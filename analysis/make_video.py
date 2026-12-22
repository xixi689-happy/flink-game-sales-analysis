# -*- coding: utf-8 -*-
"""
生成作品演示视频：将项目概览、架构、预处理、Flink 任务与分析图表串成幻灯片 MP4。
"""
import os
import subprocess
from PIL import Image, ImageDraw, ImageFont

BASE = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.join(BASE, "..")
CHART = os.path.join(PROJECT, "charts")
FRAMES = os.path.join(PROJECT, "video", "frames")
os.makedirs(FRAMES, exist_ok=True)

W, H = 1920, 1080


def _rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


BG = _rgb("#F7F8FA")
DARK = _rgb("#1F2D3D")
BLUE = _rgb("#2E5EAA")
GRAY = _rgb("#5A6675")
LIGHT = _rgb("#D9E2F3")

FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FONT_B = "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc"


def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)


def base_slide():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 14], fill=BLUE)
    return img, d


def text_center(d, cx, y, text, fnt, fill=DARK):
    bb = d.textbbox((0, 0), text, font=fnt)
    w = bb[2] - bb[0]
    d.text((cx - w / 2, y), text, font=fnt, fill=fill)


def save(img, idx):
    img.save(os.path.join(FRAMES, f"frame_{idx:03d}.png"))


# ---------- S1 封面 ----------
img, d = base_slide()
text_center(d, W / 2, 330, "基于 Flink 的电子游戏数据处理与分析", font(64, True), BLUE)
text_center(d, W / 2, 470, "《新一代大数据计算引擎》大作业 · 作品演示", font(34), GRAY)
d.rectangle([W / 2 - 220, 560, W / 2 + 220, 566], fill=LIGHT)
text_center(d, W / 2, 640, "数据获取  →  预处理  →  HDFS  →  Flink 分布式分析  →  可视化",
            font(28), DARK)
save(img, 1)

# ---------- S2 项目概览 ----------
img, d = base_slide()
d.text((120, 90), "项目概览", font=font(44, True), fill=BLUE)
points = [
    "• 数据集：Video Game Sales，原始 16,598 条游戏销量记录，覆盖 31 个平台、12 种类型",
    "• 预处理：Python + pandas 完成缺失值 / 重复值清洗、类型转换与格式统一",
    "• 分布式存储：清洗结果写入 Hadoop HDFS，供 Flink 作业共享读取",
    "• 分布式分析：Java + Flink 1.17 DataStream API 实现八项统计任务",
    "• 可视化：matplotlib / wordcloud 输出柱状、环形、折线、气泡、堆叠、散点、饼图与词云",
]
y = 230
for p in points:
    d.text((150, y), p, font=font(30), fill=DARK)
    y += 110
save(img, 2)

# ---------- S3 架构图 ----------
img, d = base_slide()
d.text((120, 70), "系统总体技术架构", font=font(40, True), fill=BLUE)
arch = Image.open(os.path.join(CHART, "00_architecture.png")).convert("RGB")
arch.thumbnail((1560, 720))
img.paste(arch, ((W - arch.width) // 2, 170))
save(img, 3)

# ---------- S4 预处理结果 ----------
img, d = base_slide()
d.text((120, 90), "数据预处理", font=font(44, True), fill=BLUE)
stats = [
    ("原始记录", "16,598 条"),
    ("剔除空值记录", "307 条"),
    ("清洗后有效记录", "16,291 条"),
    ("分隔符", "竖线 “|”"),
]
x = 150
for name, val in stats:
    d.rounded_rectangle([x, 260, x + 380, 470], 24, fill="white", outline=LIGHT, width=3)
    text_center(d, x + 190, 300, name, font(28), GRAY)
    text_center(d, x + 190, 370, val, font(40, True), BLUE)
    x += 430
d.text((150, 580), "流程：读取原始 CSV → 去重 → 删除空值记录 → Year 转整数 → 按全球销量排序刷新排名 → 写出清洗文件",
       font=font(26), fill=DARK)
save(img, 4)

# ---------- S5 八项任务 ----------
img, d = base_slide()
d.text((120, 80), "Flink 八项统计分析任务", font=font(40, True), fill=BLUE)
tasks = [
    "1. 各平台游戏数量与总销售额",
    "2. 各出版商游戏数量与总销售额",
    "3. 各类型游戏数量与平均销售额",
    "4. 每年游戏数量与总销售额",
    "5. 每年数量最多的游戏类型及数量",
    "6. 北美 / 欧洲 / 日本 / 全球销量 Top10",
    "7. 各地区总销售额",
    "8. 每年全球销量最高的游戏（年度冠军）",
]
for i, t in enumerate(tasks):
    col = 0 if i < 4 else 1
    row = i if i < 4 else i - 4
    xx = 160 + col * 880
    yy = 230 + row * 160
    d.rounded_rectangle([xx, yy, xx + 800, yy + 110], 18, fill="white", outline=LIGHT, width=2)
    d.text((xx + 30, yy + 32), t, font=font(28), fill=DARK)
save(img, 5)

# ---------- S6-S15 图表页 ----------
charts = [
    ("01_platform_share.png", "图1 各平台全球销售额市场份额",
     "PS2、X360、PS3、Wii、DS 构成第一梯队，PS2 份额约 14.0%。"),
    ("02_publisher_top50.png", "图2 销售额排名前 50 的出版商",
     "任天堂 1784.43M 居首，艺电 1093.39M 次之，头部集中度较高。"),
    ("03_genre_count_donut.png", "图3 各游戏类型数量占比",
     "动作类数量最多（3251 款），体育、杂项、角色扮演紧随其后。"),
    ("04_genre_avg_bar.png", "图4 各类型平均销售额对比",
     "平台、射击类平均单款销量最高；冒险类平均销售额最低。"),
    ("05_year_trend_line.png", "图5 年度游戏数量与销售额趋势",
     "1994—2008 年为产业高速增长期，2010 年后数量回落但仍处高位。"),
    ("06_yearly_genre_bubble.png", "图6 主流游戏类型演化",
     "早期平台/格斗/益智为主，后期动作、体育长期占据主流。"),
    ("07_global_top10_stack.png", "图7 全球 Top10 分地区销售额",
     "北美贡献最高销量；任天堂系作品全球表现突出。"),
    ("08_region_top10_scatter.png", "图8 三地区 Top10 类型分布",
     "北美类型分布广；日本榜单相对集中于角色扮演类。"),
    ("09_region_pie.png", "图9 全球各地区销售额占比",
     "北美约 49.1%，欧洲 27.3%，日本 14.6%，其他地区 9.0%。"),
    ("10_champion_wordcloud.png", "图10 年度冠军游戏名称词云",
     "Mario、Pokemon、Wii、Zelda、GTA、CoD 等经典 IP 高频出现。"),
]
idx = 6
for fname, title, note in charts:
    img, d = base_slide()
    d.text((120, 60), title, font=font(36, True), fill=BLUE)
    chart = Image.open(os.path.join(CHART, fname)).convert("RGB")
    chart.thumbnail((1500, 700))
    img.paste(chart, ((W - chart.width) // 2, 150))
    text_center(d, W / 2, 930, note, font(26), GRAY)
    save(img, idx)
    idx += 1

# ---------- S16 结论 ----------
img, d = base_slide()
d.text((120, 90), "主要分析结论", font=font(44, True), fill=BLUE)
concl = [
    "• 北美是全球最大游戏市场，贡献约 49.1% 的全球销量；欧洲、日本为重要区域市场。",
    "• 出版市场集中度高，任天堂、艺电等头部厂商占据主要份额。",
    "• 平台、射击类单款吸金能力最强；动作、体育类产出规模长期领先。",
    "• 主流类型随时间发生代际更替，动作与体育始终保持高人气。",
    "• 跨时代畅销作品依托马里奥、宝可梦、塞尔达、GTA、使命召唤等经典 IP 系列化运营。",
]
y = 250
for c in concl:
    d.text((150, y), c, font=font(29), fill=DARK)
    y += 110
save(img, 16)

# ---------- S17 结束页 ----------
img, d = base_slide()
text_center(d, W / 2, 440, "谢谢观看", font(60, True), BLUE)
text_center(d, W / 2, 560, "基于 Flink 的电子游戏数据处理与分析", font(30), GRAY)
save(img, 17)

# ---------- ffmpeg 合成 ----------
out_video = os.path.join(PROJECT, "video", "作品演示视频.mp4")
cmd = [
    "ffmpeg", "-y", "-framerate", "1/3",
    "-i", os.path.join(FRAMES, "frame_%03d.png"),
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30",
    "-vf", "fade=t=in:st=0:d=0.6,fade=t=out:st=50:d=0.8",
    out_video,
]
subprocess.run(cmd, check=True)
print("演示视频已生成：", out_video)
