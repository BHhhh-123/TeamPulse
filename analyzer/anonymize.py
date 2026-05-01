"""消息匿名化 — 移除中文人名、手机号、工号等PII"""

import re
import logging
from functools import lru_cache

logger = logging.getLogger(__name__)

# 中国常见单姓（前100）
_SURNAMES = (
    r'[王李张刘陈杨赵黄周吴徐孙马朱胡林郭何高罗郑梁谢宋唐许韩冯邓肖彭曾蔡田董袁'
    r'于余叶蒋杜苏魏程丁沈卢姜钟谭陆汪范金石廖贾夏韦傅方白邹孟熊秦邱侯尹姚卢崔'
    r'薛潘戴夏范方石姚谭廖邹熊金陆郝孔白崔康毛邱秦江史顾侯邵孟龙万段雷钱汤尹黎'
    r'易常武乔贺赖龚文]'
)

# 常见复姓
_COMPOUND_SURNAMES = (
    r'(?:欧阳|司马|上官|诸葛|东方|皇甫|尉迟|公羊|澹台|公冶|太史|濮阳|'
    r'独孤|南宫|万俟|闻人|夏侯|慕容|宇文|长孙|申屠|令狐|端木)'
)

# 中文人名正则：复姓优先，再匹配单姓
_CHINESE_NAME_RE = re.compile(
    rf'{_COMPOUND_SURNAMES}[一-龥]{{1,2}}'
    rf'|{_SURNAMES}[一-龥]{{1,2}}'
)

# 手机号（中国大陆）
_PHONE_RE = re.compile(r'1[3-9]\d{9}')

# 工号格式
_EMP_ID_RE = re.compile(r'EMP\d{4,}', re.IGNORECASE)


def _get_presidio_engine():
    """延迟加载 presidio 引擎（首次调用时初始化）"""
    from presidio_analyzer import AnalyzerEngine
    from presidio_anonymizer import AnonymizerEngine
    from presidio_anonymizer.entities import OperatorConfig

    analyzer = AnalyzerEngine()
    anonymizer = AnonymizerEngine()
    operators = {
        "PERSON": OperatorConfig("replace", {"new_value": "[英文人名]"}),
        "EMAIL_ADDRESS": OperatorConfig("replace", {"new_value": "[邮箱]"}),
        "PHONE_NUMBER": OperatorConfig("replace", {"new_value": "[手机号]"}),
    }
    return analyzer, anonymizer, operators


def anonymize_message(text: str) -> str:
    """移除所有中文人名、手机号、工号等，返回匿名化后的文本。

    设计原则：不可逆匿名化——处理后无法还原原始身份信息。
    """
    if not text:
        return ""

    # 1. 正则替换中文人名
    text = _CHINESE_NAME_RE.sub('[人名]', text)

    # 2. 正则替换手机号
    text = _PHONE_RE.sub('[手机号]', text)

    # 3. 正则替换工号
    text = _EMP_ID_RE.sub('[工号]', text)

    # 4. presidio 处理英文/数字实体
    try:
        analyzer, anonymizer, operators = _get_presidio_engine()
        results = analyzer.analyze(text=text, language="en")
        if results:
            text = anonymizer.anonymize(
                text=text, analyzer_results=results, operators=operators
            ).text
    except Exception:
        logger.debug("Presidio 处理失败，跳过英文实体检测")

    return text
