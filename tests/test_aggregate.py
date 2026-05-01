"""聚合分析模块的测试 — 验证行为而非实现"""

import pytest
from unittest.mock import patch
from analyzer.aggregate import aggregate_by_team, extract_suggestions


# ── 测试数据 ──

def _make_msg(team, text, time="2026-04-28T10:00:00"):
    return {"team": team, "text": text, "time": time}


class TestExtractSuggestions:
    """建议提取 — 不依赖外部API，纯逻辑测试"""

    def test_extracts_keyword_suggestions(self):
        texts = [
            "建议简化审批流程",
            "希望能减少会议",
            "能不能增加培训预算",
            "今天天气不错",
        ]
        result = extract_suggestions(texts)
        assert any("审批" in s for s in result)
        assert any("会议" in s for s in result)
        assert any("培训" in s for s in result)
        assert not any("天气" in s for s in result)

    def test_extracts_if_keyword(self):
        texts = ["如果可以远程办公就好了"]
        result = extract_suggestions(texts)
        assert len(result) >= 1

    def test_extracts_tiyi_keyword(self):
        texts = ["提议每周五下午不安排会议"]
        result = extract_suggestions(texts)
        assert len(result) >= 1

    def test_deduplicates_similar(self):
        texts = ["建议简化流程", "建议简化流程", "希望能简化流程"]
        result = extract_suggestions(texts)
        assert len(result) <= 3

    def test_returns_empty_for_no_suggestions(self):
        texts = ["今天天气很好", "中午吃什么"]
        result = extract_suggestions(texts)
        assert result == []


class TestAggregateByTeam:
    """团队聚合 — 核心逻辑测试"""

    def test_groups_by_team(self):
        msgs = [
            _make_msg("售后", "流程太复杂了"),
            _make_msg("售后", "希望能简化"),
            _make_msg("研发", "代码评审很有效"),
            _make_msg("研发", "需求文档清晰"),
        ]
        result = aggregate_by_team(msgs, min_team_size=2, mock_sentiment="正向")
        assert "售后" in result
        assert "研发" in result

    def test_filters_teams_below_min_size(self):
        msgs = [
            _make_msg("售后", "msg1"),
            _make_msg("售后", "msg2"),
            _make_msg("研发", "msg1"),  # 只有1条
        ]
        result = aggregate_by_team(msgs, min_team_size=2, mock_sentiment="中性")
        assert "售后" in result
        assert "研发" not in result  # 不足2人，被过滤

    def test_sentiment_counts(self):
        msgs = [
            _make_msg("售后", "msg1"),
            _make_msg("售后", "msg2"),
            _make_msg("售后", "msg3"),
            _make_msg("售后", "msg4"),
            _make_msg("售后", "msg5"),
        ]
        with patch("analyzer.aggregate._classify_batch") as mock_batch:
            mock_batch.return_value = ["正向", "正向", "中性", "负向", "负向"]
            result = aggregate_by_team(msgs, min_team_size=5, mock_topics=[])
            counts = result["售后"]["sentiment"]
            assert counts["正向"] == 2
            assert counts["中性"] == 1
            assert counts["负向"] == 2

    def test_trend_structure(self):
        msgs = [
            _make_msg("售后", "msg1", "2026-04-28T10:00:00"),
            _make_msg("售后", "msg2", "2026-04-29T10:00:00"),
            _make_msg("售后", "msg3", "2026-04-28T15:00:00"),
            _make_msg("售后", "msg4", "2026-04-29T09:00:00"),
            _make_msg("售后", "msg5", "2026-04-28T12:00:00"),
        ]
        result = aggregate_by_team(msgs, min_team_size=5, mock_sentiment="正向")
        trend = result["售后"]["trend"]
        dates = [d["date"] for d in trend]
        assert "2026-04-28" in dates
        assert "2026-04-29" in dates

    def test_produces_topics_key(self):
        msgs = [_make_msg("售后", f"msg{i}") for i in range(10)]
        result = aggregate_by_team(msgs, min_team_size=5, mock_sentiment="中性",
                                    mock_topics=[("流程问题", 5)])
        assert "topics" in result["售后"]

    def test_produces_suggestions_key(self):
        msgs = [
            _make_msg("售后", "建议简化退款流程"),
            _make_msg("售后", "其他无关消息"),
            _make_msg("售后", "msg3"),
            _make_msg("售后", "msg4"),
            _make_msg("售后", "msg5"),
        ]
        with patch("analyzer.aggregate._classify_batch",
                   return_value=["中性"] * len(msgs)):
            result = aggregate_by_team(msgs, min_team_size=5, mock_topics=[])
            assert "suggestions" in result["售后"]
            assert any("退款" in s for s in result["售后"]["suggestions"])

    def test_handles_empty_messages(self):
        result = aggregate_by_team([], min_team_size=2, mock_sentiment="正向")
        assert result == {}
