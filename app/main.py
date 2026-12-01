"""AI-менеджер для amoCRM: принимает вебхук о новом сообщении и отвечает клиенту."""
import logging

from fastapi import BackgroundTasks, FastAPI, HTTPException, Request

from . import ai, amo, store
from .config import settings

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("amo-ai-manager")

app = FastAPI(title="AI-менеджер для amoCRM")

STAGE_TITLES = {
    "qualified": "Лид квалифицирован",
    "meeting": "Назначена встреча",
    "handoff": "Нужен менеджер",
    "lost": "Отказ",
}


def parse_message(form) -> dict:
    """Достаёт поля message[add][0][...] из вебхука amoCRM."""
    prefix = "message[add][0]["
    msg: dict = {}
    for key, value in form.multi_items():
        if key.startswith(prefix):
            msg.setdefault(key[len(prefix):].split("]")[0], value)
    return msg


@app.get("/")
async def health():
    return {"status": "ok"}


@app.post("/webhook/amocrm")
async def webhook(request: Request, background: BackgroundTasks, key: str = ""):
    if not settings.webhook_secret or key != settings.webhook_secret:
        raise HTTPException(status_code=403)
    msg = parse_message(await request.form())
    text = (msg.get("text") or "").strip()
    is_lead = str(msg.get("element_type")) == str(amo.ENTITY_LEAD)
    if text and is_lead and msg.get("type") != "outgoing":
        background.add_task(handle, int(msg["element_id"]), text)
    # amoCRM ждёт быстрый ответ, вся работа идёт в фоне
    return {"ok": True}


async def handle(lead_id: int, text: str) -> None:
    try:
        store.add(lead_id, "user", text)
        lead = await amo.get_lead(lead_id)
        if lead.get("status_id") in settings.silent_status_ids:
            log.info("lead %s: сделку ведёт менеджер, агент молчит", lead_id)
            return

        decision = await ai.decide(store.history(lead_id), lead)
        if not decision.reply:
            return
        store.add(lead_id, "assistant", decision.reply)

        new_status = settings.stages.get(decision.stage) or None
        if new_status == lead.get("status_id"):
            new_status = None
        await amo.update_lead(lead_id, decision.reply, new_status)
        await amo.send_reply(lead_id)

        if new_status:
            lines = [f"🤖 {STAGE_TITLES.get(decision.stage, decision.stage)}", decision.summary]
            lines += [f"• {k}: {v}" for k, v in decision.details.items()]
            await amo.add_note(lead_id, "\n".join(filter(None, lines)))
        log.info("lead %s: ответ отправлен, этап %s", lead_id, decision.stage)
    except Exception:
        log.exception("lead %s: ошибка обработки", lead_id)
