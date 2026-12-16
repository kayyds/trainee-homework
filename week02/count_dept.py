#!/usr/bin/env python3
import json
import os
import sys

# 默认将 contacts.json 保存在当前脚本所在的 week02 目录下
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_FILE = os.path.join(BASE_DIR, "contacts.json")

# 元组（tuple）：存放不可变的候选部门字段名，兼容中英文键名
DEPT_KEYS = ("department", "dept", "部门")


def load_contacts(filename=DEFAULT_FILE):
    """读取 JSON 通讯录并反序列化为 Python 列表；默认文件不存在时自动初始化。"""
    try:
        with open(filename, "r", encoding="utf-8") as f:
            # 对象反序列化：将 JSON 文本还原为 Python 列表或字典
            data = json.load(f)
    except FileNotFoundError:
        if filename == DEFAULT_FILE:
            empty_list = []
            save_contacts(empty_list, filename)
            return empty_list
        raise FileNotFoundError(f"找不到指定的通讯录文件：{filename}")
    except json.JSONDecodeError as err:
        raise ValueError(f"JSON 格式损坏（第 {err.lineno} 行）：{err.msg}")

    if isinstance(data, list):
        return data
    elif isinstance(data, dict) and isinstance(data.get("contacts"), list):
        return data["contacts"]
    else:
        raise ValueError("JSON 顶层结构必须是联系人列表，或包含 'contacts' 列表的对象")


def save_contacts(contacts, filename=DEFAULT_FILE):
    """将联系人列表序列化并写入 JSON 文件。"""
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(contacts, f, ensure_ascii=False, indent=2)


def add_contact(contacts, name, department, phone, filename=DEFAULT_FILE):
    """新增一条联系人字典到列表中，并持久化保存到 JSON 文件。"""
    person = {
        "name": name,
        "department": department,
        "phone": phone,
    }
    contacts.append(person)
    save_contacts(contacts, filename)


def get_department(person):
    """从单条联系人字典中提取部门名称，并做字符串清洗。"""
    for key in DEPT_KEYS:
        value = person.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return "未分配部门"


def count_by_department(contacts):
    """按部门统计人数，利用集合去重、字典计数。"""
    dept_counts = {}     # 字典（dict）：记录 {部门名称: 人数}
    seen_phones = set()  # 集合（set）：记录已统计过的手机号，防止重复计数
    duplicate_count = 0  # 变量：记录跳过的重复人数

    for person in contacts:
        if not isinstance(person, dict):
            continue

        # 字符串清洗与集合去重判断
        phone = str(person.get("phone", "")).strip()
        if phone:
            if phone in seen_phones:
                duplicate_count += 1
                continue
            seen_phones.add(phone)

        # 获取部门并在字典中累加人数
        dept = get_department(person)
        if dept in dept_counts:
            dept_counts[dept] += 1
        else:
            dept_counts[dept] = 1

    return dept_counts, duplicate_count


def print_report(file_path, dept_counts, skipped):
    """格式化打印统计报告，并将汇总字典序列化为 JSON 字符串输出。"""
    divider = "=" * 38
    print(divider)
    print(f"通讯录文件：{os.path.basename(file_path)}")
    print(divider)

    if not dept_counts:
        print("通讯录为空，没有可统计的记录。")
        return

    # 列表（list）与元组（tuple）：sorted() 返回由 (部门, 人数) 元组组成的列表，按人数降序排列
    sorted_items = sorted(dept_counts.items(), key=lambda item: item[1], reverse=True)
    # 集合（set）：提取所有不重复的部门名称
    unique_depts = set(dept_counts.keys())

    total_people = 0
    for dept, count in sorted_items:  # 元组拆包
        total_people += count
        print(f"  {dept}：{count} 人")

    print("-" * 38)
    print(f"部门总数：{len(unique_depts)} 个 | 有效人数：{total_people} 人 | 过滤重复：{skipped} 条")
    print(divider)

    # 对象序列化（json.dumps）：将汇总字典转换为格式化的 JSON 字符串打印
    summary_payload = {
        "total_departments": len(unique_depts),
        "total_people": total_people,
        "skipped_duplicates": skipped,
        "departments": dict(sorted_items),
    }
    print("JSON 序列化输出结果：")
    print(json.dumps(summary_payload, ensure_ascii=False, indent=2))


def main():
    # 支持通过命令行参数指定其他 JSON 文件，未传参时默认使用同目录下的 contacts.json
    target_file = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_FILE

    try:
        contacts = load_contacts(target_file)

        # 仅当使用默认文件且通讯录为空时，自动写入 7 条测试数据
        if target_file == DEFAULT_FILE and not contacts:
            add_contact(contacts, "张三", "研发部", "13800138001")
            add_contact(contacts, "李四", "产品部", "13800138002")
            add_contact(contacts, "王五", "研发部", "13800138003")
            add_contact(contacts, "张三（重复）", "研发部", "13800138001")
            add_contact(contacts, "赵六", "运维部", "13800138004")
            add_contact(contacts, "钱七", "研发部", "13800138005")
            add_contact(contacts, "孙八", "", "13800138006")

        dept_counts, skipped = count_by_department(contacts)
        print_report(target_file, dept_counts, skipped)

    except (FileNotFoundError, ValueError, PermissionError) as e:
        print(f"运行错误：{e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()