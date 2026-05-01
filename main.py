"""OrgSense 数据处理管道 — 加载→匿名化→聚合→缓存

用法：
    python main.py              # 使用 sample_chats.json
    python main.py --input custom_data.json --output cache.json
"""

import json
import sys
import time
import logging
import argparse
from pathlib import Path

from analyzer.anonymize import anonymize_message
from analyzer.aggregate import aggregate_by_team
from config import SAMPLE_DATA_PATH, CACHE_PATH, MIN_TEAM_SIZE

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger(__name__)


def load_messages(path):
    """加载聊天数据文件。"""
    path = Path(path)
    if not path.exists():
        logger.error(f"数据文件不存在: {path}")
        sys.exit(1)
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    logger.info(f"加载 {len(data)} 条消息 from {path}")
    return data


def anonymize_messages(messages):
    """对消息文本进行匿名化处理。"""
    logger.info("开始匿名化...")
    for m in messages:
        m["text"] = anonymize_message(m["text"])
    logger.info("匿名化完成")
    return messages


def run_pipeline(input_path=SAMPLE_DATA_PATH, output_path=CACHE_PATH,
                 min_team_size=MIN_TEAM_SIZE):
    """执行完整管道：加载→匿名化→聚合→缓存。"""
    start = time.time()

    messages = load_messages(input_path)
    messages = anonymize_messages(messages)

    logger.info("开始聚合分析（调用 LLM 进行情绪分类和话题提取）...")
    result = aggregate_by_team(messages, min_team_size=min_team_size)

    # 添加元数据
    output = {
        "generated_at": time.strftime("%Y-%m-%d %H:%M:%S"),
        "message_count": len(messages),
        "team_count": len(result),
        "min_team_size": min_team_size,
        "data": result,
    }

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    elapsed = time.time() - start
    logger.info(f"管道完成，用时 {elapsed:.1f}s，结果已保存至 {output_path}")
    return output


def main():
    parser = argparse.ArgumentParser(description="OrgSense 数据处理管道")
    parser.add_argument("--input", default=SAMPLE_DATA_PATH, help="输入数据文件路径")
    parser.add_argument("--output", default=CACHE_PATH, help="聚合缓存输出路径")
    parser.add_argument("--min-team-size", type=int, default=MIN_TEAM_SIZE,
                        help="团队最少人数阈值")
    args = parser.parse_args()
    run_pipeline(args.input, args.output, args.min_team_size)


if __name__ == "__main__":
    main()
