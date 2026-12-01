
import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()

@dataclass(frozen=True)
class Config:
    bot_token: str
    owner_id: int
    db_path: str
    max_search_results: int

def load_config() -> Config:
    token = os.getenv("BOT_TOKEN", "").strip()
    owner = os.getenv("OWNER_ID", "").strip()

    if not token:
        raise RuntimeError("Укажи BOT_TOKEN в .env")

    if not owner.isdigit():
        raise RuntimeError("Укажи числовой OWNER_ID в .env")

    return Config(
        bot_token=token,
        owner_id=int(owner),
        db_path=os.getenv("DB_PATH", "shadowtrace.db"),
        max_search_results=8
    )

