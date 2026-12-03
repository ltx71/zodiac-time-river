# -*- coding: utf-8 -*-
"""《十二生肖·灵兽星河》静态站点生成器。
运行：python tools/build.py
仅依赖 Python 标准库，生成结果可直接 file:// 打开，也可部署到 GitHub Pages。
"""
from __future__ import print_function

import html
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from zodiac_data import ANIMALS, CHONG, COLD_FACTS, HAI, LIUHE, QUIZ, SANHE, SITE, TIMELINE
from emblems import EMBLEMS

TEMPLATE_DIR = os.path.join(ROOT, "templates")
PAGE_DIR = os.path.join(TEMPLATE_DIR, "pages")
REPO_URL = "https://github.com/ltx71/zodiac-time-river"
GITHUB_USER = "ltx71"
VERSION = "1.0.0"
BUILD_DATE = "2026-12-03"

BY_ID = dict((a["id"], a) for a in ANIMALS)
BY_NAME = dict((a["name"], a) for a in ANIMALS)
ORDER = [a["id"] for a in ANIMALS]
NUM_CN = ["壹", "贰", "叁", "肆", "伍", "陆", "柒", "捌", "玖", "拾", "拾壹", "拾贰"]

NAV_ITEMS = [
    ("zodiac.html", "生肖图谱", "ATLAS"),
    ("origin.html", "源流", "ORIGIN"),
    ("culture.html", "文化", "CULTURE"),
    ("quiz.html", "生肖试炼", "QUIZ"),
    ("match.html", "合肖盘", "MATCH"),
    ("journey.html", "集印册", "JOURNEY"),
]

FOOTER_LINKS = [
    ("zodiac.html", "生肖图谱"),
    ("origin.html", "生肖源流"),
    ("culture.html", "文化生活"),
    ("quiz.html", "生肖试炼"),
    ("match.html", "传统合肖"),
    ("journey.html", "集印册"),
    ("about.html", "关于作品"),
    ("credits.html", "版权与来源"),
]


def esc(value):
    return html.escape(str(value), quote=True)


def accent_rgb(hex_color):
    h = hex_color.lstrip("#")
    return ",".join(str(int(h[i:i + 2], 16)) for i in (0, 2, 4))


def read(path):
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read()


def write(path, content):
    parent = os.path.dirname(path)
    if parent and not os.path.isdir(parent):
        os.makedirs(parent)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(content)


def emblem_svg(animal_id, cls="", label=None):
    body = EMBLEMS[animal_id]
    if label:
        return ('<svg class="emblem-svg %s" viewBox="0 0 240 240" role="img" aria-label="%s">%s</svg>'
                % (cls, esc(label), body))
    return '<svg class="emblem-svg %s" viewBox="0 0 240 240" aria-hidden="true" focusable="false">%s</svg>' % (cls, body)


def relations(animal_id):
    liuhe = None
    for a, b in LIUHE:
        if animal_id == a:
            liuhe = b
        elif animal_id == b:
            liuhe = a
    sanhe = []
    for group in SANHE:
        if animal_id in group:
            sanhe = [x for x in group if x != animal_id]
    chong = None
    for a, b in CHONG:
        if animal_id == a:
            chong = b
        elif animal_id == b:
            chong = a
    hai = None
    for a, b in HAI:
        if animal_id == a:
            hai = b
        elif animal_id == b:
            hai = a
    return liuhe, sanhe, chong, hai


def build_header(page):
    root = "../" if page == "animal" else ""
    active = page
    links = []
    for href, label, en in NAV_ITEMS:
        cls = "site-nav-link"
        aria = ""
        if (active == "animals" and href == "zodiac.html") or active == href.replace(".html", ""):
            cls += " is-active"
            aria = ' aria-current="page"'
        links.append(
            '<a class="%s" href="%s%s"%s><span>%s</span><small>%s</small></a>'
            % (cls, root, href, aria, label, en)
        )
    nav_links = "\n        ".join(links)
    return """
<a class="skip-link" href="#main">跳到主要内容</a>
<div class="page-veil" id="pageVeil" aria-hidden="true"></div>
<div class="starfield" id="starfield" aria-hidden="true"></div>
<div class="cursor-glow" id="cursorGlow" aria-hidden="true"></div>
<header class="site-header" id="siteHeader">
  <div class="header-inner">
    <a class="brand" href="{root}index.html" aria-label="十二生肖·灵兽星河 首页">
      <span class="brand-seal" aria-hidden="true">肖</span>
      <span class="brand-text"><b>灵兽星河</b><small>THE TWELVE ZODIAC</small></span>
    </a>
    <button class="nav-toggle" id="navToggle" type="button" aria-expanded="false" aria-controls="siteNav" aria-label="打开导航菜单">
      <span></span><span></span><span></span>
    </button>
    <nav class="site-nav" id="siteNav" aria-label="主导航">
        {links}
    </nav>
    <div class="header-tools">
      <a class="seal-progress" href="{root}journey.html" aria-label="查看集印进度">
        <span class="seal-progress-icon" aria-hidden="true">印</span>
        <span class="seal-progress-text" id="sealProgressText">0 / 12</span>
      </a>
      <button class="motion-toggle" id="motionToggle" type="button" aria-pressed="false" title="切换动态效果">
        <span class="motion-dot" aria-hidden="true"></span><span class="motion-label">动效</span>
      </button>
    </div>
  </div>
  <div class="scroll-progress" aria-hidden="true"><i id="scrollBar"></i></div>
</header>
""".format(root=root, links=nav_links)


def build_footer(page):
    root = "../" if page == "animal" else ""
    links = "\n        ".join('<a href="%s%s">%s</a>' % (root, href, label) for href, label in FOOTER_LINKS)
    return """
<footer class="site-footer" id="siteFooter">
  <div class="footer-orbit" aria-hidden="true"></div>
  <div class="footer-inner">
    <div class="footer-brand">
      <span class="footer-seal" aria-hidden="true">十二</span>
      <div>
        <b>灵兽星河</b>
        <p>把十二生肖放回故事里，<br>让每一只动物重新醒来。</p>
      </div>
    </div>
    <div class="footer-links">
      <p class="footer-label">继续漫游</p>
      <nav aria-label="页脚导航">
        {links}
      </nav>
    </div>
    <div class="footer-meta">
      <p class="footer-label">作品信息</p>
      <p>小组署名：罗天祥 · 张绍康</p>
      <p>项目统筹 / 视觉 / 前端 / 文案：罗天祥</p>
      <p class="copyright">© {year} 罗天祥。保留所有权利。<br>原创图形、界面、代码与文案未经书面许可，不得复制、改编、商用或以他人名义提交参赛。</p>
      <p class="footer-version">v{version} · 资料核验 {build_date}</p>
    </div>
  </div>
  <div class="footer-bottom">
    <span>十二生肖 · 灵兽星河</span>
    <span class="footer-motto">见物 · 见人 · 见天地</span>
    <a href="{root}credits.html">版权与来源</a>
  </div>
</footer>
<button class="back-top" id="backTop" type="button" aria-label="回到顶部"><span>↑</span></button>
""".format(root=root, links=links, year=SITE["copyright_year"], version=VERSION,
           build_date=BUILD_DATE)


def base_html(page, title, description, body_class, content, main_class="", body_attrs="", page_script="", extra_head=""):
    template = read(os.path.join(TEMPLATE_DIR, "base.html"))
    root = "../" if page == "animal" else ""
    head_script = ('<script>document.documentElement.className='
                   'document.documentElement.className.replace("no-js","js");</script>')
    replacements = {
        "{{ROOT}}": root,
        "{{TITLE}}": esc(title),
        "{{DESCRIPTION}}": esc(description),
        "{{BODY_CLASS}}": esc(body_class),
        "{{BODY_ATTRS}}": body_attrs,
        "{{HEADER}}": build_header(page),
        "{{FOOTER}}": build_footer(page),
        "{{CONTENT}}": content,
        "{{MAIN_CLASS}}": main_class,
        "{{PAGE_SCRIPT}}": page_script,
        "{{EXTRA_HEAD}}": extra_head,
        "{{HEAD_SCRIPT}}": head_script,
        "{{REPO_URL}}": REPO_URL,
        "{{GITHUB_USER}}": GITHUB_USER,
        "{{VERSION}}": VERSION,
        "{{BUILD_DATE}}": BUILD_DATE,
    }
    for key, value in replacements.items():
        template = template.replace(key, value)
    leftover = re.findall(r"\{\{[A-Z_]+\}\}", template)
    if leftover:
        raise RuntimeError("未替换的模板变量: %s" % sorted(set(leftover)))
    return template


def render_page(template_name, page, title, description, body_class, main_class="", body_attrs="", page_script="", values=None, extra_head=""):
    body = read(os.path.join(PAGE_DIR, template_name))
    values = values or {}
    for key, value in values.items():
        body = body.replace(key, value)
    global_keys = {"REPO_URL", "VERSION", "BUILD_DATE", "GITHUB_USER"}
    leftover = [x for x in re.findall(r"\{\{([A-Z_]+)\}\}", body) if x not in global_keys]
    if leftover:
        raise RuntimeError("%s 未替换的模板变量: %s" % (template_name, sorted(set(leftover))))
    return base_html(page, title, description, body_class, body, main_class, body_attrs, page_script, extra_head)


def orbit_nodes():
    import math
    parts = []
    for idx, a in enumerate(ANIMALS):
        angle = math.radians(idx * 30 - 90)
        left = 50 + 44 * math.cos(angle)
        top = 50 + 44 * math.sin(angle)
        parts.append(
            '<a class="orbit-node" href="animals/{id}.html" style="left:{left:.3f}%;top:{top:.3f}%;--delay:{delay}s" aria-label="{name} · {hourName} {hour}">'
            '<span class="orbit-node-inner"><b>{name}</b><small>{branch}</small></span></a>'.format(
                id=a["id"], left=left, top=top, delay=round(idx * 0.11, 2), name=a["name"],
                hourName=a["hourName"], hour=a["hour"], branch=a["branch"]
            )
        )
    return "\n        ".join(parts)


def gate_cards():
    parts = []
    for idx, a in enumerate(ANIMALS):
        parts.append("""
<a class="gate-card" href="animals/{id}.html" style="--accent:{accent};--accent-rgb:{rgb}" data-reveal data-delay="{delay}">
  <span class="gate-card-glow" aria-hidden="true"></span>
  <span class="gate-card-top"><span class="gate-no">{no}</span><span class="gate-hour">{hourName} · {hour}</span></span>
  <span class="gate-card-visual">
    <span class="gate-char" aria-hidden="true">{name}</span>
    <span class="gate-emblem">{emblem}</span>
  </span>
  <span class="gate-card-body">
    <span class="gate-card-meta">{season} · 地支{branch}</span>
    <strong>{tagline}</strong>
    <span class="gate-enter">推门而入 <i aria-hidden="true">→</i></span>
  </span>
</a>""".format(
            id=a["id"], accent=a["accent"], rgb=accent_rgb(a["accent"]), delay=(idx % 4) * 70,
            no=NUM_CN[idx], hourName=a["hourName"], hour=a["hour"], name=a["name"],
            emblem=emblem_svg(a["id"], "gate-svg"), season=a["season"], branch=a["branch"],
            tagline=a["tagline"]
        ))
    return "\n".join(parts)


def feature_cards():
    items = [
        ("culture.html", "文化", "CULTURE", "生肖如何住进日常", "年俗、剪纸、邮票与器物，一条从门楣延伸到屏幕的线索。", "进入文化展"),
        ("quiz.html", "试炼", "QUIZ", "你有多懂十二生肖？", "十道题，从时辰到成语，从文物到世界回响。", "开始试炼"),
        ("match.html", "合肖", "MATCH", "两张生肖牌，一段传统关系", "以六合、三合、相冲为线索，读懂民俗而非命运。", "转动合肖盘"),
        ("journey.html", "集印", "JOURNEY", "把十二枚印章带回家", "每抵达一个生肖页，就有一枚印章落进你的集印册。", "打开集印册"),
    ]
    parts = []
    for idx, (href, no, en, title, desc, cta) in enumerate(items):
        parts.append("""
<a class="explore-card" href="{href}" data-reveal data-delay="{delay}">
  <span class="explore-no">{no}</span>
  <span class="explore-en">{en}</span>
  <h3>{title}</h3>
  <p>{desc}</p>
  <span class="explore-cta">{cta} <i aria-hidden="true">↗</i></span>
</a>""".format(href=href, no=no, en=en, title=title, desc=desc, cta=cta, delay=idx * 80))
    return "\n".join(parts)


def branch_rail():
    parts = []
    for idx, a in enumerate(ANIMALS):
        parts.append('<a class="branch-node" href="#card-{id}" data-branch="{branch}" aria-label="跳到{name}"><b>{branch}</b><span>{name}</span></a>'.format(
            id=a["id"], branch=a["branch"], name=a["name"]))
    return "\n        ".join(parts)


def season_filters():
    return """
<button class="filter-chip is-active" type="button" data-filter="all" aria-pressed="true">全部 <small>12</small></button>
<button class="filter-chip" type="button" data-filter="春" aria-pressed="false">春 <small>3</small></button>
<button class="filter-chip" type="button" data-filter="夏" aria-pressed="false">夏 <small>3</small></button>
<button class="filter-chip" type="button" data-filter="秋" aria-pressed="false">秋 <small>3</small></button>
<button class="filter-chip" type="button" data-filter="冬" aria-pressed="false">冬 <small>3</small></button>
"""


def gallery_cards():
    parts = []
    for idx, a in enumerate(ANIMALS):
        parts.append("""
<article class="atlas-card" id="card-{id}" data-season="{season}" data-id="{id}" data-reveal data-delay="{delay}" style="--accent:{accent};--accent-rgb:{rgb}">
  <a class="atlas-card-link" href="animals/{id}.html" aria-label="查看{name}详情">
    <span class="atlas-card-head"><span class="atlas-order">{no}</span><span class="atlas-hour">{hourName} · {hour}</span></span>
    <span class="atlas-art"><span class="atlas-char" aria-hidden="true">{name}</span>{emblem}<span class="atlas-season">{season}</span></span>
    <span class="atlas-body">
      <span class="atlas-title"><b>{name}</b><small>{en} · 地支{branch} · {element}</small></span>
      <span class="atlas-tagline">{tagline}</span>
      <span class="atlas-keywords">{keywords}</span>
      <span class="atlas-enter">进入这一肖 <i aria-hidden="true">→</i></span>
    </span>
  </a>
  <span class="now-badge">此刻</span>
</article>""".format(
            id=a["id"], season=a["season"], delay=(idx % 4) * 60, accent=a["accent"],
            rgb=accent_rgb(a["accent"]), no="%02d" % a["order"], hourName=a["hourName"], hour=a["hour"],
            name=a["name"], emblem=emblem_svg(a["id"], "atlas-svg"), en=a["en"], branch=a["branch"],
            element=a["element"], tagline=a["tagline"],
            keywords="".join("<em>%s</em>" % k for k in a["keywords"])
        ))
    return "\n".join(parts)


def sign_options(selected=None):
    parts = []
    for a in ANIMALS:
        sel = ' selected="selected"' if a["id"] == selected else ""
        parts.append('<option value="%s"%s>%s · %s时</option>' % (a["id"], sel, a["name"], a["hourName"]))
    return "\n".join(parts)


def passport_stamps():
    parts = []
    for idx, a in enumerate(ANIMALS):
        parts.append("""
<a class="stamp-slot" href="animals/{id}.html" data-stamp="{id}" style="--accent:{accent};--accent-rgb:{rgb}" aria-label="{name}印章，尚未点亮">
  <span class="stamp-order">{no}</span>
  <span class="stamp-char" aria-hidden="true">{name}</span>
  <span class="stamp-branch">{branch}</span>
  <span class="stamp-state">未至</span>
</a>""".format(id=a["id"], accent=a["accent"], rgb=accent_rgb(a["accent"]), name=a["name"],
               no="%02d" % a["order"], branch=a["branch"]))
    return "\n".join(parts)


def trait_bars(animal):
    parts = []
    for name, score in animal["traits"]:
        parts.append("""
<div class="trait-row">
  <span class="trait-name">{name}</span>
  <span class="trait-track"><i style="--score:{score}%"></i></span>
  <span class="trait-score">{score}</span>
</div>""".format(name=name, score=score))
    return "\n".join(parts)


def idiom_cards(animal):
    parts = []
    for idx, (phrase, meaning) in enumerate(animal["idioms"]):
        parts.append("""
<article class="idiom-card" data-reveal data-delay="{delay}">
  <span class="idiom-index">0{idx}</span>
  <h3>{phrase}</h3>
  <p>{meaning}</p>
</article>""".format(idx=idx + 1, delay=idx * 70, phrase=phrase, meaning=meaning))
    return "\n".join(parts)


def relation_links(animal):
    liuhe, sanhe, chong, hai = relations(animal["id"])
    groups = [
        ("六合", [liuhe], "传统六合"),
        ("三合", sanhe, "传统三合"),
        ("相冲", [chong], "传统相冲"),
        ("相害", [hai], "传统相害"),
    ]
    parts = []
    for label, ids, note in groups:
        links = []
        for aid in ids:
            a = BY_ID[aid]
            links.append('<a href="{id}.html" style="--accent:{accent};--accent-rgb:{rgb}"><b>{name}</b><small>{branch}</small></a>'.format(
                id=a["id"], accent=a["accent"], rgb=accent_rgb(a["accent"]), name=a["name"], branch=a["branch"]))
        parts.append("""
<div class="relation-group">
  <span class="relation-label">{label}<small>{note}</small></span>
  <div class="relation-links">{links}</div>
</div>""".format(label=label, note=note, links="".join(links)))
    return "\n".join(parts)


def build_animal_page(animal):
    idx = animal["order"] - 1
    prev_a = ANIMALS[(idx - 1) % 12]
    next_a = ANIMALS[(idx + 1) % 12]
    liuhe, sanhe, chong, hai = relations(animal["id"])
    liuhe_a = BY_ID[liuhe]
    sanhe_names = "、".join(BY_ID[x]["name"] for x in sanhe)
    title = "%s（%s%s） | 十二生肖·灵兽星河" % (animal["name"], animal["branch"], animal["name"])
    description = "%s：%s %s 对应地支%s，属%s，方位%s。%s" % (
        animal["name"], animal["hourName"], animal["hour"], animal["branch"], animal["element"],
        animal["direction"], animal["intro"][:58])
    body_attrs = ' data-animal="%s" data-animal-name="%s" style="--accent:%s;--accent-rgb:%s"' % (
        animal["id"], animal["name"], animal["accent"], accent_rgb(animal["accent"]))
    values = {
        "{{ANIMAL_ID}}": animal["id"],
        "{{ANIMAL_NAME}}": animal["name"],
        "{{ANIMAL_EN}}": animal["en"],
        "{{ANIMAL_PINYIN}}": animal["pinyin"],
        "{{ANIMAL_ORDER}}": "%02d" % animal["order"],
        "{{ANIMAL_ORDER_CN}}": NUM_CN[idx],
        "{{ANIMAL_BRANCH}}": animal["branch"],
        "{{ANIMAL_HOUR}}": animal["hour"],
        "{{ANIMAL_HOUR_NAME}}": animal["hourName"],
        "{{ANIMAL_ELEMENT}}": animal["element"],
        "{{ANIMAL_DIRECTION}}": animal["direction"],
        "{{ANIMAL_SEASON}}": animal["season"],
        "{{ANIMAL_MONTH}}": animal["month"],
        "{{ANIMAL_TAGLINE}}": animal["tagline"],
        "{{ANIMAL_INTRO}}": animal["intro"],
        "{{ANIMAL_KEYWORDS}}": "".join("<span>%s</span>" % k for k in animal["keywords"]),
        "{{ANIMAL_EMBLEM}}": emblem_svg(animal["id"], "animal-emblem-svg", "%s线描徽记" % animal["name"]),
        "{{TRAIT_BARS}}": trait_bars(animal),
        "{{LEGEND_TITLE}}": animal["legendTitle"],
        "{{LEGEND}}": animal["legend"],
        "{{ARTIFACT}}": animal["artifact"],
        "{{ARTIFACT_NOTE}}": animal["artifactNote"],
        "{{FUN_FACT}}": animal["funFact"],
        "{{MODERN}}": animal["modern"],
        "{{IDIOM_CARDS}}": idiom_cards(animal),
        "{{BLESSING}}": esc(animal["blessing"]),
        "{{RELATION_LINKS}}": relation_links(animal),
        "{{LIUHE_NAME}}": liuhe_a["name"],
        "{{LIUHE_ID}}": liuhe_a["id"],
        "{{SANHE_NAMES}}": sanhe_names,
        "{{CHONG_NAME}}": BY_ID[chong]["name"],
        "{{HAI_NAME}}": BY_ID[hai]["name"],
        "{{PREV_ID}}": prev_a["id"],
        "{{PREV_NAME}}": prev_a["name"],
        "{{PREV_BRANCH}}": prev_a["branch"],
        "{{NEXT_ID}}": next_a["id"],
        "{{NEXT_NAME}}": next_a["name"],
        "{{NEXT_BRANCH}}": next_a["branch"],
        "{{REPO_URL}}": REPO_URL,
    }
    return render_page(
        "animal.html", "animal", title, description, "page-animal", "main-animal",
        body_attrs, '<script src="../assets/js/animal.js" defer></script>', values
    ), description


def timeline_items():
    parts = []
    for idx, (era, title, text) in enumerate(TIMELINE):
        parts.append("""
<article class="timeline-item" data-reveal>
  <span class="timeline-dot" aria-hidden="true"></span>
  <div class="timeline-era"><span>{no}</span>{era}</div>
  <div class="timeline-content"><h3>{title}</h3><p>{text}</p></div>
</article>""".format(no="%02d" % (idx + 1), era=era, title=title, text=text))
    return "\n".join(parts)


def cold_facts():
    parts = []
    for idx, (title, text) in enumerate(COLD_FACTS):
        parts.append("""
<article class="fact-card" data-reveal data-delay="{delay}">
  <span class="fact-no">{no}</span>
  <h3>{title}</h3>
  <p>{text}</p>
</article>""".format(no="%02d" % (idx + 1), title=title, text=text, delay=(idx % 4) * 60))
    return "\n".join(parts)


def culture_tabs():
    tabs = [
        ("time", "时辰", "十二时辰，一日一生肖", "古人把一日分为十二时辰，每个时辰对应一个地支与一种动物。子时鼠最活跃，丑时牛反刍，寅时虎下山……这不是简单的动物对照，而是一套把天光、物候与生活节律编织起来的时间语言。", "twelve"),
        ("year", "年俗", "从门楣到餐桌的祝福", "生肖年进入春节，年画、春联、窗花、红包与“本命年”红绳共同组成年节视觉。生肖不只是年份标签，它让每一年都有了可辨认的性格与可讲述的故事。", "spring"),
        ("paper", "剪纸", "一把剪刀，让动物醒来", "剪纸艺人以阳刻、阴刻与锯齿纹塑造生肖。红纸上的鼠、牛、虎、兔不只求形似，更讲究“口彩”：蝙蝠与鹿、鱼与莲、羊与阳，图像之间藏着谐音与祝愿。", "paper"),
        ("stamp", "邮票", "方寸之间的国家记忆", "1980 年庚申猴票由黄永玉设计，成为中国生肖邮票的代表作。此后每年一枚生肖邮票，让十二动物以微型艺术的方式进入通信与收藏。", "stamp"),
        ("world", "世界", "同一套生肖，不同的本地想象", "受汉文化影响，日本、韩国、越南等地都有生肖传统。越南常以猫代兔，日本生肖中的“猪”多指野猪。传播不是复制，而是一次次本地化的再创造。", "world"),
    ]
    buttons = []
    panels = []
    for idx, (key, tab, title, text, visual) in enumerate(tabs):
        active = " is-active" if idx == 0 else ""
        buttons.append('<button class="culture-tab%s" type="button" role="tab" id="tab-%s" aria-controls="panel-%s" aria-selected="%s" tabindex="%s" data-tab="%s"><span>0%d</span>%s</button>'
                       % (active, key, key, "true" if idx == 0 else "false", "0" if idx == 0 else "-1", key, idx + 1, tab))
        panels.append("""
<div class="culture-panel%s" role="tabpanel" id="panel-%s" aria-labelledby="tab-%s" data-panel="%s"%s>
  <div class="culture-panel-text">
    <span class="panel-kicker">CULTURE / 0%d</span>
    <h3>%s</h3>
    <p>%s</p>
    <a class="text-link" href="%s">沿着这条线索继续 <i aria-hidden="true">→</i></a>
  </div>
  <div class="culture-visual visual-%s" aria-hidden="true">
    <div class="visual-sun"></div><div class="visual-ring"></div><div class="visual-animal">%s</div><div class="visual-grid"></div>
  </div>
</div>""" % (active, key, key, key, "" if idx == 0 else " hidden", idx + 1, title, text,
             "zodiac.html" if key == "time" else ("origin.html" if key == "world" else "culture.html#craftObjects"),
             visual, ["子", "春", "剪", "邮", "界"][idx]))
    return "\n".join(buttons), "\n".join(panels)


def memory_cards():
    pairs = [
        ("鼠", "投鼠忌器", "想除害又怕伤及器物，比喻做事有所顾忌。"),
        ("牛", "汗牛充栋", "书多得让牛出汗、堆满屋子，形容藏书极多。"),
        ("虎", "如虎添翼", "强者得到助力，变得更加强大。"),
        ("龙", "画龙点睛", "在关键处补上一笔，使整体顿然生动。"),
        ("马", "马到成功", "事情顺利，很快取得成功。"),
        ("羊", "亡羊补牢", "出了问题及时补救，还不算晚。"),
    ]
    cards = []
    for pair_idx, (animal, idiom, meaning) in enumerate(pairs):
        cards.append('<button class="memory-card" type="button" data-pair="%d" data-kind="animal" aria-label="翻牌：生肖%s" data-meaning="%s"><span class="memory-front" aria-hidden="true">肖</span><span class="memory-back"><b>%s</b><small>生肖</small></span></button>'
                     % (pair_idx, animal, esc(meaning), animal))
        cards.append('<button class="memory-card" type="button" data-pair="%d" data-kind="idiom" aria-label="翻牌：成语%s" data-meaning="%s"><span class="memory-front" aria-hidden="true">肖</span><span class="memory-back"><b class="memory-idiom">%s</b><small>含“%s”</small></span></button>'
                     % (pair_idx, idiom, esc(meaning), idiom, animal))
    # 交错排列，避免答案相邻
    order = [0, 3, 1, 5, 2, 8, 4, 7, 6, 10, 9, 11]
    return "\n".join(cards[i] for i in order)


def build_site():
    print("[1/5] 生成数据与资源清单...")
    write_assets()
    print("[2/5] 生成首页与图谱...")
    values = {
        "{{ORBIT_NODES}}": orbit_nodes(),
        "{{GATE_CARDS}}": gate_cards(),
        "{{FEATURE_CARDS}}": feature_cards(),
    }
    write(os.path.join(ROOT, "index.html"), render_page(
        "index.html", "index", "十二生肖·灵兽星河 | 十二只生灵，一部中国想象史",
        "十二生肖，又称属相：鼠、牛、虎、兔、龙、蛇、马、羊、猴、鸡、狗、猪。一场以生肖动物为主角的数字文化展：星图、原创徽记、传说、成语、互动测验、合肖盘与集印册。",
        "page-home", "", "", '<script src="assets/js/home.js" defer></script>', values))
    values = {
        "{{BRANCH_RAIL}}": branch_rail(),
        "{{SEASON_FILTERS}}": season_filters(),
        "{{GALLERY_CARDS}}": gallery_cards(),
    }
    write(os.path.join(ROOT, "zodiac.html"), render_page(
        "zodiac.html", "zodiac", "十二生肖图谱 | 十二只生灵与十二地支",
        "十二生肖（属相）完整图谱：鼠、牛、虎、兔、龙、蛇、马、羊、猴、鸡、狗、猪，按四季浏览，查看地支、时辰、五行、文化意象与独立详情页。",
        "page-zodiac", "", "", '<script src="assets/js/zodiac.js" defer></script>', values))

    print("[3/5] 生成十二生肖详情页...")
    for a in ANIMALS:
        page_html, _ = build_animal_page(a)
        write(os.path.join(ROOT, "animals", "%s.html" % a["id"]), page_html)

    print("[4/5] 生成文化、源流与互动页...")
    tab_buttons, tab_panels = culture_tabs()
    write(os.path.join(ROOT, "origin.html"), render_page(
        "origin.html", "origin", "生肖从哪里来 | 源流与时间轴",
        "从先秦两汉到隋唐宋元、明清与当代，梳理十二生肖如何从纪年符号成为日常文化。",
        "page-origin", "", "", "", {"{{TIMELINE_ITEMS}}": timeline_items()}))
    write(os.path.join(ROOT, "culture.html"), render_page(
        "culture.html", "culture", "生肖如何活在日常 | 文化生活展",
        "动物性格、年俗、剪纸、邮票与世界回响：十二生肖如何进入中国人的日常审美。",
        "page-culture", "", "", '<script src="assets/js/culture.js" defer></script>',
        {"{{TAB_BUTTONS}}": tab_buttons, "{{TAB_PANELS}}": tab_panels,
         "{{MEMORY_CARDS}}": memory_cards(), "{{COLD_FACTS}}": cold_facts()}))
    write(os.path.join(ROOT, "quiz.html"), render_page(
        "quiz.html", "quiz", "生肖试炼 | 十二生肖知识测验",
        "十道题测测你对十二生肖的了解：动物顺序、成语、文物、世界生肖、地支与年份计算。",
        "page-quiz", "", "", '<script src="assets/js/quiz.js" defer></script>'))
    write(os.path.join(ROOT, "match.html"), render_page(
        "match.html", "match", "合肖盘 | 传统生肖关系互动",
        "选择两个生肖，查看传统六合、三合、相冲、相害关系。仅作民俗文化展示，不作命理判断。",
        "page-match", "", "", '<script src="assets/js/match.js" defer></script>',
        {"{{SIGN_OPTIONS_A}}": sign_options("rat"), "{{SIGN_OPTIONS_B}}": sign_options("ox")}))
    write(os.path.join(ROOT, "journey.html"), render_page(
        "journey.html", "journey", "集印册 | 把十二枚生肖印章带回家",
        "每抵达一个生肖详情页，就会自动点亮一枚印章；集齐后可生成专属漫游证书。",
        "page-journey", "", "", '<script src="assets/js/journey.js" defer></script>',
        {"{{PASSPORT_STAMPS}}": passport_stamps()}))
    write(os.path.join(ROOT, "404.html"), render_page(
        "404.html", "404", "这一页藏在星图之外 | 十二生肖·灵兽星河",
        "没有找到这个页面。回到生肖图谱，继续这场生肖旅行。",
        "page-404", "", "", ""))

    print("[5/5] 生成关于、版权、说明页...")
    write(os.path.join(ROOT, "about.html"), render_page(
        "about.html", "about", "关于这场星河旅行 | 设计说明与团队",
        "《十二生肖·灵兽星河》的创作理念、视觉系统、技术实现、团队署名与版权声明。",
        "page-about", "", "", ""))
    write(os.path.join(ROOT, "credits.html"), render_page(
        "credits.html", "credits", "版权与来源 | 十二生肖·灵兽星河",
        "作品版权声明、资料核验来源、字体与图像使用说明、内容边界说明。",
        "page-credits", "", "", ""))
    print("完成：%s" % ROOT)


def write_assets():
    js_dir = os.path.join(ROOT, "assets", "js")
    img_dir = os.path.join(ROOT, "assets", "img")
    if not os.path.isdir(js_dir):
        os.makedirs(js_dir)
    if not os.path.isdir(img_dir):
        os.makedirs(img_dir)

    data = []
    for a in ANIMALS:
        item = dict(a)
        item["url"] = "animals/%s.html" % a["id"]
        item["accentRgb"] = accent_rgb(a["accent"])
        liuhe, sanhe, chong, hai = relations(a["id"])
        item["liuhe"] = liuhe
        item["sanhe"] = sanhe
        item["chong"] = chong
        item["hai"] = hai
        data.append(item)

    payload = {
        "site": SITE,
        "animals": data,
        "relations": {"liuhe": LIUHE, "sanhe": SANHE, "chong": CHONG, "hai": HAI},
        "quiz": QUIZ,
        "repo": REPO_URL,
        "version": VERSION,
    }
    js = "/* 《十二生肖·灵兽星河》数据 · 罗天祥 · 资料核验 %s */\n" % BUILD_DATE
    js += "window.ZODIAC_APP = " + json.dumps(payload, ensure_ascii=False, indent=2) + ";\n"
    js += "window.ZODIAC_DATA = window.ZODIAC_APP.animals;\n"
    js += "window.ZODIAC_QUIZ = window.ZODIAC_APP.quiz;\n"
    write(os.path.join(js_dir, "zodiac-data.js"), js.replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))

    for a in ANIMALS:
        svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 240 240" role="img" aria-label="%s线描徽记">'
               '<rect width="240" height="240" rx="120" fill="#100d0b"/>'
               '<circle cx="120" cy="120" r="108" fill="none" stroke="#d3ad66" stroke-opacity=".45" stroke-width="1.5" stroke-dasharray="2 8"/>'
               '<g color="%s">%s</g></svg>') % (a["name"], a["accent"], EMBLEMS[a["id"]])
        write(os.path.join(img_dir, "zodiac", "%s.svg" % a["id"]), svg)

    favicon = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
<rect width="64" height="64" rx="14" fill="#0d0b0a"/>
<rect x="7" y="7" width="50" height="50" rx="8" fill="none" stroke="#d3ad66" stroke-width="1.5"/>
<text x="32" y="44" text-anchor="middle" font-family="KaiTi,STKaiti,serif" font-size="34" fill="#e0523f">肖</text>
</svg>"""
    write(os.path.join(img_dir, "favicon.svg"), favicon)

    # 社交分享用的抽象封面（原创 SVG，无第三方素材）
    cover = """<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
<defs>
  <radialGradient id="g" cx="30%" cy="30%" r="80%"><stop offset="0" stop-color="#3a1712"/><stop offset="1" stop-color="#0b0908"/></radialGradient>
  <pattern id="s" width="80" height="80" patternUnits="userSpaceOnUse"><circle cx="3" cy="3" r="1" fill="#d3ad66" opacity=".35"/></pattern>
</defs>
<rect width="1200" height="630" fill="url(#g)"/><rect width="1200" height="630" fill="url(#s)"/>
<circle cx="900" cy="315" r="220" fill="none" stroke="#d3ad66" stroke-opacity=".35"/>
<circle cx="900" cy="315" r="165" fill="none" stroke="#d3ad66" stroke-opacity=".2" stroke-dasharray="3 10"/>
<text x="80" y="205" font-family="KaiTi,STKaiti,serif" font-size="150" fill="#f3e7d1">十二生肖</text>
<text x="88" y="285" font-family="Microsoft YaHei,sans-serif" font-size="34" letter-spacing="12" fill="#d3ad66">灵兽星河</text>
<text x="94" y="370" font-family="Microsoft YaHei,sans-serif" font-size="25" fill="#cbbda8">十二只生灵，一部中国想象史</text>
<text x="94" y="545" font-family="Microsoft YaHei,sans-serif" font-size="20" fill="#8f8375">罗天祥 · 张绍康 小组作品</text>
<text x="900" y="300" text-anchor="middle" font-family="KaiTi,STKaiti,serif" font-size="220" fill="#c53b2d">肖</text>
<text x="900" y="370" text-anchor="middle" font-family="Microsoft YaHei,sans-serif" font-size="18" letter-spacing="8" fill="#d3ad66">THE TWELVE ZODIAC</text>
</svg>"""
    write(os.path.join(img_dir, "cover.svg"), cover)


if __name__ == "__main__":
    build_site()
