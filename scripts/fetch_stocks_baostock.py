# -*- coding: utf-8 -*-
"""
使用 Baostock 获取 A 股股票列表
Baostock 是一个免费的证券数据接口
"""
import sys
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent.parent))

import baostock as bs
from pyquant.data.database import get_session
from pyquant.data.models import StockBasic


def convert_code(code):
    """将 Baostock 代码格式转换为 Tushare 格式
    sh.600000 -> 600000.SH
    sz.000001 -> 000001.SZ
    """
    if not code or '.' not in code:
        return None, None

    exchange, num = code.split('.')

    if exchange == 'sh':
        return f"{num}.SH", '沪市'
    elif exchange == 'sz':
        if num.startswith('0'):
            market = '深市主板'
        elif num.startswith('3'):
            market = '创业板'
        else:
            market = '深市'
        return f"{num}.SZ", market
    elif exchange == 'bj':
        return f"{num}.BJ", '北交所'
    else:
        return None, None


def fetch_stocks_from_baostock():
    """从 Baostock 获取 A 股股票列表"""
    # 登录 Baostock
    print("正在登录 Baostock...")
    lg = bs.login()
    print(f"登录结果：error_code={lg.error_code}, error_msg={lg.error_msg}")

    if lg.error_code != '0':
        print(f"登录失败：{lg.error_msg}")
        return 0

    print("登录成功，开始获取股票列表...")

    # 收集所有股票
    stocks_dict = {}

    # 查询多个指数成分股以获取更全面的 A 股列表
    queries = [
        ('query_hs300_stocks', '沪深 300'),
        ('query_sz50_stocks', '上证 50'),
        ('query_zz500_stocks', '中证 500'),
        ('query_zz800_stocks', '中证 800'),
        ('query_zz1000_stocks', '中证 1000'),
    ]

    for query_func, name in queries:
        try:
            print(f"\n正在获取 {name} 成分股...")
            rs = getattr(bs, query_func)()

            if rs.error_code != '0':
                print(f"  {name} 获取失败：{rs.error_msg}")
                continue

            columns = rs.fields
            count = 0

            while rs.next():
                row = rs.get_row_data()
                stock_data = dict(zip(columns, row))
                code = stock_data.get('code', '')
                code_name = stock_data.get('code_name', '')

                ts_code, market = convert_code(code)
                if ts_code:
                    stocks_dict[ts_code] = {
                        'ts_code': ts_code,
                        'symbol': code.split('.')[-1],
                        'name': code_name,
                        'area': None,
                        'industry': None,
                        'market': market,
                        'list_date': None,
                        'delist_date': None,
                        'is_hs': None,
                    }
                    count += 1

            print(f"  获取到 {count} 只股票")
        except AttributeError:
            print(f"  {query_func} 不存在，跳过")
        except Exception as e:
            print(f"  {name} 获取失败：{e}")

    bs.logout()

    stocks = list(stocks_dict.values())

    if not stocks:
        print("未获取到股票数据")
        return 0

    print(f"\n共获取到 {len(stocks)} 只不重复的 A 股股票")

    # 保存到数据库
    print("正在保存到数据库...")
    session = get_session()
    try:
        from sqlalchemy.dialects.postgresql import insert

        for i, stock in enumerate(stocks):
            stmt = insert(StockBasic).values(
                ts_code=stock['ts_code'],
                symbol=stock['symbol'],
                name=stock['name'],
                area=stock['area'],
                industry=stock['industry'],
                market=stock['market'],
                list_date=stock['list_date'],
                delist_date=stock['delist_date'],
                is_hs=stock['is_hs'],
            )
            stmt = stmt.on_conflict_do_update(
                index_elements=["ts_code"],
                set_={
                    'symbol': stmt.excluded.symbol,
                    'name': stmt.excluded.name,
                    'market': stmt.excluded.market,
                    'updated_at': datetime.now(),
                },
            )
            session.execute(stmt)

            if (i + 1) % 500 == 0:
                session.commit()
                print(f"  已保存 {i + 1}/{len(stocks)} 条记录")

        session.commit()
        print(f"保存完成，共 {len(stocks)} 条记录")
        return len(stocks)
    except Exception as e:
        session.rollback()
        print(f"保存失败：{e}")
        import traceback
        traceback.print_exc()
        raise
    finally:
        session.close()


if __name__ == "__main__":
    count = fetch_stocks_from_baostock()
    print(f"\n完成！共导入 {count} 只股票")
