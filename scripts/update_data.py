# -*- coding: utf-8 -*-
"""
数据更新脚本
"""
import sys
import argparse
from pathlib import Path
from datetime import date, datetime, timedelta

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from pyquant.data.updater import DataUpdater
from pyquant.config import get_config, set_config, Config


def main():
    parser = argparse.ArgumentParser(description="A股量化数据更新工具")
    parser.add_argument(
        "--token",
        type=str,
        help="Tushare Token (也可通过环境变量 TUSHARE_TOKEN 设置)",
    )
    parser.add_argument(
        "--task",
        type=str,
        choices=["all", "basic", "calendar", "kline", "adj"],
        default="all",
        help="更新任务类型",
    )
    parser.add_argument(
        "--code",
        type=str,
        help="股票代码(如 000001.SZ)，仅用于kline和adj任务",
    )
    parser.add_argument(
        "--start",
        type=str,
        help="开始日期 (YYYY-MM-DD)",
    )
    parser.add_argument(
        "--end",
        type=str,
        help="结束日期 (YYYY-MM-DD)",
    )

    args = parser.parse_args()

    # 处理配置
    config = get_config()
    if args.token:
        config.tushare.token = args.token
        set_config(config)

    # 检查Token
    if not config.tushare.token:
        print("错误: Tushare Token 未配置")
        print("请通过以下方式之一设置:")
        print("1. 命令行参数: --token YOUR_TOKEN")
        print("2. 环境变量: export TUSHARE_TOKEN=YOUR_TOKEN")
        print("3. 配置文件: config/config.yaml")
        sys.exit(1)

    # 解析日期
    start_date = None
    end_date = None
    if args.start:
        start_date = datetime.strptime(args.start, "%Y-%m-%d").date()
    if args.end:
        end_date = datetime.strptime(args.end, "%Y-%m-%d").date()

    # 创建更新器
    updater = DataUpdater(config.tushare.token)

    # 执行更新任务
    print(f"\n任务开始: {datetime.now()}")
    print("=" * 50)

    try:
        if args.task == "all":
            updater.daily_update()
        elif args.task == "basic":
            updater.update_stock_basic()
        elif args.task == "calendar":
            updater.update_trade_calendar(start_date=start_date, end_date=end_date)
        elif args.task == "kline":
            updater.update_daily_kline(
                ts_code=args.code,
                start_date=start_date,
                end_date=end_date,
            )
        elif args.task == "adj":
            updater.update_adj_factor(
                ts_code=args.code,
                start_date=start_date,
                end_date=end_date,
            )
    except Exception as e:
        print(f"\n更新失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

    print("=" * 50)
    print(f"任务完成: {datetime.now()}")


if __name__ == "__main__":
    main()