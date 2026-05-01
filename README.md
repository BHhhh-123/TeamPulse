# OrgSense — 组织氛围感知看板

**团队级、匿名化、面向管理决策**的开源工具。

从团队公开聊天记录中提取**整体情绪趋势、热议话题、员工建议**，以团队聚合报表形式提供给管理层，帮助提高决策质量。

---

## 🎯 设计哲学

OrgSense 是一个**团队感知工具，而非个人监控系统**。其核心原则：

- **只看团队，不看个人** — 所有统计指标至少聚合到 5 人以上团队
- **不可逆匿名化** — 聊天文本在进入分析前移除所有个人身份信息
- **面向决策支持** — 输出关注趋势、话题、建议，帮助管理者感知组织状态
- **明确不做的事** — 不追踪个人情绪轨迹、不用于考勤/绩效、不显示原始消息

---

## ⚠️ 道德使用指南

OrgSense 被设计为**团队级感知工具，而非个人监控系统**。使用本工具的组织必须：

1. **获得员工知情同意**，清晰告知数据收集范围（仅公开群组/频道）、匿名化处理方式
2. **禁止用于员工个人绩效评估或惩罚**
3. **提供员工退出机制**（可标记其数据不参与统计，而不被追查是谁退出）
4. **定期审计系统输出**，确保没有泄漏个人隐私

> 作者和贡献者不对滥用行为负责。如果你需要监控个人行为，请不要使用本项目。

---

## 🚀 快速开始

### 前提条件

- Python 3.10+
- OpenAI API Key（或兼容的 API 端点）

### 安装

```bash
git clone https://github.com/your-org/orgsense.git
cd orgsense
pip install -r requirements.txt
```

### 配置

```bash
cp .env.example .env
# 编辑 .env，填入你的 OPENAI_API_KEY
```

或直接设置环境变量：

```bash
export OPENAI_API_KEY=sk-your-key-here
```

### 运行

```bash
# 方式一：直接启动看板（自动运行分析管道）
streamlit run app.py

# 方式二：先预生成聚合缓存，再启动看板
python main.py
streamlit run app.py
```

浏览器访问 `http://localhost:8501` 即可看到看板。

---

## 📁 项目结构

```
.
├── README.md
├── CONTRIBUTING.md
├── LICENSE
├── requirements.txt
├── config.py                  # 全局配置
├── app.py                     # Streamlit 看板
├── main.py                    # 数据处理管道
├── analyzer/
│   ├── __init__.py
│   ├── anonymize.py           # PII 匿名化
│   ├── aggregate.py           # 情绪分类 + 团队聚合
│   └── report.py              # AI 周报生成
├── data/
│   ├── sample_chats.json      # 模拟数据（演示用）
│   └── aggregated_cache.json  # 运行后自动生成
└── tests/
    ├── test_anonymize.py
    ├── test_aggregate.py
    └── test_report.py
```

---

## 🔧 技术栈

| 组件 | 技术 |
|------|------|
| 语言 | Python 3.10+ |
| AI/LLM | OpenAI API (GPT-4o-mini) |
| 匿名化 | presidio-analyzer + 中文正则 |
| 数据处理 | pandas |
| 可视化 | Streamlit + Plotly |
| 并发 | ThreadPoolExecutor |

---

## 📊 看板功能

- **KPI 卡片**：正向率、负向率、总建议数、团队数
- **情绪分布图**：堆叠柱状图（按团队）
- **情绪趋势图**：折线图（可按团队切换）
- **热门话题**：水平条形图
- **员工建议**：折叠面板（按团队）
- **AI 周报**：自然语言管理层摘要

---

## 🔒 隐私保护机制

1. **正则匿名化**：中文人名（含复姓）、手机号、工号在进入分析前替换为占位符
2. **presidio 引擎**：检测和替换英文 PII（人名、邮箱、电话号码）
3. **最小团队阈值**：任何指标必须聚合至少 5 人（可通过 `MIN_TEAM_SIZE` 配置）
4. **不可逆**：匿名化是有损的，无法还原为原始身份信息

---

## ⚙️ 配置

编辑 `config.py`：

```python
OPENAI_MODEL = "gpt-4o-mini"      # LLM 模型
SENTIMENT_TEMPERATURE = 0.2       # 情绪分类温度
MIN_TEAM_SIZE = 5                 # 最少团队人数
MAX_WORKERS = 5                   # 并发 API 调用数
MAX_RETRIES = 3                   # API 失败重试次数
```

---

## 🧪 运行测试

```bash
pytest tests/ -v
```

---

## 🤝 贡献

见 [CONTRIBUTING.md](CONTRIBUTING.md)。

欢迎贡献：新的数据源适配器（企业微信、飞书、Slack 等）、更好的中文 NLP 支持、可视化增强。

---

## 📄 许可证

MIT License — 详见 [LICENSE](LICENSE)
