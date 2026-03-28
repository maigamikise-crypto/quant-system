#!/usr/bin/env python3
"""
粤高速A (000429) 红利股深度分析
使用akshare获取数据并按照红利股分析框架进行分析
"""

import akshare as ak
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json

# 设置显示选项
pd.set_option('display.max_columns', None)
pd.set_option('display.width', None)

def get_stock_profile(stock_code):
    """获取股票基本信息"""
    try:
        # 获取个股信息
        stock_info = ak.stock_individual_info_em(symbol=stock_code)
        profile = {}
        for _, row in stock_info.iterrows():
            profile[row['item']] = row['value']
        return profile
    except Exception as e:
        print(f"获取基本信息失败: {e}")
        return {}

def get_financial_data(stock_code):
    """获取财务数据"""
    try:
        # 获取主要财务指标
        financial = ak.stock_financial_report_sina(stock=stock_code, symbol="利润表")

        # 获取财务指标
        indicators = ak.stock_financial_analysis_indicator(symbol=stock_code)

        # 获取资产负债表
        balance = ak.stock_financial_report_sina(stock=stock_code, symbol="资产负债表")

        # 获取现金流量表
        cashflow = ak.stock_financial_report_sina(stock=stock_code, symbol="现金流量表")

        return {
            'financial': financial,
            'indicators': indicators,
            'balance': balance,
            'cashflow': cashflow
        }
    except Exception as e:
        print(f"获取财务数据失败: {e}")
        return {}

def get_dividend_data(stock_code):
    """获取分红数据"""
    try:
        # 使用历史分红数据
        dividend = ak.stock_history_dividend_detail(symbol=stock_code, indicator="分红")
        return dividend
    except Exception as e:
        print(f"获取分红数据失败: {e}")
        return pd.DataFrame()

def get_financial_summary(stock_code):
    """获取财务摘要"""
    try:
        # 获取财务摘要
        summary = ak.stock_financial_abstract(symbol=stock_code)
        return summary
    except Exception as e:
        print(f"获取财务摘要失败: {e}")
        return pd.DataFrame()

def get_stock_valuation(stock_code):
    """获取估值数据"""
    try:
        # 获取历史估值
        valuation = ak.stock_value_analysis_em(symbol=stock_code)
        return valuation
    except Exception as e:
        print(f"获取估值数据失败: {e}")
        return pd.DataFrame()

def get_stock_price(stock_code):
    """获取股价数据"""
    try:
        # 获取日线数据
        price_df = ak.stock_zh_a_hist(symbol=stock_code, period="daily",
                                       start_date="20200101", adjust="qfq")
        return price_df
    except Exception as e:
        print(f"获取股价数据失败: {e}")
        return pd.DataFrame()

def analyze_dividend_quality(dividend_df):
    """分析分红质量"""
    if dividend_df.empty:
        return {"error": "无分红数据"}

    # 按年份排序
    dividend_df = dividend_df.sort_values('公告日期', ascending=False)

    # 计算连续分红年限
    years_with_dividend = len(dividend_df[dividend_df['派息比例'] > 0])

    # 计算平均股息率（如果有这个数据）
    avg_yield = dividend_df['派息比例'].mean() if '派息比例' in dividend_df.columns else 0

    return {
        "total_records": len(dividend_df),
        "years_with_dividend": years_with_dividend,
        "avg_payout_ratio": round(avg_yield, 2) if avg_yield else None
    }

def main():
    stock_code = "000429"
    stock_name = "粤高速A"

    print(f"=" * 60)
    print(f"开始分析 {stock_name} ({stock_code})")
    print(f"=" * 60)

    # 获取基础信息
    print("\n📊 获取股票基本信息...")
    profile = get_stock_profile(stock_code)
    print(f"公司名称: {profile.get('股票简称', 'N/A')}")
    print(f"所属行业: {profile.get('行业', 'N/A')}")
    print(f"总市值: {profile.get('总市值', 'N/A')} 元")
    print(f"流通市值: {profile.get('流通市值', 'N/A')} 元")
    print(f"总股本: {profile.get('总股本', 'N/A')} 股")
    print(f"流通股本: {profile.get('流通股本', 'N/A')} 股")

    # 获取股价
    print("\n📈 获取股价数据...")
    price_df = get_stock_price(stock_code)
    if not price_df.empty:
        latest = price_df.iloc[-1]
        print(f"最新价格: {latest['收盘']} 元")
        print(f"52周最高: {price_df.tail(252)['最高'].max()} 元")
        print(f"52周最低: {price_df.tail(252)['最低'].min()} 元")

    # 获取分红数据
    print("\n💰 获取分红数据...")
    dividend_df = get_dividend_data(stock_code)
    if not dividend_df.empty:
        print(f"历史分红记录: {len(dividend_df)} 条")
        print("\n近10年分红记录:")
        print(dividend_df.head(10))

        # 计算分红指标
        recent_dividends = dividend_df.head(5)
        if '分红' in recent_dividends.columns:
            avg_dividend = recent_dividends['分红'].mean()
            print(f"\n近5年平均每股分红: {avg_dividend:.4f} 元")
            if not price_df.empty:
                latest_price = price_df.iloc[-1]['收盘']
                div_yield = avg_dividend / latest_price * 100
                print(f"按最新价计算的股息率: {div_yield:.2f}%")
    else:
        print("未获取到分红数据")

    # 获取财务摘要
    print("\n📑 获取财务摘要...")
    summary = get_financial_summary(stock_code)
    if not summary.empty:
        print("\n财务摘要:")
        print(summary)

    # 获取估值数据
    print("\n📊 获取估值数据...")
    valuation = get_stock_valuation(stock_code)
    if not valuation.empty:
        print("\n估值数据:")
        print(valuation)

    # 获取财务指标
    print("\n📈 获取财务指标...")
    financial_data = get_financial_data(stock_code)
    if financial_data and 'indicators' in financial_data:
        if not financial_data['indicators'].empty:
            print("\n主要财务指标:")
            print(financial_data['indicators'].head())

    print("\n" + "=" * 60)
    print("分析完成")
    print("=" * 60)

if __name__ == "__main__":
    main()
