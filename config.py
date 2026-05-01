"""OrgSense 全局配置 — 兼容 OpenAI / DeepSeek / 智谱 等兼容 API"""

import os
from pathlib import Path

# 自动加载项目根目录的 .env 文件
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent / ".env")
except ImportError:
    pass

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.deepseek.com/v1")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "deepseek-chat")

SENTIMENT_TEMPERATURE = 0.2
REPORT_TEMPERATURE = 0.4
TOPIC_TEMPERATURE = 0.3

MIN_TEAM_SIZE = 5
MAX_WORKERS = 5
MAX_RETRIES = 3
API_TIMEOUT = 60

SAMPLE_DATA_PATH = "data/sample_chats.json"
SAMPLE_DATA_PATH_EN = "data/sample_chats_en.json"
CACHE_PATH = "data/aggregated_cache.json"
