"""OrgSense — 组织氛围感知看板 (Streamlit)

Team-level, anonymized, management decision support tool. / 团队级、匿名化、面向管理决策的开源工具。
"""

import json
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from config import (
    SAMPLE_DATA_PATH, SAMPLE_DATA_PATH_EN, CACHE_PATH,
    MIN_TEAM_SIZE, OPENAI_MODEL,
)
from analyzer.report import generate_weekly_report
from analyzer.anomaly import detect_anomalies, compare_event
from main import run_pipeline
from i18n import t, set_lang, get_lang

# ── 页面配置 ──
st.set_page_config(
    page_title=t("browser_title"),
    page_icon="📊",
    layout="wide",
)


# ── 加载数据 ──

@st.cache_data(show_spinner=False)
def load_cached_data(cache_path):
    cache = Path(cache_path)
    if cache.exists():
        with open(cache, "r", encoding="utf-8") as f:
            return json.load(f)
    return None


def run_analysis(data_path):
    cache_path = data_path.replace(".json", "_cache.json")
    with st.spinner(t("analyzing_data")):
        result = run_pipeline(input_path=data_path, output_path=cache_path)
    st.cache_data.clear()
    return result


# ── 侧边栏 ──

st.sidebar.title("OrgSense")

# 语言切换
lang = st.sidebar.selectbox(
    t("language_label"),
    options=["en", "zh"],
    format_func=lambda x: "English" if x == "en" else "中文",
    index=0,
)
set_lang(lang)

st.sidebar.caption(t("app_subtitle"))

# 数据源切换
data_source = st.sidebar.selectbox(
    "Data Source / 数据源",
    options=["sample_chats.json", "sample_chats_en.json"],
    format_func=lambda x: f"中文演示" if "en" not in x else "English Demo",
    index=0,
)
current_data_path = SAMPLE_DATA_PATH_EN if "en" in data_source else SAMPLE_DATA_PATH
_cache_path = current_data_path.replace(".json", "_cache.json")

# 数据源切换时清空状态
if "active_data_source" not in st.session_state:
    st.session_state.active_data_source = current_data_path
if st.session_state.active_data_source != current_data_path:
    st.cache_data.clear()
    st.session_state.active_data_source = current_data_path
    st.session_state.pop("data", None)
    st.session_state.pop("report", None)

data = st.session_state.get("data")
if data is None:
    cached = load_cached_data(_cache_path)
    if cached:
        st.session_state.data = cached
        data = cached
    else:
        result = run_analysis(current_data_path)
        st.session_state.data = result
        data = result

agg = data.get("data", {})
teams = sorted(agg.keys())

selected_teams = st.sidebar.multiselect(
    t("select_team"), teams, default=teams,
    help=t("select_team_help"),
)

all_dates = set()
for tm in teams:
    for d in agg.get(tm, {}).get("trend", []):
        all_dates.add(d["date"])
all_dates = sorted(all_dates)

if all_dates:
    date_range = st.sidebar.select_slider(
        t("date_range"),
        options=all_dates,
        value=(all_dates[0], all_dates[-1]),
    )
else:
    date_range = (None, None)

st.sidebar.divider()
st.sidebar.caption(f"{t('data_updated')}：{data.get('generated_at', 'N/A')}")
st.sidebar.caption(f"{t('msg_count')}：{data.get('message_count', 0)}")
st.sidebar.caption(f"{t('team_count')}：{data.get('team_count', 0)}")

if st.sidebar.button(f"🔄 {t('reanalyze_btn')}", type="secondary"):
    st.session_state.data = run_analysis(current_data_path)
    st.cache_data.clear()
    st.rerun()

# ── 事件分析侧边栏 ──
st.sidebar.divider()
st.sidebar.subheader(f"📅 {t('event_analysis')}")

event_date = st.sidebar.selectbox(
    t("event_date"),
    options=["(none)"] + all_dates,
    format_func=lambda x: x if x != "(none)" else ("— Select —" if lang == "en" else "— 不选 —"),
)
event_label = st.sidebar.text_input(
    t("event_label"),
    placeholder="e.g. Policy change / 如：政策调整",
)
event_window = st.sidebar.slider(
    t("compare_window"), 2, 7, 3,
)

st.sidebar.divider()
# 动态显示当前模型名称
st.sidebar.caption(t("model_label", model=OPENAI_MODEL,
                      size=data.get("min_team_size", MIN_TEAM_SIZE)))

# ── 过滤 ──

def filter_by_teams_and_date(agg_data, sel_teams, dr):
    filtered = {}
    for tm in sel_teams:
        if tm not in agg_data:
            continue
        td = agg_data[tm].copy()
        if dr[0] and dr[1]:
            td["trend"] = [
                d for d in td.get("trend", [])
                if dr[0] <= d["date"] <= dr[1]
            ]
        if td["trend"]:
            sent = {"正向": 0, "中性": 0, "负向": 0}
            for d in td["trend"]:
                sent["正向"] += d.get("正向", 0)
                sent["中性"] += d.get("中性", 0)
                sent["负向"] += d.get("负向", 0)
            td["sentiment"] = sent
        filtered[tm] = td
    return filtered


filtered_agg = filter_by_teams_and_date(agg, selected_teams, date_range)

# ── 主区域 ──

st.title(f"📊 {t('page_title')}")
st.caption(t("privacy_notice"))
st.divider()

# ── KPI ──

_total_pos = sum(tm["sentiment"]["正向"] for tm in filtered_agg.values())
_total_neu = sum(tm["sentiment"]["中性"] for tm in filtered_agg.values())
_total_neg = sum(tm["sentiment"]["负向"] for tm in filtered_agg.values())
_total_all = _total_pos + _total_neu + _total_neg
_total_sug = sum(len(tm.get("suggestions", [])) for tm in filtered_agg.values())

c1, c2, c3, c4 = st.columns(4)
c1.metric(f"😊 {t('positive_rate')}",
          f"{_total_pos / max(_total_all, 1) * 100:.1f}%",
          help=t("positive_rate_help"))
c2.metric(f"😟 {t('negative_rate')}",
          f"{_total_neg / max(_total_all, 1) * 100:.1f}%",
          help=t("negative_rate_help"))
c3.metric(f"💡 {t('total_suggestions')}", _total_sug,
          help=t("suggestions_help"))
c4.metric(f"👥 {t('team_count_kpi')}", len(filtered_agg),
          help=t("team_count_help"))

st.divider()

# ── 情绪图表 ──

col_l, col_r = st.columns(2)

with col_l:
    st.subheader(t("sentiment_dist"))
    if filtered_agg:
        tl = list(filtered_agg.keys())
        fig_bar = go.Figure(data=[
            go.Bar(name=t("positive"), x=tl,
                   y=[filtered_agg[x]["sentiment"]["正向"] for x in tl],
                   marker_color="#22c55e"),
            go.Bar(name=t("neutral"), x=tl,
                   y=[filtered_agg[x]["sentiment"]["中性"] for x in tl],
                   marker_color="#94a3b8"),
            go.Bar(name=t("negative"), x=tl,
                   y=[filtered_agg[x]["sentiment"]["负向"] for x in tl],
                   marker_color="#ef4444"),
        ])
        fig_bar.update_layout(barmode="stack", height=350, margin=dict(t=10))
        st.plotly_chart(fig_bar, use_container_width=True)
    else:
        st.info(t("no_team_selected"))

with col_r:
    st.subheader(t("sentiment_trend"))
    trend_team = st.selectbox(t("select_team_trend"), selected_teams, key="trend_team")
    if trend_team and trend_team in filtered_agg:
        tdata = filtered_agg[trend_team].get("trend", [])
        if tdata:
            df_t = pd.DataFrame(tdata)
            fig_line = go.Figure()

            # 主线
            fig_line.add_trace(go.Scatter(
                x=df_t["date"], y=df_t["正向"], mode="lines+markers",
                name=t("positive"), line=dict(color="#22c55e", width=2)))
            fig_line.add_trace(go.Scatter(
                x=df_t["date"], y=df_t["中性"], mode="lines+markers",
                name=t("neutral"), line=dict(color="#94a3b8", width=2)))
            fig_line.add_trace(go.Scatter(
                x=df_t["date"], y=df_t["负向"], mode="lines+markers",
                name=t("negative"), line=dict(color="#ef4444", width=2)))

            # 异常标记
            anomalies = detect_anomalies(tdata)
            for a in anomalies:
                marker_color = "#ef4444" if a["direction"] == "negative_spike" else "#22c55e"
                marker_symbol = "x" if a["severity"] == "high" else "diamond"
                marker_size = 16 if a["severity"] == "high" else 11
                fig_line.add_trace(go.Scatter(
                    x=[a["date"]],
                    y=[a.get("neg_count", a.get("pos_count", 0))],
                    mode="markers",
                    marker=dict(color=marker_color, size=marker_size,
                                symbol=marker_symbol, line=dict(width=2, color="white")),
                    name=f"⚠ {a['detail']}",
                    hovertemplate=f"<b>{a['detail']}</b><extra></extra>",
                ))

            fig_line.update_layout(height=380, margin=dict(t=10),
                                    hovermode="x unified",
                                    showlegend=True,
                                    legend=dict(orientation="h", y=1.15))
            st.plotly_chart(fig_line, use_container_width=True)
        else:
            st.info(t("no_trend_data"))
    else:
        st.info(t("select_team_prompt"))

st.divider()

# ── 异常警报 ──

all_anomalies = []
for tm in selected_teams:
    if tm in filtered_agg:
        td = filtered_agg[tm].get("trend", [])
        for a in detect_anomalies(td):
            a["team"] = tm
            all_anomalies.append(a)

if all_anomalies:
    st.subheader(f"🚨 {t('anomaly_alerts')} ({len(all_anomalies)})")
    alert_cols = st.columns(min(len(all_anomalies), 3))
    for i, a in enumerate(all_anomalies):
        col = alert_cols[i % 3]
        icon = "🔴" if a["direction"] == "negative_spike" else "🟢"
        sev = a["severity"].upper()
        with col:
            st.markdown(
                f"""<div style="padding:10px;border-radius:8px;border:1px solid {'#ef4444' if a['direction']=='negative_spike' else '#22c55e'};
                background:{'#fef2f2' if a['direction']=='negative_spike' else '#f0fdf4'}">
                <strong>{icon} {a['team']} — {a['date']}</strong><br>
                <span style="font-size:0.85rem">{a['detail']}</span><br>
                <span style="font-size:0.75rem;color:#6b7280">Severity: {sev}</span>
                </div>""",
                unsafe_allow_html=True,
            )
else:
    with st.expander(f"🚨 {t('anomaly_alerts')}"):
        st.caption(t("no_anomalies"))

# ── 事件对比 ──

if event_date and event_date != "(none)":
    st.divider()
    st.subheader(f"📅 {t('event_analysis')}: {event_date}"
                 + (f" — {event_label}" if event_label else ""))

    evt_cols = st.columns(len(selected_teams) if selected_teams else 1)
    for i, tm in enumerate(selected_teams):
        if tm not in filtered_agg:
            continue
        td = filtered_agg[tm].get("trend", [])
        comp = compare_event(td, event_date, window=event_window)

        col = evt_cols[i % len(evt_cols)]
        with col:
            with st.container(border=True):
                st.markdown(f"**{tm}**")

                b_c1, b_c2, b_c3 = st.columns(3)
                if comp["before"]:
                    b_c1.metric(f"← {t('before_event')} {t('neg_delta')}",
                                f"{comp['before']['avg_negative']:.1f}",
                                help=t("avg_daily"))
                    b_c2.metric(f"← {t('before_event')} {t('pos_delta')}",
                                f"{comp['before']['avg_positive']:.1f}")
                    b_c3.metric(f"← {t('before_event')} {t('neu_delta')}",
                                f"{comp['before']['avg_neutral']:.1f}")

                a_c1, a_c2, a_c3 = st.columns(3)
                if comp["after"]:
                    a_c1.metric(f"→ {t('after_event')} {t('neg_delta')}",
                                f"{comp['after']['avg_negative']:.1f}")
                    a_c2.metric(f"→ {t('after_event')} {t('pos_delta')}",
                                f"{comp['after']['avg_positive']:.1f}")
                    a_c3.metric(f"→ {t('after_event')} {t('neu_delta')}",
                                f"{comp['after']['avg_neutral']:.1f}")

                if comp["change"]:
                    neg_d = comp["change"]["negative_delta"]
                    pos_d = comp["change"]["positive_delta"]
                    st.caption(
                        f"{t('change_label')}: "
                        f"😟 {t('neg_delta')} {'+' if neg_d > 0 else ''}{neg_d:.1f}  "
                        f"😊 {t('pos_delta')} {'+' if pos_d > 0 else ''}{pos_d:.1f}"
                    )

st.divider()

# ── 热门话题 ──

st.subheader(f"🔥 {t('hot_topics')}")
if filtered_agg:
    all_t = {}
    for tm, td in filtered_agg.items():
        for topic, count in td.get("topics", []):
            all_t[topic] = all_t.get(topic, 0) + count
    if all_t:
        sorted_t = sorted(all_t.items(), key=lambda x: x[1], reverse=True)[:15]
        df_topics = pd.DataFrame(sorted_t, columns=[t("topic"), t("mention_count")])
        fig_t = px.bar(df_topics, x=t("mention_count"), y=t("topic"),
                        orientation="h", color=t("mention_count"),
                        color_continuous_scale="blues")
        fig_t.update_layout(height=400, margin=dict(t=10))
        st.plotly_chart(fig_t, use_container_width=True)
    else:
        st.info(t("no_topic_data"))
else:
    st.info(t("no_topic_team"))

st.divider()

# ── 建议列表 ──

st.subheader(f"💡 {t('employee_suggestions')}")
if filtered_agg:
    for tm in selected_teams:
        if tm not in filtered_agg:
            continue
        sugs = filtered_agg[tm].get("suggestions", [])
        if sugs:
            with st.expander(f"{tm} — {t('suggestion_count', n=len(sugs))}"):
                for s in sugs:
                    st.markdown(f"- {s}")
else:
    st.info(t("no_suggestion_team"))

st.divider()

# ── AI 周报 ──

st.subheader(f"🤖 {t('ai_report')}")

if st.button(t("generate_report_btn"), type="primary"):
    if filtered_agg:
        with st.spinner(t("generating_report")):
            report = generate_weekly_report(filtered_agg, lang=get_lang())
            st.session_state.report = report
    else:
        st.warning(t("no_data_for_report"))

if "report" in st.session_state and st.session_state.report:
    st.markdown(st.session_state.report)
else:
    st.info(t("report_placeholder"))

st.divider()

# ── 底部 ──

st.markdown(
    f"""
    <div style="text-align: center; color: #94a3b8; padding: 20px; font-size: 0.85rem;
                border-top: 1px solid #e2e8f0; margin-top: 30px;">
    ⚠️ {t('ethics_footer')}
    </div>
    """,
    unsafe_allow_html=True,
)
