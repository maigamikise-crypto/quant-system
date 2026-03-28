# 股票新闻与宏观环境分析技能文档

## 📋 技能概述

本技能用于分析股票相关的新闻、政策、行业动态、地缘政治等影响因素，作为技术分析的补充，提供更全面的投资决策依据。

## 🎯 核心功能

### 1. 地缘政治影响分析
- 自动识别新闻中的战争、冲突、制裁等敏感词汇
- 分析对不同行业的差异化影响
- 提供投资建议和风险提示

**战争影响分析示例：**
```
⚔️  近期战争/冲突影响参考:
  冲突名称: 中东局势紧张
  受益板块: 石油, 黄金, 军工, 煤炭, 电力
  受损板块: 航空, 航运, 出口, 科技
  避险板块: 医药, 消费, 公用事业
  预计持续: 短期影响（1-3个月）
  投资策略: 增加防御性配置，关注能源替代主题
```

### 2. 政策影响分析
- 监测货币政策（降准、降息、加息）
- 跟踪行业政策变化
- 分析政策对不同板块的影响

**政策分析维度：**
- 货币政策：宽松/紧缩
- 行业政策：支持/监管/收紧
- 财政政策：积极/稳健

### 3. 公司特定事件分析
- 业绩公告（预增、预减、超预期）
- 分红派息
- 重大合同/订单
- 公司新闻舆情

### 4. 非技术因素整合
将新闻、政策、宏观因素整合到个股分析中，作为技术分析的补充：
- 市场因素（地缘政治、战争）
- 板块因素（行业政策）
- 资金流向因素（公司事件）

## 📁 文件结构

```
dividend_stock_analysis.py    # 主分析脚本（已整合新闻分析）
stock_news_analyzer.py        # 新闻分析技能模块
```

## 🚀 使用方法

### 1. 独立使用新闻分析技能

```bash
python3 stock_news_analyzer.py <股票代码> [股票名称]

# 示例
python3 stock_news_analyzer.py 600900 长江电力
python3 stock_news_analyzer.py 000429 粤高速A
```

**输出文件：**
- `600900_news_analysis.json` - 完整分析结果

### 2. 整合到个股完整分析

```bash
python3 dividend_stock_analysis.py <股票代码> [股票名称] [成本价] [持仓比例]

# 示例
python3 dividend_stock_analysis.py 600900 长江电力 29.1 10
```

**分析流程：**
1. 获取个股数据
2. 计算技术指标
3. 技术面分析
4. 资金流向分析
5. 板块对比
6. 技术评分
7. K线形态识别
8. 龙虎榜数据
9. **新闻与宏观环境分析（新增）**
10. 涨跌原因分析（整合技术+非技术因素）
11. 可持续性评估
12. 生成操作策略

## 📊 分析维度详解

### 地缘政治敏感词库

**战争冲突类：**
- 战争、冲突、军事行动、轰炸、导弹、袭击
- 伊朗、以色列、中东、局势紧张
- 地缘政治、武装、交火、空袭、报复

**制裁类：**
- 制裁、封锁、禁运、限制、管制、关税

**能源危机类：**
- 石油危机、能源短缺、停电、限电

**其他风险：**
- 疫情、自然灾害、金融危机

### 行业影响映射

| 行业 | 战争影响 | 能源危机影响 | 避险属性 |
|------|----------|--------------|----------|
| 电力 | 中性偏多 | 利好（替代） | ⭐⭐⭐⭐ |
| 高速公路 | 中性 | 中性 | ⭐⭐⭐ |
| 银行 | 中性偏空 | 中性 | ⭐⭐⭐ |
| 石油 | 利好 | 利好 | ⭐⭐ |
| 新能源 | 利好 | 利好 | ⭐⭐⭐⭐ |
| 半导体 | 利空（制裁） | 中性 | ⭐⭐ |
| 医药 | 中性偏多 | 中性 | ⭐⭐⭐⭐⭐ |
| 煤炭 | 利好 | 利好 | ⭐⭐⭐ |

## 🔧 技能整合说明

### 整合逻辑

1. **非技术因素分类**
   - 战争/冲突 → `market_factors`
   - 行业政策 → `sector_factors`
   - 公司事件 → `fund_flow_factors`

2. **可持续性调整**
   - 地缘政治高风险：评分-15
   - 地缘政治中风险：评分-5
   - 自动添加风险提示

3. **操作策略影响**
   - 高风险环境：建议减仓
   - 中风险环境：建议观望
   - 低风险环境：按技术分析操作

### 代码集成示例

```python
from stock_news_analyzer import analyze_stock_news_environment

# 在涨跌原因分析后加入新闻分析
news_analysis = analyze_stock_news_environment(symbol, stock_name)

# 将非技术因素合并到涨跌原因分析
for factor in news_analysis["non_technical_factors"]:
    if "战争" in factor["factor"] or "冲突" in factor["factor"]:
        reasons_analysis["market_factors"].append(factor)
    elif "政策" in factor["factor"]:
        reasons_analysis["sector_factors"].append(factor)

# 调整可持续性评分
if news_analysis["geopolitical_impact"]["impact_level"] == "high":
    sustainability["score"] -= 15
```

## 📈 输出示例

### JSON输出结构

```json
{
  "stock_code": "600900",
  "stock_name": "长江电力",
  "sector": "电力",
  "geopolitical_impact": {
    "has_conflict": true,
    "conflict_type": "中东局势紧张",
    "impact_level": "medium",
    "impact_description": "当前地缘政治局势存在不确定性",
    "sector_impact": {
      "电力": "中性偏多",
      "描述": "战争可能导致能源价格波动，但电力作为必需品和清洁能源，受影响相对较小"
    },
    "stock_specific_impact": "电力行业防御性强，战争影响有限",
    "recommendation": "当前局势对电力板块有利，可考虑逢低布局"
  },
  "policy_impact": {
    "monetary_policy": "宽松",
    "industry_policy": "支持",
    "policy_sentiment": "positive",
    "impact_description": "近期政策环境对电力板块偏利好"
  },
  "company_events": {
    "earnings": [],
    "dividend": [],
    "sentiment": "neutral",
    "summary": "近期公司运营平稳"
  },
  "war_impact_analysis": {
    "conflict_name": "中东局势紧张",
    "sector_impacts": {
      "受益板块": ["石油", "黄金", "军工", "煤炭", "电力"],
      "受损板块": ["航空", "航运", "出口", "科技"],
      "避险板块": ["医药", "消费", "公用事业"]
    }
  },
  "non_technical_factors": [
    {
      "factor": "地缘政治风险",
      "impact": "neutral",
      "description": "中东局势紧张对电力板块影响有限",
      "strength": "medium"
    }
  ],
  "overall_summary": "近期公司运营平稳，无重大事件"
}
```

## 🛠️ 扩展开发

### 添加新的敏感词

在 `StockNewsAnalyzer.SENSITIVE_KEYWORDS` 中添加：

```python
SENSITIVE_KEYWORDS = {
    "新的风险类别": [
        "关键词1", "关键词2", "关键词3"
    ],
    # ...
}
```

### 添加新的行业映射

在 `StockNewsAnalyzer.SECTOR_MAPPING` 中添加：

```python
SECTOR_MAPPING = {
    "新代码": "行业名称",
    # ...
}
```

### 自定义行业影响分析

在 `_analyze_sector_impact` 方法中添加：

```python
elif sector == "新行业":
    impacts["新行业"] = "影响评级"
    impacts["描述"] = "影响描述"
```

## ⚠️ 注意事项

1. **数据依赖**
   - 依赖akshare的新闻数据接口
   - 部分接口可能不稳定，已添加异常处理

2. **实时性**
   - 新闻数据可能有延迟
   - 建议结合实时新闻源使用

3. **主观性**
   - 战争影响分析基于历史规律
   - 实际影响可能因具体情况而异

4. **适用场景**
   - 适用于中长期投资决策
   - 短期交易仍需关注技术面

## 🔄 更新计划

- [ ] 接入更多新闻数据源（东方财富、同花顺）
- [ ] 添加舆情情绪分析（NLP情感分析）
- [ ] 接入宏观经济数据（GDP、CPI、利率）
- [ ] 添加国际关系数据库（自动识别国家间冲突）
- [ ] 机器学习模型预测新闻影响

## 📞 使用帮助

如有问题或建议，请通过以下方式反馈：
- 查看 `stock_news_analyzer.py` 源码
- 参考 `dividend_stock_analysis_enhancement.md` 技术文档
- 测试脚本：`python3 stock_news_analyzer.py 600900`
