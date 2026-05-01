"""情绪异常检测 & 事件前后对比分析

- detect_anomalies: MAD-based spike detection on sentiment trends
- compare_event: before/after comparison for a given event date
"""

import statistics


def _modified_zscore(values):
    """MAD-based modified z-scores (robust for small samples)."""
    if len(values) < 2:
        return [0.0] * len(values)
    med = statistics.median(values)
    mad = statistics.median([abs(v - med) for v in values])
    if mad == 0:
        mad = 0.01
    return [0.6745 * (v - med) / mad for v in values]


def detect_anomalies(trend, sensitivity=2.5, min_deviation=0.10):
    """检测情绪趋势中的异常波动点（MAD 修正 z-score）。

    Args:
        trend: [{date, 正向, 中性, 负向}, ...] 按日期排序
        sensitivity: 修正 z-score 阈值，默认 2.5
        min_deviation: 最小绝对偏差（百分比点），低于此值不报警，默认 0.10

    Returns:
        [{date, direction, severity, detail, value, median}]
    """
    if len(trend) < 4:
        return []

    neg_rates = []
    pos_rates = []
    for d in trend:
        total = max(d["正向"] + d["中性"] + d["负向"], 1)
        neg_rates.append(d["负向"] / total)
        pos_rates.append(d["正向"] / total)

    neg_z = _modified_zscore(neg_rates)
    pos_z = _modified_zscore(pos_rates)
    neg_med = statistics.median(neg_rates)
    pos_med = statistics.median(pos_rates)

    anomalies = []

    for i, d in enumerate(trend):
        total = max(d["正向"] + d["中性"] + d["负向"], 1)

        # 负向异常
        if neg_z[i] > sensitivity and (neg_rates[i] - neg_med) > min_deviation:
            severity = "high" if neg_z[i] > sensitivity * 1.5 else "medium"
            anomalies.append({
                "date": d["date"],
                "direction": "negative_spike",
                "severity": severity,
                "value": round(neg_rates[i] * 100, 1),
                "median": round(neg_med * 100, 1),
                "z_score": round(neg_z[i], 2),
                "neg_count": d["负向"],
                "total": total,
                "detail": (
                    f"Negativity spike: {round(neg_rates[i]*100)}% "
                    f"(median {round(neg_med*100)}%, z={neg_z[i]:.1f})"
                ),
            })

        # 正向异常
        if pos_z[i] > sensitivity and (pos_rates[i] - pos_med) > min_deviation:
            severity = "high" if pos_z[i] > sensitivity * 1.5 else "medium"
            anomalies.append({
                "date": d["date"],
                "direction": "positive_surge",
                "severity": severity,
                "value": round(pos_rates[i] * 100, 1),
                "median": round(pos_med * 100, 1),
                "z_score": round(pos_z[i], 2),
                "pos_count": d["正向"],
                "total": total,
                "detail": (
                    f"Positivity surge: {round(pos_rates[i]*100)}% "
                    f"(median {round(pos_med*100)}%, z={pos_z[i]:.1f})"
                ),
            })

    return anomalies


def compare_event(trend, event_date, window=3):
    """对比事件日前后的情绪变化。

    Args:
        trend: [{date, 正向, 中性, 负向}, ...]
        event_date: 事件日期 "YYYY-MM-DD"
        window: 前后各取几天

    Returns:
        {"before": {avg_positive, avg_neutral, avg_negative, count},
         "after": {...},
         "change": {positive_delta, negative_delta}}
    """
    before = []
    after = []
    for d in trend:
        if d["date"] < event_date:
            before.append(d)
        elif d["date"] > event_date:
            after.append(d)

    before = before[-window:] if len(before) > window else before
    after = after[:window]

    def _avg(items):
        if not items:
            return None
        n = len(items)
        return {
            "avg_positive": round(sum(x["正向"] for x in items) / n, 1),
            "avg_neutral": round(sum(x["中性"] for x in items) / n, 1),
            "avg_negative": round(sum(x["负向"] for x in items) / n, 1),
            "count": n,
        }

    b = _avg(before)
    a = _avg(after)

    change = None
    if b and a:
        change = {
            "positive_delta": round(a["avg_positive"] - b["avg_positive"], 1),
            "negative_delta": round(a["avg_negative"] - b["avg_negative"], 1),
            "neutral_delta": round(a["avg_neutral"] - b["avg_neutral"], 1),
        }

    return {"before": b, "after": a, "change": change}
