"""匿名化模块的测试 — 验证行为而非实现"""

from analyzer.anonymize import anonymize_message


def test_removes_chinese_names():
    """中文人名应被替换为[人名]"""
    result = anonymize_message("张三今天提交了报告")
    assert "张" not in result or "张三" not in result
    assert "[人名]" in result


def test_removes_phone_numbers():
    """手机号应被替换为[手机号]"""
    result = anonymize_message("请联系13812345678")
    assert "13812345678" not in result
    assert "[手机号]" in result


def test_removes_employee_ids():
    """工号应被替换为[工号]"""
    result = anonymize_message("员工EMP1234完成了任务")
    assert "EMP1234" not in result
    assert "[工号]" in result


def test_preserves_normal_text():
    """普通文本内容应保留"""
    result = anonymize_message("今天的天气很好，适合团建")
    assert "天气" in result
    assert "团建" in result


def test_handles_empty_string():
    """空字符串应安全处理"""
    result = anonymize_message("")
    assert result == ""


def test_handles_multiple_names():
    """多条人名同时出现时应全部替换"""
    result = anonymize_message("王伟和李娜讨论了需求，刘洋做了记录")
    # 所有人名都被替换
    assert "王伟" not in result
    assert "李娜" not in result
    assert "刘洋" not in result
    assert result.count("[人名]") >= 3


def test_handles_complex_surname():
    """复姓也能被识别和替换"""
    result = anonymize_message("欧阳锋提交了代码审查")
    assert "欧阳锋" not in result
    assert "[人名]" in result


def test_suggestion_content_preserved():
    """建议类内容的关键词在匿名化后保留"""
    original = "希望能简化审批流程，建议减少不必要的环节"
    result = anonymize_message(original)
    assert "建议" in result or "希望" in result
    assert "审批" in result
