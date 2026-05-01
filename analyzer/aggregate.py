"""团队级聚合分析 — 情绪分类、话题提取、建议收集"""

import re
import json
import logging
from typing import Optional
from collections import defaultdict
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

from openai import OpenAI
from config import (
    OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL,
    SENTIMENT_TEMPERATURE, TOPIC_TEMPERATURE,
    MAX_WORKERS, MAX_RETRIES, API_TIMEOUT, MIN_TEAM_SIZE,
)

logger = logging.getLogger(__name__)

_client = None


def _get_client():
    global _client
    if _client is None:
        _client = OpenAI(api_key=OPENAI_API_KEY, base_url=OPENAI_BASE_URL)
    return _client


# ── 建议提取（纯规则，不调用API） ──

_SUGGESTION_KEYWORDS = re.compile(
    r'(?:建议|希望|能不能|可否|如果可以|提议|能否|期望)'
)


def extract_suggestions(texts):
    """从消息列表中提取建议类内容，去重返回。"""
    suggestions = []
    seen = set()
    for text in texts:
        if _SUGGESTION_KEYWORDS.search(text):
            # 取关键词之后的部分
            cleaned = text.strip()
            if len(cleaned) > 2 and cleaned not in seen:
                seen.add(cleaned)
                suggestions.append(cleaned)
    return suggestions


# ── 情绪分类 ──

SENTIMENT_PROMPT = """判断以下工作消息的情绪倾向，只回一个词：正向、中性、负向。

消息：{text}

情绪："""


def classify_sentiment(text: str) -> str:
    """调用 LLM 判断单条消息的情绪类别。"""
    if not text.strip():
        return "中性"

    client = _get_client()
    for attempt in range(MAX_RETRIES):
        try:
            resp = client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "你是一个情绪分类助手，只回复正向、中性或负向。"},
                    {"role": "user", "content": SENTIMENT_PROMPT.format(text=text[:500])},
                ],
                temperature=SENTIMENT_TEMPERATURE,
                max_tokens=10,
                timeout=API_TIMEOUT,
            )
            label = resp.choices[0].message.content.strip()
            if "正向" in label:
                return "正向"
            elif "负向" in label:
                return "负向"
            else:
                return "中性"
        except Exception as e:
            logger.warning(f"情绪分类重试 {attempt+1}/{MAX_RETRIES}: {e}")
            if attempt == MAX_RETRIES - 1:
                return "中性"
    return "中性"


def _classify_batch(texts):
    """并发对多条消息进行情绪分类。"""
    if not texts:
        return []
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {executor.submit(classify_sentiment, t): i for i, t in enumerate(texts)}
        results = [""] * len(texts)
        for future in as_completed(futures):
            idx = futures[future]
            results[idx] = future.result()
    return results


# ── 话题提取 ──

TOPIC_PROMPT = """分析以下团队工作消息，提取5个最频繁讨论的话题标签。
只返回JSON数组，每个元素为 [话题名, 出现次数]。
话题应简短（2-5字），如"流程优化"、"技术债务"、"客户反馈"。

消息集：
{texts}

输出（仅JSON）："""


def extract_topics(team_texts):
    """从团队文本集中提取话题标签。"""
    if not team_texts:
        return []

    combined = "\n".join(f"- {t[:200]}" for t in team_texts[:30])

    client = _get_client()
    for attempt in range(MAX_RETRIES):
        try:
            resp = client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "你是一个文本分析助手，只输出JSON。"},
                    {"role": "user", "content": TOPIC_PROMPT.format(texts=combined)},
                ],
                temperature=TOPIC_TEMPERATURE,
                max_tokens=300,
                timeout=API_TIMEOUT,
            )
            raw = resp.choices[0].message.content.strip()
            raw = raw.strip("```json").strip("```").strip()
            topics = json.loads(raw)
            return [(t[0], int(t[1])) for t in topics[:10]]
        except Exception as e:
            logger.warning(f"话题提取重试 {attempt+1}/{MAX_RETRIES}: {e}")
            if attempt == MAX_RETRIES - 1:
                return []
    return []


# ── 团队聚合 ──

def aggregate_by_team(
    messages,
    min_team_size: int = MIN_TEAM_SIZE,
    mock_sentiment: Optional[str] = None,
    mock_topics: Optional[list] = None,
):
    """输入消息列表（已匿名化），输出团队级聚合数据。

    Args:
        messages: [{team, text, time}, ...]
        min_team_size: 团队最少人数阈值
        mock_sentiment: 测试用，跳过真实API调用
        mock_topics: 测试用，跳过真实API调用

    Returns:
        {team_name: {sentiment: {...}, trend: [...], topics: [...], suggestions: [...]}}
    """
    if not messages:
        return {}

    # 1. 按团队分组
    team_msgs = defaultdict(list)
    for m in messages:
        team_msgs[m["team"]].append(m)

    # 2. 过滤人数不足的团队
    team_msgs = {
        team: msgs
        for team, msgs in team_msgs.items()
        if len(msgs) >= min_team_size
    }
    if not team_msgs:
        return {}

    # 3. 收集所有文本用于情绪分类
    all_texts = [m["text"] for m in messages
                 if m["team"] in team_msgs]

    if mock_sentiment:
        sentiments = [mock_sentiment] * len(all_texts)
    else:
        sentiments = _classify_batch(all_texts)

    # 建立 text → sentiment 映射
    text_sent_map = dict(zip(all_texts, sentiments))

    result = {}
    for team, msgs in team_msgs.items():
        team_texts = [m["text"] for m in msgs]

        # 情绪统计
        sent_counts = {"正向": 0, "中性": 0, "负向": 0}
        for t in team_texts:
            label = text_sent_map.get(t, "中性")
            sent_counts[label] += 1

        # 按天趋势
        date_buckets = defaultdict(lambda: {"正向": 0, "中性": 0, "负向": 0})
        for m in msgs:
            day = m["time"][:10]
            label = text_sent_map.get(m["text"], "中性")
            date_buckets[day][label] += 1

        trend = [
            {"date": d, **counts}
            for d, counts in sorted(date_buckets.items())
        ]

        # 话题
        if mock_topics is not None:
            topics = mock_topics
        elif mock_sentiment:
            topics = []
        else:
            topics = extract_topics(team_texts)

        # 建议
        suggestions = extract_suggestions(team_texts)

        result[team] = {
            "sentiment": sent_counts,
            "trend": trend,
            "topics": topics,
            "suggestions": suggestions,
        }

    return result
