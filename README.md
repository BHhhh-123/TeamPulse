# TeamPulse — Privacy-First AI Team Sentiment Dashboard

[![Tests](https://github.com/BHhhh-123/TeamPulse/actions/workflows/test.yml/badge.svg)](https://github.com/BHhhh-123/TeamPulse/actions/workflows/test.yml)

**Sense your organization's pulse. No individual tracking. No surveillance.**

TeamPulse extracts **overall sentiment trends, hot topics, and employee suggestions** from public team chat channels, presenting them as anonymized, team-level aggregate reports to help leadership make better decisions — without ever identifying or monitoring individuals.

---

## 🎯 Philosophy

TeamPulse is a **team sensing tool, not an employee surveillance system**.

- **Teams, not individuals** — every metric aggregates at least 5 people (configurable)
- **Irreversible anonymization** — all PII is stripped before analysis; no way to trace back
- **Decision support, not evaluation** — outputs focus on trends, topics, and suggestions
- **What we don't do** — no individual sentiment tracking, no attendance/punch-in monitoring, no performance evaluation, no original message quoting

---

## ⚠️ Ethical Use Guidelines

Organizations using TeamPulse **must**:

1. **Obtain informed employee consent** — clearly communicate what data is collected (public channels only) and how it is anonymized
2. **Never use for individual performance evaluation or punishment**
3. **Provide an opt-out mechanism** — employees can exclude their data from statistics without being identified
4. **Regularly audit system outputs** — ensure no personal privacy leakage

> The authors and contributors are not responsible for misuse. If you need to monitor individual behavior, **do not use this project**.

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- DeepSeek API key (or any OpenAI-compatible endpoint)

### Install

```bash
git clone https://github.com/BHhhh-123/TeamPulse.git
cd TeamPulse
pip install -r requirements.txt
```

### Configure

```bash
cp .env.example .env
# Edit .env with your API key:
#   OPENAI_API_KEY=sk-your-key
```

Or export directly:

```bash
export OPENAI_API_KEY=sk-your-key
```

### Run

```bash
streamlit run app.py
```

Open `http://localhost:8501`. The first run analyzes demo data (~1-2 min via LLM); subsequent runs load from cache instantly.

---

## 📊 Dashboard Features

| Feature | Description |
|---------|-------------|
| **KPI Cards** | Positive rate, negative rate, suggestion count, team count |
| **Sentiment Distribution** | Stacked bar chart by team |
| **Sentiment Trend** | Line chart with team selector |
| **Anomaly Alerts** | Auto-detected sentiment spikes on the timeline |
| **Event Analysis** | Compare sentiment before vs after any organizational event |
| **Hot Topics** | Horizontal bar chart of trending discussion themes |
| **Employee Suggestions** | Collapsible panels grouped by team |
| **AI Weekly Report** | Natural-language management summary (bilingual EN/ZH) |
| **Language Toggle** | Full English / 中文 switch in sidebar |

---

## 🔒 Privacy by Design

1. **Regex anonymization** — Chinese names (including compound surnames), phone numbers, and employee IDs are replaced with placeholders
2. **Presidio engine** (optional) — detects and replaces English PII (names, emails, phone numbers)
3. **Minimum team threshold** — no metric is computed for teams smaller than `MIN_TEAM_SIZE` (default: 5)
4. **One-way** — anonymization is lossy and irreversible by design

---

## 📁 Project Structure

```
.
├── app.py                     # Streamlit dashboard
├── main.py                    # Data pipeline (load → anonymize → aggregate → cache)
├── config.py                  # Configuration (model, thresholds, concurrency)
├── i18n.py                    # Bilingual strings (EN / ZH)
├── analyzer/
│   ├── anonymize.py           # PII anonymization engine
│   ├── aggregate.py           # LLM sentiment classification + team aggregation
│   ├── anomaly.py             # Sentiment spike detection + event comparison
│   └── report.py              # AI weekly management report (bilingual)
├── data/
│   ├── sample_chats.json      # Chinese demo data (127 messages, 4 teams)
│   └── sample_chats_en.json   # English demo data (127 messages, 4 teams)
├── tests/                     # 37 tests covering all core modules
├── README.md
├── CONTRIBUTING.md
├── LICENSE
└── requirements.txt
```

---

## 🔧 Tech Stack

| Layer | Technology |
|-------|------------|
| Language | Python 3.10+ |
| LLM | DeepSeek / OpenAI / Zhipu (any OpenAI-compatible API) |
| Anonymization | Regex + presidio-analyzer (optional) |
| Data | pandas |
| Dashboard | Streamlit + Plotly |
| Concurrency | ThreadPoolExecutor |

---

## ⚙️ Configuration

Edit `config.py` or set environment variables:

```python
OPENAI_MODEL = "deepseek-chat"      # LLM model
OPENAI_BASE_URL = "https://api.deepseek.com/v1"
SENTIMENT_TEMPERATURE = 0.2
MIN_TEAM_SIZE = 5                   # Minimum team size for aggregation
MAX_WORKERS = 5                     # Concurrent API calls
MAX_RETRIES = 3                     # API retry on failure
```

---

## 🧪 Tests

```bash
pytest tests/ -v
# 37 passed — anonymization, aggregation, anomaly detection, reports
```

---

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

We welcome: new data source adapters (Slack, Lark, WeCom, DingTalk), better NLP for non-Chinese languages, visualization enhancements, and local-only (no-LLM) topic extraction.

---

## 📄 License

MIT — see [LICENSE](LICENSE)
