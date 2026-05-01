"""异常检测模块的测试 — 验证行为而非实现"""

from analyzer.anomaly import detect_anomalies, compare_event


class TestDetectAnomalies:
    """情绪异常波动检测"""

    def test_returns_empty_for_stable_data(self):
        """稳定数据不应产生警报"""
        trend = [
            {"date": "2026-04-20", "正向": 5, "中性": 8, "负向": 3},
            {"date": "2026-04-21", "正向": 6, "中性": 7, "负向": 3},
            {"date": "2026-04-22", "正向": 5, "中性": 8, "负向": 4},
            {"date": "2026-04-23", "正向": 4, "中性": 9, "负向": 3},
            {"date": "2026-04-24", "正向": 6, "中性": 7, "负向": 3},
            {"date": "2026-04-25", "正向": 5, "中性": 8, "负向": 2},
            {"date": "2026-04-26", "正向": 5, "中性": 9, "负向": 3},
        ]
        result = detect_anomalies(trend)
        assert result == []

    def test_detects_sudden_negative_spike(self):
        """检测突发的负向情绪飙升"""
        trend = [
            {"date": "2026-04-20", "正向": 10, "中性": 5, "负向": 1},
            {"date": "2026-04-21", "正向": 9, "中性": 6, "负向": 2},
            {"date": "2026-04-22", "正向": 2, "中性": 3, "负向": 12},  # 突变
            {"date": "2026-04-23", "正向": 8, "中性": 5, "负向": 3},
            {"date": "2026-04-24", "正向": 10, "中性": 4, "负向": 1},
        ]
        result = detect_anomalies(trend)
        assert len(result) >= 1
        assert result[0]["date"] == "2026-04-22"
        assert result[0]["direction"] == "negative_spike"

    def test_detects_positive_surge(self):
        """检测突发的正向情绪飙升"""
        trend = [
            {"date": "2026-04-20", "正向": 3, "中性": 6, "负向": 7},
            {"date": "2026-04-21", "正向": 4, "中性": 5, "负向": 6},
            {"date": "2026-04-22", "正向": 15, "中性": 2, "负向": 1},  # 突变
            {"date": "2026-04-23", "正向": 3, "中性": 6, "负向": 7},
        ]
        result = detect_anomalies(trend)
        assert len(result) >= 1
        assert result[0]["direction"] == "positive_surge"

    def test_handles_short_data(self):
        """数据太少时返回空"""
        trend = [
            {"date": "2026-04-20", "正向": 5, "中性": 3, "负向": 2},
            {"date": "2026-04-21", "正向": 6, "中性": 4, "负向": 1},
        ]
        result = detect_anomalies(trend)
        assert result == []

    def test_includes_severity_in_result(self):
        """异常结果包含严重程度"""
        trend = [
            {"date": "2026-04-20", "正向": 10, "中性": 5, "负向": 1},
            {"date": "2026-04-21", "正向": 10, "中性": 4, "负向": 1},
            {"date": "2026-04-22", "正向": 0, "中性": 2, "负向": 20},
            {"date": "2026-04-23", "正向": 10, "中性": 5, "负向": 1},
            {"date": "2026-04-24", "正向": 9, "中性": 6, "负向": 2},
        ]
        result = detect_anomalies(trend)
        assert "severity" in result[0]
        assert result[0]["severity"] in ("high", "medium", "low")

    def test_returns_multiple_anomalies(self):
        """连续多天异常都能检测到"""
        trend = [
            {"date": "2026-04-20", "正向": 10, "中性": 5, "负向": 1},
            {"date": "2026-04-21", "正向": 1, "中性": 2, "负向": 15},
            {"date": "2026-04-22", "正向": 10, "中性": 4, "负向": 1},
            {"date": "2026-04-23", "正向": 2, "中性": 3, "负向": 14},
            {"date": "2026-04-24", "正向": 10, "中性": 5, "负向": 1},
        ]
        result = detect_anomalies(trend)
        assert len(result) >= 2


class TestCompareEvent:
    """事件前后对比分析"""

    def test_compares_before_and_after(self):
        trend = [
            {"date": "2026-04-20", "正向": 10, "中性": 5, "负向": 2},
            {"date": "2026-04-21", "正向": 9, "中性": 6, "负向": 3},
            {"date": "2026-04-22", "正向": 8, "中性": 5, "负向": 4},
            {"date": "2026-04-23", "正向": 4, "中性": 3, "负向": 10},  # event here
            {"date": "2026-04-24", "正向": 3, "中性": 4, "负向": 9},
            {"date": "2026-04-25", "正向": 2, "中性": 5, "负向": 8},
            {"date": "2026-04-26", "正向": 2, "中性": 4, "负向": 10},
        ]
        result = compare_event(trend, "2026-04-23", window=2)
        assert "before" in result
        assert "after" in result
        # 事件后负向应更高
        assert result["before"]["avg_negative"] < result["after"]["avg_negative"]

    def test_handles_event_at_start(self):
        """事件在数据开头时，before 为空"""
        trend = [
            {"date": "2026-04-20", "正向": 5, "中性": 5, "负向": 5},
            {"date": "2026-04-21", "正向": 6, "中性": 4, "负向": 4},
        ]
        result = compare_event(trend, "2026-04-20", window=3)
        assert result["before"] is None or result["before"]["count"] == 0

    def test_handles_event_at_end(self):
        """事件在数据末尾时，after 为空"""
        trend = [
            {"date": "2026-04-20", "正向": 5, "中性": 5, "负向": 5},
            {"date": "2026-04-21", "正向": 6, "中性": 4, "负向": 4},
        ]
        result = compare_event(trend, "2026-04-21", window=3)
        assert result["after"] is None or result["after"]["count"] == 0
