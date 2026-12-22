# -*- coding: utf-8 -*-
"""
生成《基于 Flink 的电子游戏数据处理与分析》大作业报告（Word）。
排版：A4、2.5cm 页边距；正文宋体五号 1.5 倍行距首行缩进；标题黑体；
图表题注居中；三线表风格。
"""
import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.join(BASE, "..")
CHART = os.path.join(PROJECT, "charts")
OUT = os.path.join(PROJECT, "report", "基于Flink的电子游戏数据处理与分析报告.docx")

SONG = "宋体"
HEI = "黑体"
KAI = "楷体"
TNR = "Times New Roman"

doc = Document()

# ---------- 页面设置 ----------
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.top_margin = sec.bottom_margin = Cm(2.5)
sec.left_margin = sec.right_margin = Cm(2.5)

# ---------- 默认 Normal 样式 ----------
normal = doc.styles["Normal"]
normal.font.name = TNR
normal.font.size = Pt(12)
normal._element.rPr.rFonts.set(qn("w:eastAsia"), SONG)


def _set_run(run, cn=SONG, en=TNR, size=12, bold=False, color=None):
    run.font.name = en
    run._element.rPr.rFonts.set(qn("w:eastAsia"), cn)
    run.font.size = Pt(size)
    run.font.bold = bold
    if color:
        run.font.color.rgb = RGBColor(*color)


def add_body(text, indent=True, size=12, align="justify", space_after=0):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    if indent:
        pf.first_line_indent = Pt(24)
    p.alignment = {"justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
                   "center": WD_ALIGN_PARAGRAPH.CENTER,
                   "left": WD_ALIGN_PARAGRAPH.LEFT}[align]
    r = p.add_run(text)
    _set_run(r, size=size)
    return p


def add_h1(text):
    p = doc.add_paragraph(style="Heading 1")
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    _set_run(r, cn=HEI, size=16, bold=True, color=(0, 0, 0))
    return p


def add_h2(text):
    p = doc.add_paragraph(style="Heading 2")
    p.paragraph_format.space_before = Pt(11)
    p.paragraph_format.space_after = Pt(5)
    r = p.add_run(text)
    _set_run(r, cn=HEI, size=14, bold=True, color=(0, 0, 0))
    return p


def add_h3(text):
    p = doc.add_paragraph(style="Heading 3")
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    _set_run(r, cn=HEI, size=12, bold=True, color=(0, 0, 0))
    return p


def add_caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    _set_run(r, cn=SONG, size=10.5)
    return p


def add_image(name, caption, width=14.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(os.path.join(CHART, name), width=Cm(width))
    add_caption(caption)


def add_code_block(code, size=9):
    """等宽字体代码块，浅灰底纹。"""
    for line in code.split("\n"):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.line_spacing = 1.15
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.left_indent = Pt(12)
        r = p.add_run(line if line else " ")
        r.font.name = "Consolas"
        r._element.rPr.rFonts.set(qn("w:eastAsia"), SONG)
        r.font.size = Pt(size)
        # 浅灰底纹
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:fill"), "F4F5F7")
        p._p.get_or_add_pPr().append(shd)


def shade_cell(cell, fill="D9E2F3"):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:fill"), fill)
    cell._tc.get_or_add_tcPr().append(shd)


def add_table(headers, rows, widths=None, caption=None, font_size=10.5):
    if caption:
        add_caption(caption)
    t = doc.add_table(rows=1, cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.style = "Table Grid"
    hdr = t.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        shade_cell(hdr[i], "D9E2F3")
        para = hdr[i].paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = para.add_run(h)
        _set_run(r, cn=HEI, size=font_size, bold=True)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            para = cells[i].paragraphs[0]
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER if i == 0 else WD_ALIGN_PARAGRAPH.LEFT
            r = para.add_run(str(v))
            _set_run(r, size=font_size)
    if widths:
        for i, w in enumerate(widths):
            for row in t.rows:
                row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


# ==================== 封面 ====================
for _ in range(3):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("基于 Flink 的电子游戏数据处理与分析")
_set_run(r, cn=HEI, size=26, bold=True)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("《新一代大数据计算引擎》大作业报告")
_set_run(r, cn=KAI, size=16)

for _ in range(3):
    doc.add_paragraph()

info = [
    ("课程名称", "新一代大数据计算引擎"),
    ("作业题目", "基于 Flink 的电子游戏数据处理与分析"),
    ("技术栈", "Python 3.8 / Flink 1.17.0 / Hadoop 3.3.5 / Java 1.8 / Maven"),
    ("数据集", "Video Game Sales（销量超过 10 万份的视频游戏列表）"),
    ("完成日期", "2026 年 11 月"),
]
t = doc.add_table(rows=len(info), cols=2)
t.alignment = WD_TABLE_ALIGNMENT.CENTER
for i, (k, v) in enumerate(info):
    c0, c1 = t.rows[i].cells
    c0.width, c1.width = Cm(3.5), Cm(10.5)
    c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    pa = c0.paragraphs[0]; pa.alignment = WD_ALIGN_PARAGRAPH.CENTER
    ra = pa.add_run(k); _set_run(ra, cn=HEI, size=12, bold=True)
    pb = c1.paragraphs[0]
    rb = pb.add_run(v); _set_run(rb, size=12)

doc.add_page_break()

# ==================== 摘要 ====================
add_h1("摘要")
add_body(
    "随着数字娱乐产业的快速发展，视频游戏已经成为全球文化消费的重要组成部分，"
    "其研发、发行与销售过程中积累了海量的多维度业务数据。如何对这些多平台、多地区、"
    "多年份的游戏销量数据进行高效的获取、清洗、聚合与可视化分析，是大数据计算引擎"
    "在文娱产业落地的典型问题。本报告以经典 Video Game Sales 数据集为研究对象，"
    "围绕“数据获取—预处理—分布式存储—Flink 流式统计—可视化分析”的完整链路，"
    "设计并实现了一套基于 Apache Flink 的电子游戏数据处理与分析系统。")
add_body(
    "在数据预处理阶段，本系统使用 Python 结合 pandas 完成原始数据的缺失值与重复值"
    "清洗、字段类型转换与输出格式统一，并将清洗结果以竖线分隔符写入 CSV 文件后上传至 "
    "Hadoop HDFS，为分布式计算提供稳定的数据底座。在分布式分析阶段，基于 Flink 1.17 "
    "的 DataStream API 使用 Java 语言编写 Maven 工程，按照平台、出版商、游戏类型、发行年份、"
    "地区与销量排名等维度设计并实现了八项统计任务，覆盖市场份额、出版商格局、类型表现、"
    "年度演化、头部游戏对比、地区结构与年度冠军游戏等分析视角。在可视化阶段，使用 "
    "Python 的 matplotlib 与 wordcloud 库读取统计结果，绘制柱状图、环形图、双轴折线图、"
    "气泡图、堆叠条形图、散点图、饼图与词云等十余类图表，直观呈现游戏市场的结构与演化规律。")
add_body(
    "实验结果表明：北美是全球最大的游戏市场，贡献了约 49.1% 的全球销量；任天堂"
    "（Nintendo）以 1784.43 百万份的累计销量位居出版商榜首；平台（Platform）与射击"
    "（Shooter）类游戏的平均单款销量最高；20 世纪 90 年代中期至 2008 年是游戏产业的"
    "高速增长期；动作（Action）与体育（Sports）类型长期占据主流地位。本系统完整贯通了"
    "大数据计算引擎在实际业务场景中的应用流程，具有良好的可复现性与可扩展性。")

p = doc.add_paragraph()
p.paragraph_format.space_before = Pt(6)
r = p.add_run("关键词：")
_set_run(r, cn=HEI, size=12, bold=True)
r = p.add_run("Flink；视频游戏；数据流；分布式计算；HDFS；数据可视化")
_set_run(r, size=12)

# ==================== 目录（动态 TOC） ====================
doc.add_page_break()
add_h1("目录")
toc_p = doc.add_paragraph()
run = toc_p.add_run()
fld_begin = OxmlElement("w:fldChar"); fld_begin.set(qn("w:fldCharType"), "begin")
instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve")
instr.text = ' TOC \\o "1-2" \\h \\z \\u '
fld_sep = OxmlElement("w:fldChar"); fld_sep.set(qn("w:fldCharType"), "separate")
fld_end = OxmlElement("w:fldChar"); fld_end.set(qn("w:fldCharType"), "end")
run._r.append(fld_begin); run._r.append(instr); run._r.append(fld_sep); run._r.append(fld_end)
doc.add_page_break()

# ==================== 1 绪论 ====================
add_h1("1 绪论")

add_h2("1.1 研究背景与意义")
add_body(
    "进入移动互联网与数字娱乐时代以来，电子游戏已经从早期的小众娱乐产品发展为规模庞大的"
    "数字内容产业。一款游戏从立项、研发、发行到跨平台销售，会在不同平台、不同地区、"
    "不同年份留下大量可被量化记录的业务数据。对这些数据进行系统的采集与分析，不仅能够"
    "帮助发行商判断市场格局、优化发行策略，也能够帮助研究者理解玩家偏好的结构及其随时间"
    "演化的规律。")
add_body(
    "与传统的单机数据分析相比，文娱业务数据具有典型的大数据特征：一是数据来源分散，"
    "同一款游戏可能在主机、掌机、PC 与移动设备等多个平台上作为独立商品售卖；二是维度"
    "丰富，既包含平台、类型、出版商等结构化属性，也包含北美、欧洲、日本及其他地区的"
    "分区域销量；三是数据规模持续增长，需要借助分布式计算框架完成高效的聚合与统计。"
    "在这一背景下，以 Apache Flink 为代表的流批一体分布式计算引擎，凭借其高吞吐、"
    "低延迟、状态管理与精确一次语义等能力，被广泛应用于海量业务数据的实时与离线分析场景。")
add_body(
    "本作业选取视频游戏销量数据作为分析对象，具有两方面的现实意义。一方面，游戏市场是"
    "观察数字内容消费的重要窗口，通过分析平台份额、出版商格局、类型偏好与地区差异，"
    "可以直观呈现一个成熟娱乐产业的市场结构；另一方面，以真实业务数据为载体贯通大数据"
    "计算引擎的完整应用流程，能够将数据预处理、分布式存储、流处理编程与可视化分析等"
    "知识点串联起来，加深对 Flink 计算模型与工程化落地方式的理解。")

add_h2("1.2 相关技术与应用现状")
add_body(
    "Apache Flink 是一个面向流批一体的开源分布式计算框架，核心运行在有状态的数据流"
    "之上。其 DataStream API 提供了 map、flatMap、keyBy、reduce、union、connect、"
    "process 等丰富的算子，支持事件时间与处理时间语义、状态后端管理以及水位线机制，"
    "既可以处理不间断的实时数据流，也可以对有界的批量数据进行离线统计。在工业界，Flink "
    "被用于实时数仓、实时推荐、风控告警、日志聚合与用户行为分析等多种场景，是当前主流的"
    "大数据计算引擎之一。")
add_body(
    "在游戏与文娱数据分析领域，业界通常采用“数据仓库 + 分布式计算 + 可视化报表”的"
    "技术路线：业务数据经过清洗后进入分布式存储，由计算引擎按主题进行聚合，最终通过"
    "图表或大屏呈现市场与运营指标。围绕视频游戏销量，已有大量公开分析从平台份额、"
    "畅销榜单、类型分布与地区偏好等角度展开，为本作业的指标设计提供了参考。本报告在此"
    "基础上，进一步以 Flink 分布式程序的方式完整实现统计链路，并配合 Python 可视化"
    "形成可复现的分析案例。")
add_body(
    "与传统的离线批处理框架相比，Flink 的优势不仅在于支持实时流处理，还在于其统一的"
    "编程模型：同一套 DataStream API 既可以处理无界流，也可以处理有界数据集，作业在"
    "开发、调试与部署上保持一致。对于本案例这类以历史销量统计为主的任务，采用 Flink "
    "实现能够清晰地体现“分组—聚合—取值”的分布式计算思想；而在实际生产中，同一套"
    "算子逻辑只需接入实时数据源，即可平滑升级为实时销量看板与动态榜单，具有良好的"
    "演进空间。")

add_h2("1.3 本文主要工作")
add_body("本报告围绕基于 Flink 的电子游戏数据处理与分析，主要完成以下工作：")
for item in [
    "（1）数据预处理：使用 Python 与 pandas 读取原始游戏销量数据，完成缺失值处理、"
    "重复值去除、年份字段类型转换与输出格式统一，并将清洗结果上传至 HDFS。",
    "（2）分布式分析设计：基于 Flink 1.17 的 DataStream API，使用 Java 编写 Maven 工程，"
    "围绕平台、出版商、类型、年份、地区与销量排名等维度设计并实现八项统计任务。",
    "（3）结果可视化：使用 matplotlib 与 wordcloud 读取统计结果 CSV，绘制市场份额、"
    "出版商格局、类型表现、年度趋势、类型演化、头部游戏对比、地区结构与年度冠军词云等图表。",
    "（4）结论分析：结合可视化结果，归纳北美市场地位、头部出版商集中度、类型受欢迎程度、"
    "产业发展周期以及主流类型演化等结论，并总结系统的不足与后续改进方向。",
]:
    add_body(item)

# ==================== 2 需求分析与任务描述 ====================
add_h1("2 需求分析与任务描述")

add_h2("2.1 任务目标")
add_body(
    "本作业要求基于 Flink 技术完成电子游戏数据的处理与分析，贯通数据获取、预处理、"
    "分布式分析与可视化四个环节，最终提交分析报告、源代码与作品演示视频。整体目标是："
    "以真实游戏销量数据集为输入，构建一条可复现、可扩展的大数据分析流水线，使学习者"
    "掌握 Flink 程序的编写方式、分布式数据处理的基本范式，以及将计算结果转化为直观"
    "可视化结论的方法。")

add_h2("2.2 功能需求")
add_body("按照作业要求，系统需要满足以下功能需求：")
for item in [
    "数据获取：能够读取公开的 Video Game Sales 数据集，字段覆盖排名、名称、平台、"
    "年份、类型、出版商及四个地区与全球销量。",
    "数据预处理：对原始数据进行空值与重复值清洗，统一字段类型与分隔格式，保证后续 "
    "Flink 读取时字段对齐、类型正确。",
    "分布式分析：使用 Java 编写 Flink 程序，对清洗后的数据按多个业务维度进行聚合统计，"
    "输出结构化的结果 CSV 文件。",
    "可视化：使用 Python 读取分析结果，针对不同业务问题选择合适的图表类型进行展示，"
    "并结合数据给出分析结论。",
]:
    add_body(item)

add_h2("2.3 数据集概述")
add_body(
    "本作业使用的数据集为 Video Game Sales，包含一份销量超过 10 万份的视频游戏列表，"
    "原始记录共 16,598 条。数据来源于对 vgchartz 网站的爬取，记录了各款游戏在不同平台"
    "上的发行信息与分区域销量。数据集共包含 11 个字段，具体说明如表 2-1 所示。")

add_table(
    ["字段名", "中文含义", "类型 / 单位"],
    [
        ["Rank", "全球销量排名", "整数"],
        ["Name", "游戏名称", "字符串"],
        ["Platform", "发布平台（如 PC、PS4、Wii 等）", "字符串"],
        ["Year", "游戏发行年份", "整数"],
        ["Genre", "游戏类型（如 Action、Sports 等）", "字符串"],
        ["Publisher", "游戏发行商", "字符串"],
        ["NA_Sales", "北美地区销售额", "百万份"],
        ["EU_Sales", "欧洲地区销售额", "百万份"],
        ["JP_Sales", "日本地区销售额", "百万份"],
        ["Other_Sales", "世界其他地区销售额", "百万份"],
        ["Global_Sales", "全球总销售额", "百万份"],
    ],
    widths=[3.5, 7.5, 4.0],
    caption="表 2-1  数据集字段说明",
)
add_body(
    "从数据分布看，数据集共覆盖 31 个游戏平台、12 种游戏类型与 570 余家发行商，"
    "时间跨度从 1980 年延续至 2020 年。由于采集过程中的遗漏，部分记录的年份与发行商"
    "字段存在缺失，需要在预处理阶段进行清洗；同时，部分游戏名称中含有逗号，若继续使用"
    "逗号作为 CSV 分隔符会造成字段错位，因此清洗结果改用竖线“|”作为分隔符。")

# ==================== 3 开发与运行环境 ====================
add_h1("3 开发与运行环境")

add_h2("3.1 软硬件环境")
add_body(
    "本系统的开发与验证在 Linux 环境下完成，服务端采用 Hadoop 分布式文件系统存储清洗后"
    "的数据，计算层采用 Apache Flink 完成流式统计，可视化与预处理使用 Python 实现。"
    "具体软硬件与软件版本如表 3-1 所示。")

add_table(
    ["类别", "配置 / 版本", "说明"],
    [
        ["操作系统", "Ubuntu 16.04 / 22.04 (Linux)", "服务端运行环境"],
        ["编程语言", "Java 1.8、Python 3.8+", "Flink 程序与数据预处理/可视化"],
        ["JDK", "1.8.0_371（源码 target 1.8）", "编译与运行 Flink 作业"],
        ["分布式计算框架", "Flink 1.17.0", "DataStream API 统计分析"],
        ["分布式存储", "Hadoop 3.3.5", "HDFS 存储清洗后 CSV"],
        ["构建工具", "Maven 3.9.2（3.6.3+ 亦可）", "依赖管理与打包"],
        ["开发工具", "IntelliJ IDEA、PyCharm、Jupyter Notebook", "Java 与 Python 开发"],
        ["Python 依赖", "pandas、matplotlib、wordcloud、numpy", "清洗与可视化"],
    ],
    widths=[3.5, 5.5, 6.0],
    caption="表 3-1  开发与运行环境配置",
)

add_h2("3.2 技术选型说明")
add_body(
    "在计算引擎的选择上，本作业采用 Apache Flink 而非传统的批处理框架，主要基于以下考虑："
    "其一，Flink 以数据流为核心抽象，天然支持将有界数据集作为有界流处理，既适合离线"
    "统计，也便于平滑迁移到实时场景；其二，Flink 的 keyBy、reduce、process 等算子"
    "与本次按平台、出版商、类型、年份等维度分组聚合的需求高度契合；其三，Flink 提供"
    "显式的类型声明与状态管理机制，有利于编写结构清晰、类型安全的分布式程序。")
add_body(
    "在数据存储层选择 HDFS，是因为清洗后的数据需要被分布式作业共享读取，HDFS 提供了"
    "高吞吐、可扩展的文件存储能力，能够与 Flink 无缝对接。在可视化层选择 matplotlib "
    "与 wordcloud，是因为二者能够灵活控制图表样式，并可直接读取统计结果 CSV 生成静态"
    "图表，便于嵌入分析报告与演示材料。整体技术栈遵循“预处理与可视化用 Python、分布式"
    "计算用 Java/Flink”的分工，与作业要求一致。")

# ==================== 4 系统总体设计 ====================
add_h1("4 系统总体设计")

add_h2("4.1 总体架构")
add_body(
    "系统按照数据在处理链路中的流动顺序划分为五个层次：数据获取层、数据预处理层、"
    "分布式存储层、Flink 分布式分析层与可视化分析层。各层之间通过标准化的 CSV 文件"
    "衔接，前一层的输出作为后一层的输入，整体架构如图 4-1 所示。")
add_image("00_architecture.png", "图 4-1  系统总体技术架构", width=15.5)
add_body(
    "如图 4-1 所示，原始 Video Game Sales 数据集首先进入预处理环节，由 Python 完成"
    "清洗与格式统一；清洗后的数据写入 HDFS 进行持久化；Flink 作业从 HDFS 读取数据并"
    "执行八项统计任务，结果以 CSV 形式落地；最终由 Python 可视化程序读取结果文件，"
    "生成各类分析图表并形成结论。整个链路分层明确、接口清晰，便于单独替换或扩展某一"
    "环节。")

add_h2("4.2 数据流设计")
add_body(
    "系统的数据流可以概括为“一进、一存、八算、多图”。“一进”指原始游戏销量数据的接入；"
    "“一存”指清洗结果在 HDFS 上的持久化；“八算”指 Flink 层面向八个业务问题设计的"
    "统计任务；“多图”指可视化层针对不同结果生成的多类图表。在 Flink 作业内部，数据"
    "首先通过解析器将文本行映射为统一的 GameSales 对象，再根据不同任务进入相应的算子链：")
for item in [
    "分组聚合类任务：map 映射为“分组键 + 计数 1 + 销量”结构，keyBy 按键分组，"
    "reduce 累加计数与销售额；",
    "最大值选取类任务：keyBy 分组后使用 maxBy 选取分组内销量最大的记录；",
    "TopN 类任务：使用自定义 ProcessFunction，借助小顶堆维护销量前 N 的游戏，"
    "并在处理完成后按销量降序输出。",
]:
    add_body(item)
add_body(
    "所有统计结果统一输出为 CSV 文件，字段命名与分析任务一一对应，便于可视化程序按"
    "文件名读取与校验。")

add_h2("4.3 工程目录结构")
add_body("交付工程的目录结构与职责如表 4-1 所示。")
add_table(
    ["目录 / 文件", "职责说明"],
    [
        ["data/vgsales.csv", "原始数据集（16,598 条记录）"],
        ["data/cleaned_vgsales.csv", "清洗后数据，竖线分隔，供 Flink 读取"],
        ["analysis/preprocess.py", "Python 数据预处理脚本"],
        ["analysis/run_analysis.py", "统计结果复现脚本（与 Flink 任务对应）"],
        ["analysis/visualize.py", "matplotlib / wordcloud 可视化脚本"],
        ["flink-game-analysis/", "Java Flink Maven 工程（源码与打包配置）"],
        ["output/", "八项统计任务输出的结果 CSV"],
        ["charts/", "可视化生成的全部图表"],
        ["report/", "分析报告（Word）"],
    ],
    widths=[6.0, 9.0],
    caption="表 4-1  工程目录结构与职责",
)

# ==================== 5 数据预处理实现 ====================
add_h1("5 数据预处理实现")

add_h2("5.1 原始数据探查")
add_body(
    "在清洗之前，首先对原始数据集进行探查，了解数据规模、字段类型与缺失情况。使用 "
    "pandas 读取 vgsales.csv 后可以看到，原始数据共 16,598 条记录、11 个字段；"
    "Year 字段在原始数据中以浮点型（float64）存储，Publisher 与 Year 字段存在一定数量"
    "的空值。各字段缺失情况如表 5-1 所示。")

add_table(
    ["字段", "非空数量", "缺失数量", "原始类型"],
    [
        ["Rank", "16,598", "0", "int64"],
        ["Name", "16,598", "0", "object"],
        ["Platform", "16,598", "0", "object"],
        ["Year", "16,327", "271", "float64"],
        ["Genre", "16,598", "0", "object"],
        ["Publisher", "16,540", "58", "object"],
        ["NA_Sales", "16,598", "0", "float64"],
        ["EU_Sales", "16,598", "0", "float64"],
        ["JP_Sales", "16,598", "0", "float64"],
        ["Other_Sales", "16,598", "0", "float64"],
        ["Global_Sales", "16,598", "0", "float64"],
    ],
    widths=[3.8, 3.6, 3.6, 3.6],
    caption="表 5-1  原始数据缺失值与类型探查",
)
add_body(
    "经检查，原始数据不存在完全重复的记录。缺失主要集中在年份与发行商两个字段，"
    "这些记录无法可靠地补全，且会影响后续按年份、出版商分组的统计，因此在预处理阶段"
    "直接予以剔除。")

add_h2("5.2 清洗流程与关键代码")
add_body(
    "预处理在 Jupyter Notebook / PyCharm 中使用 Python 3 完成，主要流程包括：导入分析"
    "所需的 pandas 库；读取原始 CSV；统计并删除空值记录；删除重复记录；将 Year 字段"
    "由浮点型转换为整数；最后以竖线分隔符写出清洗结果。核心代码如下。")

add_h3("5.2.1 读取数据与缺失值探查")
add_code_block(
    "import pandas as pd\n\n"
    "# 读取原始数据\n"
    "df = pd.read_csv('vgsales.csv')\n"
    "print(df.shape)          # (16598, 11)\n"
    "print(df.dtypes)         # 查看各字段类型\n"
    "print(df.isnull().sum()) # 统计各字段缺失值数量")

add_h3("5.2.2 去除空值与重复值")
add_body(
    "首先使用 drop_duplicates 删除完全重复的记录，再使用 dropna 剔除关键字段含空值的"
    "记录。由于 Year 与 Publisher 是后续分组统计的重要维度，缺失这些字段的记录不再"
    "参与分析。")
add_code_block(
    "# 删除重复记录\n"
    "df = df.drop_duplicates()\n\n"
    "# 删除关键字段含空值的记录\n"
    "df = df.dropna(subset=['Rank', 'Name', 'Platform', 'Year', 'Genre',\n"
    "                      'Publisher', 'NA_Sales', 'EU_Sales', 'JP_Sales',\n"
    "                      'Other_Sales', 'Global_Sales'])")

add_h3("5.2.3 类型转换与结果写出")
add_body(
    "完成清洗后，将 Year 字段转换为整数类型，便于后续按年份分组与排序；考虑到部分游戏"
    "名称中含有逗号，若仍以逗号作为分隔符会导致字段错位，因此写出时使用竖线“|”作为"
    "分隔符，并按全球销量重新排序、刷新排名。")
add_code_block(
    "# Year 转为整数类型\n"
    "df['Year'] = df['Year'].astype(int)\n\n"
    "# 按全球销量降序排序并刷新排名\n"
    "df = df.sort_values('Global_Sales', ascending=False).reset_index(drop=True)\n"
    "df['Rank'] = df.index + 1\n\n"
    "# 以竖线分隔写出，避免游戏名中的逗号破坏列结构\n"
    "df.to_csv('cleaned_vgsales.csv', sep='|', index=False)")

add_h2("5.3 清洗结果与 HDFS 上传")
add_body(
    "清洗完成后，原始 16,598 条记录中剔除 307 条含空值的记录，最终保留 16,291 条有效"
    "记录。清洗后的数据集字段类型正确、分隔格式统一，可以直接被 Flink 作业读取。"
    "为模拟分布式计算环境，将清洗结果上传至 Hadoop HDFS，供 Flink 分布式作业共享读取。"
    "上传命令如下所示。")
add_code_block(
    "# 启动 Hadoop 后，创建 HDFS 输入目录并上传清洗数据\n"
    "./bin/hdfs dfs -mkdir -p /user/hadoop/input\n"
    "./bin/hdfs dfs -put cleaned_vgsales.csv /user/hadoop/input\n"
    "./bin/hdfs dfs -ls /user/hadoop/input")
add_body(
    "上传完成后，数据文件在 HDFS 中的存放目录为 /user/hadoop/input，Flink 程序通过"
    "对应的 HDFS 路径读取该文件，进入分布式统计环节。")

# ==================== 6 Flink 分布式分析设计与实现 ====================
add_h1("6 基于 Flink 的分布式分析设计与实现")

add_h2("6.1 工程结构与数据读取解析")
add_body(
    "Flink 分析工程在 IntelliJ IDEA 中创建为 Maven 项目，JDK 版本为 1.8，依赖包含 "
    "flink-java、flink-streaming-java、flink-clients 以及 Hadoop 相关客户端。工程按照"
    "模型、工具函数、自定义算子与主作业进行分层：model 包定义游戏销量记录 POJO，"
    "util 包提供文本解析器，function 包实现 TopN 自定义处理函数，主作业类 "
    "VgSalesAnalysisJob 负责组装各分析任务。")
add_body(
    "作业启动后，首先通过 env.readTextFile 读取 HDFS（或本地）上的清洗文件，再经由"
    "自定义解析器将每一行文本映射为 GameSales 对象。解析器跳过表头与字段不足的脏数据，"
    "并将各销量字段转换为数值类型。数据读取与解析的主流程如下。")
add_code_block(
    "StreamExecutionEnvironment env = StreamExecutionEnvironment\n"
    "        .getExecutionEnvironment();\n\n"
    "// 读取 HDFS 上的清洗数据\n"
    "DataStream<String> lines = env.readTextFile(inputPath);\n"
    "DataStream<GameSales> games = lines\n"
    "        .map(new GameSalesParser())\n"
    "        .filter(Objects::nonNull);")
add_body(
    "GameSales POJO 与原始数据集的 11 个字段一一对应，等价于 Flink 的 Tuple11 结构，"
    "包含排名、名称、平台、年份、类型、出版商以及北美、欧洲、日本、其他地区与全球销量。"
    "统一的对象结构使得后续各算子可以直接按字段访问数据。")
add_body(
    "从运行时角度看，Flink 作业被翻译为一串算子链，数据以并行子任务的形式在各算子之间"
    "流动：map 等无状态算子可以并行处理多条记录，keyBy 会按照分组键将相同键的数据"
    "路由到同一并行实例，reduce 与 maxBy 在分组内维护累加值或最优记录，process 算子"
    "则可以借助状态保存 TopN 等中间结果。这种“按键分区、分组聚合”的执行方式，正是"
    "Flink 能够在海量数据上完成高效统计的基础；在节点故障时，框架可基于状态快照"
    "恢复作业，保证聚合结果的一致性。")

add_h2("6.2 任务一：各平台游戏数量与总销售额")
add_body(
    "任务目标：统计每个游戏平台上的游戏数量和总销售额，以了解各平台的市场份额。"
    "同一款游戏可能在多个平台上售卖，不同平台上的版本作为不同的商品单元分别统计。")
add_body(
    "算子链路：首先使用 map 操作将原始数据流转换为包含平台名称、计数（初始为 1）和"
    "销售额的三元组；通过 returns 方法显式指定 map 的返回类型；随后使用 keyBy 按平台"
    "名称分组；最后使用 reduce 对每个平台的计数与销售额进行累加，得到各平台的游戏数量"
    "与总销售额。核心代码如下。")
add_code_block(
    "DataStream<Tuple3<String, Long, Double>> platformSum = games\n"
    "        .map(g -> Tuple3.of(g.platform, 1L, g.globalSales))\n"
    "        .returns(Types.TUPLE(Types.STRING, Types.LONG, Types.DOUBLE))\n"
    "        .keyBy(0)\n"
    "        .reduce((a, b) -> Tuple3.of(a.f0, a.f1 + b.f1, a.f2 + b.f2));\n\n"
    "platformSum.writeAsCsv(out + \"/PlatformSum.csv\");")
add_body(
    "统计结果显示，PS2、X360、PS3、Wii 与 DS 是累计销量最高的五个平台，分别贡献 "
    "1233.46、969.60、949.35、909.81 与 818.91 百万份销量；其中 PS2 以约 14.0% 的"
    "市场份额位居第一。各平台的具体数量与销售额将在第 7 章结合可视化图表进一步分析。")

add_h2("6.3 任务二：各出版商游戏数量与总销售额")
add_body(
    "任务目标：统计每个出版商发布的游戏数量和总销售额，以了解各出版商的销售情况。"
    "该任务的处理方式与任务一基本一致，仅将分组字段由平台替换为出版商。")
add_body(
    "数据流先映射为“出版商 + 计数 1 + 销售额”三元组，按出版商 keyBy 分组后 reduce "
    "累加，最终输出 PublisherSum.csv。核心代码如下。")
add_code_block(
    "DataStream<Tuple3<String, Long, Double>> publisherSum = games\n"
    "        .map(g -> Tuple3.of(g.publisher, 1L, g.globalSales))\n"
    "        .returns(Types.TUPLE(Types.STRING, Types.LONG, Types.DOUBLE))\n"
    "        .keyBy(0)\n"
    "        .reduce((a, b) -> Tuple3.of(a.f0, a.f1 + b.f1, a.f2 + b.f2));\n\n"
    "publisherSum.writeAsCsv(out + \"/PublisherSum.csv\");")
add_body(
    "结果表明，任天堂（Nintendo）以 696 款游戏、1784.43 百万份的累计销量遥遥领先；"
    "艺电（Electronic Arts）以 1339 款、1093.39 百万份位居第二；动视（Activision）、"
    "索尼电脑娱乐（Sony Computer Entertainment）与育碧（Ubisoft）紧随其后，"
    "头部出版商占据了市场的主要份额。")

add_h2("6.4 任务三：各类型游戏数量与平均销售额")
add_body(
    "任务目标：计算不同游戏类型的数量及平均销售额，以观察各类型游戏的市场表现与受欢迎"
    "程度。与累计销售额相比，平均销售额能够排除游戏数量本身的影响，反映单款游戏的"
    "平均吸金能力。")
add_body(
    "处理过程与前两个任务相似：先按类型分组 reduce 得到各类型的游戏数量与总销售额，"
    "再通过 map 计算平均销售额（总销售额 / 游戏数量），最终按平均销售额输出到 "
    "GenreAvg.csv。核心代码如下。")
add_code_block(
    "DataStream<Tuple3<String, Long, Double>> genreSum = games\n"
    "        .map(g -> Tuple3.of(g.genre, 1L, g.globalSales))\n"
    "        .returns(Types.TUPLE(Types.STRING, Types.LONG, Types.DOUBLE))\n"
    "        .keyBy(0)\n"
    "        .reduce((a, b) -> Tuple3.of(a.f0, a.f1 + b.f1, a.f2 + b.f2));\n\n"
    "DataStream<Tuple3<String, Long, Double>> genreAvg = genreSum\n"
    "        .map(t -> Tuple3.of(t.f0, t.f1, t.f2 / t.f1))\n"
    "        .returns(Types.TUPLE(Types.STRING, Types.LONG, Types.DOUBLE));\n\n"
    "genreAvg.writeAsCsv(out + \"/GenreAvg.csv\");")
add_body(
    "从平均销售额看，平台（Platform）类游戏以 0.948 百万份的平均单款销量位居首位，"
    "射击（Shooter）类以 0.801 百万份紧随其后；角色扮演、竞速与体育类处于中等水平；"
    "冒险（Adventure）类的平均销售额最低，仅为 0.184 百万份。")

add_h2("6.5 任务四：每年发布游戏数量与总销售额")
add_body(
    "任务目标：统计每年发布的游戏数量和总销售额，以观察几十年来电子游戏产业的发展脉络。"
    "数据流映射为“年份 + 计数 1 + 全球销售额”三元组，按年份 keyBy 分组后 reduce 累加，"
    "得到各年度的游戏数量与总销售额，结果写入 YearSum.csv。核心代码如下。")
add_code_block(
    "DataStream<Tuple3<Integer, Long, Double>> yearSum = games\n"
    "        .map(g -> Tuple3.of(g.year, 1L, g.globalSales))\n"
    "        .returns(Types.TUPLE(Types.INT, Types.LONG, Types.DOUBLE))\n"
    "        .keyBy(0)\n"
    "        .reduce((a, b) -> Tuple3.of(a.f0, a.f1 + b.f1, a.f2 + b.f2));\n\n"
    "yearSum.writeAsCsv(out + \"/YearSum.csv\");")
add_body(
    "从年度结果看，1980 年仅有 9 款游戏记录，销量合计 11.38 百万份；此后游戏数量与销量"
    "整体呈上升趋势，在 20 世纪 90 年代中后期至 2008 年前后达到高峰；2010 年以后数量"
    "有所回落，但仍保持在较高水平。需要说明的是，数据集中 2017 年及之后的记录较为缺失，"
    "该时段的趋势不纳入分析。")

add_h2("6.6 任务五：每年数量最多的游戏类型")
add_body(
    "任务目标：统计每年游戏数量最多的类型及其数量，以了解主流游戏类型随时间推移的变化。"
    "该任务分为两个阶段：第一阶段将数据流映射为“年份 + 类型 + 计数 1”三元组，按"
    "（年份，类型）复合键分组并 reduce 累加各类型数量；第二阶段再按年份分组，使用 "
    "maxBy 选取数量最大的类型。核心代码如下。")
add_code_block(
    "DataStream<Tuple3<Integer, String, Long>> yearGenreCount = games\n"
    "        .map(g -> Tuple3.of(g.year, g.genre, 1L))\n"
    "        .returns(Types.TUPLE(Types.INT, Types.STRING, Types.LONG))\n"
    "        .keyBy(t -> Tuple2.of(t.f0, t.f1))\n"
    "        .reduce((a, b) -> Tuple3.of(a.f0, a.f1, a.f2 + b.f2));\n\n"
    "DataStream<Tuple3<Integer, String, Long>> yearlyTopGenre = yearGenreCount\n"
    "        .keyBy(0)\n"
    "        .maxBy(2);\n\n"
    "yearlyTopGenre.writeAsCsv(out + \"/yearlyGameGenre.csv\");")
add_body(
    "结果显示，在产业发展早期，平台（Platform）、格斗（Fighting）、益智（Puzzle）等"
    "类型一度占据主流；随着时间推移，动作（Action）与体育（Sports）类型逐渐成为长期"
    "主流，并在 2000 年以后保持较高的产出规模。")

add_h2("6.7 任务六：分地区与全球销量 Top10")
add_body(
    "任务目标：分别统计北美、欧洲、日本与全球销量前十的游戏及其类型，以了解不同地区的"
    "游戏偏好以及最受欢迎的游戏。其中北美、欧洲、日本使用单地区 TopN 处理函数，"
    "全球 TopN 使用扩展版本，额外保留四个地区的销量数据。")
add_body(
    "自定义 TopNProcessFunction 采用小顶堆（最小堆）维护前 N 名：堆顶为当前第 N 名，"
    "即堆内销量最小的记录；每来一条新记录，若堆未满则直接入堆，若新记录销量大于堆顶，"
    "则弹出堆顶并压入新记录；处理完成后将堆内元素按销量降序导出。函数内部结构如下。")
add_code_block(
    "public class TopNProcessFunction\n"
    "        extends ProcessFunction<GameSales, Tuple3<String, String, Double>> {\n"
    "    private final int topN;\n"
    "    private final int fieldIndex;\n"
    "    private transient PriorityQueue<Record> heap;\n\n"
    "    @Override\n"
    "    public void processElement(GameSales g, Context ctx,\n"
    "            Collector<Tuple3<String, String, Double>> out) {\n"
    "        double sales = pickSales(g);\n"
    "        Record record = new Record(g.name, g.genre, sales);\n"
    "        if (heap.size() < topN) heap.offer(record);\n"
    "        else if (sales > heap.peek().sales) { heap.poll(); heap.offer(record); }\n"
    "        emitDescending(out);\n"
    "    }\n"
    "}")
add_body(
    "全球 TopN 对应的 TopNProcessFunction_Global 在记录名称与类型之外，额外保存 "
    "NA、EU、JP、Other 四个地区销量及全球销量，便于后续绘制分地区堆叠条形图。"
    "四项 TopN 作业的提交代码如下。")
add_code_block(
    "// 北美 / 欧洲 / 日本 Top10\n"
    "games.process(new TopNProcessFunction(10, 0)).writeAsCsv(out + \"/TopNA.csv\");\n"
    "games.process(new TopNProcessFunction(10, 1)).writeAsCsv(out + \"/TopEU.csv\");\n"
    "games.process(new TopNProcessFunction(10, 2)).writeAsCsv(out + \"/TopJP.csv\");\n"
    "// 全球 Top10（含分地区销量）\n"
    "games.process(new TopNProcessFunction_Global(10)).writeAsCsv(out + \"/TopGlobal.csv\");")
add_body(
    "全球销量前十的游戏涵盖体育、平台、竞速、角色扮演、益智与杂项等多种类型；"
    "其中 Wii Sports 以 82.74 百万份位居榜首，Super Mario Bros.、Mario Kart Wii、"
    "Wii Sports Resort、Pokemon Red/Pokemon Blue 等经典作品紧随其后。")

add_h2("6.8 任务七：各地区总销售额")
add_body(
    "任务目标：统计不同地区的总销售额，以了解各地区在全球市场中的份额。数据流映射为"
    "包含北美、欧洲、日本与其他地区销量的四元组；由于需要得到全局汇总，使用固定键将"
    "所有数据分到同一分组，再通过 reduce 逐字段累加四个地区的销量。核心代码如下。")
add_code_block(
    "DataStream<Tuple4<Double, Double, Double, Double>> regionSum = games\n"
    "        .map(g -> Tuple4.of(g.naSales, g.euSales, g.jpSales, g.otherSales))\n"
    "        .returns(Types.TUPLE(Types.DOUBLE, Types.DOUBLE, Types.DOUBLE, Types.DOUBLE))\n"
    "        .keyBy(t -> 1)   // 固定键：所有数据进入同一分组累加\n"
    "        .reduce((a, b) -> Tuple4.of(\n"
    "                a.f0 + b.f0, a.f1 + b.f1, a.f2 + b.f2, a.f3 + b.f3));\n\n"
    "regionSum.writeAsCsv(out + \"/RegionSum.csv\");")
add_body(
    "汇总结果为：北美 4327.65 百万份、欧洲 2406.69 百万份、日本 1284.27 百万份、"
    "其他地区 788.91 百万份。北美市场贡献了接近一半的全球销量，是规模最大的区域市场。")

add_h2("6.9 任务八：每年全球销量最高的游戏")
add_body(
    "任务目标：统计每年全球销售额最高的游戏，即各年度的“年度游戏”。数据流映射为"
    "“年份 + 游戏名称 + 全球销售额”三元组，按年份 keyBy 分组后使用 maxBy 选取"
    "销售额最高的记录，结果写入 yearlyGame.csv。核心代码如下。")
add_code_block(
    "DataStream<Tuple3<Integer, String, Double>> yearlyChampion = games\n"
    "        .map(g -> Tuple3.of(g.year, g.name, g.globalSales))\n"
    "        .returns(Types.TUPLE(Types.INT, Types.STRING, Types.DOUBLE))\n"
    "        .keyBy(0)\n"
    "        .maxBy(2);\n\n"
    "yearlyChampion.writeAsCsv(out + \"/yearlyGame.csv\");")
add_body(
    "年度冠军名单覆盖了从早期街机与主机作品到现代大作的诸多经典：1980 年的 Asteroids、"
    "1982 年的 Pac-Man、1985 年的 Super Mario Bros.、1986 年的 The Legend of Zelda、"
    "1989 年的 Tetris、1988 年的 Super Mario Bros. 3 等。这些作品构成了各年度最具代表性"
    "的畅销标杆，也为后续词云可视化提供了素材。")

# ==================== 7 可视化结果与分析 ====================
add_h1("7 可视化结果与分析")
add_body(
    "本章基于第 6 章输出的统计结果 CSV，使用 Python 的 matplotlib 与 wordcloud 库"
    "绘制分析图表，并结合数据对平台格局、出版商集中度、类型表现、年度演化、头部游戏"
    "对比、地区结构与年度冠军进行解读。图表按照分析主题依次展开。")

add_h2("7.1 各平台市场份额")
add_body(
    "读取平台销售数据后，计算每个平台销售额占总销售额的百分比，并以横向柱状图展示"
    "排名前 12 的平台，如图 7-1 所示。")
add_image("01_platform_share.png", "图 7-1  各游戏平台全球销售额市场份额 Top12", width=14.5)
add_body(
    "从图 7-1 可以看出，PS2、X360、PS3、Wii 与 DS 构成第一梯队，市场份额分别约为 "
    "14.0%、11.0%、10.8%、10.3% 与 9.3%；PS、GBA、PSP、PS4 与 PC 属于次主流平台，"
    "份额在 2.9%～8.3% 之间；其余老旧或小众平台（如 GG、PCFX 等）份额很小，几乎可以"
    "忽略。整体来看，主机与掌机平台在累计销量上占据主导，平台份额的分布也反映了不同"
    "世代硬件的流行程度。")

add_h2("7.2 出版商销售额情况")
add_body(
    "由于出版商数量超过 500 家，直接展示全部出版商难以阅读，因此选取销售额排名前 50 "
    "的出版商绘制横向柱状图，如图 7-2 所示。")
add_image("02_publisher_top50.png", "图 7-2  销售额排名前 50 的游戏出版商", width=13.0)
add_body(
    "如图 7-2 所示，任天堂以 1784.43 百万份的累计销量遥遥领先，成为游戏市场最具影响力"
    "的出版商；艺电（Electronic Arts）以 1093.39 百万份位居第二。动视、索尼电脑娱乐、"
    "育碧、Take-Two、THQ、科乐美等头部出版商共同占据了大部分市场份额，其余出版商则"
    "分享剩余市场。这一格局体现出游戏出版行业较高的市场集中度：少数头部厂商凭借长期"
    "积累的 IP 与发行渠道，能够持续推出畅销作品。")

add_h2("7.3 各游戏类型数量与平均销售额")
add_body(
    "为观察类型结构，先绘制不同类型游戏数量的环形图，突出各类型在全部游戏中的占比，"
    "如图 7-3 所示；再绘制各类型平均销售额柱状图，排除数量因素后比较单款游戏的平均"
    "表现，如图 7-4 所示。")
add_image("03_genre_count_donut.png", "图 7-3  各游戏类型数量占比环形图", width=12.5)
add_body(
    "从图 7-3 的数量分布看，动作（Action）类游戏数量最多，共 3251 款，约占总数的 "
    "19.96%；体育（Sports）、杂项（Misc）与角色扮演（Role-Playing）分别以 2304、"
    "1686、1470 款位居其后。类型数量分布并不均衡，少数热门类型集中了大量作品，"
    "而部分垂直类型的作品数量相对有限。")
add_image("04_genre_avg_bar.png", "图 7-4  各游戏类型平均销售额对比", width=14.0)
add_body(
    "图 7-4 从平均销售额角度给出了不同的视角：平台（Platform）与射击（Shooter）类游戏"
    "的平均单款销量最高，分别达到 0.948 与 0.801 百万份，说明这两类作品对玩家具有较强"
    "的吸引力与市场需求；竞速、体育、格斗、动作等类型处于中等水平；冒险（Adventure）"
    "类平均销售额最低，仅为 0.184 百万份，市场表现相对偏弱。结合两张图可以发现，"
    "数量多并不等于单款销量高，类型的“产出规模”与“吸金能力”需要分别评价。")

add_h2("7.4 年度游戏数量与销售额趋势")
add_body(
    "按年份汇总游戏数量与总销售额，绘制双轴折线图：左轴为游戏数量，右轴为总销售额，"
    "时间跨度为 1980 年至 2020 年，如图 7-5 所示。")
add_image("05_year_trend_line.png", "图 7-5  1980—2020 年游戏数量与总销售额发展趋势", width=14.5)
add_body(
    "如图 7-5 所示，1980 年至 2009 年前后，游戏数量整体呈稳步增长态势，尤其在 20 世纪 "
    "90 年代末至 21 世纪初以及 2005—2008 年间增长较快；2010 年以后游戏数量有所回落，"
    "但总体仍维持在较高水平。销售额的变化趋势与游戏数量大体一致：1994 年至 2008 年是"
    "游戏产业的黄金发展期，数量与销量都处于相对高位。需要注意的是，数据集缺少 2017 年"
    "及之后的完整记录，因此图中该时段的趋势不具备分析意义。")
add_body(
    "进一步观察曲线的波动结构可以发现，游戏产业的增长并非线性：每当新一代主机或掌机"
    "普及、头部系列作集中发售时，年度销量会出现明显抬升；而在硬件换代间歇期，新作数量"
    "与销量往往进入调整阶段。数量曲线与销量曲线在多数年份保持同步，说明作品供给是"
    "拉动市场规模的直接因素；个别年份销量增速高于数量增速，则反映出头部作品集中爆发"
    "对整体盘子的拉动作用。")

add_h2("7.5 主流游戏类型随时间的演化")
add_body(
    "将每年数量最多的类型及其数量绘制成气泡图：横轴为年份，纵轴为主流类型，气泡大小"
    "代表该类型当年的游戏数量，不同颜色区分类型，如图 7-6 所示。")
add_image("06_yearly_genre_bubble.png", "图 7-6  各年度数量最多的游戏类型演化", width=14.5)
add_body(
    "图 7-6 清晰呈现了主流类型的代际更替：在产业早期，平台、格斗、益智等类型一度较为"
    "突出；20 世纪 90 年代后期至 21 世纪初，体育类经历快速增长并保持较高水平；进入 "
    "2000 年代以后，动作类迅速崛起，并在 2010 年代中期之后仍保持较高产出。总体而言，"
    "随着时间推移，市场主流类型不断演变，但动作与体育始终是长期受欢迎的两大类型。")

add_h2("7.6 头部游戏分地区对比")
add_body(
    "全球销量前十游戏在不同地区的贡献情况以堆叠条形图展示：横轴为销售额，条形按北美、"
    "欧洲、日本、其他地区分段堆叠，纵轴标注游戏名称及其类型，如图 7-7 所示。")
add_image("07_global_top10_stack.png", "图 7-7  全球销量 Top10 游戏分地区销售额堆叠对比", width=14.5)
add_body(
    "如图 7-7 所示，全球前十游戏涵盖体育、平台、竞速、角色扮演、益智、射击与杂项等"
    "多种类型。从地区贡献看，北美在多数头部游戏中贡献了最高销量，欧洲次之，日本与其他"
    "地区相对较低。Wii Sports 在北美与欧洲市场表现突出，位居全球榜首；Super Mario Bros.、"
    "Mario Kart Wii 等任天堂作品在全球范围表现亮眼；Pokemon Red/Pokemon Blue 在日本市场"
    "销量较高，体现出对日本玩家的吸引力；Duck Hunt 则在北美市场尤为突出。")
add_body(
    "为比较三个地区 Top10 游戏在类型上的分布，将北美、欧洲、日本的前十游戏合并绘制为"
    "散点图：横轴为游戏类型，纵轴为该地区销售额，点的颜色代表地区，如图 7-8 所示。")
add_image("08_region_top10_scatter.png", "图 7-8  北美 / 欧洲 / 日本 Top10 游戏类型分布与销售额", width=14.5)
add_body(
    "从图 7-8 可以看出，北美 Top10 游戏的整体销售额明显高于欧洲与日本，这与北美作为"
    "全球最大视频游戏市场之一、玩家群体庞大、产业成熟度高有关。北美前十作品类型分布较"
    "广，涵盖体育、平台、射击等；欧洲前十中体育类表现稳健，同时出现竞速、模拟等类型；"
    "日本前十则相对集中于角色扮演类，体现出本地玩家对日式角色扮演作品的偏好。")

add_h2("7.7 各地区总销售额结构")
add_body(
    "将北美、欧洲、日本与其他地区的总销售额绘制成饼图，展示全球销量的地区结构，"
    "如图 7-9 所示。")
add_image("09_region_pie.png", "图 7-9  全球各地区总销售额占比", width=11.5)
add_body(
    "如图 7-9 所示，北美地区销售额最高，约占全球的 49.1%，是对游戏销售贡献最大的市场；"
    "欧洲与日本紧随其后，分别约占 27.3% 与 14.6%；其他地区合计约占 9.0%。北美市场的"
    "领先地位与其游戏文化普及程度、经济实力和成熟的产业体系密切相关；欧洲与日本同样是"
    "重要的区域市场，本地玩家具有稳定的消费热情；其他地区虽然当前份额较小，但随着全球"
    "经济发展与游戏普及，仍存在增长空间。")

add_h2("7.8 年度冠军游戏词云")
add_body(
    "将历年年度销量冠军游戏的名称按销量加权，生成词云图：字号越大代表该名称在冠军作品"
    "中出现的累计销量权重越高，如图 7-10 所示。")
add_image("10_champion_wordcloud.png", "图 7-10  历年年度销量冠军游戏名称词云", width=15.0)
add_body(
    "图 7-10 中可以清晰看到 Mario、Pokemon、Wii、Sports、Zelda、Super、Grand Theft、"
    "Call of Duty、Tetris、Duck Hunt 等高频词汇。这些词汇对应了任天堂超级马里奥、"
    "宝可梦、塞尔达，以及 GTA、使命召唤、俄罗斯方块等跨时代的经典 IP，反映出长期畅销"
    "作品往往依托强大的品牌积累与持续的系列化运营。")

# ==================== 8 系统测试与运行说明 ====================
add_h1("8 系统测试与运行说明")

add_h2("8.1 编译打包")
add_body(
    "Flink 工程采用 Maven 进行依赖管理与打包。在工程根目录执行 mvn clean package，"
    "Maven 会根据 pom.xml 下载 Flink、Hadoop 等依赖，并将业务类打包为可提交的 Jar 包，"
    "产出文件为 target/flink-game-analysis-1.0.0.jar。打包过程中通过 maven-shade-plugin "
    "对产物进行瘦身，Flink 与 Hadoop 依赖由运行集群提供，不打入业务 Jar。")
add_code_block(
    "# 在 flink-game-analysis 工程根目录执行\n"
    "mvn clean package -DskipTests\n"
    "# 产出：target/flink-game-analysis-1.0.0.jar")

add_h2("8.2 作业提交与本地调试")
add_body(
    "在具备 Hadoop 集群的环境中，先将清洗后的 cleaned_vgsales.csv 上传至 HDFS，再通过 "
    "flink run 命令提交 Flink 作业，指定输入数据路径与结果输出目录。Standalone 与 "
    "YARN 模式下的通用提交方式如下。")
add_code_block(
    "flink run -c com.game.vgsales.VgSalesAnalysisJob \\\n"
    "    target/flink-game-analysis-1.0.0.jar \\\n"
    "    hdfs:///user/hadoop/input/cleaned_vgsales.csv \\\n"
    "    /user/hadoop/ResultData")
add_body(
    "在没有 Hadoop 集群的本地调试环境中，可以将输入路径替换为本地清洗文件路径、输出"
    "目录替换为本地目录，即可在本地完成作业的运行与结果校验，命令形式如下。")
add_code_block(
    "flink run -c com.game.vgsales.VgSalesAnalysisJob \\\n"
    "    target/flink-game-analysis-1.0.0.jar \\\n"
    "    ../data/cleaned_vgsales.csv \\\n"
    "    ../output")

add_h2("8.3 结果校验")
add_body(
    "作业运行完成后，输出目录中会生成与八项任务对应的结果 CSV 文件。通过比对清洗后记录"
    "规模、各分组聚合结果与可视化图表，可以校验统计链路的正确性：清洗后有效记录为 "
    "16,291 条；平台、出版商、类型、年度等分组结果与原始数据的聚合口径一致；Top10 榜单、"
    "地区汇总与年度冠军名单均可在结果文件中逐条核对。Python 复现脚本 run_analysis.py "
    "与 Flink 任务保持相同的分组与聚合口径，可用于在无集群环境下验证结果一致性。")

# ==================== 9 总结与展望 ====================
add_h1("9 总结与展望")

add_h2("9.1 工作总结")
add_body(
    "本报告围绕基于 Flink 的电子游戏数据处理与分析，完整实现了从数据获取、预处理、"
    "HDFS 存储、Flink 分布式统计到 Python 可视化的全链路。在预处理环节，使用 pandas "
    "完成缺失值、重复值清洗与类型转换，将 16,598 条原始记录整理为 16,291 条有效记录；"
    "在分布式分析环节，基于 Flink DataStream API 设计了平台、出版商、类型、年度、"
    "类型演化、Top10、地区结构与年度冠军共八项统计任务；在可视化环节，绘制了十余类"
    "图表，系统呈现了游戏市场的结构与演化规律。")
add_body(
    "通过分析可以得到以下主要结论：第一，北美是全球最大的游戏市场，贡献约 49.1% 的"
    "全球销量；第二，出版市场集中度较高，任天堂、艺电等头部厂商占据主要份额；第三，"
    "平台与射击类游戏的平均单款销量最高，动作与体育类则在产出规模上长期领先；第四，"
    "1994 年至 2008 年是游戏产业的高速增长期，主流类型随时间发生了明显的代际更替；"
    "第五，跨时代畅销作品普遍依托马里奥、宝可梦、塞尔达、GTA、使命召唤等经典 IP 的"
    "系列化运营。")

add_h2("9.2 不足与展望")
add_body(
    "受限于数据集与实验环境，本系统仍存在一些可改进之处。首先，数据集时间覆盖不完整，"
    "2017 年之后记录缺失，难以反映近年移动游戏与跨平台发行的最新格局；其次，当前分析"
    "以离线批量统计为主，尚未充分利用 Flink 的事件时间、状态管理与实时计算能力，后续"
    "可以接入流式数据源，构建实时销量监控与榜单更新应用；再次，分析维度以销量与类型"
    "为主，后续可结合玩家评价、在线时长、退款率等更多维度，开展更细粒度的用户与商品"
    "分析。")
add_body(
    "在工程化方向上，后续可以进一步引入数据仓库分层、维度建模与调度编排，将预处理、"
    "计算与可视化纳入统一的大数据平台流程；也可以补充单元测试与数据质量监控，提升"
    "统计结果的可靠性。通过本次作业，完整贯通了大数据计算引擎在真实业务场景中的"
    "应用流程，加深了对 Flink 编程模型、分布式数据处理范式与数据可视化方法的理解，"
    "也为后续从事实时计算、数据仓库与数据分析相关工作打下了基础。")
add_body(
    "从教学与实践角度看，本案例的价值在于将抽象的分布式算子映射为可理解的业务问题："
    "平台与出版商统计对应分组求和，类型平均销量对应分组求均值，年度冠军对应分组取最大，"
    "头部榜单对应堆排序 TopN。通过把每一类算子与一个具体分析目标相对应，可以更直观地"
    "理解 Flink 程序“做什么”与“怎么做”之间的关系；而 Python 预处理与可视化环节则"
    "补齐了数据工程中“数据进得来、结果看得见”的两端，使整个分析闭环完整、可复现。")

# ==================== 参考文献 ====================
add_h1("参考文献")
refs = [
    "[1] Apache Flink. Flink 1.17 Documentation[EB/OL]. (2023)[2026-11-19]. "
    "https://nightlies.apache.org/flink/flink-docs-release-1.17/.",
    "[2] Apache Flink. DataStream API Programming Guide[EB/OL]. (2023)[2026-11-19]. "
    "https://nightlies.apache.org/flink/flink-docs-release-1.17/docs/dev/datastream/overview/.",
    "[3] Apache Hadoop. Hadoop 3.3.5 Documentation[EB/OL]. (2023)[2026-11-19]. "
    "https://hadoop.apache.org/docs/r3.3.5/.",
    "[4] The pandas development team. pandas Documentation[EB/OL]. [2026-11-19]. "
    "https://pandas.pydata.org/docs/.",
    "[5] The matplotlib development team. matplotlib Documentation[EB/OL]. [2026-11-19]. "
    "https://matplotlib.org/stable/.",
    "[6] GregorUT. Video Game Sales[DB/OL]. Kaggle, [2026-11-19]. "
    "https://www.kaggle.com/datasets/gregorut/videogamesales.",
]
for r in refs:
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(r)
    _set_run(run, size=10.5)

# ==================== 附录 ====================
add_h1("附录 A  Flink 工程源码文件清单")
add_table(
    ["源码文件", "职责"],
    [
        ["VgSalesAnalysisJob.java", "主作业入口，组装八项分析任务并提交执行"],
        ["model/GameSales.java", "游戏销量记录 POJO，对应 11 个原始字段"],
        ["util/GameSalesParser.java", "文本行到 GameSales 的解析器，过滤脏数据"],
        ["function/TopNProcessFunction.java", "单地区 TopN 小顶堆处理函数"],
        ["function/TopNProcessFunction_Global.java", "全球 TopN 处理函数，保留分地区销量"],
        ["pom.xml", "Maven 依赖、编译与打包配置"],
    ],
    widths=[6.5, 8.5],
)

add_h1("附录 B  Python 脚本清单")
add_table(
    ["脚本文件", "职责"],
    [
        ["analysis/preprocess.py", "数据探查、缺失值/重复值清洗、类型转换与结果写出"],
        ["analysis/run_analysis.py", "按 Flink 任务口径复现八项统计，输出结果 CSV"],
        ["analysis/visualize.py", "读取结果 CSV，绘制柱状/环形/折线/气泡/堆叠/散点/饼图/词云"],
        ["analysis/make_architecture.py", "绘制系统总体技术架构图"],
    ],
    widths=[6.5, 8.5],
)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
doc.save(OUT)
print("报告已生成：", OUT)
