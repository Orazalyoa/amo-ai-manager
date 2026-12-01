"""Мозг агента: решает, что ответить клиенту и куда двигать сделку."""
import json
from dataclasses import dataclass
from pathlib import Path

from openai import AsyncOpenAI

from .config import settings

PROMPT = (Path(__file__).parent.parent / "prompts" / "seller.md").read_text(encoding="utf-8")

FORMAT = """
Отвечай строго JSON-объектом:
{
  "reply": "сообщение клиенту",
  "stage": "talking | qualified | meeting | handoff | lost",
  "budget": "бюджет или null",
  "need": "потребность или null",
  "deadline": "сроки или null",
  "meeting_time": "дата и время встречи или null",
  "summary": "1-2 предложения для менеджера"
}
"""

client = AsyncOpenAI(api_key=settings.openai_api_key, base_url=settings.openai_base_url or None)


@dataclass
class Decision:
    reply: str
    stage: str
    summary: str
    details: dict


async def decide(history: list[dict], lead: dict) -> Decision:
    context = f"Сделка: «{lead.get('name', '')}», сумма: {lead.get('price') or 'не указана'}."
    messages = [{"role": "system", "content": f"{PROMPT}\n\n{context}\n{FORMAT}"}, *history]
    resp = await client.chat.completions.create(
        model=settings.openai_model,
        messages=messages,
        response_format={"type": "json_object"},
        temperature=0.4,
    )
    data = json.loads(resp.choices[0].message.content or "{}")
    return Decision(
        reply=(data.get("reply") or "").strip(),
        stage=data.get("stage") or "talking",
        summary=data.get("summary") or "",
        details={k: data.get(k) for k in ("budget", "need", "deadline", "meeting_time") if data.get(k)},
    )
