const PptxGenJS = require('pptxgenjs');

// 创建演示文稿
const pptx = new PptxGenJS();

// 设置演示文稿属性
pptx.author = 'pyquant';
pptx.title = 'A股量化交易系统';
pptx.subject = 'pyquant 项目介绍';
pptx.company = 'Quant System';

// 定义颜色主题
const colors = {
  primary: '1E3A5F',      // 深蓝色
  secondary: '2E86AB',    // 中蓝色
  accent: '4ECDC4',       // 青色
  light: 'F7F7F7',        // 浅灰色
  dark: '2C3E50',         // 深灰色
  white: 'FFFFFF',
  orange: 'E67E22',
  green: '27AE60',
  red: 'E74C3C'
};

// ========== Slide 1: 封面 ==========
let slide = pptx.addSlide();
slide.addShape(pptx.ShapeType.rect, {
  x: 0, y: 0, w: '100%', h: '100%',
  fill: { color: colors.primary }
});

slide.addText('pyquant', {
  x: 0, y: '30%', w: '100%', h: 1,
  fontSize: 72, bold: true, color: colors.white,
  align: 'center', fontFace: 'Microsoft YaHei'
});

slide.addText('A股量化交易系统', {
  x: 0, y: '45%', w: '100%', h: 0.8,
  fontSize: 36, color: colors.accent,
  align: 'center', fontFace: 'Microsoft YaHei'
});

slide.addText('数据采集 · 策略回测 · 信号生成 · 实盘交易', {
  x: 0, y: '55%', w: '100%', h: 0.6,
  fontSize: 20, color: colors.white,
  align: 'center', fontFace: 'Microsoft YaHei'
});

slide.addText('Version 0.1.0', {
  x: 0, y: '85%', w: '100%', h: 0.5,
  fontSize: 16, color: colors.white,
  align: 'center', fontFace: 'Microsoft YaHei'
});

// ========== Slide 2: 项目概述 ==========
slide = pptx.addSlide();
addTitleSlide(slide, '项目概述');

slide.addText([
  { text: 'pyquant', options: { bold: true, color: colors.primary } },
  { text: ' 是一个完整的A股量化交易系统，提供从数据采集到实盘交易的全流程解决方案。' }
], {
  x: 0.5, y: 1.2, w: '90%', h: 0.8,
  fontSize: 18, color: colors.dark, fontFace: 'Microsoft YaHei'
});

const overviewItems = [
  { label: '数据采集', desc: '基于Tushare Pro的A股数据采集' },
  { label: '策略框架', desc: '灵活的策略基类和丰富的技术指标' },
  { label: '回测引擎', desc: '事件驱动回测，支持佣金、滑点模拟' },
  { label: '风控模块', desc: '仓位控制、止损止盈、风险监控' },
  { label: '交易接口', desc: '券商接口抽象，支持实盘对接' }
];

overviewItems.forEach((item, i) => {
  slide.addShape(pptx.ShapeType.rect, {
    x: 0.5, y: 2.0 + i * 0.85, w: 0.3, h: 0.3,
    fill: { color: colors.secondary }
  });
  slide.addText(item.label, {
    x: 1.0, y: 1.95 + i * 0.85, w: 2, h: 0.4,
    fontSize: 16, bold: true, color: colors.primary, fontFace: 'Microsoft YaHei'
  });
  slide.addText(item.desc, {
    x: 3.0, y: 1.95 + i * 0.85, w: 7, h: 0.4,
    fontSize: 14, color: colors.dark, fontFace: 'Microsoft YaHei'
  });
});

// ========== Slide 3: 系统架构 ==========
slide = pptx.addSlide();
addTitleSlide(slide, '系统架构');

const modules = [
  { name: '数据模块\ndata', x: 0.5, y: 1.5, color: colors.secondary },
  { name: '策略模块\nstrategy', x: 3.5, y: 1.5, color: colors.accent },
  { name: '回测模块\nbacktest', x: 6.5, y: 1.5, color: colors.orange },
  { name: '交易模块\ntrade', x: 9.5, y: 1.5, color: colors.green }
];

modules.forEach(mod => {
  slide.addShape(pptx.ShapeType.roundRect, {
    x: mod.x, y: mod.y, w: 2.5, h: 1.2,
    fill: { color: mod.color },
    shadow: { type: 'outer', blur: 3, offset: 2, angle: 45, opacity: 0.3 }
  });
  slide.addText(mod.name, {
    x: mod.x, y: mod.y + 0.3, w: 2.5, h: 0.8,
    fontSize: 14, bold: true, color: colors.white,
    align: 'center', fontFace: 'Microsoft YaHei'
  });
});

// 数据库
slide.addShape(pptx.ShapeType.roundRect, {
  x: 2, y: 3.5, w: 3, h: 0.8,
  fill: { color: colors.dark }
});
slide.addText('PostgreSQL 数据库', {
  x: 2, y: 3.6, w: 3, h: 0.6,
  fontSize: 14, color: colors.white, align: 'center', fontFace: 'Microsoft YaHei'
});

// Tushare
slide.addShape(pptx.ShapeType.roundRect, {
  x: 6, y: 3.5, w: 3, h: 0.8,
  fill: { color: colors.dark }
});
slide.addText('Tushare Pro API', {
  x: 6, y: 3.6, w: 3, h: 0.6,
  fontSize: 14, color: colors.white, align: 'center', fontFace: 'Microsoft YaHei'
});

// 箭头连接
slide.addShape(pptx.ShapeType.line, {
  x: 1.75, y: 2.7, w: 0, h: 0.7,
  line: { color: colors.dark, width: 2, endArrowType: 'triangle' }
});
slide.addShape(pptx.ShapeType.line, {
  x: 7.75, y: 2.7, w: 0, h: 0.7,
  line: { color: colors.dark, width: 2, endArrowType: 'triangle' }
});

// ========== Slide 4: 项目结构 ==========
slide = pptx.addSlide();
addTitleSlide(slide, '项目结构');

const structure = `quant-system/
├── pyquant/                    # Python核心包
│   ├── config.py               # 配置管理
│   ├── data/                   # 数据模块
│   │   ├── database.py         # 数据库操作
│   │   ├── tushare_client.py   # Tushare客户端
│   │   └── updater.py          # 数据更新器
│   ├── strategy/               # 策略模块
│   │   ├── base.py             # 策略基类
│   │   ├── indicators.py       # 技术指标
│   │   └── examples/           # 策略示例
│   ├── backtest/               # 回测模块
│   │   ├── engine.py           # 回测引擎
│   │   ├── portfolio.py        # 组合管理
│   │   └── report.py           # 回测报告
│   └── trade/                  # 交易模块
│       ├── broker.py           # 券商接口
│       └── risk.py             # 风控管理
├── scripts/                    # 脚本
├── config/                     # 配置
└── tests/                      # 测试`;

slide.addText(structure, {
  x: 0.5, y: 1.3, w: '90%', h: 4.5,
  fontSize: 12, color: colors.dark,
  fontFace: 'Consolas',
  valign: 'top'
});

// ========== Slide 5: 数据模块 ==========
slide = pptx.addSlide();
addTitleSlide(slide, '数据模块');

slide.addText('数据库表结构', {
  x: 0.5, y: 1.2, w: '90%', h: 0.5,
  fontSize: 18, bold: true, color: colors.primary, fontFace: 'Microsoft YaHei'
});

const tables = [
  { name: 'stock_basic', desc: '股票基础信息' },
  { name: 'daily_kline', desc: '日K线数据' },
  { name: 'adj_factor', desc: '复权因子' },
  { name: 'trade_calendar', desc: '交易日历' }
];

slide.addTable(
  [['表名', '说明'], ...tables.map(t => [t.name, t.desc])],
  {
    x: 0.5, y: 1.8, w: 5, h: 2,
    fontSize: 14,
    color: colors.dark,
    fontFace: 'Microsoft YaHei',
    border: { color: colors.light, pt: 1 },
    colW: [2.5, 2.5]
  }
);

slide.addText('数据更新命令', {
  x: 6, y: 1.2, w: 4, h: 0.5,
  fontSize: 18, bold: true, color: colors.primary, fontFace: 'Microsoft YaHei'
});

const commands = `# 更新全部数据
python scripts/update_data.py

# 仅更新股票基础信息
python scripts/update_data.py --task basic

# 更新指定股票K线
python scripts/update_data.py \\
  --task kline --code 000001.SZ`;

slide.addText(commands, {
  x: 6, y: 1.8, w: 4, h: 2.5,
  fontSize: 11, color: colors.dark,
  fontFace: 'Consolas',
  fill: { color: colors.light }
});

// ========== Slide 6: 策略框架 ==========
slide = pptx.addSlide();
addTitleSlide(slide, '策略框架');

slide.addText('策略基类 (BaseStrategy)', {
  x: 0.5, y: 1.2, w: '90%', h: 0.5,
  fontSize: 18, bold: true, color: colors.primary, fontFace: 'Microsoft YaHei'
});

slide.addText('所有自定义策略需继承 BaseStrategy 并实现 generate_signals() 方法', {
  x: 0.5, y: 1.7, w: '90%', h: 0.4,
  fontSize: 14, color: colors.dark, fontFace: 'Microsoft YaHei'
});

const code = `from pyquant.strategy.base import BaseStrategy, Signal
from pyquant.strategy.indicators import moving_average

class MyStrategy(BaseStrategy):
    def generate_signals(self, data=None):
        if data is not None:
            self.set_data(data)

        df = self._data.copy()
        df["ma5"] = moving_average(df["close"], 5)
        df["ma20"] = moving_average(df["close"], 20)

        signals = []
        for i in range(1, len(df)):
            # 金叉买入
            if df.iloc[i]["ma5"] > df.iloc[i]["ma20"]:
                signals.append(Signal(
                    ts_code=df.iloc[i]["ts_code"],
                    signal_type=SignalType.BUY,
                    date=df.iloc[i]["trade_date"],
                ))
        return signals`;

slide.addText(code, {
  x: 0.5, y: 2.2, w: '90%', h: 3,
  fontSize: 11, color: colors.dark,
  fontFace: 'Consolas',
  fill: { color: colors.light }
});

// ========== Slide 7: 技术指标 ==========
slide = pptx.addSlide();
addTitleSlide(slide, '技术指标');

const indicators = [
  { name: 'MA', desc: '简单移动平均线', name2: 'RSI', desc2: '相对强弱指标' },
  { name: 'EMA', desc: '指数移动平均线', name2: 'KDJ', desc2: '随机指标' },
  { name: 'MACD', desc: '指数平滑异同移动平均线', name2: 'BOLL', desc2: '布林带' },
  { name: 'ATR', desc: '平均真实波幅', name2: 'OBV', desc2: '能量潮' },
  { name: 'WR', desc: '威廉指标', name2: 'CCI', desc2: '顺势指标' }
];

indicators.forEach((ind, i) => {
  // Left column
  slide.addShape(pptx.ShapeType.roundRect, {
    x: 0.5, y: 1.3 + i * 0.75, w: 1.2, h: 0.5,
    fill: { color: colors.secondary }
  });
  slide.addText(ind.name, {
    x: 0.5, y: 1.35 + i * 0.75, w: 1.2, h: 0.4,
    fontSize: 14, bold: true, color: colors.white,
    align: 'center', fontFace: 'Microsoft YaHei'
  });
  slide.addText(ind.desc, {
    x: 1.8, y: 1.35 + i * 0.75, w: 3.5, h: 0.4,
    fontSize: 13, color: colors.dark, fontFace: 'Microsoft YaHei'
  });

  // Right column
  slide.addShape(pptx.ShapeType.roundRect, {
    x: 6, y: 1.3 + i * 0.75, w: 1.2, h: 0.5,
    fill: { color: colors.accent }
  });
  slide.addText(ind.name2, {
    x: 6, y: 1.35 + i * 0.75, w: 1.2, h: 0.4,
    fontSize: 14, bold: true, color: colors.white,
    align: 'center', fontFace: 'Microsoft YaHei'
  });
  slide.addText(ind.desc2, {
    x: 7.3, y: 1.35 + i * 0.75, w: 3, h: 0.4,
    fontSize: 13, color: colors.dark, fontFace: 'Microsoft YaHei'
  });
});

// ========== Slide 8: 回测引擎 ==========
slide = pptx.addSlide();
addTitleSlide(slide, '回测引擎');

slide.addText('回测配置参数', {
  x: 0.5, y: 1.2, w: 4, h: 0.5,
  fontSize: 16, bold: true, color: colors.primary, fontFace: 'Microsoft YaHei'
});

const configItems = [
  { param: 'initial_cash', value: '1,000,000', desc: '初始资金' },
  { param: 'commission_rate', value: '0.03%', desc: '佣金率' },
  { param: 'stamp_duty_rate', value: '0.1%', desc: '印花税(卖出)' },
  { param: 'slippage_rate', value: '0.1%', desc: '滑点' },
  { param: 'min_commission', value: '5', desc: '最低佣金' },
  { param: 'position_ratio', value: '95%', desc: '仓位比例' }
];

configItems.forEach((item, i) => {
  slide.addText(item.param, {
    x: 0.5, y: 1.7 + i * 0.45, w: 2, h: 0.4,
    fontSize: 12, color: colors.dark, fontFace: 'Consolas'
  });
  slide.addText(item.value, {
    x: 2.5, y: 1.7 + i * 0.45, w: 1.2, h: 0.4,
    fontSize: 12, bold: true, color: colors.secondary, fontFace: 'Microsoft YaHei'
  });
  slide.addText(item.desc, {
    x: 3.8, y: 1.7 + i * 0.45, w: 1.5, h: 0.4,
    fontSize: 12, color: colors.dark, fontFace: 'Microsoft YaHei'
  });
});

slide.addText('回测报告指标', {
  x: 5.5, y: 1.2, w: 4, h: 0.5,
  fontSize: 16, bold: true, color: colors.primary, fontFace: 'Microsoft YaHei'
});

const reportItems = [
  '总收益率 (total_return)',
  '年化收益 (annual_return)',
  '最大回撤 (max_drawdown)',
  '夏普比率 (sharpe_ratio)',
  '胜率 (win_rate)',
  '交易记录 (trades)'
];

reportItems.forEach((item, i) => {
  slide.addShape(pptx.ShapeType.ellipse, {
    x: 5.5, y: 1.85 + i * 0.45, w: 0.15, h: 0.15,
    fill: { color: colors.accent }
  });
  slide.addText(item, {
    x: 5.8, y: 1.75 + i * 0.45, w: 4, h: 0.4,
    fontSize: 12, color: colors.dark, fontFace: 'Microsoft YaHei'
  });
});

// ========== Slide 9: 风控模块 ==========
slide = pptx.addSlide();
addTitleSlide(slide, '风控模块');

const riskItems = [
  { name: '仓位控制', items: ['最大仓位比例: 95%', '单只股票最大仓位: 20%'] },
  { name: '止损止盈', items: ['止损比例: 8%', '止盈比例: 20%'] },
  { name: '交易限制', items: ['每日最大交易次数: 10', '黑名单股票过滤'] },
  { name: '风险监控', items: ['单日最大亏损: 5%', '总最大亏损: 10%'] }
];

riskItems.forEach((group, i) => {
  const x = (i % 2) * 5 + 0.5;
  const y = Math.floor(i / 2) * 2 + 1.3;

  slide.addShape(pptx.ShapeType.roundRect, {
    x: x, y: y, w: 4.5, h: 1.7,
    fill: { color: colors.light },
    line: { color: colors.secondary, width: 1 }
  });

  slide.addText(group.name, {
    x: x + 0.2, y: y + 0.1, w: 4, h: 0.5,
    fontSize: 16, bold: true, color: colors.primary, fontFace: 'Microsoft YaHei'
  });

  group.items.forEach((item, j) => {
    slide.addText('• ' + item, {
      x: x + 0.3, y: y + 0.6 + j * 0.45, w: 4, h: 0.4,
      fontSize: 13, color: colors.dark, fontFace: 'Microsoft YaHei'
    });
  });
});

// ========== Slide 10: 快速开始 ==========
slide = pptx.addSlide();
addTitleSlide(slide, '快速开始');

const steps = [
  { step: '1', title: '安装依赖', cmd: 'pip install -r requirements.txt' },
  { step: '2', title: '配置', cmd: 'cp config/config.example.yaml config/config.yaml' },
  { step: '3', title: '初始化数据库', cmd: 'python scripts/init_db.py' },
  { step: '4', title: '更新数据', cmd: 'python scripts/update_data.py' },
  { step: '5', title: '运行测试', cmd: 'pytest tests/' }
];

steps.forEach((s, i) => {
  slide.addShape(pptx.ShapeType.ellipse, {
    x: 0.5, y: 1.3 + i * 0.9, w: 0.5, h: 0.5,
    fill: { color: colors.secondary }
  });
  slide.addText(s.step, {
    x: 0.5, y: 1.35 + i * 0.9, w: 0.5, h: 0.4,
    fontSize: 18, bold: true, color: colors.white,
    align: 'center', fontFace: 'Microsoft YaHei'
  });
  slide.addText(s.title, {
    x: 1.2, y: 1.35 + i * 0.9, w: 2.5, h: 0.4,
    fontSize: 14, bold: true, color: colors.primary, fontFace: 'Microsoft YaHei'
  });
  slide.addText(s.cmd, {
    x: 3.8, y: 1.35 + i * 0.9, w: 6, h: 0.4,
    fontSize: 12, color: colors.dark, fontFace: 'Consolas'
  });
});

// ========== Slide 11: 技术栈 ==========
slide = pptx.addSlide();
addTitleSlide(slide, '技术栈');

const techStack = [
  { category: '编程语言', items: 'Python 3.9+' },
  { category: '数据处理', items: 'Pandas, NumPy' },
  { category: '数据库', items: 'PostgreSQL 12+' },
  { category: '缓存', items: 'Redis (可选)' },
  { category: '数据源', items: 'Tushare Pro' },
  { category: '后端框架', items: 'FastAPI' },
  { category: '前端框架', items: 'React, TailwindCSS' },
  { category: '可视化', items: 'Lightweight Charts' }
];

techStack.forEach((tech, i) => {
  const x = (i % 2) * 5 + 0.5;
  const y = Math.floor(i / 2) * 1 + 1.3;

  slide.addText(tech.category, {
    x: x, y: y, w: 2, h: 0.4,
    fontSize: 14, color: colors.dark, fontFace: 'Microsoft YaHei'
  });
  slide.addText(tech.items, {
    x: x + 2, y: y, w: 2.5, h: 0.4,
    fontSize: 14, bold: true, color: colors.secondary, fontFace: 'Microsoft YaHei'
  });
});

// ========== Slide 12: 结束页 ==========
slide = pptx.addSlide();
slide.addShape(pptx.ShapeType.rect, {
  x: 0, y: 0, w: '100%', h: '100%',
  fill: { color: colors.primary }
});

slide.addText('谢谢观看', {
  x: 0, y: '35%', w: '100%', h: 1,
  fontSize: 48, bold: true, color: colors.white,
  align: 'center', fontFace: 'Microsoft YaHei'
});

slide.addText('pyquant - A股量化交易系统', {
  x: 0, y: '50%', w: '100%', h: 0.6,
  fontSize: 24, color: colors.accent,
  align: 'center', fontFace: 'Microsoft YaHei'
});

slide.addText('MIT License', {
  x: 0, y: '75%', w: '100%', h: 0.5,
  fontSize: 14, color: colors.white,
  align: 'center', fontFace: 'Microsoft YaHei'
});

// 辅助函数：添加标题
function addTitleSlide(slide, title) {
  slide.addShape(pptx.ShapeType.rect, {
    x: 0, y: 0, w: '100%', h: 0.8,
    fill: { color: colors.primary }
  });
  slide.addText(title, {
    x: 0.5, y: 0.15, w: '90%', h: 0.5,
    fontSize: 24, bold: true, color: colors.white,
    fontFace: 'Microsoft YaHei'
  });
}

// 保存文件
pptx.writeFile({ fileName: 'pyquant-presentation.pptx' })
  .then(fileName => {
    console.log(`PPT created successfully: ${fileName}`);
  })
  .catch(err => {
    console.error('Error creating PPT:', err);
  });