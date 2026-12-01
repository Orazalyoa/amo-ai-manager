"""Минимальный клиент amoCRM API v4."""
import httpx

from .config import settings

ENTITY_LEAD = 2


def _client() -> httpx.AsyncClient:
    return httpx.AsyncClient(
        base_url=settings.base_url,
        headers={"Authorization": f"Bearer {settings.amo_token}"},
        timeout=20,
    )


async def get_lead(lead_id: int) -> dict:
    async with _client() as c:
        r = await c.get(f"/api/v4/leads/{lead_id}", params={"with": "contacts"})
        r.raise_for_status()
        return r.json()


async def update_lead(lead_id: int, reply: str, status_id: int | None = None) -> None:
    body: dict = {
        "custom_fields_values": [
            {"field_id": settings.reply_field_id, "values": [{"value": reply}]}
        ]
    }
    if status_id:
        body["status_id"] = status_id
        if settings.pipeline_id:
            body["pipeline_id"] = settings.pipeline_id
    async with _client() as c:
        r = await c.patch(f"/api/v4/leads/{lead_id}", json=body)
        r.raise_for_status()


async def add_note(lead_id: int, text: str) -> None:
    async with _client() as c:
        r = await c.post(
            f"/api/v4/leads/{lead_id}/notes",
            json=[{"note_type": "common", "params": {"text": text}}],
        )
        r.raise_for_status()


async def send_reply(lead_id: int) -> None:
    """Запускает Salesbot, который отправляет клиенту текст из поля «AI ответ»."""
    async with _client() as c:
        r = await c.post(
            "/api/v2/salesbot/run",
            json=[{"bot_id": settings.salesbot_id, "entity_id": lead_id, "entity_type": ENTITY_LEAD}],
        )
        r.raise_for_status()
