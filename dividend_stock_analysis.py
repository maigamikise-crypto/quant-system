#!/usr/bin/env python3
"""
红利股深度分析脚本 - 增强版
包含：技术分析、资金流向、涨跌原因分析、可持续性评估、操作策略

使用方法: python3 dividend_stock_analysis.py <股票代码> [股票名称] [成本价] [持仓比例]
示例: python3 dividend_stock_analysis.py 600900 长江电力 29.1 10

参数说明:
  股票代码  - 股票代码（如 600900, 000429）
  股票名称  - 可选，股票名称
  成本价    - 可选，您的持仓成本价（用于生成个性化建议）
  持仓比例  - 可选，您的持仓比例%（用于生成个性化建议）
"""

import akshare as ak
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import sys

# 导入新闻分析模块
try:
    from stock_news_analyzer import analyze_stock_news_environment
    NEWS_ANALYZER_AVAILABLE = True
except ImportError:
    NEWS_ANALYZER_AVAILABLE = False
    print("⚠️  新闻分析模块未找到，将仅使用技术分析")

def get_stock_name(symbol):
    """根据代码获取股票名称"""
    try:
        # 尝试获取股票名称
        stock_info = ak.stock_zh_a_spot_em()
        match = stock_info[stock_info['代码'] == symbol]
        if not match.empty:
            return match.iloc[0]['名称']
    except:
        pass
    return symbol  # 如果获取失败，返回代码本身

def get_stock_data(symbol="000429", days=250):
    """获取个股历史数据"""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days+30)

    # 获取个股K线数据
    df = ak.stock_zh_a_hist(
        symbol=symbol,
        period="daily",
        start_date=start_date.strftime("%Y%m%d"),
        end_date=end_date.strftime("%Y%m%d"),
        adjust="qfq"  # 前复权
    )

    if df.empty:
        return None

    df = df.sort_values('日期').reset_index(drop=True)
    return df

def calculate_ma(df):
    """计算均线"""
    df['MA5'] = df['收盘'].rolling(window=5).mean()
    df['MA10'] = df['收盘'].rolling(window=10).mean()
    df['MA20'] = df['收盘'].rolling(window=20).mean()
    df['MA60'] = df['收盘'].rolling(window=60).mean()
    df['MA120'] = df['收盘'].rolling(window=120).mean()
    df['MA250'] = df['收盘'].rolling(window=250).mean()
    return df

def calculate_macd(df, fast=12, slow=26, signal=9):
    """计算MACD"""
    ema_fast = df['收盘'].ewm(span=fast, adjust=False).mean()
    ema_slow = df['收盘'].ewm(span=slow, adjust=False).mean()
    df['DIF'] = ema_fast - ema_slow
    df['DEA'] = df['DIF'].ewm(span=signal, adjust=False).mean()
    df['MACD'] = 2 * (df['DIF'] - df['DEA'])
    return df

def calculate_rsi(df, period=14):
    """计算RSI"""
    delta = df['收盘'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss
    df['RSI'] = 100 - (100 / (1 + rs))
    return df

def calculate_bollinger(df, window=20, num_std=2):
    """计算布林带"""
    df['BOLL_MID'] = df['收盘'].rolling(window=window).mean()
    df['BOLL_STD'] = df['收盘'].rolling(window=window).std()
    df['BOLL_UP'] = df['BOLL_MID'] + (df['BOLL_STD'] * num_std)
    df['BOLL_DOWN'] = df['BOLL_MID'] - (df['BOLL_STD'] * num_std)
    return df

def get_sector_index_data(symbol="H00922", days=120):
    """获取板块指数数据（中证红利）"""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days+30)

    try:
        # 尝试获取指数数据
        df = ak.index_zh_a_hist(
            symbol=symbol,
            period="daily",
            start_date=start_date.strftime("%Y%m%d"),
            end_date=end_date.strftime("%Y%m%d")
        )
        return df
    except:
        return None

def get_northbound_data():
    """获取北向资金数据"""
    try:
        # 获取深股通数据（粤高速A是深交所股票）
        df = ak.stock_hsgt_hist_em(symbol="深股通")
        if not df.empty:
            df['日期'] = pd.to_datetime(df['日期'])
            return df
    except Exception as e:
        print(f"北向数据获取失败: {e}")
    return None

def get_margin_data(symbol="000429"):
    """获取融资融券数据"""
    try:
        df = ak.stock_margin_detail_em(start_date=(datetime.now()-timedelta(days=30)).strftime("%Y%m%d"))
        # 筛选特定股票
        stock_data = df[df['证券代码'] == symbol] if '证券代码' in df.columns else None
        return stock_data
    except:
        return None


def get_capital_flow(symbol="000429"):
    """
    获取个股资金流向数据
    分析主力、散户、机构资金流向
    """
    try:
        # 尝试多个akshare接口获取资金流向数据
        # 方案1：使用 stock_fund_flow_individual
        try:
            df = ak.stock_fund_flow_individual(symbol=symbol)
            if not df.empty:
                df['日期'] = pd.to_datetime(df['日期'])
                df = df.sort_values('日期')
                return df
        except:
            pass

        # 方案2：使用 stock_fund_flow_detail_em
        try:
            df = ak.stock_fund_flow_detail_em()
            if not df.empty and '代码' in df.columns:
                match = df[df['代码'] == symbol]
                if not match.empty:
                    return match
        except:
            pass

        # 方案3：使用 stock_individual_fund_flow_rank
        try:
            df = ak.stock_individual_fund_flow_rank(indicator="今日")
            if not df.empty and '代码' in df.columns:
                match = df[df['代码'] == symbol]
                if not match.empty:
                    return match
        except:
            pass

    except Exception as e:
        print(f"资金流向数据获取失败: {e}")
    return None


def get_sector_flow(sector_name="电力"):
    """
    获取板块资金流向数据
    """
    try:
        # 方案1：使用行业资金流向
        try:
            df = ak.stock_fund_flow_industry()
            if not df.empty and '行业' in df.columns:
                # 查找匹配的行业
                for idx, row in df.iterrows():
                    if sector_name in str(row.get('行业', '')):
                        return row.to_dict()
        except:
            pass

        # 方案2：使用板块资金流向
        try:
            df = ak.stock_fund_flow_concept()
            if not df.empty and '板块' in df.columns:
                for idx, row in df.iterrows():
                    if sector_name in str(row.get('板块', '')):
                        return row.to_dict()
        except:
            pass

    except Exception as e:
        print(f"板块资金流向获取失败: {e}")
    return None


def get_lhb_data(symbol="000429", days=20):
    """
    获取龙虎榜数据
    分析机构买卖情况
    """
    try:
        # 获取最近龙虎榜数据
        start_date = (datetime.now() - timedelta(days=days)).strftime("%Y%m%d")
        df = ak.stock_lhb_detail_em(start_date=start_date, end_date=datetime.now().strftime("%Y%m%d"))
        if not df.empty and '代码' in df.columns:
            # 筛选特定股票
            stock_lhb = df[df['代码'] == symbol]
            if not stock_lhb.empty:
                return stock_lhb.to_dict('records')
    except Exception as e:
        print(f"龙虎榜数据获取失败: {e}")
    return None


def get_stock_news(symbol="000429"):
    """
    获取个股新闻舆情数据
    """
    try:
        df = ak.stock_news_em(symbol=symbol)
        if not df.empty:
            return df.head(10).to_dict('records')
    except Exception as e:
        print(f"新闻数据获取失败: {e}")
    return None


def get_industry_pe(symbol="000429"):
    """
    获取行业估值数据
    """
    try:
        df = ak.stock_industry_pe(symbol)
        if not df.empty:
            return df.to_dict('records')
    except Exception as e:
        print(f"行业PE数据获取失败: {e}")
    return None


def get_main_report(symbol="000429"):
    """
    获取机构研报数据
    """
    try:
        df = ak.stock_report_research_em(symbol=symbol)
        if not df.empty:
            return df.head(5).to_dict('records')
    except Exception as e:
        print(f"研报数据获取失败: {e}")
    return None


def analyze_price_movement_reasons(df_stock, df_flow=None, sector_flow=None, lhb_data=None):
    """
    分析近期涨跌原因
    基于技术面、资金流向、板块效应等多维度分析
    """
    if df_stock.empty or len(df_stock) < 20:
        return None

    latest = df_stock.iloc[-1]
    price_5d = df_stock.iloc[-5]['收盘'] if len(df_stock) >= 5 else latest['收盘']
    price_20d = df_stock.iloc[-20]['收盘'] if len(df_stock) >= 20 else latest['收盘']
    price_60d = df_stock.iloc[-60]['收盘'] if len(df_stock) >= 60 else latest['收盘']

    current_price = latest['收盘']
    return_5d = (current_price - price_5d) / price_5d * 100
    return_20d = (current_price - price_20d) / price_20d * 100
    return_60d = (current_price - price_60d) / price_60d * 100

    reasons = {
        "price_change": {
            "5d": round(return_5d, 2),
            "20d": round(return_20d, 2),
            "60d": round(return_60d, 2),
            "trend_direction": "上涨" if return_20d > 0 else "下跌" if return_20d < 0 else "震荡"
        },
        "technical_factors": [],
        "fund_flow_factors": [],
        "sector_factors": [],
        "market_factors": [],
        "summary": ""
    }

    # 1. 技术面因素分析
    # 均线排列
    ma5 = latest['MA5'] if not pd.isna(latest['MA5']) else current_price
    ma10 = latest['MA10'] if not pd.isna(latest['MA10']) else current_price
    ma20 = latest['MA20'] if not pd.isna(latest['MA20']) else current_price
    ma60 = latest['MA60'] if not pd.isna(latest['MA60']) else current_price

    if current_price > ma5 > ma20 > ma60:
        reasons["technical_factors"].append({
            "factor": "均线多头排列",
            "impact": "positive",
            "description": "股价站在所有均线上方，技术形态强势，支撑有力",
            "strength": "high"
        })
    elif current_price < ma5 < ma20 < ma60:
        reasons["technical_factors"].append({
            "factor": "均线空头排列",
            "impact": "negative",
            "description": "股价在所有均线下方，技术形态弱势，压力较大",
            "strength": "high"
        })
    elif current_price > ma5 and ma5 > ma10:
        reasons["technical_factors"].append({
            "factor": "短期均线支撑",
            "impact": "positive",
            "description": f"股价在MA5({ma5:.2f})上方，短期有支撑",
            "strength": "medium"
        })
    elif current_price < ma5 and ma5 < ma10:
        reasons["technical_factors"].append({
            "factor": "短期均线压制",
            "impact": "negative",
            "description": f"股价在MA5({ma5:.2f})下方，短期承压",
            "strength": "medium"
        })

    # MACD分析
    dif = latest['DIF'] if not pd.isna(latest['DIF']) else 0
    dea = latest['DEA'] if not pd.isna(latest['DEA']) else 0
    prev_dif = df_stock.iloc[-2]['DIF'] if len(df_stock) > 1 and not pd.isna(df_stock.iloc[-2]['DIF']) else 0
    prev_dea = df_stock.iloc[-2]['DEA'] if len(df_stock) > 1 and not pd.isna(df_stock.iloc[-2]['DEA']) else 0

    if dif > dea and prev_dif <= prev_dea:
        reasons["technical_factors"].append({
            "factor": "MACD金叉",
            "impact": "positive",
            "description": "MACD刚形成金叉，动能转强",
            "strength": "medium"
        })
    elif dif < dea and prev_dif >= prev_dea:
        reasons["technical_factors"].append({
            "factor": "MACD死叉",
            "impact": "negative",
            "description": "MACD形成死叉，动能转弱",
            "strength": "medium"
        })

    if dif > 0 and dea > 0:
        reasons["technical_factors"].append({
            "factor": "MACD零轴上方",
            "impact": "positive",
            "description": "MACD在零轴上方运行，中期趋势向好",
            "strength": "medium"
        })
    elif dif < 0 and dea < 0:
        reasons["technical_factors"].append({
            "factor": "MACD零轴下方",
            "impact": "negative",
            "description": "MACD在零轴下方运行，中期趋势偏弱",
            "strength": "medium"
        })

    # RSI分析
    rsi = latest['RSI'] if not pd.isna(latest['RSI']) else 50
    if rsi > 70:
        reasons["technical_factors"].append({
            "factor": "RSI超买",
            "impact": "negative",
            "description": f"RSI({rsi:.1f})超买，短期回调压力较大",
            "strength": "medium"
        })
    elif rsi < 30:
        reasons["technical_factors"].append({
            "factor": "RSI超卖",
            "impact": "positive",
            "description": f"RSI({rsi:.1f})超卖，短期反弹概率较高",
            "strength": "medium"
        })
    elif 40 <= rsi <= 60:
        reasons["technical_factors"].append({
            "factor": "RSI健康",
            "impact": "positive",
            "description": f"RSI({rsi:.1f})处于健康区间，上涨动能充足",
            "strength": "low"
        })

    # 成交量分析
    recent_volume = df_stock.iloc[-5:]['成交量'].mean()
    avg_volume_60 = df_stock.iloc[-60:]['成交量'].mean()
    volume_ratio = recent_volume / avg_volume_60 if avg_volume_60 > 0 else 1

    if volume_ratio > 1.5 and return_5d > 0:
        reasons["technical_factors"].append({
            "factor": "放量上涨",
            "impact": "positive",
            "description": f"成交量放大{volume_ratio:.1f}倍，量价齐升，资金主动介入",
            "strength": "high"
        })
    elif volume_ratio > 1.5 and return_5d < 0:
        reasons["technical_factors"].append({
            "factor": "放量下跌",
            "impact": "negative",
            "description": f"成交量放大{volume_ratio:.1f}倍，资金出逃明显",
            "strength": "high"
        })
    elif volume_ratio < 0.7 and return_5d > 0:
        reasons["technical_factors"].append({
            "factor": "缩量上涨",
            "impact": "neutral",
            "description": "成交量萎缩，上涨动能不足，需警惕回调",
            "strength": "medium"
        })
    elif volume_ratio < 0.7:
        reasons["technical_factors"].append({
            "factor": "缩量整理",
            "impact": "neutral",
            "description": "成交量萎缩，市场观望情绪浓，等待方向选择",
            "strength": "low"
        })

    # 布林带分析
    boll_up = latest['BOLL_UP'] if not pd.isna(latest['BOLL_UP']) else current_price * 1.1
    boll_mid = latest['BOLL_MID'] if not pd.isna(latest['BOLL_MID']) else current_price
    boll_down = latest['BOLL_DOWN'] if not pd.isna(latest['BOLL_DOWN']) else current_price * 0.9

    if current_price > boll_up * 0.99:
        reasons["technical_factors"].append({
            "factor": "突破布林上轨",
            "impact": "positive",
            "description": "股价突破布林带上轨，强势特征明显",
            "strength": "medium"
        })
    elif current_price < boll_down * 1.01:
        reasons["technical_factors"].append({
            "factor": "触及布林下轨",
            "impact": "positive",
            "description": "股价触及布林带下轨，可能存在反弹机会",
            "strength": "medium"
        })

    # 支撑阻力位突破
    recent_20_high = df_stock.iloc[-20:]['最高'].max()
    recent_20_low = df_stock.iloc[-20:]['最低'].min()

    if current_price > recent_20_high * 0.99:
        reasons["technical_factors"].append({
            "factor": "突破近期高点",
            "impact": "positive",
            "description": f"股价突破20日高点{recent_20_high:.2f}元，打开上涨空间",
            "strength": "high"
        })
    elif current_price < recent_20_low * 1.01:
        reasons["technical_factors"].append({
            "factor": "跌破近期低点",
            "impact": "negative",
            "description": f"股价跌破20日低点{recent_20_low:.2f}元，技术形态走弱",
            "strength": "high"
        })

    # 添加当前价格到返回数据
    reasons["price_change"]["current_price"] = round(current_price, 2)

    # 2. 资金流向因素分析（如果有数据）
    if df_flow is not None and not df_flow.empty:
        try:
            # 分析近5日资金流向
            recent_flow = df_flow.tail(5)
            if '主力净流入' in recent_flow.columns:
                main_inflow = recent_flow['主力净流入'].sum()
                if main_inflow > 1000:  # 主力大幅流入
                    reasons["fund_flow_factors"].append({
                        "factor": "主力资金流入",
                        "impact": "positive",
                        "description": f"近5日主力净流入{main_inflow:.0f}万元，机构资金看好",
                        "strength": "high"
                    })
                elif main_inflow < -1000:  # 主力大幅流出
                    reasons["fund_flow_factors"].append({
                        "factor": "主力资金流出",
                        "impact": "negative",
                        "description": f"近5日主力净流出{abs(main_inflow):.0f}万元，机构资金撤离",
                        "strength": "high"
                    })
        except Exception:
            pass

    # 3. 板块因素分析（如果有数据）
    if sector_flow:
        try:
            if '今日主力净流入' in sector_flow or '主力净流入' in sector_flow:
                sector_inflow = float(sector_flow.get('今日主力净流入', sector_flow.get('主力净流入', 0)))
                if sector_inflow > 0:
                    reasons["sector_factors"].append({
                        "factor": "板块资金流入",
                        "impact": "positive",
                        "description": f"所属板块今日主力净流入{sector_inflow:.0f}万元，板块效应带动",
                        "strength": "medium"
                    })
                else:
                    reasons["sector_factors"].append({
                        "factor": "板块资金流出",
                        "impact": "negative",
                        "description": f"所属板块今日主力净流出{abs(sector_inflow):.0f}万元，板块拖累",
                        "strength": "medium"
                    })
        except Exception:
            pass

    # 4. 龙虎榜因素（如果有数据）
    if lhb_data and len(lhb_data) > 0:
        try:
            recent_lhb = lhb_data[-1]
            if '机构买入' in str(recent_lhb) or '机构专用' in str(recent_lhb):
                reasons["fund_flow_factors"].append({
                    "factor": "机构龙虎榜买入",
                    "impact": "positive",
                    "description": "近期出现机构席位买入，专业投资者看好",
                    "strength": "high"
                })
        except Exception:
            pass

    # 5. 生成综合分析摘要
    positive_factors = [f for f in reasons["technical_factors"] + reasons["fund_flow_factors"] + reasons["sector_factors"] + reasons.get("market_factors", []) if f["impact"] == "positive"]
    negative_factors = [f for f in reasons["technical_factors"] + reasons["fund_flow_factors"] + reasons["sector_factors"] + reasons.get("market_factors", []) if f["impact"] == "negative"]

    # 基于涨跌情况生成更精准的摘要
    if return_20d > 3:  # 明显上涨
        if len(positive_factors) > len(negative_factors):
            reasons["summary"] = f"近期上涨{return_20d:.1f}%主要受" + ", ".join([f"{f['factor']}" for f in positive_factors[:3]]) + "等因素驱动，技术形态改善"
        else:
            reasons["summary"] = f"近期上涨{return_20d:.1f}%但技术信号分化，需关注后续资金配合情况"
    elif return_20d < -3:  # 明显下跌
        if len(negative_factors) > len(positive_factors):
            reasons["summary"] = f"近期下跌{abs(return_20d):.1f}%主要受" + ", ".join([f"{f['factor']}" for f in negative_factors[:3]]) + "等因素影响，技术形态走弱"
        else:
            reasons["summary"] = f"近期下跌{abs(return_20d):.1f}%但部分技术指标显示超卖，可能存在反弹机会"
    else:  # 震荡
        if len(positive_factors) > len(negative_factors) + 1:
            reasons["summary"] = "近期走势震荡偏强，技术面因素略占优，关注能否突破关键阻力"
        elif len(negative_factors) > len(positive_factors) + 1:
            reasons["summary"] = "近期走势震荡偏弱，技术面承压，关注下方支撑有效性"
        else:
            reasons["summary"] = "近期走势呈现多空博弈格局，技术面和资金面因素交织，方向尚待明确"

    return reasons


def analyze_sustainability(df_stock, reasons_analysis, symbol="000429"):
    """
    分析涨跌原因的可持续性
    评估当前趋势的持续时间和强度
    """
    if df_stock.empty or not reasons_analysis:
        return None

    latest = df_stock.iloc[-1]
    current_price = latest['收盘']

    sustainability = {
        "overall_rating": "neutral",  # strong_positive, positive, neutral, negative, strong_negative
        "score": 50,  # 0-100
        "short_term": {"duration": "", "probability": 0, "factors": []},
        "medium_term": {"duration": "", "probability": 0, "factors": []},
        "long_term": {"duration": "", "probability": 0, "factors": []},
        "risks": [],
        "recommendation": ""
    }

    # 基于涨跌原因计算可持续性评分
    positive_factors = [f for f in reasons_analysis.get("technical_factors", []) + reasons_analysis.get("fund_flow_factors", []) + reasons_analysis.get("sector_factors", []) + reasons_analysis.get("market_factors", []) if f["impact"] == "positive"]
    negative_factors = [f for f in reasons_analysis.get("technical_factors", []) + reasons_analysis.get("fund_flow_factors", []) + reasons_analysis.get("sector_factors", []) + reasons_analysis.get("market_factors", []) if f["impact"] == "negative"]

    base_score = 50
    for f in positive_factors:
        if f["strength"] == "high":
            base_score += 10
        elif f["strength"] == "medium":
            base_score += 5

    for f in negative_factors:
        if f["strength"] == "high":
            base_score -= 10
        elif f["strength"] == "medium":
            base_score -= 5

    sustainability["score"] = max(0, min(100, base_score))

    # 评级
    if sustainability["score"] >= 80:
        sustainability["overall_rating"] = "strong_positive"
    elif sustainability["score"] >= 60:
        sustainability["overall_rating"] = "positive"
    elif sustainability["score"] >= 40:
        sustainability["overall_rating"] = "neutral"
    elif sustainability["score"] >= 20:
        sustainability["overall_rating"] = "negative"
    else:
        sustainability["overall_rating"] = "strong_negative"

    # 短期可持续性（1-4周）
    # 基于技术指标超买超卖、量能持续性
    rsi = latest['RSI'] if not pd.isna(latest['RSI']) else 50
    volume_ratio = reasons_analysis.get("technical_factors", [{}])[0].get("description", "") if reasons_analysis.get("technical_factors") else ""

    short_factors = []
    short_prob = 50

    # RSI因素
    if rsi > 70:
        short_factors.append("RSI超买，短期回调风险较大")
        short_prob -= 20
    elif rsi < 30:
        short_factors.append("RSI超卖，短期反弹概率较高")
        short_prob += 15
    elif 40 < rsi < 60:
        short_factors.append("RSI处于健康区间，短期可延续")
        short_prob += 10

    # MACD动能
    dif = latest['DIF'] if not pd.isna(latest['DIF']) else 0
    dea = latest['DEA'] if not pd.isna(latest['DEA']) else 0
    macd_val = latest['MACD'] if not pd.isna(latest['MACD']) else 0

    if dif > dea and macd_val > 0:
        short_factors.append("MACD红柱放大，短期动能向上")
        short_prob += 10
    elif dif < dea and macd_val < 0:
        short_factors.append("MACD绿柱放大，短期动能向下")
        short_prob -= 10

    # 支撑阻力
    recent_20_high = df_stock.iloc[-20:]['最高'].max()
    recent_20_low = df_stock.iloc[-20:]['最低'].min()

    if current_price > recent_20_high * 0.995:
        short_factors.append("接近或突破前高，需观察能否站稳")
        short_prob += 5

    sustainability["short_term"] = {
        "duration": "1-4周",
        "probability": max(0, min(100, short_prob)),
        "trend": "可能延续" if short_prob > 55 else "可能调整" if short_prob < 45 else "方向不明",
        "factors": short_factors
    }

    # 中期可持续性（1-3个月）
    medium_factors = []
    medium_prob = 50

    # 均线趋势
    ma20_trend = latest['MA20'] - df_stock.iloc[-20]['MA20'] if len(df_stock) >= 20 and not pd.isna(latest['MA20']) else 0
    ma60_trend = latest['MA60'] - df_stock.iloc[-20]['MA60'] if len(df_stock) >= 60 and not pd.isna(latest['MA60']) else 0

    if ma20_trend > 0 and ma60_trend > 0:
        medium_factors.append("中期均线向上，趋势健康")
        medium_prob += 15
    elif ma20_trend < 0 and ma60_trend < 0:
        medium_factors.append("中期均线向下，趋势偏弱")
        medium_prob -= 15

    # 资金持续性
    if any("主力" in f["factor"] for f in positive_factors):
        medium_factors.append("主力资金持续流入，中期支撑较强")
        medium_prob += 10
    if any("主力" in f["factor"] for f in negative_factors):
        medium_factors.append("主力资金流出，中期承压")
        medium_prob -= 10

    # 板块效应
    if any("板块" in f["factor"] for f in positive_factors):
        medium_factors.append("板块热度有望延续")
        medium_prob += 8

    sustainability["medium_term"] = {
        "duration": "1-3个月",
        "probability": max(0, min(100, medium_prob)),
        "trend": "可能延续" if medium_prob > 55 else "可能反转" if medium_prob < 45 else "震荡为主",
        "factors": medium_factors
    }

    # 长期可持续性（6个月以上）
    long_factors = []
    long_prob = 50

    # 年线趋势
    ma250 = latest['MA250'] if not pd.isna(latest['MA250']) else None
    if ma250:
        ma250_trend = latest['MA250'] - df_stock.iloc[-60]['MA250'] if len(df_stock) >= 60 else 0
        if ma250_trend > 0:
            long_factors.append("年线向上，长期趋势向好")
            long_prob += 15
        else:
            long_factors.append("年线走平或向下，长期趋势一般")

    # 估值位置（基于高低点）
    year_high = df_stock.iloc[-250:]['最高'].max() if len(df_stock) >= 250 else current_price * 1.2
    year_low = df_stock.iloc[-250:]['最低'].min() if len(df_stock) >= 250 else current_price * 0.8
    position = (current_price - year_low) / (year_high - year_low) if year_high > year_low else 0.5

    if position > 0.8:
        long_factors.append("股价处于年内高位区间，继续上涨空间有限")
        long_prob -= 10
    elif position < 0.3:
        long_factors.append("股价处于年内低位区间，长期配置价值显现")
        long_prob += 15
    else:
        long_factors.append("股价处于合理区间，长期可正常配置")
        long_prob += 5

    sustainability["long_term"] = {
        "duration": "6个月以上",
        "probability": max(0, min(100, long_prob)),
        "trend": "向好" if long_prob > 60 else "向淡" if long_prob < 40 else "中性",
        "factors": long_factors
    }

    # 风险因素
    risks = []
    if rsi > 75:
        risks.append("技术指标严重超买，短期回调风险")
    if position > 0.85:
        risks.append("股价处于高位，获利盘回吐压力")
    if any("资金流出" in f["factor"] for f in negative_factors):
        risks.append("资金持续流出，支撑力度减弱")
    if current_price < latest['MA60']:
        risks.append("跌破中期均线，趋势转弱风险")
    # 添加宏观风险
    if any("战争" in f["factor"] or "冲突" in f["factor"] or "地缘" in f["factor"] for f in negative_factors):
        risks.append("地缘政治风险，全球市场避险情绪升温")

    sustainability["risks"] = risks if risks else ["暂无重大风险因素"]

    # 综合建议
    if sustainability["score"] >= 70:
        sustainability["recommendation"] = "当前趋势较强，可持续性较好，可继续持有或逢低加仓"
    elif sustainability["score"] >= 50:
        sustainability["recommendation"] = "趋势尚可但需观察，建议持有并关注关键支撑位"
    elif sustainability["score"] >= 30:
        sustainability["recommendation"] = "趋势偏弱，建议减仓或观望，等待更明确信号"
    else:
        sustainability["recommendation"] = "趋势较弱，建议离场或大幅减仓，规避风险"

    return sustainability


def generate_operation_strategy(reasons_analysis, sustainability, technical_score, user_cost=None, user_position=None):
    """
    基于涨跌原因和可持续性分析，生成具体操作策略
    """
    strategy = {
        "current_assessment": "",
        "short_term_strategy": "",
        "medium_term_strategy": "",
        "key_levels": {"support": [], "resistance": []},
        "position_suggestions": []
    }

    price_change = reasons_analysis.get("price_change", {}) if reasons_analysis else {}
    trend = price_change.get("trend_direction", "震荡")
    score = sustainability.get("score", 50) if sustainability else 50
    tech_score = technical_score.get("total_score", 50) if technical_score else 50
    current_price = price_change.get("current_price", 0)

    # 当前评估
    if trend == "上涨" and score >= 60:
        strategy["current_assessment"] = "上涨动能充足，可持续性较好"
    elif trend == "上涨" and score < 50:
        strategy["current_assessment"] = "短期上涨但动力不足，需警惕回调"
    elif trend == "下跌" and score <= 40:
        strategy["current_assessment"] = "下跌压力较大，短期难以扭转"
    elif trend == "下跌" and score > 50:
        strategy["current_assessment"] = "短期调整但支撑较强，不宜过度悲观"
    else:
        strategy["current_assessment"] = "震荡整理，方向待明"

    # 短期策略（1-4周）
    short_prob = sustainability.get("short_term", {}).get("probability", 50)
    if short_prob >= 65:
        strategy["short_term_strategy"] = "逢低买入，短期积极做多"
    elif short_prob >= 55:
        strategy["short_term_strategy"] = "持有为主，回调可适量加仓"
    elif short_prob >= 45:
        strategy["short_term_strategy"] = "观望为主，等待方向明确"
    elif short_prob >= 35:
        strategy["short_term_strategy"] = "逢高减仓，降低短期风险"
    else:
        strategy["short_term_strategy"] = "离场观望，规避短期调整"

    # 中期策略（1-3个月）
    medium_prob = sustainability.get("medium_term", {}).get("probability", 50)
    if medium_prob >= 65:
        strategy["medium_term_strategy"] = "中期趋势向好，可逐步建仓"
    elif medium_prob >= 55:
        strategy["medium_term_strategy"] = "中期可持有，关注业绩和政策变化"
    elif medium_prob >= 45:
        strategy["medium_term_strategy"] = "中期方向不明，保持灵活仓位"
    else:
        strategy["medium_term_strategy"] = "中期压力较大，反弹减仓为宜"

    # 结合用户持仓生成个性化建议
    if user_cost and user_position:
        current_price = price_change.get("current_price", user_cost)
        profit_pct = (current_price - user_cost) / user_cost * 100

        if profit_pct > 10:
            strategy["position_suggestions"].append(f"当前浮盈{profit_pct:.1f}%，可考虑部分止盈")
        elif profit_pct > 0:
            strategy["position_suggestions"].append(f"当前浮盈{profit_pct:.1f}%，可继续持有")
        elif profit_pct > -10:
            strategy["position_suggestions"].append(f"当前浮亏{abs(profit_pct):.1f}%，若趋势向好可补仓摊薄成本")
        else:
            strategy["position_suggestions"].append(f"当前浮亏{abs(profit_pct):.1f}%，需谨慎评估是否补仓或止损")

        if user_position > 20:
            strategy["position_suggestions"].append(f"持仓比例{user_position}%较高，建议控制仓位不超过20%")
        elif user_position < 5 and score >= 60:
            strategy["position_suggestions"].append(f"持仓比例{user_position}%较低，可适当加仓")

    return strategy

def analyze_technical(df):
    """技术面分析"""
    if df.empty or len(df) < 60:
        return None

    latest = df.iloc[-1]
    prev = df.iloc[-2] if len(df) > 1 else latest

    # 趋势判断
    trend = {
        "current_price": round(latest['收盘'], 2),
        "price_5d_ago": round(df.iloc[-5]['收盘'], 2) if len(df) >= 5 else None,
        "price_20d_ago": round(df.iloc[-20]['收盘'], 2) if len(df) >= 20 else None,
        "price_60d_ago": round(df.iloc[-60]['收盘'], 2) if len(df) >= 60 else None,
        "ma5": round(latest['MA5'], 2) if not pd.isna(latest['MA5']) else None,
        "ma10": round(latest['MA10'], 2) if not pd.isna(latest['MA10']) else None,
        "ma20": round(latest['MA20'], 2) if not pd.isna(latest['MA20']) else None,
        "ma60": round(latest['MA60'], 2) if not pd.isna(latest['MA60']) else None,
        "ma120": round(latest['MA120'], 2) if not pd.isna(latest['MA120']) else None,
        "ma250": round(latest['MA250'], 2) if not pd.isna(latest['MA250']) else None,
    }

    # 判断趋势
    if trend['ma250'] and latest['收盘'] > trend['ma250']:
        ma250_20days_ago = df.iloc[-20]['MA250'] if len(df) >= 20 else None
        if ma250_20days_ago and not pd.isna(ma250_20days_ago):
            trend['long_term'] = "UP" if latest['MA250'] > ma250_20days_ago else "DOWN"
        else:
            trend['long_term'] = "FLAT"
    else:
        trend['long_term'] = "DOWN"

    # MACD分析
    macd = {
        "dif": float(round(latest['DIF'], 3)) if not pd.isna(latest['DIF']) else None,
        "dea": float(round(latest['DEA'], 3)) if not pd.isna(latest['DEA']) else None,
        "macd": float(round(latest['MACD'], 3)) if not pd.isna(latest['MACD']) else None,
        "golden_cross": bool(latest['DIF'] > latest['DEA'] and prev['DIF'] <= prev['DEA']) if not pd.isna(prev['DIF']) else False,
        "death_cross": bool(latest['DIF'] < latest['DEA'] and prev['DIF'] >= prev['DEA']) if not pd.isna(prev['DIF']) else False,
        "above_zero": bool(latest['DIF'] > 0) if not pd.isna(latest['DIF']) else None
    }

    # RSI分析
    rsi = {
        "rsi14": round(latest['RSI'], 2) if not pd.isna(latest['RSI']) else None,
        "level": "OVERBOUGHT" if latest['RSI'] > 70 else "OVERSOLD" if latest['RSI'] < 30 else "NEUTRAL" if not pd.isna(latest['RSI']) else None
    }

    # 布林带分析
    bollinger = {
        "upper": round(latest['BOLL_UP'], 2) if not pd.isna(latest['BOLL_UP']) else None,
        "mid": round(latest['BOLL_MID'], 2) if not pd.isna(latest['BOLL_MID']) else None,
        "lower": round(latest['BOLL_DOWN'], 2) if not pd.isna(latest['BOLL_DOWN']) else None,
        "position": "UPPER" if latest['收盘'] > latest['BOLL_UP'] else "LOWER" if latest['收盘'] < latest['BOLL_DOWN'] else "MIDDLE" if not pd.isna(latest['BOLL_UP']) else None
    }

    # 成交量分析
    recent_volume = df.iloc[-5:]['成交量'].mean()
    avg_volume_60 = df.iloc[-60:]['成交量'].mean()

    volume = {
        "recent_avg_volume": round(recent_volume, 0) if not pd.isna(recent_volume) else None,
        "avg_volume_60d": round(avg_volume_60, 0) if not pd.isna(avg_volume_60) else None,
        "volume_ratio": round(recent_volume / avg_volume_60, 2) if avg_volume_60 > 0 else None,
        "turnover_rate": round(latest['换手率'], 2) if '换手率' in latest and not pd.isna(latest['换手率']) else None
    }

    # 关键价位（近期高低点）
    recent_20_high = df.iloc[-20:]['最高'].max()
    recent_20_low = df.iloc[-20:]['最低'].min()
    recent_60_high = df.iloc[-60:]['最高'].max()
    recent_60_low = df.iloc[-60:]['最低'].min()

    support_resistance = {
        "recent_20_high": round(recent_20_high, 2),
        "recent_20_low": round(recent_20_low, 2),
        "recent_60_high": round(recent_60_high, 2),
        "recent_60_low": round(recent_60_low, 2),
        "year_high": round(df.iloc[-250:]['最高'].max(), 2) if len(df) >= 250 else None,
        "year_low": round(df.iloc[-250:]['最低'].min(), 2) if len(df) >= 250 else None
    }

    return {
        "trend": trend,
        "macd": macd,
        "rsi": rsi,
        "bollinger": bollinger,
        "volume": volume,
        "support_resistance": support_resistance
    }

def calculate_performance(df_stock, df_sector=None):
    """计算个股与板块的表现对比"""
    if df_stock.empty:
        return None

    # 个股收益率
    stock_5d_return = (df_stock.iloc[-1]['收盘'] - df_stock.iloc[-5]['收盘']) / df_stock.iloc[-5]['收盘'] * 100 if len(df_stock) >= 5 else None
    stock_20d_return = (df_stock.iloc[-1]['收盘'] - df_stock.iloc[-20]['收盘']) / df_stock.iloc[-20]['收盘'] * 100 if len(df_stock) >= 20 else None
    stock_60d_return = (df_stock.iloc[-1]['收盘'] - df_stock.iloc[-60]['收盘']) / df_stock.iloc[-60]['收盘'] * 100 if len(df_stock) >= 60 else None

    result = {
        "stock": {
            "5d_return": round(stock_5d_return, 2) if stock_5d_return else None,
            "20d_return": round(stock_20d_return, 2) if stock_20d_return else None,
            "60d_return": round(stock_60d_return, 2) if stock_60d_return else None
        }
    }

    # 板块对比
    if df_sector is not None and not df_sector.empty:
        sector_5d_return = (df_sector.iloc[-1]['收盘'] - df_sector.iloc[-5]['收盘']) / df_sector.iloc[-5]['收盘'] * 100 if len(df_sector) >= 5 else None
        sector_20d_return = (df_sector.iloc[-1]['收盘'] - df_sector.iloc[-20]['收盘']) / df_sector.iloc[-20]['收盘'] * 100 if len(df_sector) >= 20 else None

        result["sector"] = {
            "5d_return": round(sector_5d_return, 2) if sector_5d_return else None,
            "20d_return": round(sector_20d_return, 2) if sector_20d_return else None
        }

        # 相对强弱
        result["relative_strength"] = {
            "5d_vs_sector": round(stock_5d_return - sector_5d_return, 2) if stock_5d_return and sector_5d_return else None,
            "20d_vs_sector": round(stock_20d_return - sector_20d_return, 2) if stock_20d_return and sector_20d_return else None
        }

    return result


def calculate_technical_score(df):
    """
    技术面综合评分 (0-100)
    实现自 dividend-stock-analyzer.md 6.4 技术评分模型
    """
    if df.empty or len(df) < 60:
        return None

    latest = df.iloc[-1]
    prev = df.iloc[-2] if len(df) > 1 else latest
    scores = {}

    # 1. 趋势评分 (30分)
    price = latest['收盘']
    ma250 = latest['MA250'] if not pd.isna(latest['MA250']) else None
    ma120 = latest['MA120'] if not pd.isna(latest['MA120']) else None
    ma60 = latest['MA60'] if not pd.isna(latest['MA60']) else None

    if ma250 and price > ma250:
        # 检查年线方向
        ma250_prev = df.iloc[-20]['MA250'] if len(df) >= 20 and not pd.isna(df.iloc[-20]['MA250']) else None
        if ma250_prev and ma250 > ma250_prev:
            scores['trend'] = 30  # 年线上方且向上
        else:
            scores['trend'] = 25  # 年线上方但走平
    elif ma120 and price > ma120:
        scores['trend'] = 25 if (ma60 and ma120 > ma60) else 20
    elif ma60 and price > ma60:
        scores['trend'] = 15
    else:
        scores['trend'] = 5

    # 2. 均线排列 (20分)
    ma5 = latest['MA5'] if not pd.isna(latest['MA5']) else None
    ma10 = latest['MA10'] if not pd.isna(latest['MA10']) else None
    ma20 = latest['MA20'] if not pd.isna(latest['MA20']) else None

    if ma5 and ma10 and ma20 and ma60:
        if ma5 > ma10 > ma20 > ma60:
            scores['ma_alignment'] = 20  # 完全多头排列
        elif ma5 > ma10 > ma20:
            scores['ma_alignment'] = 15  # 短期多头排列
        elif ma5 > ma10:
            scores['ma_alignment'] = 10  # 短期金叉
        else:
            scores['ma_alignment'] = 5   # 空头排列
    else:
        scores['ma_alignment'] = 10

    # 3. MACD评分 (20分)
    dif = latest['DIF'] if not pd.isna(latest['DIF']) else None
    dea = latest['DEA'] if not pd.isna(latest['DEA']) else None
    dif_prev = prev['DIF'] if not pd.isna(prev['DIF']) else None
    dea_prev = prev['DEA'] if not pd.isna(prev['DEA']) else None

    if dif and dea and dif_prev and dea_prev:
        macd_golden_cross = dif > dea and dif_prev <= dea_prev
        macd_above_zero = dif > 0

        if macd_golden_cross and macd_above_zero:
            scores['macd'] = 20
        elif macd_above_zero:
            scores['macd'] = 15
        elif macd_golden_cross:
            scores['macd'] = 10
        else:
            scores['macd'] = 5
    else:
        scores['macd'] = 10

    # 4. RSI评分 (15分)
    rsi = latest['RSI'] if not pd.isna(latest['RSI']) else None
    if rsi:
        if 40 < rsi < 60:  # 健康区间
            scores['rsi'] = 15
        elif 30 < rsi < 70:  # 正常区间
            scores['rsi'] = 10
        else:  # 超买超卖
            scores['rsi'] = 5
    else:
        scores['rsi'] = 10

    # 5. 量能配合 (15分)
    recent_volume = df.iloc[-5:]['成交量'].mean()
    avg_volume_60 = df.iloc[-60:]['成交量'].mean()
    price_5d_ago = df.iloc[-5]['收盘'] if len(df) >= 5 else None

    volume_ratio = recent_volume / avg_volume_60 if avg_volume_60 > 0 else 1
    price_rising = price > price_5d_ago if price_5d_ago else False

    if volume_ratio > 1.2 and price_rising:
        scores['volume'] = 15  # 量价齐升
    elif volume_ratio > 0.8:
        scores['volume'] = 10  # 量能正常
    else:
        scores['volume'] = 5   # 量能萎缩

    total_score = sum(scores.values())

    # 评级
    if total_score >= 80:
        rating = "强势 - 技术面健康，适合关注"
    elif total_score >= 60:
        rating = "中性偏多 - 技术面尚可"
    elif total_score >= 40:
        rating = "中性 - 技术面一般"
    else:
        rating = "弱势 - 技术面不佳，谨慎"

    return {
        "total_score": total_score,
        "max_score": 100,
        "rating": rating,
        "component_scores": scores,
        "breakdown": {
            "trend": f"{scores['trend']}/30 (趋势评分)",
            "ma_alignment": f"{scores['ma_alignment']}/20 (均线排列)",
            "macd": f"{scores['macd']}/20 (MACD)",
            "rsi": f"{scores['rsi']}/15 (RSI)",
            "volume": f"{scores['volume']}/15 (量能配合)"
        }
    }


def detect_kline_patterns(df):
    """
    K线形态识别
    实现自 dividend-stock-analyzer.md 6.1 K线形态分析
    """
    if len(df) < 20:
        return {}

    patterns = []
    latest = df.iloc[-1]
    prev = df.iloc[-2]
    prev2 = df.iloc[-3] if len(df) >= 3 else prev

    # 获取近期高低点
    recent_20 = df.iloc[-20:]
    recent_high = recent_20['最高'].max()
    recent_low = recent_20['最低'].min()
    price = latest['收盘']

    # 1. 长上影线检测（顶部警示）
    body = abs(latest['收盘'] - latest['开盘'])
    upper_shadow = latest['最高'] - max(latest['收盘'], latest['开盘'])
    if body > 0 and upper_shadow > body * 2 and latest['最高'] == recent_high:
        patterns.append({
            "pattern": "长上影线",
            "type": "警示",
            "signal": "⚠️ 高位长上影线，可能是抛压信号"
        })

    # 2. 乌云盖顶检测
    if prev['收盘'] > prev['开盘'] and latest['收盘'] < latest['开盘']:
        prev_mid = (prev['开盘'] + prev['收盘']) / 2
        if latest['收盘'] < prev_mid and latest['开盘'] > prev['收盘']:
            patterns.append({
                "pattern": "乌云盖顶",
                "type": "看跌",
                "signal": "⚠️ 乌云盖顶形态，短期可能回调"
            })

    # 3. 看涨吞没
    if prev['收盘'] < prev['开盘'] and latest['收盘'] > latest['开盘']:
        if latest['开盘'] < prev['收盘'] and latest['收盘'] > prev['开盘']:
            patterns.append({
                "pattern": "看涨吞没",
                "type": "看涨",
                "signal": "✅ 看涨吞没形态，可能反转向上"
            })

    # 4. 锤子线（底部信号）
    if price > recent_low * 1.02:  # 接近近期低点
        lower_shadow = min(latest['收盘'], latest['开盘']) - latest['最低']
        if lower_shadow > body * 2 and upper_shadow < body * 0.5:
            patterns.append({
                "pattern": "锤子线",
                "type": "看涨",
                "signal": "✅ 低位锤子线，可能见底"
            })

    # 5. 十字星（变盘信号）
    if body < (latest['最高'] - latest['最低']) * 0.1:
        patterns.append({
            "pattern": "十字星",
            "type": "中性",
            "signal": "⚡ 十字星出现，关注变盘可能"
        })

    # 6. 趋势判断
    ma5 = latest['MA5'] if not pd.isna(latest['MA5']) else price
    ma20 = latest['MA20'] if not pd.isna(latest['MA20']) else price

    if price > ma5 > ma20:
        trend = "上升趋势"
    elif price < ma5 < ma20:
        trend = "下降趋势"
    else:
        trend = "震荡整理"

    return {
        "patterns": patterns,
        "trend_status": trend,
        "near_high": round((price / recent_high - 1) * 100, 2),
        "near_low": round((price / recent_low - 1) * 100, 2)
    }

def main():
    # 解析命令行参数
    if len(sys.argv) > 1:
        symbol = sys.argv[1]
    else:
        symbol = "000429"  # 默认粤高速A

    if len(sys.argv) > 2:
        stock_name = sys.argv[2]
    else:
        stock_name = get_stock_name(symbol)

    print("=" * 60)
    print(f"{stock_name} ({symbol}) 红利股技术分析报告")
    print("=" * 60)
    print(f"分析时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()

    # 1. 获取个股数据
    print(f"【1】正在获取 {stock_name}({symbol}) 数据...")
    df_stock = get_stock_data(symbol, days=300)
    if df_stock is None:
        print("❌ 个股数据获取失败")
        sys.exit(1)

    # 2. 计算技术指标
    print("【2】计算技术指标...")
    df_stock = calculate_ma(df_stock)
    df_stock = calculate_macd(df_stock)
    df_stock = calculate_rsi(df_stock)
    df_stock = calculate_bollinger(df_stock)

    # 3. 技术面分析
    print("【3】进行技术面分析...")
    technical = analyze_technical(df_stock)

    # 4. 获取板块数据
    print("【4】获取板块数据...")
    df_sector = get_sector_index_data("H00922", days=120)

    # 5. 表现对比
    print("【5】计算相对表现...")
    performance = calculate_performance(df_stock, df_sector)

    # 6. 技术评分
    print("【6】计算技术评分...")
    technical_score = calculate_technical_score(df_stock)

    # 7. K线形态识别
    print("【7】识别K线形态...")
    kline_patterns = detect_kline_patterns(df_stock)

    # 8. 获取资金流向数据
    print("【8】获取资金流向数据...")
    northbound = get_northbound_data()
    margin = get_margin_data(symbol)

    # 9. 获取更详细的资金流向数据
    print("【9】获取主力资金流向...")
    capital_flow = get_capital_flow(symbol)

    # 10. 获取板块资金流向
    print("【10】获取板块资金流向...")
    # 根据股票代码判断所属板块（简化处理）
    sector_name = "电力" if symbol in ["600900", "600011", "600027"] else "高速公路"
    sector_flow = get_sector_flow(sector_name)

    # 11. 获取龙虎榜数据
    print("【11】获取龙虎榜数据...")
    lhb_data = get_lhb_data(symbol, days=20)

    # 12. 涨跌原因分析
    print("【12】分析涨跌原因...")
    reasons_analysis = analyze_price_movement_reasons(df_stock, capital_flow, sector_flow, lhb_data)

    # 13. 新闻与宏观环境分析
    news_analysis = None
    if NEWS_ANALYZER_AVAILABLE:
        print("【13】分析新闻与宏观环境...")
        try:
            news_analysis = analyze_stock_news_environment(symbol, stock_name)
            # 将非技术因素合并到涨跌原因分析中
            if news_analysis and news_analysis.get("non_technical_factors"):
                for factor in news_analysis["non_technical_factors"]:
                    # 根据因素类型分类
                    if "战争" in factor["factor"] or "冲突" in factor["factor"] or "地缘" in factor["factor"]:
                        reasons_analysis["market_factors"].append(factor)
                    elif "政策" in factor["factor"]:
                        reasons_analysis["sector_factors"].append(factor)
                    else:
                        reasons_analysis["fund_flow_factors"].append(factor)

                # 更新涨跌原因摘要
                if news_analysis.get("overall_summary"):
                    reasons_analysis["summary"] += " | 非技术因素: " + news_analysis["overall_summary"]
        except Exception as e:
            print(f"新闻分析失败: {e}")
    else:
        print("【13】新闻分析模块未加载，跳过...")

    # 14. 可持续性分析（包含新闻因素影响）
    print("【14】评估趋势可持续性...")
    sustainability = analyze_sustainability(df_stock, reasons_analysis, symbol)

    # 合并新闻分析的可持续性调整
    if news_analysis:
        # 如果存在地缘政治高影响，调整可持续性评分
        geo = news_analysis.get("geopolitical_impact", {})
        if geo.get("impact_level") == "high":
            sustainability["risks"].append("地缘政治风险高企，建议降低仓位")
            sustainability["score"] = max(0, sustainability["score"] - 15)
            sustainability["recommendation"] = "地缘政治风险高，建议减仓观望"
        elif geo.get("impact_level") == "medium":
            sustainability["score"] = max(0, sustainability["score"] - 5)

    # 15. 生成操作策略
    print("【15】生成操作策略建议...")
    # 可以从命令行参数获取用户持仓信息
    user_cost = float(sys.argv[3]) if len(sys.argv) > 3 else None
    user_position = float(sys.argv[4]) if len(sys.argv) > 4 else None

    operation_strategy = generate_operation_strategy(
        reasons_analysis,
        sustainability,
        technical_score,
        user_cost,
        user_position
    )

    # 输出完整报告
    print("\n" + "=" * 60)
    print("完整分析报告")
    print("=" * 60)

    report = {
        "stock_code": symbol,
        "stock_name": stock_name,
        "analysis_date": datetime.now().strftime('%Y-%m-%d'),
        "technical": technical,
        "technical_score": technical_score,
        "kline_patterns": kline_patterns,
        "performance": performance,
        "price_movement_analysis": reasons_analysis,
        "sustainability": sustainability,
        "operation_strategy": operation_strategy,
        "news_analysis": news_analysis,
        "data_summary": {
            "total_days": len(df_stock),
            "latest_price": round(df_stock.iloc[-1]['收盘'], 2),
            "latest_volume": int(df_stock.iloc[-1]['成交量']),
            "latest_date": str(df_stock.iloc[-1]['日期'])
        }
    }

    print(json.dumps(report, indent=2, ensure_ascii=False, default=str))

    # 保存到文件
    output_file = f"{symbol}_technical_analysis.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print(f"\n✅ 分析报告已保存到: {output_file}")

    # 简要文字报告
    print("\n" + "=" * 60)
    print("简要技术诊断")
    print("=" * 60)

    if technical:
        t = technical['trend']
        m = technical['macd']
        r = technical['rsi']
        v = technical['volume']
        sr = technical['support_resistance']

        print(f"\n📊 价格信息:")
        print(f"  当前价: {t['current_price']} 元")
        print(f"  5日前: {t['price_5d_ago']} 元 (涨跌: {round((t['current_price']/t['price_5d_ago']-1)*100, 2)}%)")
        print(f"  20日前: {t['price_20d_ago']} 元 (涨跌: {round((t['current_price']/t['price_20d_ago']-1)*100, 2)}%)")

        print(f"\n📈 均线系统:")
        print(f"  MA5: {t['ma5']}, MA10: {t['ma10']}, MA20: {t['ma20']}")
        print(f"  MA60: {t['ma60']}, MA120: {t['ma120']}, MA250: {t['ma250']}")

        print(f"\n📉 MACD:")
        print(f"  DIF: {m['dif']}, DEA: {m['dea']}, MACD: {m['macd']}")
        print(f"  零轴上方: {'是' if m['above_zero'] else '否'}, 金叉: {'是' if m['golden_cross'] else '否'}")

        print(f"\n⚡ RSI:")
        print(f"  RSI(14): {r['rsi14']} ({r['level']})")

        print(f"\n📊 成交量:")
        print(f"  量比: {v['volume_ratio']}, 换手率: {v['turnover_rate']}%")

        print(f"\n🎯 关键价位:")
        print(f"  20日高点: {sr['recent_20_high']}, 20日低点: {sr['recent_20_low']}")
        print(f"  60日高点: {sr['recent_60_high']}, 60日低点: {sr['recent_60_low']}")

        if performance and 'sector' in performance:
            print(f"\n🏆 板块对比 (vs 中证红利):")
            rs = performance['relative_strength']
            print(f"  5日相对强弱: {rs['5d_vs_sector']}%")
            print(f"  20日相对强弱: {rs['20d_vs_sector']}%")

    # 技术评分输出
    if technical_score:
        print("\n" + "=" * 60)
        print("技术面综合评分")
        print("=" * 60)
        print(f"\n📊 总评分: {technical_score['total_score']}/100")
        print(f"📈 评级: {technical_score['rating']}")
        print(f"\n📋 分项得分:")
        for key, value in technical_score['breakdown'].items():
            print(f"  {value}")

    # K线形态输出
    if kline_patterns:
        print("\n" + "=" * 60)
        print("K线形态分析")
        print("=" * 60)
        print(f"\n📈 趋势状态: {kline_patterns['trend_status']}")
        print(f"📊 距离20日高点: {kline_patterns['near_high']}%")
        print(f"📊 距离20日低点: {kline_patterns['near_low']}%")
        if kline_patterns['patterns']:
            print(f"\n🔍 识别到的形态:")
            for p in kline_patterns['patterns']:
                print(f"  {p['signal']}")
        else:
            print(f"\n🔍 未识别到特殊形态")

    # 涨跌原因分析输出
    if reasons_analysis:
        print("\n" + "=" * 60)
        print("涨跌原因分析")
        print("=" * 60)

        pc = reasons_analysis['price_change']
        print(f"\n📊 近期涨跌情况:")
        print(f"  5日涨跌: {pc['5d']}%")
        print(f"  20日涨跌: {pc['20d']}%")
        print(f"  60日涨跌: {pc['60d']}%")
        print(f"  趋势方向: {pc['trend_direction']}")

        if reasons_analysis['technical_factors']:
            print(f"\n📈 技术面因素:")
            for f in reasons_analysis['technical_factors']:
                emoji = "✅" if f['impact'] == 'positive' else "❌" if f['impact'] == 'negative' else "⚡"
                print(f"  {emoji} {f['factor']}: {f['description']}")

        if reasons_analysis['fund_flow_factors']:
            print(f"\n💰 资金流向因素:")
            for f in reasons_analysis['fund_flow_factors']:
                emoji = "✅" if f['impact'] == 'positive' else "❌" if f['impact'] == 'negative' else "⚡"
                print(f"  {emoji} {f['factor']}: {f['description']}")

        if reasons_analysis['sector_factors']:
            print(f"\n🏭 板块因素:")
            for f in reasons_analysis['sector_factors']:
                emoji = "✅" if f['impact'] == 'positive' else "❌" if f['impact'] == 'negative' else "⚡"
                print(f"  {emoji} {f['factor']}: {f['description']}")

        if reasons_analysis.get('market_factors'):
            print(f"\n🌍 市场/宏观因素:")
            for f in reasons_analysis['market_factors']:
                emoji = "✅" if f['impact'] == 'positive' else "❌" if f['impact'] == 'negative' else "⚡"
                print(f"  {emoji} {f['factor']}: {f['description']}")

        print(f"\n📝 综合分析: {reasons_analysis['summary']}")

    # 可持续性分析输出
    if sustainability:
        print("\n" + "=" * 60)
        print("趋势可持续性分析")
        print("=" * 60)

        rating_map = {
            "strong_positive": "⭐⭐⭐⭐⭐ 强可持续",
            "positive": "⭐⭐⭐⭐ 较可持续",
            "neutral": "⭐⭐⭐ 中性",
            "negative": "⭐⭐ 较弱",
            "strong_negative": "⭐ 弱可持续"
        }
        print(f"\n📊 可持续性评分: {sustainability['score']}/100")
        print(f"📈 综合评级: {rating_map.get(sustainability['overall_rating'], sustainability['overall_rating'])}")

        # 短期
        st = sustainability['short_term']
        print(f"\n📅 短期 ({st['duration']}):")
        print(f"  概率: {st['probability']}% - {st['trend']}")
        for f in st['factors']:
            print(f"  • {f}")

        # 中期
        mt = sustainability['medium_term']
        print(f"\n📅 中期 ({mt['duration']}):")
        print(f"  概率: {mt['probability']}% - {mt['trend']}")
        for f in mt['factors']:
            print(f"  • {f}")

        # 长期
        lt = sustainability['long_term']
        print(f"\n📅 长期 ({lt['duration']}):")
        print(f"  概率: {lt['probability']}% - {lt['trend']}")
        for f in lt['factors']:
            print(f"  • {f}")

        print(f"\n⚠️ 风险提示:")
        for risk in sustainability['risks']:
            print(f"  • {risk}")

        print(f"\n💡 综合建议: {sustainability['recommendation']}")

    # 操作策略输出
    if operation_strategy:
        print("\n" + "=" * 60)
        print("操作策略建议")
        print("=" * 60)
        print(f"\n📊 当前评估: {operation_strategy['current_assessment']}")
        print(f"📈 短期策略: {operation_strategy['short_term_strategy']}")
        print(f"📉 中期策略: {operation_strategy['medium_term_strategy']}")

        if operation_strategy['position_suggestions']:
            print(f"\n💼 持仓建议:")
            for s in operation_strategy['position_suggestions']:
                print(f"  • {s}")

    # 新闻与宏观环境分析输出
    if news_analysis:
        print("\n" + "=" * 60)
        print("新闻与宏观环境分析")
        print("=" * 60)

        # 地缘政治影响
        geo = news_analysis.get("geopolitical_impact", {})
        if geo.get("has_conflict") or geo.get("impact_level") != "low":
            print(f"\n🔥 地缘政治影响:")
            print(f"  冲突类型: {geo.get('conflict_type', '无')}")
            print(f"  影响级别: {geo.get('impact_level', 'low')}")
            print(f"  影响描述: {geo.get('impact_description', '')}")
            print(f"  投资建议: {geo.get('recommendation', '')}")

        # 政策影响
        policy = news_analysis.get("policy_impact", {})
        if policy.get("key_policies"):
            print(f"\n📋 政策影响:")
            print(f"  政策情绪: {policy.get('policy_sentiment', 'neutral')}")
            print(f"  影响描述: {policy.get('impact_description', '')}")

        # 公司事件
        events = news_analysis.get("company_events", {})
        if events.get("earnings") or events.get("dividend") or events.get("contracts"):
            print(f"\n📊 公司事件:")
            print(f"  整体情绪: {events.get('sentiment', 'neutral')}")
            print(f"  事件摘要: {events.get('summary', '')}")

        # 非技术因素
        if news_analysis.get("non_technical_factors"):
            print(f"\n📌 非技术因素:")
            for factor in news_analysis["non_technical_factors"][:5]:
                emoji = "✅" if factor["impact"] == "positive" else "❌" if factor["impact"] == "negative" else "⚡"
                print(f"  {emoji} {factor['factor']}: {factor['description'][:60]}...")

        # 战争影响参考
        war = news_analysis.get("war_impact_analysis", {})
        if war:
            print(f"\n⚔️  近期战争/冲突影响参考:")
            print(f"  冲突名称: {war.get('conflict_name', 'N/A')}")
            print(f"  受益板块: {', '.join(war.get('sector_impacts', {}).get('受益板块', [])[:5])}")
            print(f"  避险板块: {', '.join(war.get('sector_impacts', {}).get('避险板块', [])[:5])}")

        # 综合分析摘要
        if news_analysis.get("overall_summary"):
            print(f"\n📝 新闻综合摘要: {news_analysis['overall_summary']}")

if __name__ == "__main__":
    main()
