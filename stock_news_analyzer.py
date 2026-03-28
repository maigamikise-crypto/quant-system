#!/usr/bin/env python3
"""
股票新闻与宏观环境分析技能
分析股票相关的新闻、政策、行业动态、地缘政治等影响因素

使用方法:
  from stock_news_analyzer import analyze_stock_news_environment
  result = analyze_stock_news_environment("600900", "长江电力")
"""

import akshare as ak
import pandas as pd
from datetime import datetime, timedelta
import json
import re
from typing import Dict, List, Optional


class StockNewsAnalyzer:
    """股票新闻与宏观环境分析器"""

    # 行业分类映射
    SECTOR_MAPPING = {
        # 电力行业
        "600900": "电力",  # 长江电力
        "600011": "电力",  # 华能国际
        "600027": "电力",  # 华电国际
        "600795": "电力",  # 国电电力
        "601991": "电力",  # 大唐发电
        # 高速公路
        "000429": "高速公路",  # 粤高速A
        "600377": "高速公路",  # 宁沪高速
        "600548": "高速公路",  # 深高速
        "600012": "高速公路",  # 皖通高速
        # 银行
        "600036": "银行",  # 招商银行
        "601398": "银行",  # 工商银行
        "601288": "银行",  # 农业银行
        # 石油
        "601857": "石油",  # 中石油
        "600028": "石油",  # 中石化
        # 煤炭
        "601088": "煤炭",  # 中国神华
        "600188": "煤炭",  # 兖矿能源
        # 新能源
        "300750": "新能源",  # 宁德时代
        "002594": "新能源",  # 比亚迪
        # 半导体
        "688981": "半导体",  # 中芯国际
        "603501": "半导体",  # 韦尔股份
        # 医药
        "600276": "医药",  # 恒瑞医药
        "300760": "医药",  # 迈瑞医疗
    }

    # 敏感关键词库
    SENSITIVE_KEYWORDS = {
        "战争冲突": [
            "战争", "冲突", "军事行动", "轰炸", "导弹", "袭击", "伊朗", "以色列",
            "中东", "局势紧张", "地缘政治", "武装", "交火", "空袭", "报复"
        ],
        "制裁": [
            "制裁", "封锁", "禁运", "限制", "管制", "关税", "贸易壁垒"
        ],
        "能源危机": [
            "石油危机", "能源短缺", "停电", "限电", "能源危机", "油价暴涨"
        ],
        "疫情": [
            "疫情", "病毒", "封控", "隔离", "口罩", "核酸检测"
        ],
        "自然灾害": [
            "地震", "洪水", "台风", "干旱", "灾害", "极端天气"
        ],
        "金融危机": [
            "金融危机", "银行倒闭", "信用危机", "流动性危机", "系统性风险"
        ],
    }

    def __init__(self, symbol: str, stock_name: str = ""):
        self.symbol = symbol
        self.stock_name = stock_name or symbol
        self.sector = self._get_sector()
        self.news_data = []
        self.policy_data = []
        self.macro_data = {}

    def _get_sector(self) -> str:
        """获取股票所属行业"""
        return self.SECTOR_MAPPING.get(self.symbol, "其他")

    def get_company_news(self, days: int = 30) -> List[Dict]:
        """
        获取个股相关新闻
        """
        news_list = []
        try:
            # 获取个股新闻
            df = ak.stock_news_em(symbol=self.symbol)
            if not df.empty:
                for _, row in df.head(20).iterrows():
                    news_list.append({
                        "title": row.get("标题", ""),
                        "content": row.get("内容", "")[:500],  # 截取前500字
                        "date": str(row.get("发布时间", ""))[:10],
                        "source": row.get("来源", ""),
                        "type": "company"
                    })
        except Exception as e:
            print(f"公司新闻获取失败: {e}")

        self.news_data.extend(news_list)
        return news_list

    def get_sector_news(self, days: int = 30) -> List[Dict]:
        """
        获取行业新闻
        """
        news_list = []
        try:
            # 尝试获取行业新闻
            # 通过搜索相关行业关键词
            keywords = [self.sector, self.stock_name[:2]]

            for keyword in keywords:
                try:
                    # 获取相关新闻
                    df = ak.stock_news_em(symbol=self.symbol)
                    if not df.empty:
                        # 筛选包含行业关键词的新闻
                        for _, row in df.head(15).iterrows():
                            title = str(row.get("标题", ""))
                            if keyword in title and not any(n["title"] == title for n in news_list):
                                news_list.append({
                                    "title": title,
                                    "content": str(row.get("内容", ""))[:500],
                                    "date": str(row.get("发布时间", ""))[:10],
                                    "source": row.get("来源", ""),
                                    "type": "sector"
                                })
                except:
                    continue
        except Exception as e:
            print(f"行业新闻获取失败: {e}")

        self.news_data.extend(news_list)
        return news_list

    def get_macro_policy_news(self) -> List[Dict]:
        """
        获取宏观政策新闻
        """
        news_list = []
        try:
            # 获取财经要闻
            df = ak.stock_news_em(symbol="000001")  # 上证指数作为宏观新闻源
            if not df.empty:
                for _, row in df.head(10).iterrows():
                    title = str(row.get("标题", ""))
                    # 筛选政策相关新闻
                    if any(keyword in title for keyword in ["政策", "央行", "降准", "降息", "GDP", "CPI", "通胀"]):
                        news_list.append({
                            "title": title,
                            "content": str(row.get("内容", ""))[:500],
                            "date": str(row.get("发布时间", ""))[:10],
                            "source": row.get("来源", ""),
                            "type": "macro"
                        })
        except Exception as e:
            print(f"宏观新闻获取失败: {e}")

        self.news_data.extend(news_list)
        return news_list

    def analyze_geopolitical_impact(self) -> Dict:
        """
        分析地缘政治影响（战争、制裁等）
        """
        impact = {
            "has_conflict": False,
            "conflict_type": "",
            "impact_level": "low",  # low, medium, high
            "impact_description": "",
            "sector_impact": {},
            "stock_specific_impact": "",
            "recommendation": ""
        }

        # 检查新闻中是否包含战争/冲突相关关键词
        conflict_keywords = self.SENSITIVE_KEYWORDS["战争冲突"]
        sanction_keywords = self.SENSITIVE_KEYWORDS["制裁"]
        energy_keywords = self.SENSITIVE_KEYWORDS["能源危机"]

        conflict_mentions = 0
        sanction_mentions = 0
        energy_mentions = 0

        for news in self.news_data:
            title = news.get("title", "")
            content = news.get("content", "")
            text = title + content

            for keyword in conflict_keywords:
                if keyword in text:
                    conflict_mentions += 1

            for keyword in sanction_keywords:
                if keyword in text:
                    sanction_mentions += 1

            for keyword in energy_keywords:
                if keyword in text:
                    energy_mentions += 1

        # 判断影响程度
        if conflict_mentions > 5 or sanction_mentions > 3:
            impact["has_conflict"] = True
            impact["impact_level"] = "high"
            impact["conflict_type"] = "战争冲突+制裁"
        elif conflict_mentions > 2 or sanction_mentions > 1:
            impact["has_conflict"] = True
            impact["impact_level"] = "medium"
            impact["conflict_type"] = "地缘政治紧张"
        elif energy_mentions > 2:
            impact["impact_level"] = "medium"
            impact["conflict_type"] = "能源危机"

        # 分析对特定行业的影响
        if impact["has_conflict"] or impact["impact_level"] != "low":
            sector_impacts = self._analyze_sector_impact(impact)
            impact["sector_impact"] = sector_impacts
            impact["stock_specific_impact"] = self._analyze_stock_specific_impact(impact)
            impact["impact_description"] = self._generate_impact_description(impact)
            impact["recommendation"] = self._generate_geopolitical_recommendation(impact)

        return impact

    def _analyze_sector_impact(self, impact: Dict) -> Dict[str, str]:
        """
        分析战争/制裁对不同行业的影响
        """
        sector = self.sector
        impacts = {}

        # 电力行业影响
        if sector == "电力":
            impacts["电力"] = "中性偏多"
            impacts["描述"] = "战争可能导致能源价格波动，但电力作为必需品和清洁能源，受影响相对较小。若油价上涨，反而可能提升电力替代价值"

        # 高速公路影响
        elif sector == "高速公路":
            impacts["高速公路"] = "中性"
            impacts["描述"] = "战争对国内交通运输影响有限，主要影响国际油价和物流成本"

        # 银行影响
        elif sector == "银行":
            impacts["银行"] = "中性偏空"
            impacts["描述"] = "战争可能导致坏账风险上升、市场避险情绪升温，对金融板块整体不利"

        # 石油影响
        elif sector == "石油":
            impacts["石油"] = "利好"
            impacts["描述"] = "中东战争通常导致油价上涨，对石油开采企业利好"

        # 新能源影响
        elif sector == "新能源":
            impacts["新能源"] = "利好"
            impacts["描述"] = "能源危机和油价上涨提升新能源替代价值，长期利好"

        # 半导体影响
        elif sector == "半导体":
            impacts["半导体"] = "利空"
            impacts["描述"] = "若涉及对华制裁，可能影响芯片供应链；但整体国产替代逻辑强化"

        # 医药影响
        elif sector == "医药":
            impacts["医药"] = "中性偏多"
            impacts["描述"] = "医药属防御性板块，战争期间通常表现稳健"

        # 煤炭影响
        elif sector == "煤炭":
            impacts["煤炭"] = "利好"
            impacts["描述"] = "能源危机提升传统能源价值，煤炭作为替代能源受益"

        else:
            impacts["其他"] = "待观察"
            impacts["描述"] = "需根据具体行业特征评估"

        return impacts

    def _analyze_stock_specific_impact(self, impact: Dict) -> str:
        """
        分析对个股的具体影响
        """
        sector = self.sector
        conflict_type = impact.get("conflict_type", "")

        if sector == "电力":
            if "伊朗" in conflict_type or "中东" in conflict_type:
                return f"{self.stock_name}作为水电龙头，不受油价直接影响。但若战争升级导致全球经济衰退，可能影响电力需求"
            return "电力行业防御性强，战争影响有限"

        elif sector == "高速公路":
            return "车流量受战争影响小，但经济下行可能抑制运输需求"

        elif sector == "石油":
            return "油价上涨直接利好业绩，但需关注制裁对出口的影响"

        elif sector == "新能源":
            return "能源安全关注度提升，长期利好新能源发展"

        elif sector == "半导体":
            return "供应链风险增加，但国产替代逻辑强化"

        return "需密切关注战争进展对行业的连锁反应"

    def _generate_impact_description(self, impact: Dict) -> str:
        """
        生成影响描述
        """
        level = impact.get("impact_level", "low")
        conflict_type = impact.get("conflict_type", "")

        if level == "high":
            return f"当前{conflict_type}局势紧张，对全球金融市场造成显著冲击，避险情绪升温"
        elif level == "medium":
            return f"{conflict_type}局势存在不确定性，需关注事态发展对市场的潜在影响"
        else:
            return "地缘政治风险可控，对市场影响有限"

    def _generate_geopolitical_recommendation(self, impact: Dict) -> str:
        """
        生成地缘政治投资建议
        """
        level = impact.get("impact_level", "low")
        sector_impact = impact.get("sector_impact", {})

        if level == "high":
            return "建议降低仓位，增加防御性资产配置，规避高风险板块"
        elif level == "medium":
            sector_effect = sector_impact.get(self.sector, "中性")
            if "利好" in sector_effect:
                return f"当前局势对{self.sector}板块有利，可考虑逢低布局"
            elif "利空" in sector_effect:
                return f"当前局势对{self.sector}板块不利，建议减仓观望"
            else:
                return "保持观望，关注局势进展"
        else:
            return "地缘政治风险可控，按正常投资策略操作"

    def analyze_policy_impact(self) -> Dict:
        """
        分析政策影响（行业政策、货币政策、财政政策）
        """
        policy_impact = {
            "monetary_policy": "",  # 货币政策
            "fiscal_policy": "",    # 财政政策
            "industry_policy": "",  # 行业政策
            "policy_sentiment": "neutral",  # positive, neutral, negative
            "key_policies": [],
            "impact_description": ""
        }

        # 分析新闻中的政策关键词
        for news in self.news_data:
            title = news.get("title", "")

            # 货币政策
            if "降准" in title:
                policy_impact["monetary_policy"] = "宽松"
                policy_impact["key_policies"].append({"type": "货币", "event": "降准", "impact": "positive"})
            elif "降息" in title:
                policy_impact["monetary_policy"] = "宽松"
                policy_impact["key_policies"].append({"type": "货币", "event": "降息", "impact": "positive"})
            elif "加息" in title:
                policy_impact["monetary_policy"] = "紧缩"
                policy_impact["key_policies"].append({"type": "货币", "event": "加息", "impact": "negative"})

            # 行业政策
            if self.sector in title:
                if "利好" in title or "支持" in title or "扶持" in title:
                    policy_impact["industry_policy"] = "支持"
                    policy_impact["key_policies"].append({"type": "行业", "event": f"{self.sector}政策支持", "impact": "positive"})
                elif "监管" in title or "限制" in title:
                    policy_impact["industry_policy"] = "收紧"
                    policy_impact["key_policies"].append({"type": "行业", "event": f"{self.sector}监管加强", "impact": "negative"})

        # 生成政策影响描述
        positive_count = sum(1 for p in policy_impact["key_policies"] if p["impact"] == "positive")
        negative_count = sum(1 for p in policy_impact["key_policies"] if p["impact"] == "negative")

        if positive_count > negative_count:
            policy_impact["policy_sentiment"] = "positive"
            policy_impact["impact_description"] = f"近期政策环境对{self.sector}板块偏利好，支持力度加大"
        elif negative_count > positive_count:
            policy_impact["policy_sentiment"] = "negative"
            policy_impact["impact_description"] = f"近期政策环境对{self.sector}板块偏紧，需关注监管风险"
        else:
            policy_impact["policy_sentiment"] = "neutral"
            policy_impact["impact_description"] = "近期政策环境平稳，无重大政策变化"

        return policy_impact

    def analyze_company_specific_events(self) -> Dict:
        """
        分析公司特定事件（业绩、分红、重大合同等）
        """
        events = {
            "earnings": [],
            "dividend": [],
            "contracts": [],
            "other": [],
            "sentiment": "neutral",
            "summary": ""
        }

        for news in self.news_data:
            title = news.get("title", "")
            content = news.get("content", "")
            text = title + content

            # 业绩相关
            if any(kw in text for kw in ["业绩", "净利润", "营收", "增长", "预增", "预减"]):
                if "预增" in text or "增长" in text or "超预期" in text:
                    events["earnings"].append({"event": title, "impact": "positive"})
                elif "预减" in text or "下滑" in text or "亏损" in text:
                    events["earnings"].append({"event": title, "impact": "negative"})

            # 分红相关
            if any(kw in text for kw in ["分红", "派息", "股息", "送转"]):
                if "高分红" in text or "高股息" in text:
                    events["dividend"].append({"event": title, "impact": "positive"})

            # 重大合同
            if any(kw in text for kw in ["合同", "订单", "中标", "签约", "合作"]):
                if "亿元" in text or "重大" in text:
                    events["contracts"].append({"event": title, "impact": "positive"})

        # 计算情绪
        positive_events = len([e for e in events["earnings"] if e["impact"] == "positive"]) + \
                         len([e for e in events["dividend"] if e["impact"] == "positive"]) + \
                         len([e for e in events["contracts"] if e["impact"] == "positive"])
        negative_events = len([e for e in events["earnings"] if e["impact"] == "negative"])

        if positive_events > negative_events + 1:
            events["sentiment"] = "positive"
            events["summary"] = f"近期公司利好事件较多，包括{positive_events}项积极进展"
        elif negative_events > positive_events:
            events["sentiment"] = "negative"
            events["summary"] = f"近期公司面临{negative_events}项不利因素"
        else:
            events["sentiment"] = "neutral"
            events["summary"] = "近期公司运营平稳，无重大事件"

        return events

    def generate_news_summary(self) -> str:
        """
        生成新闻综合分析摘要
        """
        # 获取各类分析结果
        geo_impact = self.analyze_geopolitical_impact()
        policy_impact = self.analyze_policy_impact()
        company_events = self.analyze_company_specific_events()

        summary_parts = []

        # 地缘政治部分
        if geo_impact.get("has_conflict") or geo_impact.get("impact_level") != "low":
            summary_parts.append(geo_impact.get("impact_description", ""))

        # 政策部分
        if policy_impact.get("key_policies"):
            summary_parts.append(policy_impact.get("impact_description", ""))

        # 公司事件部分
        summary_parts.append(company_events.get("summary", ""))

        return "；".join([s for s in summary_parts if s])

    def get_recent_war_impact_analysis(self) -> Dict:
        """
        获取近期战争（美伊/中东）对股市的影响分析
        """
        analysis = {
            "conflict_name": "中东局势紧张",
            "time_period": "2024年至今",
            "market_impact": {
                "a_share": "中东局势紧张导致全球避险情绪升温，A股市场波动加大，石油、黄金等板块受益",
                "us_market": "美股受能源价格影响，通胀预期升温可能推迟降息",
                "commodities": "油价上涨，黄金避险需求增加"
            },
            "sector_impacts": {
                "受益板块": ["石油", "黄金", "军工", "煤炭", "电力"],
                "受损板块": ["航空", "航运", "出口", "科技"],
                "避险板块": ["医药", "消费", "公用事业"]
            },
            "duration_estimate": "短期影响（1-3个月）取决于战争规模，若升级为区域战争，影响可能延长至半年以上",
            "investment_strategy": "增加防御性配置，关注能源替代主题，规避高风险出口企业"
        }

        return analysis


def analyze_stock_news_environment(symbol: str, stock_name: str = "") -> Dict:
    """
    主函数：分析股票的新闻与宏观环境

    Args:
        symbol: 股票代码
        stock_name: 股票名称

    Returns:
        Dict: 包含新闻分析、政策影响、地缘政治影响的综合分析结果
    """
    analyzer = StockNewsAnalyzer(symbol, stock_name)

    # 获取新闻数据
    company_news = analyzer.get_company_news(days=30)
    sector_news = analyzer.get_sector_news(days=30)
    macro_news = analyzer.get_macro_policy_news()

    # 分析各类影响
    geopolitical_impact = analyzer.analyze_geopolitical_impact()
    policy_impact = analyzer.analyze_policy_impact()
    company_events = analyzer.analyze_company_specific_events()

    # 生成综合结果
    result = {
        "stock_code": symbol,
        "stock_name": stock_name or symbol,
        "sector": analyzer.sector,
        "analysis_date": datetime.now().strftime("%Y-%m-%d"),
        "geopolitical_impact": {
            "has_conflict": geopolitical_impact.get("has_conflict", False),
            "conflict_type": geopolitical_impact.get("conflict_type", ""),
            "impact_level": geopolitical_impact.get("impact_level", "low"),
            "impact_description": geopolitical_impact.get("impact_description", ""),
            "sector_impact": geopolitical_impact.get("sector_impact", {}),
            "stock_specific_impact": geopolitical_impact.get("stock_specific_impact", ""),
            "recommendation": geopolitical_impact.get("recommendation", "")
        },
        "policy_impact": {
            "monetary_policy": policy_impact.get("monetary_policy", ""),
            "fiscal_policy": policy_impact.get("fiscal_policy", ""),
            "industry_policy": policy_impact.get("industry_policy", ""),
            "policy_sentiment": policy_impact.get("policy_sentiment", "neutral"),
            "key_policies": policy_impact.get("key_policies", []),
            "impact_description": policy_impact.get("impact_description", "")
        },
        "company_events": {
            "earnings": company_events.get("earnings", []),
            "dividend": company_events.get("dividend", []),
            "contracts": company_events.get("contracts", []),
            "sentiment": company_events.get("sentiment", "neutral"),
            "summary": company_events.get("summary", "")
        },
        "news_data": {
            "company_news_count": len([n for n in analyzer.news_data if n.get("type") == "company"]),
            "sector_news_count": len([n for n in analyzer.news_data if n.get("type") == "sector"]),
            "macro_news_count": len([n for n in analyzer.news_data if n.get("type") == "macro"]),
            "recent_headlines": [n.get("title", "") for n in analyzer.news_data[:5]]
        },
        "war_impact_analysis": analyzer.get_recent_war_impact_analysis(),
        "overall_summary": analyzer.generate_news_summary(),
        "non_technical_factors": []
    }

    # 生成非技术因素列表（用于与技术分析结合）
    non_tech_factors = []

    # 地缘政治因素
    if result["geopolitical_impact"]["has_conflict"]:
        non_tech_factors.append({
            "factor": result["geopolitical_impact"]["conflict_type"],
            "impact": "negative" if result["geopolitical_impact"]["impact_level"] in ["high", "medium"] else "neutral",
            "description": result["geopolitical_impact"]["impact_description"],
            "strength": "high" if result["geopolitical_impact"]["impact_level"] == "high" else "medium"
        })

    # 政策因素
    for policy in result["policy_impact"]["key_policies"]:
        non_tech_factors.append({
            "factor": policy["event"],
            "impact": policy["impact"],
            "description": result["policy_impact"]["impact_description"],
            "strength": "medium"
        })

    # 公司事件因素
    if result["company_events"]["sentiment"] != "neutral":
        for event in result["company_events"]["earnings"] + result["company_events"]["dividend"] + result["company_events"]["contracts"]:
            non_tech_factors.append({
                "factor": "公司事件",
                "impact": event["impact"],
                "description": event["event"][:50] + "..." if len(event["event"]) > 50 else event["event"],
                "strength": "medium"
            })

    result["non_technical_factors"] = non_tech_factors

    return result


def print_news_analysis_report(result: Dict):
    """
    打印新闻分析报告
    """
    print("=" * 70)
    print(f"📰 {result['stock_name']}({result['stock_code']}) 新闻与宏观环境分析报告")
    print("=" * 70)
    print(f"分析时间: {result['analysis_date']}")
    print(f"所属行业: {result['sector']}")
    print()

    # 地缘政治影响
    geo = result["geopolitical_impact"]
    if geo.get("has_conflict") or geo.get("impact_level") != "low":
        print("🔥 地缘政治影响分析")
        print("-" * 70)
        print(f"  冲突类型: {geo.get('conflict_type', '无')}")
        print(f"  影响级别: {geo.get('impact_level', 'low')}")
        print(f"  影响描述: {geo.get('impact_description', '')}")
        print(f"  行业影响: {geo.get('sector_impact', {})}")
        print(f"  个股影响: {geo.get('stock_specific_impact', '')}")
        print(f"  投资建议: {geo.get('recommendation', '')}")
        print()

    # 政策影响
    policy = result["policy_impact"]
    if policy.get("key_policies"):
        print("📋 政策影响分析")
        print("-" * 70)
        print(f"  政策情绪: {policy.get('policy_sentiment', 'neutral')}")
        print(f"  货币政策: {policy.get('monetary_policy', '未提及')}")
        print(f"  行业政策: {policy.get('industry_policy', '未提及')}")
        print(f"  影响描述: {policy.get('impact_description', '')}")
        print("  关键政策:")
        for p in policy.get("key_policies", [])[:3]:
            print(f"    - {p['type']}: {p['event']} ({p['impact']})")
        print()

    # 公司事件
    events = result["company_events"]
    if events.get("earnings") or events.get("dividend") or events.get("contracts"):
        print("📊 公司事件分析")
        print("-" * 70)
        print(f"  整体情绪: {events.get('sentiment', 'neutral')}")
        print(f"  事件摘要: {events.get('summary', '')}")
        if events.get("earnings"):
            print(f"  业绩事件: {len(events['earnings'])}条")
        if events.get("dividend"):
            print(f"  分红事件: {len(events['dividend'])}条")
        if events.get("contracts"):
            print(f"  合同订单: {len(events['contracts'])}条")
        print()

    # 战争影响参考
    war = result.get("war_impact_analysis", {})
    if war:
        print("⚔️  近期战争/冲突影响参考")
        print("-" * 70)
        print(f"  冲突名称: {war.get('conflict_name', 'N/A')}")
        print(f"  受益板块: {', '.join(war.get('sector_impacts', {}).get('受益板块', []))}")
        print(f"  受损板块: {', '.join(war.get('sector_impacts', {}).get('受损板块', []))}")
        print(f"  避险板块: {', '.join(war.get('sector_impacts', {}).get('避险板块', []))}")
        print(f"  预计持续: {war.get('duration_estimate', '')}")
        print(f"  投资策略: {war.get('investment_strategy', '')}")
        print()

    # 非技术因素摘要
    print("📌 非技术因素摘要")
    print("-" * 70)
    if result.get("non_technical_factors"):
        for factor in result["non_technical_factors"][:5]:
            emoji = "✅" if factor["impact"] == "positive" else "❌" if factor["impact"] == "negative" else "⚡"
            print(f"  {emoji} {factor['factor']}: {factor['description']}")
    else:
        print("  近期无重大非技术影响因素")
    print()

    # 综合摘要
    print("📝 综合分析摘要")
    print("-" * 70)
    print(f"  {result.get('overall_summary', '无')}")
    print()

    print("=" * 70)


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        symbol = sys.argv[1]
        stock_name = sys.argv[2] if len(sys.argv) > 2 else ""
    else:
        symbol = "600900"
        stock_name = "长江电力"

    print(f"正在分析 {stock_name}({symbol}) 的新闻与宏观环境...\n")
    result = analyze_stock_news_environment(symbol, stock_name)
    print_news_analysis_report(result)

    # 保存到文件
    output_file = f"{symbol}_news_analysis.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=2, ensure_ascii=False, default=str)
    print(f"\n✅ 分析报告已保存到: {output_file}")
