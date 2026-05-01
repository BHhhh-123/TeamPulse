"""AI 周报生成模块的测试 — 验证行为而非实现"""

from unittest.mock import patch
from analyzer.report import generate_weekly_report


SAMPLE_DATA = {
    "售后": {
        "sentiment": {"正向": 25, "中性": 40, "负向": 15},
        "trend": [
            {"date": "2026-04-20", "正向": 5, "中性": 8, "负向": 3},
            {"date": "2026-04-21", "正向": 6, "中性": 10, "负向": 2},
        ],
        "topics": [("流程优化", 12), ("客户投诉", 8), ("培训需求", 6)],
        "suggestions": ["希望简化退款流程", "建议增加培训次数"],
    },
    "研发": {
        "sentiment": {"正向": 30, "中性": 20, "负向": 10},
        "trend": [
            {"date": "2026-04-20", "正向": 8, "中性": 5, "负向": 2},
            {"date": "2026-04-21", "正向": 7, "中性": 6, "负向": 3},
        ],
        "topics": [("技术债务", 15), ("代码评审", 10)],
        "suggestions": ["希望能引入自动化测试"],
    },
}

MOCK_REPORT_EN = """## Overall Sentiment Trends
Positive rate ~55%, neutral ~30%, negative ~15%.

## Teams Worth Attention
- After-sales: negative ratio elevated, recommend attention
- R&D: overall sentiment healthy

## Employee Suggestions
- After-sales: simplify refund process, increase training
- R&D: introduce automated testing

## Hot Topics
- Process optimization, technical debt
"""


def test_returns_markdown_string():
    with patch("analyzer.report._call_llm") as mock_llm:
        mock_llm.return_value = MOCK_REPORT_EN
        result = generate_weekly_report(SAMPLE_DATA)
        assert isinstance(result, str)
        assert len(result) > 50


def test_contains_required_sections():
    with patch("analyzer.report._call_llm") as mock_llm:
        mock_llm.return_value = MOCK_REPORT_EN
        result = generate_weekly_report(SAMPLE_DATA)
        assert "Sentiment" in result or "Trends" in result or "情绪" in result or "趋势" in result


def test_no_individual_names_in_output():
    with patch("analyzer.report._call_llm") as mock_llm:
        mock_llm.return_value = MOCK_REPORT_EN
        result = generate_weekly_report(SAMPLE_DATA)
        assert "张三" not in result
        assert "李四" not in result


def test_handles_empty_data():
    result = generate_weekly_report({})
    assert len(result) > 0


def test_handles_single_team():
    single_team = {"产品": SAMPLE_DATA["售后"]}
    with patch("analyzer.report._call_llm") as mock_llm:
        mock_llm.return_value = MOCK_REPORT_EN
        result = generate_weekly_report(single_team)
        assert isinstance(result, str)


def test_prompt_forbids_individual_references():
    """验证 prompt 包含禁止引用个人的指令 — EN 版本"""
    with patch("analyzer.report._call_llm") as mock_llm:
        mock_llm.return_value = MOCK_REPORT_EN
        generate_weekly_report(SAMPLE_DATA, lang="en")
        system_prompt = mock_llm.call_args[0][1]
        assert "individual" in system_prompt.lower() or "personal" in system_prompt.lower()


def test_prompt_forbids_individual_references_zh():
    """验证中文 prompt 包含禁止引用个人的指令"""
    with patch("analyzer.report._call_llm") as mock_llm:
        mock_llm.return_value = MOCK_REPORT_EN
        generate_weekly_report(SAMPLE_DATA, lang="zh")
        system_prompt = mock_llm.call_args[0][1]
        assert "个人" in system_prompt


def test_chinese_lang_uses_chinese_prompt():
    """中文模式下使用中文 prompt"""
    with patch("analyzer.report._call_llm") as mock_llm:
        mock_llm.return_value = "# 周报\n内容"
        generate_weekly_report(SAMPLE_DATA, lang="zh")
        user_prompt = mock_llm.call_args[0][0]
        assert "数据摘要" in user_prompt or "情绪" in user_prompt
