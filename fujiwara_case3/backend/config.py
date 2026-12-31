"""アプリケーション設定（環境変数・パス）. """
from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

DB_PATH = DATA_DIR / "nexus.db"
DATABASE_URL = f"sqlite:///{DB_PATH.as_posix()}"

# エージェントの記憶（短期＝会話履歴、長期＝セッション横断の知識）を保存するファイル
MEMORY_DIR = DATA_DIR / "memory"
SHORT_TERM_MEMORY_DIR = MEMORY_DIR / "short_term"
LONG_TERM_MEMORY_PATH = MEMORY_DIR / "long_term.json"
SHORT_TERM_MEMORY_DIR.mkdir(parents=True, exist_ok=True)

FRONTEND_DIR = BASE_DIR / "frontend"

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY", "").strip()
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com").strip()
DEEPSEEK_MODEL_NAME = os.getenv("DEEPSEEK_MODEL_NAME", "deepseek-flash").strip()

APPROVAL_THRESHOLD = int(os.getenv("APPROVAL_THRESHOLD", "3000000"))

COMPANY_NAME = "ネクスティエレクトロニクス株式会社"
COMPANY_SHORT = "NEXTY Electronics"
