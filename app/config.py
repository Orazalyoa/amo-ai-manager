import os
from dataclasses import dataclass, field

from dotenv import load_dotenv

load_dotenv()


def _int(name: str, default: int = 0) -> int:
    value = os.getenv(name, "").strip()
    return int(value) if value else default


@dataclass(frozen=True)
class Settings:
    # amoCRM
    amo_subdomain: str = os.getenv("AMO_SUBDOMAIN", "")
    amo_domain: str = os.getenv("AMO_DOMAIN", "amocrm.ru")
    amo_token: str = os.getenv("AMO_TOKEN", "")
    reply_field_id: int = _int("AMO_REPLY_FIELD_ID")
    salesbot_id: int = _int("AMO_SALESBOT_ID")
    pipeline_id: int = _int("AMO_PIPELINE_ID")

    # Этапы воронки, куда агент переносит сделку (ID статусов amoCRM)
    stages: dict = field(default_factory=lambda: {
        "qualified": _int("STATUS_QUALIFIED"),
        "meeting": _int("STATUS_MEETING"),
        "handoff": _int("STATUS_HANDOFF"),
        "lost": _int("STATUS_LOST"),
    })

    # OpenAI (или любой совместимый API)
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_base_url: str = os.getenv("OPENAI_BASE_URL", "")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    # Сервис
    webhook_secret: str = os.getenv("WEBHOOK_SECRET", "")
    history_limit: int = _int("HISTORY_LIMIT", 20)
    db_path: str = os.getenv("DB_PATH", "data/dialogs.db")

    @property
    def base_url(self) -> str:
        return f"https://{self.amo_subdomain}.{self.amo_domain}"

    @property
    def silent_status_ids(self) -> set[int]:
        """На этих этапах сделку ведёт человек, агент молчит."""
        return {v for k, v in self.stages.items() if k in ("meeting", "handoff", "lost") and v}


settings = Settings()
