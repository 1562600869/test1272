import re
from datetime import datetime
from storage import CAMP_TYPES, Transaction


def validate_date(date_str):
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def validate_month(month_str):
    try:
        datetime.strptime(month_str, "%Y-%m")
        return True
    except ValueError:
        return False


def validate_phone(phone):
    return bool(re.match(r'^1[3-9]\d{9}$', phone)) or bool(re.match(r'^1[3-9]\d{1,4}x{2,6}$', phone))


def add_camp(camp_id, name, camp_type, start_date, end_date, capacity):
    if camp_type not in CAMP_TYPES:
        print(f"错误：营期类型必须是以下之一：{', '.join(CAMP_TYPES)}")
        return False

    if not validate_date(start_date) or not validate_date(end_date):
        print("错误：日期格式必须是 YYYY-MM-DD")
        return False

    if start_date > end_date:
        print("错误：开始日期不能晚于结束日期")
        return False

    if not isinstance(capacity, int) or capacity <= 0:
        print("错误：最大人数必须是正整数")
        return False

    with Transaction() as data:
        if camp_id in data["camps"]:
            print(f"错误：营期 {camp_id} 已存在")
            return False

        data["camps"][camp_id] = {
            "name": name,
            "type": camp_type,
            "start_date": start_date,
            "end_date": end_date,
            "capacity": capacity
        }
        print(f"成功添加营期：{camp_id} - {name}")
        return True


def enroll(camp_id, name, parent, phone):
    if not validate_phone(phone):
        print("错误：手机号格式不正确")
        return False

    with Transaction() as data:
        if camp_id not in data["camps"]:
            print(f"错误：营期 {camp_id} 不存在")
            return False

        camp = data["camps"][camp_id]
        enroll_key = f"{camp_id}_{phone}"

        if enroll_key in data["enrollments"]:
            print(f"错误：{name} 已经报名了营期 {camp_id}")
            return False

        current_count = sum(1 for k in data["enrollments"] if k.startswith(camp_id + "_"))
        if current_count >= camp["capacity"]:
            print(f"错误：营期 {camp_id} 已满员（{current_count}/{camp['capacity']}）")
            return False

        data["enrollments"][enroll_key] = {
            "camp_id": camp_id,
            "name": name,
            "parent": parent,
            "phone": phone,
            "enroll_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        print(f"报名成功：{name} - {camp_id}（当前人数：{current_count + 1}/{camp['capacity']}）")
        return True


def log_event(student_phone, camp_id, date, event, score):
    with Transaction() as data:
        if not validate_phone(student_phone):
            print("错误：学员手机号格式不正确")
            return False

        if not validate_date(date):
            print("错误：日期格式必须是 YYYY-MM-DD")
            return False

        if not isinstance(score, int) or score < 0 or score > 100:
            print("错误：分数必须是 0-100 的整数")
            return False

        if camp_id not in data["camps"]:
            print(f"错误：营期 {camp_id} 不存在")
            return False

        enroll_key = f"{camp_id}_{student_phone}"
        if enroll_key not in data["enrollments"]:
            print(f"错误：该学员未报名营期 {camp_id}")
            return False

        log_key = f"{camp_id}_{student_phone}_{event}"
        if log_key in data["logs"]:
            print(f"错误：该学员在营期 {camp_id} 的 {event} 事件已记录过")
            return False

        student_name = data["enrollments"][enroll_key]["name"]
        data["logs"][log_key] = {
            "camp_id": camp_id,
            "phone": student_phone,
            "name": student_name,
            "date": date,
            "event": event,
            "score": score
        }
        print(f"记录成功：{student_name} - {event} - {score}分")
        return True


def camp_report(camp_id):
    with Transaction() as data:
        if camp_id not in data["camps"]:
            print(f"错误：营期 {camp_id} 不存在")
            return False

        camp = data["camps"][camp_id]
        enrollments = [e for e in data["enrollments"].values() if e["camp_id"] == camp_id]
        logs = [l for l in data["logs"].values() if l["camp_id"] == camp_id]

        print(f"\n=== 营期报告：{camp_id} - {camp['name']} ===")
        print(f"类型：{camp['type']}")
        print(f"时间：{camp['start_date']} 至 {camp['end_date']}")
        print(f"报名人数：{len(enrollments)}/{camp['capacity']}")

        if logs:
            avg_score = sum(l["score"] for l in logs) / len(logs)
            print(f"平均分：{avg_score:.1f}")

            event_stats = {}
            for log in logs:
                event = log["event"]
                if event not in event_stats:
                    event_stats[event] = {"count": 0, "scores": []}
                event_stats[event]["count"] += 1
                event_stats[event]["scores"].append(log["score"])

            print("\n各事件完成情况：")
            for event, stats in event_stats.items():
                avg = sum(stats["scores"]) / len(stats["scores"])
                print(f"  {event}：{stats['count']}人完成，平均分 {avg:.1f}")
        else:
            print("暂无成长记录")
        return True


def monthly_report(month):
    if not validate_month(month):
        print("错误：月份格式必须是 YYYY-MM")
        return False

    with Transaction() as data:
        print(f"\n=== {month} 月统计报告 ===")

        type_stats = {t: {"enrollments": 0, "camps": set()} for t in CAMP_TYPES}

        for camp_id, camp in data["camps"].items():
            if camp["start_date"].startswith(month) or camp["end_date"].startswith(month):
                camp_type = camp["type"]
                type_stats[camp_type]["camps"].add(camp_id)

        for enroll in data["enrollments"].values():
            camp_id = enroll["camp_id"]
            if camp_id in data["camps"]:
                camp = data["camps"][camp_id]
                if camp["start_date"].startswith(month) or camp["end_date"].startswith(month):
                    type_stats[camp["type"]]["enrollments"] += 1

        for camp_type in CAMP_TYPES:
            stats = type_stats[camp_type]
            print(f"{camp_type}：{len(stats['camps'])}个营期，{stats['enrollments']}人次报名")

        return True
