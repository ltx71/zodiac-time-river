# -*- coding: utf-8 -*-
"""《十二生肖·灵兽星河》10 页参赛提案 PPT 生成器。
运行：python tools/make_ppt.py
作者：罗天祥 | 版权：© 2026 罗天祥
"""
from __future__ import print_function

import os
import math

import numpy as np
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt
from pptx.oxml.xmlchemy import OxmlElement

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PREVIEW = os.path.join(ROOT, "preview")
PPT_DIR = os.path.join(ROOT, "ppt")
if not os.path.isdir(PPT_DIR):
    os.makedirs(PPT_DIR)

SW, SH = 13.333, 7.5
INK = RGBColor(0x0C, 0x0A, 0x09)
INK2 = RGBColor(0x15, 0x11, 0x0E)
PAPER = RGBColor(0xF3, 0xE7, 0xD1)
PAPER_DIM = RGBColor(0xCB, 0xBD, 0xA8)
GOLD = RGBColor(0xD3, 0xAD, 0x66)
GOLD_PALE = RGBColor(0xF0, 0xDC, 0xA8)
CINNABAR = RGBColor(0xC5, 0x3B, 0x2D)
CINNABAR_LIGHT = RGBColor(0xE0, 0x52, 0x3F)
MUTED = RGBColor(0x9A, 0x8F, 0x80)
DIM = RGBColor(0x70, 0x66, 0x59)
LINE = RGBColor(0x3A, 0x2D, 0x20)
WHITE = RGBColor(0xFF, 0xF8, 0xEC)

ANIMALS = [
    ("鼠", "子", 0x8D, 0xB7, 0xC9), ("牛", "丑", 0xC3, 0xA0, 0x6A),
    ("虎", "寅", 0xE0, 0x8A, 0x4B), ("兔", "卯", 0xD9, 0xB8, 0xC8),
    ("龙", "辰", 0xE4, 0xC4, 0x77), ("蛇", "巳", 0x7F, 0xA3, 0x8B),
    ("马", "午", 0xD6, 0x5B, 0x43), ("羊", "未", 0xCD, 0xB7, 0x8C),
    ("猴", "申", 0xB5, 0x94, 0x70), ("鸡", "酉", 0xD5, 0x8B, 0x68),
    ("狗", "戌", 0xB0, 0x9A, 0x75), ("猪", "亥", 0xD5, 0x9A, 0x9D),
]


def rgb(hex_or_tuple):
    if isinstance(hex_or_tuple, tuple):
        return RGBColor(*hex_or_tuple)
    return RGBColor(hex_or_tuple[0], hex_or_tuple[1], hex_or_tuple[2])


def make_background():
    """生成一张原创星图背景，避免任何第三方图片素材。"""
    w, h = 1920, 1080
    y, x = np.mgrid[0:h, 0:w]
    base = np.zeros((h, w, 3), dtype=np.float32)
    base[:, :, 0] = 12
    base[:, :, 1] = 10
    base[:, :, 2] = 9

    def glow(cx, cy, radius, color, strength):
        dist = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
        falloff = np.clip(1 - dist / radius, 0, 1) ** 2.2
        for i in range(3):
            base[:, :, i] += falloff * color[i] * strength

    glow(1580, -80, 900, (110, 30, 20), 0.55)
    glow(90, 1030, 760, (80, 62, 30), 0.38)
    glow(1150, 560, 640, (40, 18, 12), 0.26)

    rng = np.random.default_rng(20261203)
    stars = rng.random((90, 2))
    for sx, sy in stars:
        px, py = int(sx * w), int(sy * h)
        base[max(0, py - 1):py + 2, max(0, px - 1):px + 2, :] += rng.uniform(18, 62)

    grain = rng.normal(0, 3.1, (h, w, 1))
    base = np.clip(base + grain, 0, 255).astype(np.uint8)
    img = Image.fromarray(base, "RGB")
    # 轻微暗角
    vignette = Image.new("L", (w, h), 0)
    vd = np.clip(1 - np.sqrt(((x - w / 2) / (w * .68)) ** 2 + ((y - h / 2) / (h * .68)) ** 2), 0, 1)
    arr = (np.clip((1 - vd) * 70, 0, 60)).astype(np.uint8)
    vignette = Image.fromarray(arr, "L")
    black = Image.new("RGB", (w, h), (6, 5, 4))
    img = Image.composite(black, img, vignette)
    out = os.path.join(PREVIEW, "ppt-background.png")
    img.save(out, quality=92)
    return out


def set_run_font(run, size=14, color=PAPER, font="Microsoft YaHei", bold=False, italic=False):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    run.font.name = font
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = OxmlElement(tag)
            rPr.append(el)
        el.set("typeface", font)


def add_text(slide, text, x, y, w, h, size=14, color=PAPER, font="Microsoft YaHei",
             bold=False, align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, spacing=1.18,
             space_after=0, margin=0):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin)
    tf.margin_bottom = Inches(margin)
    tf.vertical_anchor = valign
    lines = text.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = spacing
        p.space_after = Pt(space_after)
        run = p.add_run()
        run.text = line
        set_run_font(run, size=size, color=color, font=font, bold=bold)
    return box


def add_rect(slide, x, y, w, h, fill=None, line=None, line_width=0.8, shape=MSO_SHAPE.RECTANGLE):
    sp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill is None:
        sp.fill.background()
    else:
        sp.fill.solid()
        sp.fill.fore_color.rgb = fill
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line
        sp.line.width = Pt(line_width)
    sp.shadow.inherit = False
    return sp


def add_line(slide, x1, y1, x2, y2, color=LINE, width=0.7):
    from pptx.enum.shapes import MSO_CONNECTOR
    line = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    line.line.color.rgb = color
    line.line.width = Pt(width)


def add_pic_cover(slide, path, x, y, w, h, focus="center", border=True):
    if not os.path.exists(path):
        add_rect(slide, x, y, w, h, fill=INK2, line=LINE)
        add_text(slide, "截图缺失", x + 0.2, y + 0.2, w - 0.4, 0.4, size=11, color=MUTED)
        return None
    iw, ih = Image.open(path).size
    r = iw / float(ih)
    target = w / float(h)
    pic = slide.shapes.add_picture(path, Inches(x), Inches(y), width=Inches(w), height=Inches(h))
    if r > target:
        total = 1 - target / r
        if focus == "left":
            pic.crop_left, pic.crop_right = 0.0, total
        elif focus == "right":
            pic.crop_left, pic.crop_right = total, 0.0
        else:
            pic.crop_left = pic.crop_right = total / 2
    elif r < target:
        total = 1 - r / target
        if focus == "top":
            pic.crop_top, pic.crop_bottom = 0.0, total
        elif focus == "bottom":
            pic.crop_top, pic.crop_bottom = total, 0.0
        else:
            pic.crop_top = pic.crop_bottom = total / 2
    if border:
        add_rect(slide, x, y, w, h, fill=None, line=RGBColor(0x4A, 0x38, 0x24), line_width=0.8)
    return pic


def add_header(slide, index, section):
    add_text(slide, "十二生肖 · 灵兽星河", 0.55, 0.24, 3.2, 0.25, size=8, color=GOLD, font="Microsoft YaHei")
    add_text(slide, section, 0.55, 0.43, 5.6, 0.2, size=7, color=DIM, font="Georgia")
    add_text(slide, "%02d" % index, 12.35, 0.25, 0.45, 0.25, size=9, color=GOLD, font="Georgia", align=PP_ALIGN.RIGHT)
    add_line(slide, 0.55, 0.68, 12.78, 0.68, color=LINE, width=0.55)


def add_footer(slide, index, dark=True):
    add_line(slide, 0.55, 7.12, 12.78, 7.12, color=LINE, width=0.45)
    add_text(slide, "© 2026 罗天祥 · 保留所有权利 · 小组署名：罗天祥、张绍康", 0.55, 7.17, 7.8, 0.2, size=7, color=DIM)
    add_text(slide, "十二生肖 · 灵兽星河  /  %02d" % index, 10.0, 7.17, 2.78, 0.2, size=7, color=DIM, align=PP_ALIGN.RIGHT)


def add_kicker(slide, text, x, y, color=GOLD):
    add_text(slide, text, x, y, 8.5, 0.25, size=8, color=color, font="Microsoft YaHei")


def add_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def build():
    bg_path = make_background()
    prs = Presentation()
    prs.slide_width = Inches(SW)
    prs.slide_height = Inches(SH)
    blank = prs.slide_layouts[6]

    def new_slide():
        s = prs.slides.add_slide(blank)
        s.shapes.add_picture(bg_path, 0, 0, width=Inches(SW), height=Inches(SH))
        return s

    # ================= 01 封面 =================
    s = new_slide()
    add_rect(s, 0, 0, SW, SH, fill=None, line=RGBColor(0x38, 0x2A, 0x1C), line_width=0.8)
    add_text(s, "2026 · 中国传统文化数字展  /  网页设计竞赛提案", 0.72, 0.62, 7.0, 0.3, size=9, color=GOLD)
    add_text(s, "十二生肖", 0.66, 1.18, 6.7, 1.25, size=58, color=PAPER, font="KaiTi")
    add_text(s, "灵兽星河", 0.72, 2.4, 5.8, 0.9, size=44, color=GOLD, font="KaiTi")
    add_line(s, 0.75, 3.45, 5.7, 3.45, color=CINNABAR, width=1.2)
    add_text(s, "让十二只生肖动物重新醒来。", 0.75, 3.64, 5.6, 0.45, size=20, color=PAPER, font="KaiTi")
    add_text(s, "22 个页面  ·  12 个独立生肖页  ·  6 类互动  ·  全平台离线可用", 0.75, 4.22, 6.4, 0.3, size=10, color=MUTED)
    add_text(s, "从“年份标签”到“文化漫游”：\n一场可以走进去的生肖数字展。", 0.75, 4.66, 5.8, 0.7, size=11, color=PAPER_DIM, spacing=1.35)
    add_text(s, "罗天祥  ·  张绍康", 0.75, 5.94, 4.5, 0.4, size=14, color=GOLD_PALE, font="KaiTi")
    add_text(s, "项目统筹 / 视觉 / 前端 / 文案 / 演示：罗天祥", 0.75, 6.34, 5.5, 0.25, size=8, color=MUTED)
    add_text(s, "© 2026 罗天祥。保留所有权利。", 0.75, 6.9, 5.0, 0.22, size=7, color=DIM)

    cx, cy, radius = 9.85, 3.78, 2.05
    add_rect(s, cx - 2.55, cy - 2.55, 5.1, 5.1, fill=None, line=RGBColor(0x4A, 0x38, 0x24), line_width=0.7, shape=MSO_SHAPE.OVAL)
    add_rect(s, cx - 2.05, cy - 2.05, 4.1, 4.1, fill=None, line=RGBColor(0x42, 0x30, 0x1E), line_width=0.7, shape=MSO_SHAPE.OVAL)
    add_rect(s, cx - 1.25, cy - 1.25, 2.5, 2.5, fill=RGBColor(0x1C, 0x0E, 0x0A), line=RGBColor(0x6B, 0x2C, 0x20), line_width=0.9, shape=MSO_SHAPE.OVAL)
    add_text(s, "肖", cx - 0.55, cy - 0.72, 1.1, 1.1, size=48, color=GOLD_PALE, font="KaiTi", align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_text(s, "THE TWELVE ZODIAC", cx - 1.1, cy + 1.15, 2.2, 0.2, size=7, color=GOLD, font="Georgia", align=PP_ALIGN.CENTER)
    for i, (name, branch, r0, g0, b0) in enumerate(ANIMALS):
        angle = math.radians(i * 30 - 90)
        px = cx + radius * math.cos(angle) - 0.3
        py = cy + radius * math.sin(angle) - 0.3
        add_rect(s, px, py, 0.6, 0.6, fill=RGBColor(0x14, 0x10, 0x0D), line=RGBColor(r0, g0, b0), line_width=0.9, shape=MSO_SHAPE.OVAL)
        add_text(s, name, px + 0.06, py + 0.08, 0.48, 0.3, size=16, color=rgb((r0, g0, b0)), font="KaiTi", align=PP_ALIGN.CENTER)
        add_text(s, branch, px + 0.08, py + 0.39, 0.44, 0.15, size=6, color=rgb((r0, g0, b0)), align=PP_ALIGN.CENTER)
    add_text(s, "十二只生灵  /  十二扇门", 9.3, 6.55, 4.0, 0.25, size=8, color=GOLD, align=PP_ALIGN.CENTER)
    add_notes(s, "开场只讲一件事：这不是一个生肖年份查询工具，而是一场以十二只动物为主角的数字文化漫游。22 个页面、12 个独立生肖页、6 类互动，全部离线可用。")

    # ================= 02 命题 =================
    s = new_slide()
    add_header(s, 2, "PROBLEM / 命题洞察")
    add_kicker(s, "PROBLEM / 命题洞察", 0.55, 0.92)
    add_text(s, "我们不缺生肖知识，\n缺的是一次愿意停下来的相遇。", 0.55, 1.28, 11.8, 1.45, size=31, color=PAPER, font="KaiTi", spacing=1.3)
    add_text(s, "十二生肖，又称属相：鼠、牛、虎、兔、龙、蛇、马、羊、猴、鸡、狗、猪。\n它对应的不只是年份，还有动物性格、民间故事、成语、器物与生活记忆。", 0.58, 2.92, 11.3, 0.75, size=11, color=PAPER_DIM, spacing=1.5)
    cards = [
        ("01", "被标签化", "生肖常被压缩成出生年份与运势标签，\n动物本身的性格、故事与审美被忽略。"),
        ("02", "被碎片化", "知识散落在成语、年俗、文物与传说里，\n缺少一条可以自然走动的路径。"),
        ("03", "缺少参与感", "年轻观众想要可点、可玩、可收藏、\n可带走的展览，而不是单向阅读。"),
    ]
    for i, (no, title, body) in enumerate(cards):
        x = 0.55 + i * 4.13
        add_rect(s, x, 3.95, 3.85, 2.55, fill=RGBColor(0x14, 0x10, 0x0D), line=LINE, line_width=0.7)
        add_text(s, no, x + 0.28, 4.14, 0.5, 0.3, size=10, color=CINNABAR_LIGHT, font="Georgia")
        add_text(s, title, x + 0.28, 4.55, 3.2, 0.4, size=20, color=GOLD_PALE, font="KaiTi")
        add_text(s, body, x + 0.28, 5.1, 3.25, 1.1, size=9.5, color=MUTED, spacing=1.5)
    add_text(s, "从“知识展示”到“文化漫游”  /  从“读完”到“带走”", 0.55, 6.72, 10.0, 0.25, size=9, color=GOLD)
    add_footer(s, 2)
    add_notes(s, "三个洞察：标签化、碎片化、缺少参与感。我们的设计目标不是再做一个生肖百科，而是设计一条让观众愿意停留、可以参与、最后能带走纪念物的路径。")

    # ================= 03 概念 =================
    s = new_slide()
    add_header(s, 3, "CONCEPT / 创意概念")
    add_kicker(s, "CONCEPT / 让十二只动物重新醒来", 0.55, 0.92)
    add_text(s, "把生肖放回\n它自己的故事里。", 0.55, 1.3, 5.2, 1.45, size=34, color=PAPER, font="KaiTi", spacing=1.25)
    add_text(s, "不是十二种命运，是十二只生灵的文化想象。", 0.58, 2.85, 5.5, 0.35, size=12, color=GOLD)
    add_text(s, "我们让动物成为绝对主角：一只动物，一个独立页面，一枚原创线描徽记，一段传说、三则成语、一句今日灵感。时辰、地支与五行退到第二层，成为动物身上的文化刻度。", 0.58, 3.3, 5.45, 1.35, size=10.5, color=MUTED, spacing=1.55)
    principles = [
        ("动物先行", "视觉中心是动物，不是年份与命理"),
        ("一肖一页", "12 个独立 URL，形成真正的分层漫游"),
        ("星图暗线", "十二时辰/地支作为轻量文化坐标"),
    ]
    for i, (a, b) in enumerate(principles):
        y = 4.95 + i * 0.58
        add_rect(s, 0.58, y + 0.08, 0.12, 0.12, fill=CINNABAR)
        add_text(s, a + "  /  " + b, 0.85, y, 5.0, 0.3, size=10, color=PAPER_DIM)
    add_pic_cover(s, os.path.join(PREVIEW, "animal-rat-desktop.png"), 6.65, 1.02, 6.05, 4.0, focus="center")
    add_rect(s, 6.65, 5.1, 6.05, 1.18, fill=RGBColor(0x14, 0x10, 0x0D), line=LINE, line_width=0.6)
    add_text(s, "“鼠是十二生肖的开篇。它机敏、记路，也懂得在狭缝里为自己留退路。”", 6.92, 5.27, 5.5, 0.3, size=9.5, color=GOLD_PALE, font="KaiTi")
    add_text(s, "详情页把徽记、素材、性格光谱与故事放在同一个叙事场里；交互不是装饰，是让观众“进入”动物的方式。", 6.92, 5.64, 5.45, 0.45, size=8, color=MUTED, spacing=1.35)
    add_footer(s, 3)
    add_notes(s, "创意概念一句话：把生肖放回它自己的故事里。三原则是动物先行、一肖一页、星图暗线。时辰不是主角，只是地图上的刻度。")

    # ================= 04 视觉 =================
    s = new_slide()
    add_header(s, 4, "VISUAL SYSTEM / 视觉系统")
    add_kicker(s, "VISUAL SYSTEM / 星图 × 剪纸 × 印章", 0.55, 0.92)
    add_text(s, "让传统，\n长出当代的皮肤。", 0.55, 1.28, 5.2, 1.4, size=33, color=PAPER, font="KaiTi", spacing=1.25)
    add_text(s, "深墨夜空托住十二只动物，朱砂提供年节温度，鎏金负责星线与仪式感；标题用楷体，正文用黑体，既像书写，也像展览。", 0.58, 2.78, 5.2, 0.85, size=10, color=MUTED, spacing=1.5)
    palette = [("玄墨", INK, "背景"), ("朱砂", CINNABAR, "印章"), ("鎏金", GOLD, "星线"), ("宣纸", PAPER, "正文"), ("青玉", RGBColor(0x6F, 0x8C, 0x78), "点缀")]
    for i, (name, color, usage) in enumerate(palette):
        x = 0.58 + i * 1.02
        add_rect(s, x, 3.95, 0.82, 0.72, fill=color, line=RGBColor(0x40, 0x35, 0x28), line_width=0.6)
        add_text(s, name, x - 0.02, 4.78, 0.9, 0.22, size=8, color=PAPER_DIM)
        add_text(s, usage, x - 0.02, 5.03, 0.9, 0.2, size=6.5, color=DIM)
    add_text(s, "12 枚原创 SVG 线描徽记", 0.58, 5.55, 4.5, 0.35, size=13, color=GOLD_PALE, font="KaiTi")
    add_text(s, "鼠耳与尾、牛角、虎纹、兔耳、龙角、蛇身、马鬃、羊角、猴脸、鸡冠、狗耳、猪鼻——每只动物只保留最有辨识度的轮廓。全部由手工 SVG 路径编写，不使用第三方图库。", 0.58, 5.9, 5.1, 0.85, size=8.5, color=MUTED, spacing=1.5)
    add_pic_cover(s, os.path.join(PREVIEW, "emblems-v3.png"), 6.2, 1.0, 6.5, 5.3, focus="center")
    add_text(s, "原创徽记 · 统一圆环 · 独立强调色", 6.55, 6.47, 5.8, 0.25, size=8, color=GOLD, align=PP_ALIGN.CENTER)
    add_footer(s, 4)
    add_notes(s, "视觉不是把传统元素堆上去，而是建立一个可以复用的系统：深墨、朱砂、鎏金、宣纸、青玉五色，楷体标题加黑体正文，十二枚同一语法下的动物徽记。所有图形原创。")

    # ================= 05 架构 =================
    s = new_slide()
    add_header(s, 5, "ARCHITECTURE / 信息架构")
    add_kicker(s, "ARCHITECTURE / 一座可以走的园林", 0.55, 0.92)
    add_text(s, "不是一页长图，\n是 22 个可以抵达的现场。", 0.55, 1.28, 7.0, 1.35, size=31, color=PAPER, font="KaiTi", spacing=1.3)
    add_text(s, "首页建立世界观，图谱负责分流，12 个独立详情页承担深度；源流、文化、试炼、合肖与集印册负责延长停留。每一层都能被超链接自然抵达。", 0.58, 2.85, 7.0, 0.8, size=10, color=MUTED, spacing=1.5)
    # 架构图
    add_rect(s, 0.62, 3.86, 2.15, 0.62, fill=RGBColor(0x24, 0x12, 0x0E), line=CINNABAR, line_width=0.8)
    add_text(s, "首页 · 星盘", 0.75, 3.98, 1.9, 0.3, size=11, color=GOLD_PALE, font="KaiTi")
    add_text(s, "入口 / 寻肖", 0.75, 4.25, 1.9, 0.2, size=7, color=MUTED)
    add_line(s, 2.77, 4.17, 3.35, 4.17, color=LINE)
    add_rect(s, 3.4, 3.55, 2.35, 0.58, fill=INK2, line=LINE)
    add_text(s, "生肖图谱", 3.55, 3.65, 2.0, 0.3, size=11, color=PAPER, font="KaiTi")
    add_text(s, "四季 / 地支导航", 3.55, 3.91, 2.0, 0.2, size=7, color=MUTED)
    add_rect(s, 3.4, 4.22, 2.35, 0.58, fill=INK2, line=LINE)
    add_text(s, "生肖源流", 3.55, 4.32, 2.0, 0.3, size=11, color=PAPER, font="KaiTi")
    add_text(s, "时间轴 / 世界传播", 3.55, 4.58, 2.0, 0.2, size=7, color=MUTED)
    add_rect(s, 3.4, 4.89, 2.35, 0.58, fill=INK2, line=LINE)
    add_text(s, "文化生活", 3.55, 4.99, 2.0, 0.3, size=11, color=PAPER, font="KaiTi")
    add_text(s, "六个切片 / 翻牌", 3.55, 5.25, 2.0, 0.2, size=7, color=MUTED)
    add_line(s, 5.75, 4.17, 6.2, 4.17, color=LINE)
    add_rect(s, 6.25, 3.55, 3.1, 1.92, fill=RGBColor(0x16, 0x11, 0x0D), line=RGBColor(0x4A, 0x38, 0x24))
    add_text(s, "12 个生肖详情页", 6.45, 3.74, 2.7, 0.3, size=12, color=GOLD_PALE, font="KaiTi")
    add_text(s, "鼠 牛 虎 兔 龙 蛇\n马 羊 猴 鸡 狗 猪", 6.45, 4.15, 2.65, 0.75, size=14, color=PAPER, font="KaiTi", spacing=1.55)
    add_text(s, "独立 URL / 上一肖下一肖 / 集印", 6.45, 5.02, 2.7, 0.2, size=7, color=MUTED)
    for i, (char, label) in enumerate([("问", "生肖试炼"), ("合", "合肖盘"), ("印", "集印册"), ("源", "关于/来源")]):
        x = 6.25 + (i % 2) * 1.6
        y = 5.62 + (i // 2) * 0.52
        add_rect(s, x, y, 1.46, 0.4, fill=INK2, line=LINE)
        add_text(s, char + "  " + label, x + 0.1, y + 0.08, 1.3, 0.25, size=8, color=PAPER_DIM)
    add_text(s, "22", 10.1, 2.2, 1.1, 1.0, size=64, color=RGBColor(0x38, 0x25, 0x19), font="Georgia", align=PP_ALIGN.RIGHT)
    add_text(s, "个可直接访问页面", 10.2, 3.18, 2.4, 0.25, size=8, color=GOLD, align=PP_ALIGN.RIGHT)
    add_text(s, "12", 10.1, 3.75, 1.1, 0.9, size=52, color=RGBColor(0x38, 0x25, 0x19), font="Georgia", align=PP_ALIGN.RIGHT)
    add_text(s, "个独立生肖详情页", 10.2, 4.6, 2.4, 0.25, size=8, color=GOLD, align=PP_ALIGN.RIGHT)
    add_text(s, "687", 10.0, 5.1, 1.2, 0.8, size=40, color=RGBColor(0x38, 0x25, 0x19), font="Georgia", align=PP_ALIGN.RIGHT)
    add_text(s, "条内部超链接", 10.2, 5.78, 2.4, 0.25, size=8, color=GOLD, align=PP_ALIGN.RIGHT)
    add_footer(s, 5)
    add_notes(s, "信息架构的关键词是“分层”：首页不承担知识密度，图谱负责分流，12 个详情页承担核心内容，互动页负责延长停留。22 个页面、687 条内部链接，形成一张自然可走的网络。")

    # ================= 06 核心页面 =================
    s = new_slide()
    add_header(s, 6, "CORE PAGES / 核心页面")
    add_kicker(s, "CORE PAGES / 一肖一页，动物成为主角", 0.55, 0.92)
    add_text(s, "首页给世界观，\n详情页给一个完整的它。", 0.55, 1.26, 7.2, 1.25, size=30, color=PAPER, font="KaiTi", spacing=1.3)
    add_text(s, "首页星盘可点击进入任意生肖；详情页用大幅徽记、地支水印、性格光谱、传说、成语与关系网，构成一只动物的完整肖像。", 0.58, 2.7, 7.0, 0.55, size=9.5, color=MUTED)
    add_rect(s, 0.58, 3.45, 7.25, 3.28, fill=RGBColor(0x14, 0x10, 0x0D), line=LINE)
    add_pic_cover(s, os.path.join(PREVIEW, "home-desktop.png"), 0.66, 3.53, 7.09, 3.12, focus="top")
    add_text(s, "01  首页 · 星盘与漫游入口", 0.68, 6.74, 5.0, 0.2, size=8, color=GOLD)
    add_rect(s, 8.12, 3.45, 4.55, 3.28, fill=RGBColor(0x14, 0x10, 0x0D), line=LINE)
    add_pic_cover(s, os.path.join(PREVIEW, "animal-rat-desktop.png"), 8.2, 3.53, 4.39, 3.12, focus="top")
    add_text(s, "02  鼠 · 独立详情页", 8.2, 6.74, 4.3, 0.2, size=8, color=GOLD)
    add_footer(s, 6)
    add_notes(s, "左边是首页，负责世界观与入口；右边是鼠的独立详情页，负责深度。我们刻意让 12 只动物各自拥有一个 URL，而不是塞进一个弹窗或一页长图。")

    # ================= 07 交互 =================
    s = new_slide()
    add_header(s, 7, "INTERACTION / 交互设计")
    add_kicker(s, "INTERACTION / 从“看”到“走”", 0.55, 0.92)
    add_text(s, "让观众动手，\n知识才会留下。", 0.55, 1.24, 5.4, 1.2, size=31, color=PAPER, font="KaiTi", spacing=1.3)
    add_text(s, "寻肖、选项卡、翻牌、十题测验、合肖盘、集印证书——六类互动，覆盖“发现—理解—游戏—收藏”的完整路径。", 0.58, 2.62, 5.1, 0.65, size=9.5, color=MUTED, spacing=1.45)
    items = [
        ("01", "翻牌识成语", "将生肖与成语配对，\n6 对全部找到后显示释义。", "interaction-memory.png"),
        ("02", "十题生肖试炼", "即时反馈 + 解析 + 等级签，\n成绩保存本机。", "interaction-quiz.png"),
        ("03", "合肖盘", "龙 + 鸡 = 六合；鼠 + 马 = 相冲。\n只展示传统说法。", "interaction-match.png"),
        ("04", "集印证书", "12 枚印章自动收集，\nCanvas 生成可保存 PNG。", "interaction-journey.png"),
    ]
    for i, (no, title, desc, img) in enumerate(items):
        x = 0.55 + (i % 2) * 6.26
        y = 3.4 + (i // 2) * 1.78
        add_rect(s, x, y, 6.0, 1.62, fill=RGBColor(0x14, 0x10, 0x0D), line=LINE)
        add_text(s, no, x + 0.18, y + 0.12, 0.3, 0.2, size=7, color=CINNABAR_LIGHT, font="Georgia")
        add_text(s, title, x + 0.18, y + 0.32, 2.1, 0.28, size=11, color=GOLD_PALE, font="KaiTi")
        add_text(s, desc, x + 0.18, y + 0.68, 2.2, 0.7, size=7.5, color=MUTED, spacing=1.35)
        add_pic_cover(s, os.path.join(PREVIEW, img), x + 2.55, y + 0.12, 3.3, 1.38, focus="center")
    add_footer(s, 7)
    add_notes(s, "交互不是点缀。翻牌把动物与成语绑定；测验给即时反馈；合肖盘把抽象关系变成双牌操作；集印证书把浏览行为变成一个可以保存的纪念物。每一类互动都能在无服务器环境下运行。")

    # ================= 08 内容与版权 =================
    s = new_slide()
    add_header(s, 8, "CONTENT & COPYRIGHT / 内容与版权")
    add_kicker(s, "CONTENT & COPYRIGHT / 每一句话都有来处", 0.55, 0.92)
    add_text(s, "不把传说写成史实，\n不把俗信写成结论。", 0.55, 1.24, 7.0, 1.25, size=30, color=PAPER, font="KaiTi", spacing=1.3)
    add_text(s, "12 项权威来源核验 · 3 类内容边界 · 1 份完整版权声明", 0.58, 2.66, 7.0, 0.25, size=10, color=GOLD)
    cols = [
        ("来处", "故宫博物院、人民网、新华网、中国新闻网、\n复旦大学、中国社会科学院考古所/社会学所、\n中国非遗网等公开资料；访问日期 2026-12-03。"),
        ("边界", "生肖性格 = 文化意象，不是心理测评；\n六合/三合/冲/害 = 传统说法，不是科学结论；\n年份边界 = 春节/立春并列说明，不绝对化。"),
        ("版权", "原创图形、代码、文案、PPT 著作权归罗天祥；\n张绍康保留小组署名权；\n未经书面许可不得复制、商用或冒名参赛。"),
    ]
    for i, (title, body) in enumerate(cols):
        x = 0.55 + i * 3.55
        add_rect(s, x, 3.25, 3.28, 2.95, fill=RGBColor(0x14, 0x10, 0x0D), line=LINE)
        add_text(s, title, x + 0.26, 3.47, 2.7, 0.4, size=20, color=GOLD_PALE, font="KaiTi")
        add_text(s, body, x + 0.26, 4.05, 2.8, 1.9, size=8.2, color=MUTED, spacing=1.55)
        add_text(s, ["源", "界", "权"][i], x + 2.35, 5.22, 0.7, 0.7, size=40, color=RGBColor(0x33, 0x24, 0x18), font="KaiTi", align=PP_ALIGN.RIGHT)
    add_text(s, "“生肖不是命运，是十二只动物被中国人反复讲述的故事。”", 0.58, 6.5, 11.8, 0.35, size=12, color=GOLD, font="KaiTi")
    add_footer(s, 8)
    add_notes(s, "内容严谨是作品的一部分。所有资料访问日期统一为 2026-12-03；生肖性格明确标注为文化意象；合肖关系标注传统说法；年份边界并列春节与立春；版权归罗天祥，张绍康保留署名。")

    # ================= 09 技术 =================
    s = new_slide()
    add_header(s, 9, "TECH / 技术与实现")
    add_kicker(s, "TECH / 轻，但不简单", 0.55, 0.92)
    add_text(s, "零外部依赖，\n也能做出完整的展。", 0.55, 1.24, 6.2, 1.25, size=30, color=PAPER, font="KaiTi", spacing=1.3)
    metrics = [
        ("0", "外部框架 / CDN / 在线字体"),
        ("22", "可直接访问页面"),
        ("687", "条内部超链接"),
        ("9", "项关键交互自动测试"),
        ("0", "控制台错误"),
    ]
    for i, (num, label) in enumerate(metrics):
        y = 2.8 + i * 0.62
        add_text(s, num, 0.6, y - 0.04, 0.9, 0.38, size=20, color=GOLD, font="Georgia")
        add_text(s, label, 1.55, y, 4.3, 0.28, size=9, color=PAPER_DIM)
    add_text(s, "渐进增强：无 JavaScript 仍可阅读与跳转 · 键盘/ARIA · 减少动效适配", 0.58, 5.82, 5.8, 0.25, size=7.5, color=GOLD)
    add_text(s, "HTML5 · CSS3 · 原生 JS · SVG · Canvas\nPython 生成器 · Java 8 本地服务器 · Edge CDP 验收", 0.58, 6.35, 5.4, 0.55, size=7.5, color=MUTED, spacing=1.4)
    # 手机框
    add_rect(s, 7.15, 1.25, 2.42, 5.35, fill=RGBColor(0x18, 0x13, 0x0F), line=RGBColor(0x4A, 0x38, 0x24), line_width=1.0)
    add_pic_cover(s, os.path.join(PREVIEW, "home-mobile-top.png"), 7.28, 1.42, 2.16, 4.72, focus="top", border=False)
    add_text(s, "首页 · 移动端", 7.35, 6.25, 2.0, 0.2, size=7.5, color=GOLD)
    add_rect(s, 9.92, 1.25, 2.42, 5.35, fill=RGBColor(0x18, 0x13, 0x0F), line=RGBColor(0x4A, 0x38, 0x24), line_width=1.0)
    add_pic_cover(s, os.path.join(PREVIEW, "animal-horse-mobile-top.png"), 10.05, 1.42, 2.16, 4.72, focus="top", border=False)
    add_text(s, "详情页 · 移动端", 10.12, 6.25, 2.0, 0.2, size=7.5, color=GOLD)
    add_footer(s, 9)
    add_notes(s, "技术上刻意做减法：没有框架、没有 CDN、没有在线字体。22 个页面、687 条内部链接、9 项关键交互测试、0 控制台错误。网页可离线打开，也可用 Java 8 本地服务器或 GitHub Pages。")

    # ================= 10 团队 =================
    s = new_slide()
    add_header(s, 10, "TEAM & DELIVERY / 团队与交付")
    add_kicker(s, "TEAM & DELIVERY / 团队与交付", 0.55, 0.92)
    add_text(s, "让十二只动物，\n继续活在故事里。", 0.55, 1.26, 7.0, 1.3, size=32, color=PAPER, font="KaiTi", spacing=1.3)
    add_text(s, "罗天祥", 0.58, 2.95, 3.0, 0.55, size=26, color=GOLD_PALE, font="KaiTi")
    add_text(s, "项目统筹 / 视觉 / 前端 / 文案 / 演示文稿", 0.6, 3.55, 4.4, 0.25, size=9, color=MUTED)
    add_text(s, "张绍康", 0.58, 4.02, 3.0, 0.5, size=22, color=PAPER, font="KaiTi")
    add_text(s, "小组共同署名", 0.6, 4.52, 3.5, 0.25, size=9, color=MUTED)
    add_line(s, 0.58, 5.1, 4.9, 5.1, color=LINE)
    add_text(s, "交付清单", 0.58, 5.3, 2.0, 0.25, size=8, color=GOLD)
    add_text(s, "22 页网页 · 10 页 PPT · 设计说明 · 版权声明\n浏览器截图 · 自动测试报告 · GitHub 仓库", 0.58, 5.62, 4.9, 0.55, size=8, color=PAPER_DIM, spacing=1.55)
    add_text(s, "github.com/ltx71/zodiac-time-river", 0.58, 6.5, 5.3, 0.3, size=10, color=GOLD, font="Georgia")
    add_text(s, "发布账号 ltx71（罗天祥）  ·  仓库内容以罗天祥名义声明版权", 0.58, 6.82, 5.6, 0.2, size=6.8, color=DIM)
    # 右侧收束
    add_rect(s, 7.15, 1.35, 5.45, 4.9, fill=RGBColor(0x14, 0x10, 0x0D), line=RGBColor(0x4A, 0x38, 0x24), line_width=0.8)
    add_text(s, "十二生肖，又称属相", 7.5, 1.7, 4.6, 0.3, size=9, color=GOLD)
    add_text(s, "鼠 牛 虎 兔 龙 蛇\n马 羊 猴 鸡 狗 猪", 7.48, 2.08, 4.5, 1.15, size=31, color=PAPER, font="KaiTi", spacing=1.5)
    add_line(s, 7.5, 3.55, 12.15, 3.55, color=CINNABAR, width=0.8)
    add_text(s, "子鼠 · 丑牛 · 寅虎 · 卯兔 · 辰龙 · 巳蛇\n午马 · 未羊 · 申猴 · 酉鸡 · 戌狗 · 亥猪", 7.5, 3.75, 4.65, 0.6, size=8.5, color=PAPER_DIM, spacing=1.5)
    add_text(s, "一场展览能做的，\n是让人愿意多看一眼。", 7.5, 4.62, 4.5, 0.85, size=19, color=GOLD_PALE, font="KaiTi", spacing=1.35)
    add_text(s, "© 2026 罗天祥 · 保留所有权利", 7.5, 5.75, 4.0, 0.2, size=7, color=DIM)
    add_text(s, "谢谢观看  /  THANK YOU", 8.05, 6.5, 3.7, 0.25, size=8, color=GOLD, align=PP_ALIGN.CENTER)
    add_footer(s, 10)
    add_notes(s, "最后落到团队与交付：罗天祥负责统筹、视觉、前端、文案与演示；张绍康为小组共同署名。交付包括网页、PPT、设计说明、版权声明、截图、测试报告和 GitHub 仓库。")

    # 文档属性
    cp = prs.core_properties
    cp.title = "十二生肖·灵兽星河｜参赛提案"
    cp.subject = "传统文化数字展览 / 多页面网页设计"
    cp.author = "罗天祥"
    cp.last_modified_by = "罗天祥"
    cp.keywords = "十二生肖, 灵兽星河, 传统文化, 网页设计, 交互设计, 罗天祥, 张绍康"
    cp.comments = "© 2026 罗天祥。保留所有权利。小组署名：罗天祥、张绍康。"
    cp.category = "网页设计竞赛提案"

    out = os.path.join(PPT_DIR, "十二生肖·灵兽星河_参赛提案.pptx")
    prs.save(out)
    print("saved:", out)
    print("slides:", len(prs.slides))


if __name__ == "__main__":
    build()
