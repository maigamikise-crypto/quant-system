# -*- coding: utf-8 -*-
"""
使用 Baostock 获取股票 K 线数据
"""
import sys
from pathlib import Path
from datetime import datetime, timedelta, date

sys.path.insert(0, str(Path(__file__).parent.parent))

import baostock as bs
from pyquant.data.database import get_session
from pyquant.data.models import DailyKline
from sqlalchemy.dialects.postgresql import insert


def convert_code(code):
    """将 Baostock 代码格式转换为 Tushare 格式"""
    if not code or '.' not in code:
        return None
    exchange, num = code.split('.')
    if exchange == 'sh':
        return f"{num}.SH"
    elif exchange == 'sz':
        return f"{num}.SZ"
    elif exchange == 'bj':
        return f"{num}.BJ"
    return None


def fetch_kline_for_stock(code, name, start_date, end_date):
    """获取单只股票的 K 线数据"""
    ts_code = convert_code(code)
    if not ts_code:
        return 0

    print(f"  获取 {ts_code} ({name}) 的 K 线数据...")

    # 查询日线数据
    rs = bs.query_history_k_data_plus(
        code,
        "date,code,open,high,low,close,volume,amount,preclose",
        start_date=start_date.strftime("%Y-%m-%d"),
        end_date=end_date.strftime("%Y-%m-%d"),
        frequency="d",
        adjustflag="3"  # 不复权
    )

    if rs.error_code != '0':
        print(f"    失败：{rs.error_msg}")
        return 0

    columns = rs.fields
    klines = []

    while rs.next():
        row = rs.get_row_data()
        data = dict(zip(columns, row))

        trade_date = data.get('date', '')
        try:
            trade_date_obj = datetime.strptime(trade_date, "%Y-%m-%d").date()
        except:
            continue

        klines.append({
            'ts_code': ts_code,
            'trade_date': trade_date_obj,
            'open': float(data['open']) if data.get('open') else None,
            'high': float(data['high']) if data.get('high') else None,
            'low': float(data['low']) if data.get('low') else None,
            'close': float(data['close']) if data.get('close') else None,
            'pre_close': float(data['preclose']) if data.get('preclose') else None,
            'volume': float(data['volume']) if data.get('volume') else None,
            'amount': float(data['amount']) if data.get('amount') else None,
            'pct_chg': None,  # Baostock 不直接提供涨跌幅
        })

    if klines:
        print(f"    获取到 {len(klines)} 条数据")
    return klines


def fetch_kline_from_baostock(days: int = 365, codes: list = None):
    """从 Baostock 获取 K 线数据

    Args:
        days: 获取最近多少天的数据
        codes: 指定股票代码列表，如果为 None 则获取所有股票的数据
    """
    # 登录 Baostock
    print("正在登录 Baostock...")
    lg = bs.login()
    if lg.error_code != '0':
        print(f"登录失败：{lg.error_msg}")
        return 0

    print("登录成功！")

    end_date = date.today()
    start_date = end_date - timedelta(days=days)

    # 获取股票列表
    if codes is None:
        print("正在获取股票列表...")
        rs = bs.query_all_stock(day=end_date.strftime("%Y-%m-%d"))
        if rs.error_code == '0':
            columns = rs.fields
            stocks = []
            while rs.next():
                row = rs.get_row_data()
                data = dict(zip(columns, row))
                code = data.get('code', '')
                if code and data.get('issuspend') != '1':  # 排除停牌股票
                    stocks.append((code, data.get('code_name', '')))
            print(f"获取到 {len(stocks)} 只股票")
        else:
            print(f"获取股票列表失败：{rs.error_msg}")
            stocks = []
    else:
        stocks = [(code, '') for code in codes]

    # 保存到数据库
    session = get_session()
    total_count = 0

    try:
        for i, (code, name) in enumerate(stocks):
            klines = fetch_kline_for_stock(code, name, start_date, end_date)

            if klines:
                for kline in klines:
                    stmt = insert(DailyKline).values(**kline)
                    stmt = stmt.on_conflict_do_update(
                        index_elements=["ts_code", "trade_date"],
                        set_={
                            'open': stmt.excluded.open,
                            'high': stmt.excluded.high,
                            'low': stmt.excluded.low,
                            'close': stmt.excluded.close,
                            'volume': stmt.excluded.volume,
                            'amount': stmt.excluded.amount,
                            'updated_at': datetime.now(),
                        },
                    )
                    session.execute(stmt)
                total_count += len(klines)

            # 每 10 只股票提交一次
            if (i + 1) % 10 == 0:
                session.commit()
                print(f"已处理 {i + 1}/{len(stocks)} 只股票，共 {total_count} 条 K 线数据")

        session.commit()
        print(f"\n完成！共导入 {total_count} 条 K 线数据")
        return total_count

    except Exception as e:
        session.rollback()
        print(f"保存失败：{e}")
        import traceback
        traceback.print_exc()
        raise

    finally:
        session.close()
        bs.logout()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="使用 Baostock 获取股票 K 线数据")
    parser.add_argument("--days", type=int, default=365, help="获取最近多少天的数据")
    parser.add_argument("--code", type=str, action="append", help="指定股票代码（可多次使用）")

    args = parser.parse_args()

    fetch_kline_from_baostock(days=args.days, codes=args.code)
