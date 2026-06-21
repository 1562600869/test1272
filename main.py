import sys
import argparse
from commands import add_camp, enroll, log_event, camp_report, monthly_report
from storage import CAMP_TYPES


def main():
    parser = argparse.ArgumentParser(description="青少年户外拓展基地营期管理系统")
    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    parser_add = subparsers.add_parser("add-camp", help="添加营期")
    parser_add.add_argument("camp_id", help="营期编号")
    parser_add.add_argument("name", help="营期名称")
    parser_add.add_argument("--type", required=True, choices=CAMP_TYPES, help="营期类型")
    parser_add.add_argument("--start", required=True, help="开始日期 YYYY-MM-DD")
    parser_add.add_argument("--end", required=True, help="结束日期 YYYY-MM-DD")
    parser_add.add_argument("--capacity", required=True, type=int, help="最大人数")

    parser_enroll = subparsers.add_parser("enroll", help="学员报名")
    parser_enroll.add_argument("camp_id", help="营期编号")
    parser_enroll.add_argument("--name", required=True, help="学员姓名")
    parser_enroll.add_argument("--parent", required=True, help="家长姓名")
    parser_enroll.add_argument("--phone", required=True, help="联系电话")

    parser_log = subparsers.add_parser("log", help="记录成长事件")
    parser_log.add_argument("phone", help="学员手机号")
    parser_log.add_argument("--camp", required=True, help="营期编号")
    parser_log.add_argument("--date", required=True, help="事件日期 YYYY-MM-DD")
    parser_log.add_argument("--event", required=True, help="事件名称")
    parser_log.add_argument("--score", required=True, type=int, help="得分 0-100")

    parser_camp = subparsers.add_parser("camp-report", help="查看营期报告")
    parser_camp.add_argument("camp_id", help="营期编号")

    parser_monthly = subparsers.add_parser("monthly", help="查看月度统计")
    parser_monthly.add_argument("--month", required=True, help="月份 YYYY-MM")

    if len(sys.argv) < 2:
        parser.print_help()
        sys.exit(1)

    args = parser.parse_args()

    if args.command == "add-camp":
        success = add_camp(args.camp_id, args.name, args.type, args.start, args.end, args.capacity)
    elif args.command == "enroll":
        success = enroll(args.camp_id, args.name, args.parent, args.phone)
    elif args.command == "log":
        success = log_event(args.phone, args.camp, args.date, args.event, args.score)
    elif args.command == "camp-report":
        success = camp_report(args.camp_id)
    elif args.command == "monthly":
        success = monthly_report(args.month)
    else:
        parser.print_help()
        success = False

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
