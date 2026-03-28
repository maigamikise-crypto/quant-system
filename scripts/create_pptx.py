# -*- coding: utf-8 -*-
"""
生成开源量化项目对比分析 PPT
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor as RgbColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE

# 创建演示文稿
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

# 定义颜色
PRIMARY_COLOR = RgbColor(0x2E, 0x86, 0xAB)  # 蓝绿色
SECONDARY_COLOR = RgbColor(0x28, 0x74, 0xA6)  # 深蓝绿
ACCENT_COLOR = RgbColor(0xF39C, 0x12, 0x12)  # 橙色
SUCCESS_COLOR = RgbColor(0x27, 0xAE, 0x60)  # 绿色
WARNING_COLOR = RgbColor(0xE7, 0x4C, 0x3C)  # 红色
LIGHT_GRAY = RgbColor(0xF5, 0xF5, 0xF5)
DARK_GRAY = RgbColor(0x33, 0x33, 0x33)

def add_title_slide(prs, title, subtitle):
    """添加标题页"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # 空白布局

    # 背景渐变
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = RgbColor(0x1A, 0x1A, 0x2E)

    # 标题
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(2.5), Inches(12), Inches(2))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(48)
    p.font.bold = True
    p.font.color.rgb = RgbColor(0xFF, 0xFF, 0xFF)
    p.alignment = PP_ALIGN.CENTER

    # 副标题
    sub_box = slide.shapes.add_textbox(Inches(0.5), Inches(4.2), Inches(12), Inches(1))
    tf = sub_box.text_frame
    p = tf.paragraphs[0]
    p.text = subtitle
    p.font.size = Pt(28)
    p.font.color.rgb = RgbColor(0x2E, 0x86, 0xAB)
    p.alignment = PP_ALIGN.CENTER

    # 日期
    date_box = slide.shapes.add_textbox(Inches(0.5), Inches(6.5), Inches(12), Inches(0.5))
    tf = date_box.text_frame
    p = tf.paragraphs[0]
    p.text = "2026-03-04"
    p.font.size = Pt(16)
    p.font.color.rgb = RgbColor(0x88, 0x88, 0x88)
    p.alignment = PP_ALIGN.CENTER

    return slide

def add_section_slide(prs, title, content_points=None):
    """添加章节页"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # 左侧色块
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, Inches(4), Inches(7.5)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = PRIMARY_COLOR
    shape.line.fill.background()

    # 章节标题
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(3), Inches(3), Inches(1.5))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = RgbColor(0xFF, 0xFF, 0xFF)

    # 内容
    if content_points:
        content_box = slide.shapes.add_textbox(Inches(4.5), Inches(2), Inches(8), Inches(4))
        tf = content_box.text_frame
        for i, point in enumerate(content_points):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = f"• {point}"
            p.font.size = Pt(20)
            p.font.color.rgb = DARK_GRAY
            p.space_after = Pt(12)

    return slide

def add_content_slide(prs, title, content=None):
    """添加内容页"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])

    # 标题栏
    header = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(1)
    )
    header.fill.solid()
    header.fill.fore_color.rgb = PRIMARY_COLOR
    header.line.fill.background()

    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(12), Inches(0.5))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = RgbColor(0xFF, 0xFF, 0xFF)

    return slide

def add_table_slide(prs, title, headers, data, column_widths=None):
    """添加表格页"""
    slide = add_content_slide(prs, title)

    # 创建表格
    rows = len(data) + 1
    cols = len(headers)

    left = Inches(0.3)
    top = Inches(1.3)
    width = Inches(12.7)
    height = Inches(0.6)

    table = slide.shapes.add_table(rows, cols, left, top, width, height).table

    # 设置列宽
    if column_widths:
        for i, w in enumerate(column_widths):
            table.columns[i].width = Inches(w)
    else:
        table.columns[0].width = Inches(2.5)
        for i in range(1, cols):
            table.columns[i].width = Inches((12.7 - 2.5) / (cols - 1))

    # 填充表头
    for i, header in enumerate(headers):
        cell = table.cell(0, i)
        cell.text = header
        cell.fill.solid()
        cell.fill.fore_color.rgb = PRIMARY_COLOR
        tf = cell.text_frame
        tf.paragraphs[0].font.size = Pt(14)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = RgbColor(0xFF, 0xFF, 0xFF)
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER

    # 填充数据
    for row_idx, row_data in enumerate(data, 1):
        for col_idx, cell_data in enumerate(row_data):
            cell = table.cell(row_idx, col_idx)
            cell.text = str(cell_data)
            tf = cell.text_frame
            tf.paragraphs[0].font.size = Pt(11)
            tf.paragraphs[0].font.color.rgb = DARK_GRAY
            tf.paragraphs[0].alignment = PP_ALIGN.CENTER

            # 交替行颜色
            if row_idx % 2 == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RgbColor(0xF8, 0xF9, 0xFA)

    return slide

def add_comparison_slide(prs, title, projects):
    """添加项目对比页"""
    slide = add_content_slide(prs, title)

    # 项目列表
    left = Inches(0.3)
    top = Inches(1.2)
    card_width = Inches(4)
    card_height = Inches(5.5)
    gap = Inches(0.25)

    colors = [
        RgbColor(0x34, 0x98, 0xDB),
        RgbColor(0xE7, 0x4C, 0x3C),
        RgbColor(0x2E, 0xCC, 0x71),
        RgbColor(0x9B, 0x59, 0xB6),
        RgbColor(0xF3, 0x9C, 0x12),
        RgbColor(0x1A, 0xB9, 0x84),
        RgbColor(0xE6, 0x7E, 0x22),
    ]

    for i, proj in enumerate(projects):
        x = left + i * (card_width + gap)

        # 卡片背景
        card = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, x, top, card_width, card_height
        )
        card.fill.solid()
        card.fill.fore_color.rgb = RgbColor(0xF8, 0xF9, 0xFA)
        card.line.color.rgb = colors[i % len(colors)]
        card.line.width = Pt(3)

        # 项目名称
        name_box = slide.shapes.add_textbox(x + Inches(0.2), top + Inches(0.2), card_width - Inches(0.4), Inches(0.6))
        tf = name_box.text_frame
        p = tf.paragraphs[0]
        p.text = proj['name']
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = colors[i % len(colors)]

        # Stars
        stars_box = slide.shapes.add_textbox(x + Inches(0.2), top + Inches(0.7), card_width - Inches(0.4), Inches(0.4))
        tf = stars_box.text_frame
        p = tf.paragraphs[0]
        p.text = f"⭐ {proj.get('stars', '-')}"
        p.font.size = Pt(14)
        p.font.color.rgb = RgbColor(0xF3, 0x9C, 0x12)

        # 语言
        lang_box = slide.shapes.add_textbox(x + Inches(0.2), top + Inches(1.1), card_width - Inches(0.4), Inches(0.4))
        tf = lang_box.text_frame
        p = tf.paragraphs[0]
        p.text = f"语言：{proj.get('language', '-')}"
        p.font.size = Pt(12)
        p.font.color.rgb = DARK_GRAY

        # 定位
        pos_box = slide.shapes.add_textbox(x + Inches(0.2), top + Inches(1.5), card_width - Inches(0.4), Inches(0.8))
        tf = pos_box.text_frame
        p = tf.paragraphs[0]
        p.text = f"定位：{proj.get('positioning', '-')}"
        p.font.size = Pt(12)
        p.font.color.rgb = DARK_GRAY
        p.space_after = Pt(6)

        # 特点
        features_box = slide.shapes.add_textbox(x + Inches(0.2), top + Inches(2.3), card_width - Inches(0.4), Inches(3))
        tf = features_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = "特点:"
        p.font.size = Pt(12)
        p.font.bold = True
        p.font.color.rgb = PRIMARY_COLOR

        for j, feature in enumerate(proj.get('features', [])):
            p = tf.add_paragraph()
            p.text = f"  • {feature}"
            p.font.size = Pt(11)
            p.font.color.rgb = DARK_GRAY

    return slide

def add_matrix_slide(prs, title, headers, rows, data):
    """添加功能矩阵页"""
    slide = add_content_slide(prs, title)

    # 创建表格
    table_rows = len(rows) + 1
    table_cols = len(headers) + 1

    left = Inches(0.3)
    top = Inches(1.2)
    width = Inches(12.7)
    height = Inches(5.8)

    table = slide.shapes.add_table(table_rows, table_cols, left, top, width, height).table

    # 列宽
    table.columns[0].width = Inches(2)
    for i in range(1, table_cols):
        table.columns[i].width = Inches(1.5)

    # 表头
    headers_full = ['功能模块'] + headers
    for i, header in enumerate(headers_full):
        cell = table.cell(0, i)
        cell.text = header
        cell.fill.solid()
        cell.fill.fore_color.rgb = PRIMARY_COLOR
        tf = cell.text_frame
        tf.paragraphs[0].font.size = Pt(12)
        tf.paragraphs[0].font.bold = True
        tf.paragraphs[0].font.color.rgb = RgbColor(0xFF, 0xFF, 0xFF)
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER

    # 数据
    for row_idx, (row_name, row_data) in enumerate(zip(rows, data), 1):
        cell = table.cell(row_idx, 0)
        cell.text = row_name
        cell.fill.solid()
        cell.fill.fore_color.rgb = RgbColor(0xE8, 0xF4, 0xF8)
        tf = cell.text_frame
        tf.paragraphs[0].font.size = Pt(11)
        tf.paragraphs[0].font.bold = True

        for col_idx, value in enumerate(row_data, 1):
            cell = table.cell(row_idx, col_idx)
            cell.text = value
            tf = cell.text_frame
            tf.paragraphs[0].font.size = Pt(14)
            tf.paragraphs[0].alignment = PP_ALIGN.CENTER

            # 根据值设置颜色
            if value == '✅':
                tf.paragraphs[0].font.color.rgb = SUCCESS_COLOR
            elif value == '❌':
                tf.paragraphs[0].font.color.rgb = WARNING_COLOR
            elif value == '⚠️':
                tf.paragraphs[0].font.color.rgb = ACCENT_COLOR
            elif value == '⏳':
                tf.paragraphs[0].font.color.rgb = RgbColor(0x95, 0xA5, 0xA6)

    return slide

def add_swot_slide(prs, title, swot_data):
    """添加 SWOT 分析页"""
    slide = add_content_slide(prs, title)

    quadrants = [
        ('S - 优势', swot_data['strengths'], SUCCESS_COLOR),
        ('W - 劣势', swot_data['weaknesses'], WARNING_COLOR),
        ('O - 机会', swot_data['opportunities'], RgbColor(0x34, 0x98, 0xDB)),
        ('T - 威胁', swot_data['threats'], RgbColor(0x95, 0xA5, 0xA6)),
    ]

    # 2x2 网格
    positions = [
        (Inches(0.3), Inches(1.3), Inches(6.2), Inches(2.8)),  # 左上
        (Inches(6.7), Inches(1.3), Inches(6.3), Inches(2.8)),  # 右上
        (Inches(0.3), Inches(4.2), Inches(6.2), Inches(2.8)),  # 左下
        (Inches(6.7), Inches(4.2), Inches(6.3), Inches(2.8)),  # 右下
    ]

    for i, (quad_title, items, color) in enumerate(quadrants):
        x, y, w, h = positions[i]

        # 背景框
        box = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, x, y, w, h
        )
        box.fill.solid()
        box.fill.fore_color.rgb = RgbColor(0xF8, 0xF9, 0xFA)
        box.line.color.rgb = color
        box.line.width = Pt(2)

        # 标题
        title_box = slide.shapes.add_textbox(x + Inches(0.2), y + Inches(0.2), w - Inches(0.4), Inches(0.5))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = quad_title
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = color

        # 内容
        content_box = slide.shapes.add_textbox(x + Inches(0.3), y + Inches(0.7), w - Inches(0.6), h - Inches(0.8))
        tf = content_box.text_frame
        tf.word_wrap = True

        for j, item in enumerate(items):
            p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
            p.text = f"• {item}"
            p.font.size = Pt(12)
            p.font.color.rgb = DARK_GRAY
            p.space_after = Pt(6)

    return slide

def add_recommendations_slide(prs, title, recommendations):
    """添加建议页"""
    slide = add_content_slide(prs, title)

    colors = {
        'short': RgbColor(0x27, 0xAE, 0x60),
        'medium': RgbColor(0x34, 0x98, 0xDB),
        'long': RgbColor(0x9B, 0x59, 0xB6),
    }

    positions = [
        (Inches(0.3), Inches(1.3), Inches(4), Inches(5.5)),
        (Inches(4.65), Inches(1.3), Inches(4), Inches(5.5)),
        (Inches(9), Inches(1.3), Inches(4), Inches(5.5)),
    ]

    labels = ['短期 (1-3 月)', '中期 (3-6 月)', '长期 (6-12 月)']
    keys = ['short', 'medium', 'long']

    for i, (label, key) in enumerate(zip(labels, keys)):
        x, y, w, h = positions[i]

        # 背景框
        box = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h
        )
        box.fill.solid()
        box.fill.fore_color.rgb = RgbColor(0xF8, 0xF9, 0xFA)
        box.line.color.rgb = colors[key]
        box.line.width = Pt(3)

        # 标题
        title_box = slide.shapes.add_textbox(x + Inches(0.2), y + Inches(0.2), w - Inches(0.4), Inches(0.5))
        tf = title_box.text_frame
        p = tf.paragraphs[0]
        p.text = label
        p.font.size = Pt(16)
        p.font.bold = True
        p.font.color.rgb = colors[key]
        p.alignment = PP_ALIGN.CENTER

        # 内容
        content_box = slide.shapes.add_textbox(x + Inches(0.3), y + Inches(0.8), w - Inches(0.6), h - Inches(0.9))
        tf = content_box.text_frame
        tf.word_wrap = True

        for j, item in enumerate(recommendations[key]):
            p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
            p.text = f"• {item}"
            p.font.size = Pt(12)
            p.font.color.rgb = DARK_GRAY
            p.space_after = Pt(8)

    return slide

def add_conclusion_slide(prs, title, content):
    """添加总结页"""
    slide = add_content_slide(prs, title)

    # 内容框
    content_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(12), Inches(5))
    tf = content_box.text_frame
    tf.word_wrap = True

    for i, line in enumerate(content):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.font.size = Pt(18)
        p.font.color.rgb = DARK_GRAY
        p.space_after = Pt(12)

    return slide

# ============ 开始创建幻灯片 ============

# 1. 标题页
add_title_slide(prs, "开源量化项目技术框架对比分析", "pyquant 项目竞品分析报告")

# 2. 目录
slide = add_section_slide(prs, "目录", [
    "竞品项目概览",
    "技术架构对比",
    "功能特性分析",
    "重点项目详解",
    "本项目定位与 SWOT 分析",
    "发展建议"
])

# 3. 竞品概览
projects_overview = [
    {'name': 'vnpy', 'stars': '20k+', 'language': 'Python', 'positioning': '全功能交易平台',
     'features': ['事件驱动架构', '全市场覆盖', '丰富交易接口', '完整生态']},
    {'name': 'QuantConnect Lean', 'stars': '10k+', 'language': 'C# + Python', 'positioning': '云端量化平台',
     'features': ['云端优先', '多语言支持', '机构级数据', '券商直连']},
    {'name': 'backtrader', 'stars': '10k+', 'language': 'Python', 'positioning': '回测框架',
     'features': ['纯 Python', '高度可定制', '100+ 指标', '可视化支持']},
    {'name': 'freqtrade', 'stars': '25k+', 'language': 'Python', 'positioning': '加密货币交易机器人',
     'features': ['加密货币专用', '50+ 交易所', 'Telegram 集成', 'freqAI 模块']},
    {'name': 'zipline', 'stars': '5k+', 'language': 'Python', 'positioning': '美股回测引擎',
     'features': ['事件驱动', '因子研究', '组合优化', 'pandas 集成']},
    {'name': 'Hikyuu', 'stars': '3k+', 'language': 'C++ + Python', 'positioning': '高性能量化框架',
     'features': ['C++ 核心', '极高性能', 'Python 绑定', '多市场支持']},
]

slide = add_content_slide(prs, "竞品项目概览")

# 创建项目卡片
left = Inches(0.3)
top = Inches(1.3)
card_width = Inches(6)
card_height = Inches(2.3)
gap = Inches(0.2)

colors = [RgbColor(0x34, 0x98, 0xDB), RgbColor(0xE7, 0x4C, 0x3C), RgbColor(0x2E, 0xCC, 0x71),
          RgbColor(0x9B, 0x59, 0xB6), RgbColor(0xF3, 0x9C, 0x12), RgbColor(0x1A, 0xB9, 0x84)]

for i, proj in enumerate(projects_overview):
    row = i // 3
    col = i % 3
    x = left + col * (card_width + gap)
    y = top + row * (card_height + gap)

    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, x, y, card_width, card_height
    )
    card.fill.solid()
    card.fill.fore_color.rgb = RgbColor(0xF8, 0xF9, 0xFA)
    card.line.color.rgb = colors[i]
    card.line.width = Pt(3)

    # 名称
    name_box = slide.shapes.add_textbox(x + Inches(0.2), y + Inches(0.15), card_width - Inches(0.4), Inches(0.4))
    tf = name_box.text_frame
    p = tf.paragraphs[0]
    p.text = proj['name']
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = colors[i]

    # Stars
    stars_box = slide.shapes.add_textbox(x + Inches(0.2), y + Inches(0.5), card_width - Inches(0.4), Inches(0.3))
    tf = stars_box.text_frame
    p = tf.paragraphs[0]
    p.text = f"⭐ GitHub Stars: {proj['stars']}"
    p.font.size = Pt(12)
    p.font.color.rgb = RgbColor(0xF3, 0x9C, 0x12)

    # 语言和定位
    info_box = slide.shapes.add_textbox(x + Inches(0.2), y + Inches(0.8), card_width - Inches(0.4), Inches(1.4))
    tf = info_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = f"语言：{proj['language']}\n定位：{proj['positioning']}\n特点：{', '.join(proj['features'][:2])}"
    p.font.size = Pt(11)
    p.font.color.rgb = DARK_GRAY
    p.space_after = Pt(4)

# 4. 技术栈对比表
headers = ['项目', '核心语言', 'Web 框架', '前端', '数据存储', '数据源']
tech_data = [
    ['vnpy', 'Python', '-', 'Vue', 'SQLite/MySQL', 'Tushare/RQData/IB'],
    ['Lean', 'C# + Python', 'ASP.NET Core', 'React', 'PostgreSQL', 'QuantConnect'],
    ['backtrader', 'Python', '-', '-', 'CSV/内存', '本地文件'],
    ['freqtrade', 'Python', 'FastAPI', 'React', 'SQLite/PostgreSQL', 'CCXT'],
    ['zipline', 'Python', '-', '-', 'HDF5/SQLite', 'Quandl'],
    ['Hikyuu', 'C++ + Python', '-', '-', '二进制文件', '本地文件'],
    ['pyquant', 'Python', 'FastAPI', 'React+TS', 'PostgreSQL', 'Tushare'],
]

add_table_slide(prs, "技术栈对比", headers, tech_data)

# 5. 功能矩阵
matrix_headers = ['vnpy', 'Lean', 'backtrader', 'freqtrade', 'zipline', 'Hikyuu', 'pyquant']
matrix_rows = ['策略回测', '实盘交易', '多市场支持', '风险控制', 'Web UI', 'REST API', '数据管理']
matrix_data = [
    ['✅', '✅', '✅', '✅', '✅', '✅', '✅'],
    ['✅', '✅', '❌', '✅', '❌', '✅', '⏳'],
    ['✅', '✅', '⚠️', '✅', '⚠️', '✅', '❌'],
    ['✅', '✅', '❌', '✅', '❌', '✅', '✅'],
    ['✅', '✅', '⚠️', '✅', '❌', '❌', '✅'],
    ['✅', '✅', '❌', '✅', '❌', '❌', '✅'],
    ['✅', '✅', '❌', '⚠️', '❌', '⚠️', '✅'],
]

add_matrix_slide(prs, "功能特性矩阵", matrix_headers, matrix_rows, matrix_data)

# 6. 资产类别支持
asset_headers = ['vnpy', 'Lean', 'backtrader', 'freqtrade', 'zipline', 'Hikyuu', 'pyquant']
asset_rows = ['A 股', '美股', '期货', '加密货币', '外汇', '期权']
asset_data = [
    ['✅', '✅', '⚠️', '❌', '⚠️', '✅', '✅'],
    ['✅', '✅', '⚠️', '❌', '✅', '✅', '❌'],
    ['✅', '✅', '⚠️', '❌', '❌', '✅', '❌'],
    ['⚠️', '✅', '⚠️', '✅', '❌', '❌', '❌'],
    ['⚠️', '✅', '⚠️', '⚠️', '❌', '❌', '❌'],
    ['✅', '✅', '⚠️', '❌', '⚠️', '✅', '❌'],
]

add_matrix_slide(prs, "支持的资产类别", asset_headers, asset_rows, asset_data)

# 7. vnpy 详解
slide = add_content_slide(prs, "vnpy - 中国最流行的开源量化交易平台")

# 左侧
left_box = slide.shapes.add_shape(
    MSO_SHAPE.RECTANGLE, Inches(0.3), Inches(1.3), Inches(6), Inches(5.5)
)
left_box.fill.solid()
left_box.fill.fore_color.rgb = RgbColor(0xF8, 0xF9, 0xFA)
left_box.line.color.rgb = PRIMARY_COLOR

tf = left_box.text_frame
tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "核心特点:\n\n"
p.font.size = Pt(16)
p.font.bold = True
p.font.color.rgb = PRIMARY_COLOR

features = [
    "事件驱动架构 - 基于事件引擎的高性能交易框架",
    "全市场覆盖 - 股票、期货、期权、基金、外汇",
    "交易接口丰富 - 支持国内几乎所有券商和期货公司",
    "完整生态 - 从数据、回测、实盘到风控的完整方案",
]

for feature in features:
    p = tf.add_paragraph()
    p.text = f"• {feature}"
    p.font.size = Pt(14)
    p.font.color.rgb = DARK_GRAY
    p.space_after = Pt(8)

# 右侧
right_box = slide.shapes.add_shape(
    MSO_SHAPE.RECTANGLE, Inches(6.6), Inches(1.3), Inches(6.4), Inches(2.5)
)
right_box.fill.solid()
right_box.fill.fore_color.rgb = RgbColor(0xE8, 0xF4, 0xF8)
right_box.line.fill.background()

tf = right_box.text_frame
p = tf.paragraphs[0]
p.text = "技术栈:\n"
p.font.size = Pt(14)
p.font.bold = True
p.font.color.rgb = PRIMARY_COLOR

techs = ["Python 3.7+", "PyQtGraph (桌面 UI)", "SQLAlchemy (ORM)", "MongoDB/InfluxDB"]
for tech in techs:
    p = tf.add_paragraph()
    p.text = f"  → {tech}"
    p.font.size = Pt(13)
    p.font.color.rgb = DARK_GRAY
    p.space_after = Pt(4)

# 对比
compare_box = slide.shapes.add_shape(
    MSO_SHAPE.RECTANGLE, Inches(6.6), Inches(4.1), Inches(6.4), Inches(2.7)
)
compare_box.fill.solid()
compare_box.fill.fore_color.rgb = RgbColor(0xFFFF, 0xE8, 0xD0)
compare_box.line.fill.background()

tf = compare_box.text_frame
p = tf.paragraphs[0]
p.text = "与 pyquant 差异:\n"
p.font.size = Pt(14)
p.font.bold = True
p.font.color.rgb = ACCENT_COLOR

diffs = [
    "vnpy 侧重实盘交易对接",
    "pyquant 侧重 A 股数据 + 回测",
    "vnpy 架构更复杂，学习曲线陡峭",
    "pyquant Web 化更好，部署更轻量",
]
for diff in diffs:
    p = tf.add_paragraph()
    p.text = f"  → {diff}"
    p.font.size = Pt(12)
    p.font.color.rgb = DARK_GRAY
    p.space_after = Pt(4)

# 8. QuantConnect Lean 详解
slide = add_content_slide(prs, "QuantConnect Lean - 云端量化研究平台")

left_box = slide.shapes.add_shape(
    MSO_SHAPE.RECTANGLE, Inches(0.3), Inches(1.3), Inches(6), Inches(5.5)
)
left_box.fill.solid()
left_box.fill.fore_color.rgb = RgbColor(0xF8, 0xF9, 0xFA)
left_box.line.color.rgb = PRIMARY_COLOR

tf = left_box.text_frame
tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "核心特点:\n\n"
p.font.size = Pt(16)
p.font.bold = True
p.font.color.rgb = PRIMARY_COLOR

features = [
    "云端优先 - 基于云的研究和回测平台",
    "多语言支持 - C#、Python、F#、VB",
    "机构级数据 - 提供清洗过的高质量历史数据",
    "Brokerage 集成 - 直接对接多家券商进行实盘交易",
]

for feature in features:
    p = tf.add_paragraph()
    p.text = f"• {feature}"
    p.font.size = Pt(14)
    p.font.color.rgb = DARK_GRAY
    p.space_after = Pt(8)

right_box = slide.shapes.add_shape(
    MSO_SHAPE.RECTANGLE, Inches(6.6), Inches(1.3), Inches(6.4), Inches(2.5)
)
right_box.fill.solid()
right_box.fill.fore_color.rgb = RgbColor(0xE8, 0xF4, 0xF8)
right_box.line.fill.background()

tf = right_box.text_frame
p = tf.paragraphs[0]
p.text = "技术栈:\n"
p.font.size = Pt(14)
p.font.bold = True
p.font.color.rgb = PRIMARY_COLOR

techs = ["C# (.NET Core)", "Python.NET", "PostgreSQL", "Redis"]
for tech in techs:
    p = tf.add_paragraph()
    p.text = f"  → {tech}"
    p.font.size = Pt(13)
    p.font.color.rgb = DARK_GRAY
    p.space_after = Pt(4)

compare_box = slide.shapes.add_shape(
    MSO_SHAPE.RECTANGLE, Inches(6.6), Inches(4.1), Inches(6.4), Inches(2.7)
)
compare_box.fill.solid()
compare_box.fill.fore_color.rgb = RgbColor(0xFFFF, 0xE8, 0xD0)
compare_box.line.fill.background()

tf = compare_box.text_frame
p = tf.paragraphs[0]
p.text = "与 pyquant 差异:\n"
p.font.size = Pt(14)
p.font.bold = True
p.font.color.rgb = ACCENT_COLOR

diffs = [
    "Lean 是商业平台的开源引擎",
    "依赖 QuantConnect 数据服务",
    "Lean 更重量级，适合机构",
    "pyquant 完全开源，可自建数据源",
]
for diff in diffs:
    p = tf.add_paragraph()
    p.text = f"  → {diff}"
    p.font.size = Pt(12)
    p.font.color.rgb = DARK_GRAY
    p.space_after = Pt(4)

# 9. backtrader 详解
slide = add_content_slide(prs, "backtrader - 最流行的 Python 回测框架")

left_box = slide.shapes.add_shape(
    MSO_SHAPE.RECTANGLE, Inches(0.3), Inches(1.3), Inches(6), Inches(5.5)
)
left_box.fill.solid()
left_box.fill.fore_color.rgb = RgbColor(0xF8, 0xF9, 0xFA)
left_box.line.color.rgb = PRIMARY_COLOR

tf = left_box.text_frame
tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "核心特点:\n\n"
p.font.size = Pt(16)
p.font.bold = True
p.font.color.rgb = PRIMARY_COLOR

features = [
    "纯 Python - 易于理解和使用",
    "高度可定制 - 灵活的策略编写方式",
    "丰富的指标 - 内置 100+ 技术指标",
    "可视化 - 支持 matplotlib 绘图",
]

for feature in features:
    p = tf.add_paragraph()
    p.text = f"• {feature}"
    p.font.size = Pt(14)
    p.font.color.rgb = DARK_GRAY
    p.space_after = Pt(8)

right_box = slide.shapes.add_shape(
    MSO_SHAPE.RECTANGLE, Inches(6.6), Inches(1.3), Inches(6.4), Inches(2.5)
)
right_box.fill.solid()
right_box.fill.fore_color.rgb = RgbColor(0xE8, 0xF4, 0xF8)
right_box.line.fill.background()

tf = right_box.text_frame
p = tf.paragraphs[0]
p.text = "技术栈:\n"
p.font.size = Pt(14)
p.font.bold = True
p.font.color.rgb = PRIMARY_COLOR

techs = ["Python", "Matplotlib", "NumPy/Pandas"]
for tech in techs:
    p = tf.add_paragraph()
    p.text = f"  → {tech}"
    p.font.size = Pt(13)
    p.font.color.rgb = DARK_GRAY
    p.space_after = Pt(4)

compare_box = slide.shapes.add_shape(
    MSO_SHAPE.RECTANGLE, Inches(6.6), Inches(4.1), Inches(6.4), Inches(2.7)
)
compare_box.fill.solid()
compare_box.fill.fore_color.rgb = RgbColor(0xFFFF, 0xE8, 0xD0)
compare_box.line.fill.background()

tf = compare_box.text_frame
p = tf.paragraphs[0]
p.text = "与 pyquant 差异:\n"
p.font.size = Pt(14)
p.font.bold = True
p.font.color.rgb = ACCENT_COLOR

diffs = [
    "backtrader 只关注回测",
    "无数据采集和交易模块",
    "pyquant 提供完整流程",
    "pyquant 有完整 Web 界面",
]
for diff in diffs:
    p = tf.add_paragraph()
    p.text = f"  → {diff}"
    p.font.size = Pt(12)
    p.font.color.rgb = DARK_GRAY
    p.space_after = Pt(4)

# 10. freqtrade 详解
slide = add_content_slide(prs, "freqtrade - 加密货币交易机器人")

left_box = slide.shapes.add_shape(
    MSO_SHAPE.RECTANGLE, Inches(0.3), Inches(1.3), Inches(6), Inches(5.5)
)
left_box.fill.solid()
left_box.fill.fore_color.rgb = RgbColor(0xF8, 0xF9, 0xFA)
left_box.line.color.rgb = PRIMARY_COLOR

tf = left_box.text_frame
tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "核心特点:\n\n"
p.font.size = Pt(16)
p.font.bold = True
p.font.color.rgb = PRIMARY_COLOR

features = [
    "加密货币专用 - 专注于数字货币交易",
    "交易所集成 - 支持 Binance、Coinbase 等 50+ 交易所",
    "Telegram 集成 - 手机控制交易机器人",
    "机器学习 - 支持 freqAI 模块进行 ML 预测",
]

for feature in features:
    p = tf.add_paragraph()
    p.text = f"• {feature}"
    p.font.size = Pt(14)
    p.font.color.rgb = DARK_GRAY
    p.space_after = Pt(8)

right_box = slide.shapes.add_shape(
    MSO_SHAPE.RECTANGLE, Inches(6.6), Inches(1.3), Inches(6.4), Inches(2.5)
)
right_box.fill.solid()
right_box.fill.fore_color.rgb = RgbColor(0xE8, 0xF4, 0xF8)
right_box.line.fill.background()

tf = right_box.text_frame
p = tf.paragraphs[0]
p.text = "技术栈:\n"
p.font.size = Pt(14)
p.font.bold = True
p.font.color.rgb = PRIMARY_COLOR

techs = ["Python", "ccxt (交易所接口)", "SQLAlchemy", "Telegram Bot API", "Docker"]
for tech in techs:
    p = tf.add_paragraph()
    p.text = f"  → {tech}"
    p.font.size = Pt(12)
    p.font.color.rgb = DARK_GRAY
    p.space_after = Pt(3)

compare_box = slide.shapes.add_shape(
    MSO_SHAPE.RECTANGLE, Inches(6.6), Inches(4.1), Inches(6.4), Inches(2.7)
)
compare_box.fill.solid()
compare_box.fill.fore_color.rgb = RgbColor(0xFFFF, 0xE8, 0xD0)
compare_box.line.fill.background()

tf = compare_box.text_frame
p = tf.paragraphs[0]
p.text = "与 pyquant 差异:\n"
p.font.size = Pt(14)
p.font.bold = True
p.font.color.rgb = ACCENT_COLOR

diffs = [
    "freqtrade 专注加密货币 7x24 交易",
    "pyquant 专注 A 股 T+1 交易规则",
    "交易逻辑和风控完全不同",
    "加密货币市场无涨跌停限制",
]
for diff in diffs:
    p = tf.add_paragraph()
    p.text = f"  → {diff}"
    p.font.size = Pt(12)
    p.font.color.rgb = DARK_GRAY
    p.space_after = Pt(4)

# 11. pyquant 当前状态
slide = add_content_slide(prs, "pyquant 当前功能状态")

# 状态表格
status_data = [
    ('数据采集', '✅ 完成', 'Tushare Pro 接口，支持日 K 线、基础信息'),
    ('数据存储', '✅ 完成', 'PostgreSQL 持久化'),
    ('技术指标', '✅ 完成', 'MA/EMA/MACD/RSI/KDJ/BOLL/ATR/OBV/CCI/WR'),
    ('策略框架', '✅ 完成', '抽象基类 + 示例策略'),
    ('回测引擎', '✅ 完成', '事件驱动，支持佣金/滑点/印花税'),
    ('风控模块', '✅ 完成', '仓位控制、止损止盈'),
    ('Web API', '✅ 完成', 'FastAPI 后端'),
    ('前端 UI', '✅ 完成', 'React + TypeScript'),
    ('实盘交易', '⏳ 待开发', 'Broker 抽象层已定义'),
    ('多策略组合', '❌ 待开发', '-'),
]

table = slide.shapes.add_table(11, 4, Inches(0.3), Inches(1.3), Inches(12.7), Inches(5.5)).table

# 列宽
table.columns[0].width = Inches(2)
table.columns[1].width = Inches(2.5)
table.columns[2].width = Inches(8.2)

headers = ['模块', '状态', '说明']
for i, header in enumerate(headers):
    cell = table.cell(0, i)
    cell.text = header
    cell.fill.solid()
    cell.fill.fore_color.rgb = PRIMARY_COLOR
    tf = cell.text_frame
    tf.paragraphs[0].font.size = Pt(14)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = RgbColor(0xFF, 0xFF, 0xFF)
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER

for row_idx, (module, status, desc) in enumerate(status_data, 1):
    cell = table.cell(row_idx, 0)
    cell.text = module
    cell.fill.solid()
    cell.fill.fore_color.rgb = RgbColor(0xE8, 0xF4, 0xF8)
    tf = cell.text_frame
    tf.paragraphs[0].font.size = Pt(13)
    tf.paragraphs[0].font.bold = True

    cell = table.cell(row_idx, 1)
    cell.text = status
    tf = cell.text_frame
    tf.paragraphs[0].font.size = Pt(13)
    if '✅' in status:
        tf.paragraphs[0].font.color.rgb = SUCCESS_COLOR
    elif '⏳' in status:
        tf.paragraphs[0].font.color.rgb = ACCENT_COLOR
    else:
        tf.paragraphs[0].font.color.rgb = WARNING_COLOR
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER

    cell = table.cell(row_idx, 2)
    cell.text = desc
    tf = cell.text_frame
    tf.paragraphs[0].font.size = Pt(12)
    tf.paragraphs[0].font.color.rgb = DARK_GRAY

# 12. SWOT 分析
swot_data = {
    'strengths': [
        '完整的 Web 应用架构，用户体验好',
        '专注 A 股市场，规则贴合实际',
        '代码结构清晰，易于扩展',
        '轻量级部署，Docker 一键启动',
    ],
    'weaknesses': [
        '仅支持 A 股市场',
        '实盘交易功能未完成',
        '社区生态较小',
        '缺少高级功能（多因子、组合优化）',
    ],
    'opportunities': [
        'A 股量化需求增长',
        '个人投资者对专业工具需求',
        '可扩展到基金、可转债等品种',
    ],
    'threats': [
        'vnpy 等成熟竞品竞争',
        '商业平台的免费策略',
        '监管政策变化',
    ],
}

add_swot_slide(prs, "pyquant SWOT 分析", swot_data)

# 13. 功能对比总结
slide = add_content_slide(prs, "功能对比总结")

summary_data = [
    ('数据接入', '多源', '云端', 'CSV', 'CCXT', 'Quandl', '自定义', 'Tushare'),
    ('策略编写', 'Python', 'C#/Py', 'Python', 'Python', 'Python', 'C++/Py', 'Python'),
    ('回测速度', '中', '快', '中', '快', '中', '极快', '中'),
    ('实盘支持', '✅', '✅', '❌', '✅', '❌', '✅', '⏳'),
    ('Web 界面', '✅', '✅', '❌', '✅', '❌', '❌', '✅'),
    ('REST API', '✅', '✅', '❌', '✅', '❌', '❌', '✅'),
    ('技术指标', '丰富', '丰富', '最多', '中等', '中等', '丰富', '基础'),
    ('风险控制', '完善', '完善', '无', '完善', '无', '完善', '基础'),
    ('部署难度', '中', '难', '简单', '简单', '中', '难', '简单'),
]

table = slide.shapes.add_table(10, 8, Inches(0.3), Inches(1.2), Inches(12.7), Inches(5.6)).table

headers = ['功能点', 'vnpy', 'Lean', 'backtrader', 'freqtrade', 'zipline', 'Hikyuu', 'pyquant']
for i, header in enumerate(headers):
    cell = table.cell(0, i)
    cell.text = header
    cell.fill.solid()
    cell.fill.fore_color.rgb = PRIMARY_COLOR
    tf = cell.text_frame
    tf.paragraphs[0].font.size = Pt(11)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = RgbColor(0xFF, 0xFF, 0xFF)
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER

table.columns[0].width = Inches(1.5)
for i in range(1, 8):
    table.columns[i].width = Inches(1.6)

for row_idx, (feature, *values) in enumerate(summary_data, 1):
    for col_idx, value in enumerate(values):
        cell = table.cell(row_idx, col_idx)
        cell.text = value
        tf = cell.text_frame
        tf.paragraphs[0].font.size = Pt(11)
        tf.paragraphs[0].alignment = PP_ALIGN.CENTER
        if value == '✅':
            tf.paragraphs[0].font.color.rgb = SUCCESS_COLOR
        elif value == '❌':
            tf.paragraphs[0].font.color.rgb = WARNING_COLOR

# 14. 发展建议
recommendations = {
    'short': [
        '完善实盘交易模块',
        '完成 Broker 抽象层实现',
        '对接 1-2 家主流券商接口',
        '增强前端 K 线图表功能',
        '回测结果可视化',
    ],
    'medium': [
        '多策略框架支持',
        '策略组合回测',
        '策略权重优化',
        '因子研究平台',
        '因子 IC/IR 分析',
        '性能优化（向量化回测）',
    ],
    'long': [
        '扩展市场支持（港股通）',
        '支持场内基金/可转债',
        '机器学习集成',
        '策略分享平台',
        '用户贡献指标库',
        '社区建设',
    ],
}

add_recommendations_slide(prs, "发展建议与规划", recommendations)

# 15. 总结
slide = add_content_slide(prs, "总结与定位")

content = """
目标用户定位:
  A 股个人量化投资者、量化学习者

核心价值:
  开箱即用的 A 股量化系统，无需复杂配置

技术特色:
  现代 Web 技术栈（React + FastAPI），前后端分离

市场定位:
  A 股专用，轻量级，易部署

与竞品差异化:
  • 相比 vnpy：更轻量，Web 化更好，学习曲线平缓
  • 相比 backtrader：提供完整数据 - 回测 - 实盘流程
  • 相比 freqtrade：专注 A 股市场规则
  • 相比 Lean：完全开源，可自建部署
"""

content_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.5), Inches(12), Inches(5))
tf = content_box.text_frame
tf.word_wrap = True

lines = content.strip().split('\n')
for i, line in enumerate(lines):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    p.text = line.strip()
    if line.startswith(('目标用户', '核心价值', '技术特色', '市场定位', '与竞品')):
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = PRIMARY_COLOR
    else:
        p.font.size = Pt(16)
        p.font.color.rgb = DARK_GRAY
    p.space_after = Pt(10)

# 16. 结束页
slide = prs.slides.add_slide(prs.slide_layouts[6])
bg = slide.background
fill = bg.fill
fill.solid()
fill.fore_color.rgb = RgbColor(0x1A, 0x1A, 0x2E)

end_box = slide.shapes.add_textbox(Inches(0.5), Inches(3), Inches(12), Inches(1.5))
tf = end_box.text_frame
p = tf.paragraphs[0]
p.text = "感谢观看"
p.font.size = Pt(48)
p.font.bold = True
p.font.color.rgb = RgbColor(0xFF, 0xFF, 0xFF)
p.alignment = PP_ALIGN.CENTER

sub_box = slide.shapes.add_textbox(Inches(0.5), Inches(4.5), Inches(12), Inches(1))
tf = sub_box.text_frame
p = tf.paragraphs[0]
p.text = "Q & A"
p.font.size = Pt(32)
p.font.color.rgb = PRIMARY_COLOR
p.alignment = PP_ALIGN.CENTER

# 保存 PPTX
output_path = '/Users/wuxiao/workspace/quant-system/docs/quant_projects_comparison.pptx'
prs.save(output_path)
print(f"PPTX 已保存到：{output_path}")
