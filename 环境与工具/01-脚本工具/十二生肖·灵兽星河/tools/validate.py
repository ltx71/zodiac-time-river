# -*- coding: utf-8 -*-
"""《十二生肖·灵兽星河》离线静态验收脚本。
检查：内部链接、锚点、资源、重复 id、页面结构、品牌一致性、生肖完整性。
运行：python tools/validate.py
"""
from __future__ import print_function

import io
import os
import re
import sys
from collections import Counter
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ANIMALS = ["rat", "ox", "tiger", "rabbit", "dragon", "snake", "horse", "goat", "monkey", "rooster", "dog", "pig"]
NAMES = ["鼠", "牛", "虎", "兔", "龙", "蛇", "马", "羊", "猴", "鸡", "狗", "猪"]
BRANCHES = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]


class PageParser(HTMLParser):
    def __init__(self):
        HTMLParser.__init__(self, convert_charrefs=True)
        self.links = []
        self.resources = []
        self.ids = []
        self.h1 = 0
        self.title = []
        self.in_title = False
        self.meta = {}
        self.has_viewport = False
        self.has_lang = False
        self.has_skip = False
        self.images_without_alt = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "html":
            self.has_lang = "lang" in attrs
        if tag == "a" and "href" in attrs:
            self.links.append(attrs.get("href", ""))
            if "skip-link" in (attrs.get("class") or ""):
                self.has_skip = True
        if tag in ("script", "link", "img", "source") and ("src" in attrs or "href" in attrs):
            value = attrs.get("src") or attrs.get("href")
            if value:
                self.resources.append(value)
        if tag == "img" and "alt" not in attrs:
            self.images_without_alt += 1
        if "id" in attrs:
            self.ids.append(attrs["id"])
        if tag == "h1":
            self.h1 += 1
        if tag == "title":
            self.in_title = True
        if tag == "meta":
            name = attrs.get("name")
            if name:
                self.meta[name] = attrs.get("content", "")
            if attrs.get("name") == "viewport":
                self.has_viewport = True

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title.append(data)


def read(path):
    with io.open(path, "r", encoding="utf-8") as fh:
        return fh.read()


def resolve(from_file, href):
    parts = urlsplit(href)
    if parts.scheme in ("http", "https", "mailto", "tel", "javascript", "data"):
        return None, ""
    path = unquote(parts.path)
    if not path:
        return from_file, parts.fragment
    if path.startswith("/"):
        target = os.path.join(ROOT, path.lstrip("/"))
    else:
        target = os.path.normpath(os.path.join(os.path.dirname(from_file), path))
    return target, parts.fragment


def rel(path):
    return os.path.relpath(path, ROOT).replace("\\", "/")


def main():
    html_files = []
    for directory, _, files in os.walk(ROOT):
        if os.sep + "templates" in directory:
            continue
        for name in files:
            if name.endswith(".html"):
                html_files.append(os.path.join(directory, name))
    html_files.sort()

    errors = []
    warnings = []
    info = []
    parsed = {}
    total_links = 0

    for path in html_files:
        text = read(path)
        parser = PageParser()
        parser.feed(text)
        parsed[path] = (parser, text)
        page = rel(path)
        if parser.h1 != 1:
            errors.append("%s: h1 数量为 %d（应为 1）" % (page, parser.h1))
        if not parser.title or not "".join(parser.title).strip():
            errors.append("%s: 缺少 title" % page)
        if not parser.meta.get("description"):
            warnings.append("%s: 缺少 meta description" % page)
        if not parser.has_viewport:
            errors.append("%s: 缺少 viewport" % page)
        if not parser.has_lang:
            warnings.append("%s: html 缺少 lang" % page)
        if not parser.has_skip:
            warnings.append("%s: 缺少跳至主内容链接" % page)
        if parser.images_without_alt:
            errors.append("%s: %d 个 img 缺少 alt" % (page, parser.images_without_alt))
        dup = [item for item, count in Counter(parser.ids).items() if count > 1]
        if dup:
            errors.append("%s: 重复 id %s" % (page, ", ".join(dup)))

    for path, (parser, text) in parsed.items():
        page = rel(path)
        for href in parser.links:
            if not href or href.startswith("javascript:") or href.startswith("mailto:"):
                continue
            if href.startswith("http"):
                if "github.com" not in href and page not in ("credits.html",):
                    warnings.append("%s: 外部链接 %s（资料页外链建议核对）" % (page, href))
                continue
            target, fragment = resolve(path, href)
            total_links += 1
            if target is None:
                continue
            if not os.path.exists(target):
                errors.append("%s: 死链 %s" % (page, href))
                continue
            if fragment and target.endswith(".html"):
                try:
                    target_text = read(target)
                except Exception:
                    target_text = ""
                if ('id="%s"' % fragment) not in target_text:
                    warnings.append("%s: 锚点不存在 %s" % (page, href))
        for src in parser.resources:
            if src.startswith("http") or src.startswith("data:"):
                continue
            target, _ = resolve(path, src)
            if target and not os.path.exists(target):
                errors.append("%s: 资源缺失 %s" % (page, src))

    index_text = read(os.path.join(ROOT, "index.html"))
    zodiac_text = read(os.path.join(ROOT, "zodiac.html"))
    for name in NAMES:
        if name not in index_text:
            errors.append("index.html: 缺少生肖“%s”" % name)
    if "子鼠、丑牛、寅虎、卯兔、辰龙、巳蛇、午马、未羊、申猴、酉鸡、戌狗、亥猪" not in index_text:
        errors.append("index.html: 十二生肖与地支的完整对应缺失")
    if "又称属相" not in index_text or "又称属相" not in zodiac_text:
        errors.append("首页/图谱页缺少“又称属相”的定义说明")
    for animal in ANIMALS:
        if 'id="card-%s"' % animal not in zodiac_text:
            errors.append("zodiac.html: 缺少 %s 卡片" % animal)
        if 'href="animals/%s.html"' % animal not in zodiac_text:
            errors.append("zodiac.html: 缺少 %s 链接" % animal)
        if not os.path.exists(os.path.join(ROOT, "animals", animal + ".html")):
            errors.append("animals/%s.html 缺失" % animal)

    # 十二地支顺序
    order_positions = [index_text.find(b + n) for b, n in zip(BRANCHES, NAMES)]
    if any(pos < 0 for pos in order_positions):
        errors.append("首页缺少完整“地支 + 生肖”顺序")
    else:
        info.append("十二生肖顺序检查：子鼠 → 亥猪 完整")

    # 动物页前后链接闭环
    for idx, animal in enumerate(ANIMALS):
        path = os.path.join(ROOT, "animals", animal + ".html")
        text = read(path)
        prev_id = ANIMALS[(idx - 1) % 12]
        next_id = ANIMALS[(idx + 1) % 12]
        if 'href="%s.html"' % prev_id not in text:
            errors.append("animals/%s.html: 缺少上一肖链接" % animal)
        if 'href="%s.html"' % next_id not in text:
            errors.append("animals/%s.html: 缺少下一肖链接" % animal)
        if "集印" not in text:
            errors.append("animals/%s.html: 缺少集印提示" % animal)

    all_text = "\n".join(text for _, text in parsed.values())
    for old, message in [
        ("时辰星河", "旧品牌“时辰星河”仍有残留"),
        ("时辰试炼", "旧导航“时辰试炼”仍有残留"),
    ]:
        if old in all_text:
            errors.append(message)
    if "十二生肖·灵兽星河" not in index_text:
        errors.append("首页缺少统一品牌名")
    if "罗天祥" not in all_text or "张绍康" not in all_text:
        errors.append("页面缺少小组署名")
    if "All Rights Reserved" not in all_text and "保留所有权利" not in all_text:
        errors.append("缺少版权声明")
    if "不构成" not in all_text:
        warnings.append("内容边界提示不足")

    # 品牌重心检查：只提示，不判错
    zodiac_count = all_text.count("生肖")
    hour_count = all_text.count("时辰")
    info.append("全站关键词：生肖 %d 次 / 时辰 %d 次" % (zodiac_count, hour_count))
    if zodiac_count < hour_count:
        warnings.append("“时辰”出现次数高于“生肖”，请检查叙事重心")

    print("《十二生肖·灵兽星河》静态验收")
    print("=" * 44)
    print("页面：%d 个｜内部链接：%d 条" % (len(html_files), total_links))
    for item in info:
        print("· " + item)
    if warnings:
        print("\n提醒（%d）：" % len(warnings))
        for item in warnings:
            print("  ! " + item)
    if errors:
        print("\n错误（%d）：" % len(errors))
        for item in errors:
            print("  × " + item)
        return 1
    print("\n结果：通过。未发现死链、缺失资源、重复 id 或页面结构错误。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
