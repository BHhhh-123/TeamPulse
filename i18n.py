"""OrgSense 国际化 — English / 中文

Usage:
    from i18n import t
    t("select_team")  # returns the string in current language

Set language via:
    set_lang("en")  # or "zh"
    get_lang()      # returns "en" or "zh"
"""

_lang = "en"  # 默认英文

STRINGS = {
    # ── 侧边栏 ──
    "app_subtitle": {
        "en": "Team-level Sensing · Anonymized · Non-surveillance",
        "zh": "团队级感知 · 匿名化 · 非监控",
    },
    "select_team": {
        "en": "Select Teams",
        "zh": "选择团队",
    },
    "select_team_help": {
        "en": "Only show data for selected teams",
        "zh": "仅显示选中团队的数据",
    },
    "date_range": {
        "en": "Date Range",
        "zh": "日期范围",
    },
    "data_updated": {
        "en": "Data updated",
        "zh": "数据更新时间",
    },
    "msg_count": {
        "en": "Messages analyzed",
        "zh": "覆盖消息数",
    },
    "team_count": {
        "en": "Teams aggregated",
        "zh": "聚合团队数",
    },
    "reanalyze_btn": {
        "en": "Re-analyze (calls AI)",
        "zh": "重新分析（调用AI）",
    },
    "model_label": {
        "en": "Model: {model} | Min {size} persons/team",
        "zh": "模型：{model} | 最少{size}人/团队",
    },
    "language_label": {
        "en": "Language / 语言",
        "zh": "Language / 语言",
    },
    # ── 主区域 ──
    "page_title": {
        "en": "OrgSense — Organizational Sentiment Dashboard",
        "zh": "OrgSense — 组织氛围感知看板",
    },
    "privacy_notice": {
        "en": "All data is anonymized. Only team-level statistics are shown. Individuals cannot be identified.",
        "zh": "所有数据均已匿名化，仅展示团队级统计，无法反查个人。",
    },
    # ── KPI ──
    "positive_rate": {
        "en": "Positive Rate",
        "zh": "正向率",
    },
    "negative_rate": {
        "en": "Negative Rate",
        "zh": "负向率",
    },
    "total_suggestions": {
        "en": "Total Suggestions",
        "zh": "总建议数",
    },
    "team_count_kpi": {
        "en": "Teams",
        "zh": "团队数",
    },
    "positive_rate_help": {
        "en": "Percentage of positive messages in selected teams",
        "zh": "正向消息占该团队总消息的比例",
    },
    "negative_rate_help": {
        "en": "Percentage of negative messages in selected teams",
        "zh": "负向消息占该团队总消息的比例",
    },
    "suggestions_help": {
        "en": "Suggestions proactively raised by employees via keywords",
        "zh": "员工通过关键词主动提出的优化建议",
    },
    "team_count_help": {
        "en": "Number of teams under current filter",
        "zh": "当前筛选条件下的团队数量",
    },
    # ── 图表 ──
    "sentiment_dist": {
        "en": "Sentiment Distribution (by Team)",
        "zh": "情绪分布（按团队）",
    },
    "sentiment_trend": {
        "en": "Sentiment Trend",
        "zh": "情绪趋势",
    },
    "select_team_trend": {
        "en": "Select a team to view trend",
        "zh": "选择团队查看趋势",
    },
    "positive": {
        "en": "Positive",
        "zh": "正向",
    },
    "neutral": {
        "en": "Neutral",
        "zh": "中性",
    },
    "negative": {
        "en": "Negative",
        "zh": "负向",
    },
    "hot_topics": {
        "en": "Hot Topics",
        "zh": "热门话题",
    },
    "topic": {
        "en": "Topic",
        "zh": "话题",
    },
    "mention_count": {
        "en": "Mentions",
        "zh": "提及次数",
    },
    "employee_suggestions": {
        "en": "Employee Suggestions",
        "zh": "员工建议",
    },
    "suggestion_count": {
        "en": "{n} suggestion(s)",
        "zh": "{n} 条建议",
    },
    "ai_report": {
        "en": "AI Management Weekly Report",
        "zh": "AI 管理周报",
    },
    "generate_report_btn": {
        "en": "Generate AI Report",
        "zh": "生成 AI 周报",
    },
    "generating_report": {
        "en": "Generating management report (calling AI)...",
        "zh": "正在生成管理层周报（调用 AI）...",
    },
    # ── 提示/警告 ──
    "no_team_selected": {
        "en": "Select at least one team to view sentiment distribution",
        "zh": "选择至少一个团队查看情绪分布",
    },
    "no_trend_data": {
        "en": "No data for this team in the selected date range",
        "zh": "该团队在当前日期范围内无数据",
    },
    "select_team_prompt": {
        "en": "Select a team to view sentiment trend",
        "zh": "选择一个团队查看情绪趋势",
    },
    "no_topic_data": {
        "en": "No topic data yet. Run analysis first.",
        "zh": "暂无话题数据，请先运行分析",
    },
    "no_topic_team": {
        "en": "Select at least one team to view hot topics",
        "zh": "选择至少一个团队查看热门话题",
    },
    "no_suggestion_team": {
        "en": "Select at least one team to view suggestions",
        "zh": "选择至少一个团队查看建议",
    },
    "no_data_for_report": {
        "en": "No data under current filter. Cannot generate report.",
        "zh": "当前筛选条件下无数据，无法生成报告",
    },
    "report_placeholder": {
        "en": "Click 'Generate AI Report' for an AI-powered management summary based on current filters.",
        "zh": "点击「生成 AI 周报」获取基于当前筛选条件的智能管理报告",
    },
    "analyzing_data": {
        "en": "Analyzing data (calling AI for sentiment classification and topic extraction, ~1-2 min)...",
        "zh": "正在分析数据（调用 AI 进行情绪分类和话题提取，约需1-2分钟）...",
    },
    # ── 底部 ──
    "ethics_footer": {
        "en": (
            "<strong>Ethics Notice</strong>: All data is anonymized. "
            "Only team-level statistics are displayed. "
            "This tool cannot trace individual identities or original messages. "
            "OrgSense is a team sensing tool, not a surveillance system."
        ),
        "zh": (
            "<strong>道德声明</strong>：所有数据均已匿名化处理，仅展示团队级统计指标。"
            "本工具无法反查个人身份或原始消息内容。"
            "OrgSense 是团队感知工具，不是个人监控系统。"
        ),
    },
    # ── Browser tab ──
    "browser_title": {
        "en": "OrgSense — Organizational Sentiment",
        "zh": "OrgSense — 组织氛围感知",
    },
    # ── 事件分析 ──
    "event_analysis": {
        "en": "Event Analysis",
        "zh": "事件分析",
    },
    "event_date": {
        "en": "Event Date",
        "zh": "事件日期",
    },
    "event_label": {
        "en": "Event Label (optional)",
        "zh": "事件标签（可选）",
    },
    "compare_window": {
        "en": "Compare Window (days)",
        "zh": "对比窗口（天）",
    },
    "before_event": {
        "en": "Before Event",
        "zh": "事件前",
    },
    "after_event": {
        "en": "After Event",
        "zh": "事件后",
    },
    "change_label": {
        "en": "Change",
        "zh": "变化",
    },
    "no_event_data": {
        "en": "Select an event date to compare sentiment before vs after.",
        "zh": "选择一个事件日期来对比前后情绪变化。",
    },
    # ── 异常检测 ──
    "anomaly_alerts": {
        "en": "Anomaly Alerts",
        "zh": "异常警报",
    },
    "no_anomalies": {
        "en": "No significant anomalies detected in the current date range.",
        "zh": "当前日期范围内未检测到显著异常。",
    },
    "pos_delta": {
        "en": "Positive",
        "zh": "正向",
    },
    "neg_delta": {
        "en": "Negative",
        "zh": "负向",
    },
    "neu_delta": {
        "en": "Neutral",
        "zh": "中性",
    },
    "avg_daily": {
        "en": "avg/day",
        "zh": "日均",
    },
}


def set_lang(lang):
    global _lang
    if lang in ("en", "zh"):
        _lang = lang


def get_lang():
    return _lang


def t(key, **kwargs):
    """Get translated string. Usage: t("select_team") or t("model_label", model="deepseek-chat", size=5)"""
    entry = STRINGS.get(key, {})
    text = entry.get(_lang) or entry.get("en", key)
    if kwargs:
        text = text.format(**kwargs)
    return text
