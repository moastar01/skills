#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_metadata.py — 校验 App Store 各语言商店元数据是否符合 Apple 的字段限制。
Validate App Store per-locale metadata against Apple's field limits.

只用 Python 3 标准库（3.8+），macOS / Linux / Windows 都能运行。
Standard library only (Python 3.8+); runs on macOS, Linux and Windows.

输入 / Input:
  * CSV：第一行是表头，一行一个语言。关键词里有英文逗号，整个单元格要用英文双引号包起来。
  * JSON：数组 [{...}, {...}]，或 {"locales": [...]}，或 {"zh-Hans": {...}, "en-US": {...}}（键当 locale）。
  字段名（大小写、空格、下划线、连字符不敏感）：
    locale, name, subtitle, keywords, promotional_text, description, whats_new,
    support_url, marketing_url, privacy_policy_url

退出码 / Exit code: 0 = 没有错误；1 = 有错误（加 --strict 时警告也算）；2 = 文件读不了或格式不对。
"""
import argparse
import csv
import io
import json
import re
import sys
import unicodedata
from collections import Counter

# Apple 官方限制（见 SKILL.md 第 4 节与参考来源）
LIMITS = {
    "name": (2, 30),          # 2–30 个字符
    "subtitle": (0, 30),      # 最多 30 个字符
    "promotional_text": (0, 170),  # 最多 170 个字符
    "description": (0, 4000), # 最多 4000 个字符
    "whats_new": (0, 4000),   # 最多 4000 个字符
}
KEYWORDS_MAX_BYTES = 100      # 关键词总共最多 100 字节（UTF-8）
KEYWORD_MIN_CHARS = 3         # 每个关键词要「多于两个字符」

# App Store Connect 的 50 个元数据语言及 API locale 短代码
ASC_LOCALES = {
    "ar-SA": "Arabic", "bn-BD": "Bengali", "ca": "Catalan",
    "zh-Hans": "Chinese (Simplified)", "zh-Hant": "Chinese (Traditional)",
    "hr": "Croatian", "cs": "Czech", "da": "Danish", "nl-NL": "Dutch",
    "en-AU": "English (Australia)", "en-CA": "English (Canada)",
    "en-GB": "English (U.K.)", "en-US": "English (U.S.)", "fi": "Finnish",
    "fr-FR": "French", "fr-CA": "French (Canada)", "de-DE": "German",
    "el": "Greek", "gu-IN": "Gujarati", "he": "Hebrew", "hi": "Hindi",
    "hu": "Hungarian", "id": "Indonesian", "it": "Italian", "ja": "Japanese",
    "kn-IN": "Kannada", "ko": "Korean", "ms": "Malay", "ml-IN": "Malayalam",
    "mr-IN": "Marathi", "no": "Norwegian", "or-IN": "Odia", "pl": "Polish",
    "pt-BR": "Portuguese (Brazil)", "pt-PT": "Portuguese (Portugal)",
    "pa-IN": "Punjabi", "ro": "Romanian", "ru": "Russian", "sk": "Slovak",
    "sl-SI": "Slovenian", "es-MX": "Spanish (Mexico)", "es-ES": "Spanish (Spain)",
    "sv": "Swedish", "ta-IN": "Tamil", "te-IN": "Telugu", "th": "Thai",
    "tr": "Turkish", "uk": "Ukrainian", "ur-PK": "Urdu", "vi": "Vietnamese",
}
_ASC_LOWER = {k.lower(): k for k in ASC_LOCALES}

# 常见但不是 App Store Connect 短代码的写法 → 建议改成的短代码
LOCALE_HINTS = {
    "zh": "zh-Hans 或 zh-Hant", "zh-cn": "zh-Hans", "zh-sg": "zh-Hans",
    "zh-tw": "zh-Hant", "zh-hk": "zh-Hant", "zh-hant-tw": "zh-Hant",
    "zh-hans-cn": "zh-Hans", "en": "en-US / en-GB / en-AU / en-CA",
    "de": "de-DE", "fr": "fr-FR", "es": "es-ES 或 es-MX", "pt": "pt-BR 或 pt-PT",
    "nl": "nl-NL", "ar": "ar-SA", "nb": "no", "nb-no": "no", "sl": "sl-SI",
    "bn": "bn-BD", "ur": "ur-PK", "iw": "he",
}

ALIASES = {
    "locale": "locale", "language": "locale", "lang": "locale", "语言": "locale",
    "name": "name", "appname": "name", "名称": "name", "名字": "name",
    "subtitle": "subtitle", "副标题": "subtitle",
    "keywords": "keywords", "keyword": "keywords", "关键词": "keywords", "关键字": "keywords",
    "promotionaltext": "promotional_text", "promo": "promotional_text",
    "promotext": "promotional_text", "推广文本": "promotional_text", "宣传文本": "promotional_text",
    "description": "description", "描述": "description", "简介": "description",
    "whatsnew": "whats_new", "whatsnewinthisversion": "whats_new",
    "releasenotes": "whats_new", "新功能": "whats_new", "版本更新说明": "whats_new",
    "supporturl": "support_url", "marketingurl": "marketing_url",
    "privacypolicyurl": "privacy_policy_url", "privacyurl": "privacy_policy_url",
}
TEXT_FIELDS = ["name", "subtitle", "keywords", "promotional_text", "description", "whats_new"]
URL_FIELDS = ["support_url", "marketing_url", "privacy_policy_url"]
FIELD_LABEL = {
    "name": "名称 Name", "subtitle": "副标题 Subtitle", "keywords": "关键词 Keywords",
    "promotional_text": "推广文本 Promotional Text", "description": "描述 Description",
    "whats_new": "新功能 What's New",
}

# 双向控制字符：正常的 RTL 文本不需要手写这些；夹在里面常导致显示顺序错乱
BIDI_CONTROLS = {"\u200e", "\u200f", "\u202a", "\u202b", "\u202c", "\u202d", "\u202e",
                 "\u2066", "\u2067", "\u2068", "\u2069"}
PLACEHOLDER_RE = re.compile(r"(\{\{|\}\}|\[\[|\]\]|<[^>]{1,40}>|\bTODO\b|\bTBD\b|\bFIXME\b|待补|待定|占位|XXX)", re.I)
HTML_RE = re.compile(r"</?[a-zA-Z][^>]*>|&(nbsp|amp|lt|gt|quot);")
PRICE_RE = re.compile(r"(免费|免費|限时免费|打折|折扣|\bfree\b|\bsale\b|\bdiscount\b|[$€£¥￥]\s?\d|\d+\s?(元|円|원))", re.I)
LATIN_PLURAL_LOCALES = ("en-",)


def norm_key(k):
    k = str(k).strip().lstrip("\ufeff")
    k = re.sub(r"[\s_\-]+", "", k).lower()
    return ALIASES.get(k, k)


def graphemes(s):
    """按「用户看到的字符」（字素簇）计数：组合符号、emoji 组合、旗帜等算 1 个。"""
    count, prev_zwj, ri_run = 0, False, 0
    for ch in s:
        cp = ord(ch)
        combining = (unicodedata.combining(ch) != 0
                     or unicodedata.category(ch) in ("Mn", "Me")
                     or 0xFE00 <= cp <= 0xFE0F          # 变体选择符
                     or 0x1F3FB <= cp <= 0x1F3FF        # emoji 肤色
                     or cp == 0x200D)
        if ch == "\r":
            continue
        if combining or prev_zwj:
            prev_zwj = (cp == 0x200D)
            continue
        if 0x1F1E6 <= cp <= 0x1F1FF:                     # 区域指示符，两个组成一面旗
            ri_run += 1
            if ri_run % 2 == 0:
                continue
        else:
            ri_run = 0
        count += 1
        prev_zwj = False
    return count


def utf8_len(s):
    return len(s.encode("utf-8"))


class Report:
    def __init__(self):
        self.items = []  # (level, locale, field, message)

    def add(self, level, locale, field, msg):
        self.items.append((level, locale, field, msg))

    def count(self, level):
        return sum(1 for i in self.items if i[0] == level)


def load_rows(path):
    with open(path, "rb") as f:
        raw = f.read()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise ValueError("文件不是 UTF-8 编码，请另存为 UTF-8（Excel 选「CSV UTF-8」）/ file is not UTF-8")
    stripped = text.lstrip()
    rows = []
    if path.lower().endswith(".json") or stripped[:1] in "[{":
        data = json.loads(text)
        if isinstance(data, dict) and isinstance(data.get("locales"), list):
            data = data["locales"]
        if isinstance(data, dict):
            data = [dict(v, locale=v.get("locale", k)) if isinstance(v, dict) else {"locale": k}
                    for k, v in data.items()]
        if not isinstance(data, list):
            raise ValueError("JSON 顶层必须是数组或对象 / top level must be an array or object")
        for item in data:
            if not isinstance(item, dict):
                raise ValueError("JSON 数组里的每一项必须是对象 / each item must be an object")
            rows.append({norm_key(k): ("" if v is None else str(v)) for k, v in item.items()})
    else:
        reader = csv.reader(io.StringIO(text))
        header = next(reader, None)
        if not header:
            raise ValueError("CSV 为空 / empty CSV")
        keys = [norm_key(h) for h in header]
        if "locale" not in keys:
            raise ValueError("CSV 表头里没有 locale 列（请用英文逗号分隔，分号分隔不行）/ no 'locale' column in header")
        for n, rec in enumerate(reader, start=2):
            if not any(c.strip() for c in rec):
                continue
            row = {}
            for k, v in zip(keys, rec):
                row[k] = v
            if len(rec) > len(keys):
                row["_extra_columns"] = str(len(rec) - len(keys))
            row["_line"] = str(n)
            rows.append(row)
    return rows


def split_keywords(s):
    return [k.strip() for k in s.split(",")]


def check_row(row, rep, opts, primary_row):
    loc_raw = row.get("locale", "").strip()
    loc = loc_raw or "(缺少 locale)"
    where = f"第 {row['_line']} 行" if "_line" in row else ""

    if "_extra_columns" in row:
        rep.add("ERROR", loc, "-", f"{where} 列数多于表头，通常是关键词里的逗号没有用双引号包住整个单元格")

    # locale
    canon = _ASC_LOWER.get(loc_raw.lower())
    if not loc_raw:
        rep.add("ERROR", loc, "locale", f"{where} 缺少 locale")
    elif canon is None:
        hint = LOCALE_HINTS.get(loc_raw.lower())
        rep.add("ERROR", loc, "locale",
                f"「{loc_raw}」不是 App Store Connect 的语言短代码" + (f"，应写 {hint}" if hint else "")
                + "（完整列表见 SKILL.md 第 2 节）")
    elif canon != loc_raw:
        rep.add("WARN", loc, "locale", f"大小写与官方短代码不一致，建议写 {canon}")
    loc_id = canon or loc_raw

    # 通用字符检查
    for f in TEXT_FIELDS:
        v = row.get(f)
        if v is None:
            continue
        if v != v.strip() and v.strip():
            rep.add("WARN", loc, f, "开头或结尾有空白字符")
        if "\ufffd" in v:
            rep.add("ERROR", loc, f, "含有乱码替换符 U+FFFD，文件可能不是 UTF-8 编码")
        bad = sorted({c for c in v if unicodedata.category(c) == "Cc" and c not in "\n\t"} |
                     {c for c in v if c in BIDI_CONTROLS})
        if bad:
            rep.add("WARN", loc, f, "含有控制字符或双向控制符：" + " ".join(f"U+{ord(c):04X}" for c in bad))
        m = PLACEHOLDER_RE.search(v)
        if m:
            rep.add("WARN", loc, f, f"疑似占位符或模板残留：「{m.group(0)}」")

    # 名称、副标题、推广文本、描述、新功能：按字符数
    for f, (lo, hi) in LIMITS.items():
        v = row.get(f)
        if v is None or v == "":
            if f == "name":
                rep.add("WARN", loc, f, "名称为空（名称是必填项）")
            if f == "description":
                rep.add("WARN", loc, f, "描述为空（描述是必填项）")
            continue
        n, cp = graphemes(v), len(v)
        label = f"{n} 字符"
        if cp != n:
            label += f"（{cp} 个码位）"
        if n > hi:
            rep.add("ERROR", loc, f, f"{label}，超过上限 {hi}")
        elif lo and n < lo:
            rep.add("ERROR", loc, f, f"{label}，少于最少 {lo} 个字符")
        elif n >= hi * 0.9 and hi <= 170:
            rep.add("WARN", loc, f, f"{label}，已接近上限 {hi}，留意商店页面上的截断")
        if f == "description" and HTML_RE.search(v):
            rep.add("ERROR", loc, f, "描述不支持 HTML，请改成纯文本和换行")

    # 关键词：按 UTF-8 字节
    kw = row.get("keywords")
    if kw is None or kw.strip() == "":
        rep.add("WARN", loc, "keywords", "关键词为空（关键词是必填项）")
    else:
        b = utf8_len(kw)
        if b > KEYWORDS_MAX_BYTES:
            rep.add("ERROR", loc, "keywords", f"{b} 字节（UTF-8），超过上限 {KEYWORDS_MAX_BYTES} 字节")
        elif b >= 90:
            rep.add("INFO", loc, "keywords", f"{b} 字节，接近 100 字节上限")
        if "，" in kw or "、" in kw:
            rep.add("WARN", loc, "keywords", "含有中文逗号「，」或顿号「、」，分隔关键词要用英文逗号 ,")
        if re.search(r",\s", kw):
            rep.add("WARN", loc, "keywords", "逗号后面有空格，空格也占字节；建议写成 a,b,c")
        terms = split_keywords(kw)
        if any(t == "" for t in terms):
            rep.add("WARN", loc, "keywords", "有空的关键词（连续逗号或开头/结尾是逗号）")
        terms = [t for t in terms if t]
        uniq_terms = list(dict.fromkeys(t.casefold() for t in terms))
        for t in dict.fromkeys(terms):
            if graphemes(t) < KEYWORD_MIN_CHARS:
                rep.add("ERROR", loc, "keywords", f"关键词「{t}」只有 {graphemes(t)} 个字符，每个关键词要多于两个字符")
        lower = [t.casefold() for t in terms]
        for t, c in Counter(lower).items():
            if c > 1:
                rep.add("WARN", loc, "keywords", f"关键词「{t}」重复了 {c} 次")
        # 与名称、副标题重复（名称会被用于搜索，Apple 建议不重复；副标题只作提示）
        def contains(text, tl):
            text = text.casefold()
            return tl in set(re.findall(r"\w+", text)) or (not tl.isascii() and len(tl) >= 2 and tl in text)
        for tl in uniq_terms:
            t = tl
            if contains(row.get("name", ""), tl):
                rep.add("WARN", loc, "keywords", f"关键词「{t}」已出现在名称里，Apple 建议关键词不要重复应用名")
            elif contains(row.get("subtitle", ""), tl):
                rep.add("INFO", loc, "keywords", f"关键词「{t}」已出现在副标题里，可考虑换成别的词")
        # 英语复数
        if loc_id.startswith(LATIN_PLURAL_LOCALES) or loc_id in ("en-GB",):
            s = set(lower)
            for t in lower:
                if t.endswith("s") and t[:-1] in s:
                    rep.add("WARN", loc, "keywords", f"「{t}」和「{t[:-1]}」是单复数，通常只留一个")
        for t in terms:
            if t.casefold() in ("app", "apps", "应用", "应用软件"):
                rep.add("WARN", loc, "keywords", f"关键词「{t}」没有区分度")
        if re.search(r"[#@]", kw):
            rep.add("INFO", loc, "keywords", "含有 # 或 @，除非是品牌的一部分，否则不必加")

    # 价格、促销用语（审核指南 2.3.7）
    for f in ("name", "subtitle"):
        v = row.get(f, "")
        if v and PRICE_RE.search(v):
            rep.add("WARN", loc, f, f"疑似价格或促销用语「{PRICE_RE.search(v).group(0)}」，审核指南 2.3.7 不允许元数据里出现价格")

    # 链接
    for f in URL_FIELDS:
        v = row.get(f, "").strip()
        if v and not re.match(r"^https?://[^\s/$.?#].[^\s]*$", v, re.I):
            rep.add("ERROR", loc, f, f"链接「{v}」要写完整，包含 http:// 或 https://")

    # 与源语言相同：可能忘了翻译
    if opts.primary and primary_row is not None and primary_row is not row:
        same = [f for f in ("description", "subtitle")
                if row.get(f, "").strip() and row.get(f, "").strip() == primary_row.get(f, "").strip()]
        if same:
            rep.add("WARN", loc, ",".join(same), "与源语言完全相同，可能忘了本地化")
    return loc_id


def summary_table(rows):
    cols = ["name", "subtitle", "keywords", "promotional_text", "description", "whats_new"]
    head = ["locale", "name", "subtitle", "keywords(B)", "promo", "desc", "whats_new"]
    lines = [head]
    for r in rows:
        line = [r.get("locale", "").strip() or "?"]
        for c in cols:
            v = r.get(c, "")
            if c not in r or v == "":
                line.append("-")
            elif c == "keywords":
                line.append(str(utf8_len(v)))
            else:
                line.append(str(graphemes(v)))
        lines.append(line)
    widths = [max(len(l[i]) for l in lines) for i in range(len(head))]
    out = []
    for i, l in enumerate(lines):
        out.append("  ".join(x.ljust(widths[j]) for j, x in enumerate(l)).rstrip())
        if i == 0:
            out.append("  ".join("-" * w for w in widths))
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description="校验 App Store 各语言元数据 / Validate App Store per-locale metadata")
    ap.add_argument("file", help="metadata.csv 或 metadata.json")
    ap.add_argument("--primary", help="源语言 locale（检查其他语言是否忘了翻译），默认取第一行")
    ap.add_argument("--strict", action="store_true", help="有警告时也返回 1")
    ap.add_argument("--json", action="store_true", help="以 JSON 输出结果")
    opts = ap.parse_args(argv)

    try:
        rows = load_rows(opts.file)
    except (OSError, ValueError, UnicodeDecodeError, json.JSONDecodeError, csv.Error) as e:
        print(f"读取失败 / cannot read {opts.file}: {e}", file=sys.stderr)
        return 2
    if not rows:
        print("文件里没有任何语言 / no locale rows", file=sys.stderr)
        return 2

    rep = Report()
    primary_row = rows[0]
    if opts.primary:
        primary_row = next((r for r in rows if r.get("locale", "").strip().lower() == opts.primary.lower()), rows[0])
        if primary_row is rows[0] and rows[0].get("locale", "").strip().lower() != opts.primary.lower():
            rep.add("WARN", "-", "-", f"找不到 --primary {opts.primary}，改用第一行")

    seen = Counter()
    ids = []
    for r in rows:
        ids.append(check_row(r, rep, opts, primary_row))
        seen[r.get("locale", "").strip().lower()] += 1
    for loc, c in seen.items():
        if loc and c > 1:
            rep.add("ERROR", loc, "locale", f"出现了 {c} 次")

    # 跨语言：关键词与其他语言完全相同
    kws = {}
    for r, lid in zip(rows, ids):
        k = r.get("keywords", "").strip().casefold()
        if k:
            kws.setdefault(k, []).append(lid)
    for k, locs in kws.items():
        if len(locs) > 1 and len({l.split("-")[0] for l in locs}) > 1:
            rep.add("INFO", ",".join(locs), "keywords", "这些语言的关键词完全相同，确认是否按当地用户的搜索习惯重写过")

    errors, warns = rep.count("ERROR"), rep.count("WARN")
    if opts.json:
        print(json.dumps({
            "locales": ids, "errors": errors, "warnings": warns,
            "items": [{"level": a, "locale": b, "field": c, "message": d} for a, b, c, d in rep.items],
        }, ensure_ascii=False, indent=2))
    else:
        print(f"检查 {len(rows)} 个语言 / checked {len(rows)} locales: {opts.file}\n")
        print(summary_table(rows))
        print()
        order = {"ERROR": 0, "WARN": 1, "INFO": 2}
        for level, loc, field, msg in sorted(rep.items, key=lambda i: order[i[0]]):
            print(f"[{level}] {loc} · {field}: {msg}")
        if not rep.items:
            print("没有发现问题 / no issues found")
        print(f"\n结果 / result: {errors} 个错误 error(s), {warns} 个警告 warning(s)")
    if errors or (opts.strict and warns):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
