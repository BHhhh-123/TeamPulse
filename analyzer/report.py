"""AI 周报生成 — 从团队聚合数据生成管理层自然语言报告 (Bilingual EN/ZH)"""

import json
import logging
from config import (
    OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL,
    REPORT_TEMPERATURE, MAX_RETRIES, API_TIMEOUT,
)
from openai import OpenAI

logger = logging.getLogger(__name__)

_client = None


def _get_client():
    global _client
    if _client is None:
        _client = OpenAI(api_key=OPENAI_API_KEY, base_url=OPENAI_BASE_URL)
    return _client


SYSTEM_PROMPTS = {
    "en": (
        "You are an organizational behavior analyst. "
        "Summarize insights from team-level aggregate data only. "
        "Every output must be based on statistical aggregates. "
        "Never mention any individual name. Never quote original messages. "
        "Only use percentages, trends, and common topics."
    ),
    "zh": (
        "你是一个组织行为分析师，只从团队群体数据中总结洞察。"
        "你输出的每一句话都必须基于聚合统计数据，"
        "不得提及任何个人姓名，不得引用原始消息原文。"
        "只使用百分比、趋势、常见话题。"
    ),
}

REPORT_PROMPTS = {
    "en": """Generate a management weekly report based on the following team aggregate data.

## Data Summary
{summaries}

## Full Aggregate Data
```json
{data_json}
```

## Output Structure
Please output a Markdown report with the following sections:

## Overall Sentiment Trends
- Summarize sentiment distribution across teams using percentages. No individual names.

## Teams Worth Attention
- Identify teams with significant sentiment shifts or concentrated suggestions.
- Flag any team with negative sentiment above 30%.

## High-Frequency Employee Suggestions
- List optimization suggestions proactively raised by employees, grouped by team.
- Never quote original text — only summarize themes and directions.

## Hot Topics This Week
- List the core discussion themes across or within teams.

## Rules
- No personal information whatsoever.
- No original message quotes.
- Use only statistics and percentages.
- If data is insufficient for solid conclusions, state so honestly.""",

    "zh": """基于以下团队聚合统计数据，生成一份管理层周报。

## 数据摘要
{summaries}

## 完整聚合数据
```json
{data_json}
```

## 输出要求
请按以下结构输出 Markdown 格式周报：

## 整体情绪趋势
- 总结各团队整体情绪分布，使用百分比，不提及个人。

## 值得关注的团队
- 指出情绪显著变化或建议集中的团队，分析可能原因。
- 如果某团队负向率超过30%，特别标注。

## 员工主动提出的高频建议
- 分团队列出员工通过关键词主动提出的优化建议。
- 禁止引用原文，只概括方向和主题。

## 本周热议话题
- 列出跨团队或各团队内的核心讨论主题。

## 规则
- 不得提及任何个人信息。
- 不得引用原始发言原文。
- 只使用统计数据和百分比。
- 如果数据不足以得出结论，如实说明。""",
}

EMPTY_DATA_MESSAGES = {
    "en": "Insufficient data to generate reliable insights this week. Continue observing next week.",
    "zh": "本周数据不足以生成可靠洞察，建议下周继续观察。",
}

ERROR_MESSAGES = {
    "en": "Report generation failed. Please try again later.",
    "zh": "报告生成失败，请稍后重试。",
}


def _call_llm(prompt, system_prompt):
    """调用 LLM 生成报告。"""
    client = _get_client()
    for attempt in range(MAX_RETRIES):
        try:
            resp = client.chat.completions.create(
                model=OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": prompt},
                ],
                temperature=REPORT_TEMPERATURE,
                max_tokens=1200,
                timeout=API_TIMEOUT,
            )
            return resp.choices[0].message.content.strip()
        except Exception as e:
            logger.warning(f"Report generation retry {attempt+1}/{MAX_RETRIES}: {e}")
            if attempt == MAX_RETRIES - 1:
                return ERROR_MESSAGES.get("en", "Report generation failed.")
    return ""


def generate_weekly_report(aggregated_data, lang="en"):
    """Generate a management-facing natural-language weekly report.

    Args:
        aggregated_data: team-level aggregate dict
        lang: "en" or "zh" — report output language

    Constraints: no individual names, no original message quotes.
    """
    if not aggregated_data:
        return EMPTY_DATA_MESSAGES.get(lang, EMPTY_DATA_MESSAGES["en"])

    # Build structured summary
    summaries = []
    for team, data in aggregated_data.items():
        sent = data.get("sentiment", {})
        total = sum(sent.values()) or 1
        pos_pct = round(sent.get("正向", 0) / total * 100, 1)
        neg_pct = round(sent.get("负向", 0) / total * 100, 1)
        topics = [t[0] for t in data.get("topics", [])[:5]]
        suggestions = data.get("suggestions", [])[:5]

        if lang == "zh":
            summaries.append(
                f"**{team}**：消息总数{total}，正向{pos_pct}%，负向{neg_pct}%。"
                f"热门话题：{'、'.join(topics) if topics else '无'}。"
                f"员工建议：{'；'.join(suggestions) if suggestions else '无'}。"
            )
        else:
            summaries.append(
                f"**{team}**: {total} messages, {pos_pct}% positive, {neg_pct}% negative. "
                f"Hot topics: {', '.join(topics) if topics else 'none'}. "
                f"Suggestions: {'; '.join(suggestions) if suggestions else 'none'}."
            )

    data_json = json.dumps(aggregated_data, ensure_ascii=False, indent=2)

    prompt_template = REPORT_PROMPTS.get(lang, REPORT_PROMPTS["en"])
    prompt = prompt_template.format(
        summaries=chr(10).join(summaries),
        data_json=data_json,
    )

    system_prompt = SYSTEM_PROMPTS.get(lang, SYSTEM_PROMPTS["en"])

    return _call_llm(prompt, system_prompt)
