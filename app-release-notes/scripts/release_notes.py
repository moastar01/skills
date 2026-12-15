#!/usr/bin/env python3
"""release_notes.py - 从两个 git 标签之间的提交生成多语言发布说明。

只用 Python 标准库 + 系统 git，不调用任何付费 API。

示例：
  python3 release_notes.py --repo . --from v1.2.0 --to v1.3.0 \
      --locales zh-Hans,en,ja,de,ar --out notes/ --app-name Tuckivo \
      --translations notes-translations.csv
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import subprocess
import sys
import unicodedata
from xml.sax.saxutils import escape as xml_escape

WHATS_NEW_LIMIT = 4000          # App Store Connect「此版本的新增内容」，按字符计
X_LIMIT = 280                  # X 帖子加权字符上限
X_URL_WEIGHT = 23              # 每个链接按 t.co 计 23

# 默认标题（可在 --config 的 headings 里覆盖）
HEADINGS = {
    "zh-Hans": {"title": "更新内容", "breaking": "重要变更", "feat": "新功能", "perf": "体验优化", "fix": "问题修复", "other": "其他更新"},
    "zh-Hant": {"title": "更新內容", "breaking": "重要變更", "feat": "新功能", "perf": "體驗優化", "fix": "問題修復", "other": "其他更新"},
    "en": {"title": "What's New", "breaking": "Important changes", "feat": "New", "perf": "Improvements", "fix": "Fixes", "other": "Other changes"},
    "ja": {"title": "アップデート内容", "breaking": "重要なお知らせ", "feat": "新機能", "perf": "改善", "fix": "不具合の修正", "other": "その他の変更"},
    "ko": {"title": "업데이트 내용", "breaking": "중요한 변경 사항", "feat": "새로운 기능", "perf": "개선 사항", "fix": "버그 수정", "other": "기타 변경 사항"},
    "de": {"title": "Neuigkeiten", "breaking": "Wichtige Änderungen", "feat": "Neu", "perf": "Verbesserungen", "fix": "Fehlerbehebungen", "other": "Weitere Änderungen"},
    "fr": {"title": "Nouveautés", "breaking": "Changements importants", "feat": "Nouveautés", "perf": "Améliorations", "fix": "Corrections", "other": "Autres changements"},
    "es": {"title": "Novedades", "breaking": "Cambios importantes", "feat": "Novedades", "perf": "Mejoras", "fix": "Correcciones", "other": "Otros cambios"},
    "ar": {"title": "ما الجديد", "breaking": "تغييرات مهمة", "feat": "ميزات جديدة", "perf": "تحسينات", "fix": "إصلاحات", "other": "تغييرات أخرى"},
    "he": {"title": "מה חדש", "breaking": "שינויים חשובים", "feat": "חדש", "perf": "שיפורים", "fix": "תיקונים", "other": "שינויים נוספים"},
    "th": {"title": "มีอะไรใหม่", "breaking": "การเปลี่ยนแปลงสำคัญ", "feat": "ฟีเจอร์ใหม่", "perf": "การปรับปรุง", "fix": "การแก้ไข", "other": "การเปลี่ยนแปลงอื่น ๆ"},
    "hi": {"title": "नया क्या है", "breaking": "महत्वपूर्ण बदलाव", "feat": "नई सुविधाएँ", "perf": "सुधार", "fix": "बग फ़िक्स", "other": "अन्य बदलाव"},
}
RTL = {"ar", "he", "fa", "ur"}
GROUPS = ["breaking", "feat", "perf", "fix", "other"]

# Conventional Commits 类型 -> 分组；None 表示默认丢弃（噪音）
TYPE_MAP = {
    "feat": "feat", "feature": "feat",
    "fix": "fix", "bugfix": "fix", "hotfix": "fix",
    "perf": "perf", "improve": "perf", "improvement": "perf",
    "revert": "other", "security": "fix",
    "新增": "feat", "功能": "feat", "添加": "feat", "修复": "fix", "修正": "fix",
    "优化": "perf", "改进": "perf", "性能": "perf",
    "重构": None, "杂项": None, "构建": None, "测试": None, "文档": None, "样式": None,
    "refactor": None, "style": None, "chore": None, "ci": None,
    "build": None, "test": None, "tests": None, "docs": None, "release": None,
}

CC_RE = re.compile(r"^(?P<type>[A-Za-z\u4e00-\u9fff]+)(?:\((?P<scope>[^)]*)\))?(?P<bang>!)?\s*[:：]\s*(?P<desc>.+)$")
MERGE_RE = re.compile(r"^(Merge (branch|pull request|remote-tracking)|合并分支)", re.I)
URL_RE = re.compile(r"https?://\S+")
RLM = "\u200f"


def git(repo, *args):
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"git {' '.join(args)} 失败：{r.stderr.strip()}")
    return r.stdout


def read_commits(repo, start, end):
    rng = f"{start}..{end}" if start else end
    out = git(repo, "log", rng, "--format=%H%x1f%P%x1f%s%x1f%b%x1e")
    commits = []
    for rec in out.split("\x1e"):
        rec = rec.strip("\n")
        if not rec.strip():
            continue
        h, parents, subject, body = (rec.split("\x1f") + ["", "", "", ""])[:4]
        commits.append({"hash": h.strip(), "short": h.strip()[:7], "parents": parents.split(),
                        "subject": subject.strip(), "body": body.strip()})
    return commits


PR_SUFFIX_RE = re.compile(r"\s*\(#\d+\)\s*$")
TRAILER_RE = re.compile(
    r"^(?P<key>User-Note(?:-[A-Za-z0-9-]+)?|Release-Notes?)\s*[:：]\s*(?P<val>.*)$", re.I)
LOCALE_ALIASES = {
    "zh": "zh-Hans", "zh-cn": "zh-Hans", "zh-sg": "zh-Hans", "zh-hans": "zh-Hans",
    "zh-tw": "zh-Hant", "zh-hk": "zh-Hant", "zh-mo": "zh-Hant", "zh-hant": "zh-Hant",
}


def parse_trailers(body):
    """读取提交正文里的 User-Note / User-Note-<locale> / Release-Notes: skip。"""
    notes, generic, skip = {}, None, False
    for line in body.splitlines():
        m = TRAILER_RE.match(line.strip())
        if not m:
            continue
        key, val = m.group("key").lower(), m.group("val").strip()
        if key in ("release-note", "release-notes"):
            skip = skip or val.lower() in ("skip", "none", "hide", "no")
        elif key == "user-note":
            generic = val or generic
        elif val:
            notes[key[len("user-note-"):].replace("_", "-")] = val
    return notes, generic, skip


def trailer_for(c, loc):
    notes = c.get("trailer_notes") or {}
    low = loc.lower().replace("_", "-")
    cands = [low]
    canon = LOCALE_ALIASES.get(low) or LOCALE_ALIASES.get(low.split("-")[0])
    if canon:
        cands.append(canon.lower())
    cands += [a for a, k in LOCALE_ALIASES.items() if canon and k == canon]
    if "-" not in low:
        cands += [k for k in notes if k.split("-")[0] == low]
    elif low.split("-")[0] not in ("zh",):
        cands.append(low.split("-")[0])
    for k in cands:
        if notes.get(k):
            return notes[k]
    return c.get("trailer_generic")


def classify(c, keep_types, drop_types):
    """返回 (group 或 None, 说明)。None 表示丢弃。"""
    rv = re.match(r'^Revert\s+"(?P<orig>.+)"\s*$', c["subject"])
    if rv:
        c["desc"] = "Revert: " + rv.group("orig")
        return "other", "revert"
    if len(c["parents"]) > 1 or MERGE_RE.match(c["subject"]):
        return None, "merge"
    m = CC_RE.match(c["subject"])
    body = c["body"]
    breaking = bool(re.search(r"^BREAKING[ -]CHANGE\s*[:：]", body, re.M))
    if not m:
        return "other", "非约定式提交"
    t = m.group("type").lower()
    c["desc"] = m.group("desc").strip()
    c["scope"] = (m.group("scope") or "").strip()
    if m.group("bang"):
        breaking = True
    c["breaking"] = breaking
    if breaking and t not in drop_types:
        return "breaking", t
    if t in drop_types:
        return None, t
    if t in keep_types:
        return TYPE_MAP.get(t) or "other", t
    if t in TYPE_MAP:
        g = TYPE_MAP[t]
        return (g, t) if g else (None, t)
    return "other", t


def load_translations(path):
    """CSV 或 JSON。CSV 列：hash,<locale>...；JSON：{hash: {locale: text}}。hash 可用 7 位短哈希或完整哈希。
    行 key 也可以是 "feat" 这类分组名加 "_fallback"，保留给以后扩展，这里忽略。"""
    if not path:
        return {}
    table = {}
    if path.endswith(".json"):
        data = json.load(open(path, encoding="utf-8"))
        for k, v in data.items():
            table[k.strip()] = {loc: str(s).strip() for loc, s in v.items()}
    else:
        with open(path, encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                k = (row.get("hash") or "").strip()
                if not k:
                    continue
                table[k] = {loc: (v or "").strip() for loc, v in row.items() if loc and loc != "hash"}
    return table


def lookup(table, c):
    for k in (c["hash"], c["short"]):
        if k in table:
            return table[k]
    for k, v in table.items():
        if len(k) >= 7 and c["hash"].startswith(k):
            return v
    return {}


def x_weight(text):
    """近似 X 加权计数：链接计 23；U+0000–U+10FF、U+2000–U+200D、U+2010–U+201F、U+2032–U+2037 计 1，其余计 2。
    emoji 组合序列按单个 emoji 计，属近似值。"""
    urls = URL_RE.findall(text)
    rest = URL_RE.sub("", text)
    total = X_URL_WEIGHT * len(urls)
    chars = list(rest)
    i = 0
    while i < len(chars):
        ch = chars[i]
        cp = ord(ch)
        if cp in (0x200D, 0xFE0F, 0xFE0E) or 0x1F3FB <= cp <= 0x1F3FF or unicodedata.combining(ch):
            i += 1
            continue
        light = cp <= 0x10FF or 0x2000 <= cp <= 0x200D or 0x2010 <= cp <= 0x201F or 0x2032 <= cp <= 0x2037
        total += 1 if light else 2
        # 跳过紧随其后的 ZWJ 序列
        j = i + 1
        while j + 1 < len(chars) and ord(chars[j]) == 0x200D:
            j += 2
        i = max(i + 1, j) if j > i + 1 else i + 1
    return total


def headings_for(loc, cfg):
    low = loc.lower().replace("_", "-")
    canon = LOCALE_ALIASES.get(low) or (LOCALE_ALIASES.get(low.split("-")[0]) if low.startswith("zh") else None)
    if canon:
        base = dict(HEADINGS[canon])
    else:
        base = dict(HEADINGS.get(loc) or HEADINGS.get(loc.split("-")[0])
                    or next((v for k, v in HEADINGS.items() if k.lower() == low.split("-")[0]), None)
                    or HEADINGS["en"])
    base.update((cfg.get("headings") or {}).get(loc, {}))
    return base


def bullet(text, rtl):
    return f"- {RLM}{text}" if rtl else f"- {text}"


def render_md(loc, version, items, cfg, app_name):
    h = headings_for(loc, cfg)
    rtl = loc.split("-")[0] in RTL
    lines = [f"# {h['title']} {version}".rstrip(), ""]
    for g in GROUPS:
        rows = [it for it in items if it["group"] == g]
        if not rows:
            continue
        lines.append(f"## {h[g]}")
        lines.append("")
        for it in rows:
            lines.append(bullet(it["text"][loc], rtl))
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def render_whats_new(loc, items, cfg):
    """App Store「此版本的新增内容」用纯文本：不支持 HTML/Markdown，所以不用 # 和 -。"""
    h = headings_for(loc, cfg)
    rtl = loc.split("-")[0] in RTL
    blocks = []
    for g in GROUPS:
        rows = [it for it in items if it["group"] == g]
        if not rows:
            continue
        head = (RLM + h[g] + ":") if rtl else (h[g] + ("：" if loc.startswith(("zh", "ja")) else ":"))
        body = [(RLM + "• " + it["text"][loc]) if rtl else ("• " + it["text"][loc]) for it in rows]
        blocks.append("\n".join([head] + body))
    return "\n\n".join(blocks) + "\n"


def render_html(loc, version, items, cfg):
    h = headings_for(loc, cfg)
    rtl = loc.split("-")[0] in RTL
    d = ' dir="rtl"' if rtl else ""
    out = ["<!DOCTYPE html>", f'<html lang="{loc}"{d}><head><meta charset="utf-8">',
           f"<title>{xml_escape(h['title'])} {xml_escape(version)}</title></head><body>",
           f"<h1>{xml_escape(h['title'])} {xml_escape(version)}</h1>"]
    for g in GROUPS:
        rows = [it for it in items if it["group"] == g]
        if not rows:
            continue
        out.append(f"<h2>{xml_escape(h[g])}</h2>")
        out.append("<ul>")
        out += [f"<li>{xml_escape(it['text'][loc])}</li>" for it in rows]
        out.append("</ul>")
    out.append("</body></html>")
    return "\n".join(out) + "\n"


def detect_source_locale(desc, default, locales):
    """提交描述里有假名就当日文、有汉字就当中文，其余用 --source-locale。
    这样中英文混写提交的仓库不会把中文描述塞进 en 列。"""
    if re.search(r"[\u3040-\u30ff]", desc):
        cands = [l for l in locales if l.split("-")[0] == "ja"]
        if cands:
            return cands[0]
    if re.search(r"[\u4e00-\u9fff]", desc):
        pref = ["zh-Hans", "zh-CN", "zh", "zh-Hant", "zh-TW", "zh-HK"]
        for p in pref:
            if p in locales:
                return p
        cands = [l for l in locales if l.startswith("zh")]
        if cands:
            return cands[0]
    return default


def fail(msg):
    print(f"错误 / error: {msg}", file=sys.stderr)
    sys.exit(2)


def main(argv=None):
    ap = argparse.ArgumentParser(description="从 git 历史生成多语言发布说明（草稿 + 检查）")
    ap.add_argument("--repo", default=".")
    ap.add_argument("--from", dest="start", help="上一个发布标签，例如 v1.2.0（不含该标签）")
    ap.add_argument("--to", dest="end", default="HEAD", help="本次发布标签或提交，默认 HEAD")
    ap.add_argument("--version", help="对外版本号（CFBundleShortVersionString），默认取 --to 去掉开头的 v")
    ap.add_argument("--build", default="", help="构建号（CFBundleVersion），用于 Sparkle 片段")
    ap.add_argument("--locales", default="zh-Hans,en", help="逗号分隔，例如 zh-Hans,en,ja,de,ar")
    ap.add_argument("--source-locale", default="en", help="提交信息所用语言；该语言缺译文时直接用提交描述")
    ap.add_argument("--translations", help="译文表 CSV/JSON：hash,<locale>,...")
    ap.add_argument("--config", help="JSON：headings 覆盖、keep_types、drop_types、exclude_hashes")
    ap.add_argument("--out", default="release-notes-out")
    ap.add_argument("--app-name", default="")
    ap.add_argument("--app-names", help="JSON：{locale: name} 各语言的应用名，用于 X 草稿标题")
    ap.add_argument("--url", default="", help="发布帖里的链接（官网或 App Store）")
    ap.add_argument("--notes-base-url", default="", help="Sparkle 分语言 releaseNotesLink 的基础 URL")
    ap.add_argument("--limit", type=int, default=WHATS_NEW_LIMIT)
    ap.add_argument("--strict", action="store_true", help="有超长或缺失译文时以非 0 退出")
    a = ap.parse_args(argv)

    for label, path in (("--config", a.config), ("--translations", a.translations), ("--app-names", a.app_names)):
        if path and not os.path.isfile(path):
            fail(f"{label} 文件不存在 / file not found: {path}")
    try:
        cfg = json.load(open(a.config, encoding="utf-8")) if a.config else {}
        app_names = json.load(open(a.app_names, encoding="utf-8")) if a.app_names else {}
    except json.JSONDecodeError as e:
        fail(f"JSON 格式错误 / invalid JSON: {e}")
    locales = [x.strip() for x in a.locales.split(",") if x.strip()]
    if a.source_locale not in locales:
        locales.append(a.source_locale)
    version = a.version or re.sub(r"^[vV]", "", a.end if a.end != "HEAD" else "")
    keep = set(t.lower() for t in cfg.get("keep_types", []))
    drop = set(t.lower() for t in cfg.get("drop_types", []))
    exclude = set(cfg.get("exclude_hashes", []))

    commits = read_commits(a.repo, a.start, a.end)
    table = load_translations(a.translations)
    items, dropped, unknown_types = [], [], []
    for c in commits:
        notes, generic, skip = parse_trailers(c["body"])
        c.update(trailer_notes=notes, trailer_generic=generic)
        if skip:
            dropped.append((c["short"], c["subject"], "Release-Notes: skip"))
            continue
        if c["short"] in exclude or c["hash"] in exclude:
            dropped.append((c["short"], c["subject"], "exclude_hashes"))
            continue
        g, why = classify(c, keep, drop)
        if g is None:
            dropped.append((c["short"], c["subject"], why))
            continue
        if why == "非约定式提交":
            unknown_types.append((c["short"], c["subject"]))
        desc = PR_SUFFIX_RE.sub("", c.get("desc") or c["subject"])
        tr = dict(lookup(table, c))
        from_trailer = {}
        for loc in locales:
            if not tr.get(loc):
                v = trailer_for(c, loc)
                if v:
                    tr[loc] = v
                    from_trailer[loc] = True
        src = detect_source_locale(desc, a.source_locale, locales)
        text, missing = {}, []
        for loc in locales:
            if tr.get(loc):
                text[loc] = tr[loc]
            elif loc == src:
                text[loc] = desc
            else:
                text[loc] = f"[TODO {loc}] {desc}"
                missing.append(loc)
        items.append({"hash": c["short"], "group": g, "type": why, "source": desc,
                      "scope": c.get("scope", ""), "text": text, "missing": missing})

    if not items:
        print("警告 / warning: 这个范围内没有可写进发布说明的提交（检查 --from/--to 是否写反，或提交是否都是 chore/ci 等）",
              file=sys.stderr)
        if a.strict:
            sys.exit(1)
    os.makedirs(a.out, exist_ok=True)
    report = {"range": f"{a.start or '(root)'}..{a.end}", "version": version, "locales": locales,
              "kept": len(items), "dropped": [{"hash": h, "subject": s, "reason": r} for h, s, r in dropped],
              "non_conventional": [{"hash": h, "subject": s} for h, s in unknown_types], "per_locale": {}}
    problems = 0
    asc_rows = []
    for loc in locales:
        d = os.path.join(a.out, loc)
        os.makedirs(d, exist_ok=True)
        md = render_md(loc, version, items, cfg, a.app_name)
        wn = render_whats_new(loc, items, cfg)
        open(os.path.join(d, "release-notes.md"), "w", encoding="utf-8").write(md)
        open(os.path.join(d, "whats-new.txt"), "w", encoding="utf-8").write(wn)
        open(os.path.join(d, "release-notes.html"), "w", encoding="utf-8").write(render_html(loc, version, items, cfg))
        payload = {"locale": loc, "version": version, "whatsNew": wn.rstrip("\n")}
        json.dump(payload, open(os.path.join(d, "appstoreconnect.json"), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=2)
        with open(os.path.join(d, "appstoreconnect.csv"), "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(["locale", "version", "whatsNew"])
            w.writerow([loc, version, wn.rstrip("\n")])
        asc_rows.append([loc, version, wn.rstrip("\n")])
        chars = len(wn.rstrip("\n"))
        nbytes = len(wn.rstrip("\n").encode("utf-8"))
        miss = [it["hash"] for it in items if loc in it["missing"]]
        over = chars > a.limit
        problems += int(over) + len(miss)
        report["per_locale"][loc] = {"whats_new_chars": chars, "whats_new_utf8_bytes": nbytes,
                                    "limit": a.limit, "over_limit": over, "missing_translations": miss}
        # X 帖草稿：标题 + 前 3 条 + 链接
        h = headings_for(loc, cfg)
        rtl = loc.split("-")[0] in RTL
        x_order = ["breaking", "feat", "perf", "fix", "other"]
        top = sorted(items, key=lambda it: x_order.index(it["group"]))[:3]
        name = app_names.get(loc) or a.app_name
        post_lines = [f"{name} {version} {h['title']}".strip()] + [bullet(it["text"][loc], rtl) for it in top]
        if a.url:
            post_lines.append(a.url)
        post = "\n".join((RLM + x if rtl and not x.startswith(RLM) else x) for x in post_lines) + "\n"
        open(os.path.join(d, "x-post-draft.txt"), "w", encoding="utf-8").write(post)
        report["per_locale"][loc]["x_post_weighted"] = x_weight(post.rstrip("\n").replace(RLM, ""))
        report["per_locale"][loc]["x_post_over_280"] = report["per_locale"][loc]["x_post_weighted"] > X_LIMIT

    with open(os.path.join(a.out, "appstoreconnect-all.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["locale", "version", "whatsNew"])
        w.writerows(asc_rows)

    # 审阅表：每条保留项一行，方便人工改写成用户视角并补译文
    with open(os.path.join(a.out, "review.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["hash", "group", "type", "scope", "source"] + locales)
        for it in items:
            w.writerow([it["hash"], it["group"], it["type"], it["scope"], it["source"]] +
                       ["" if loc in it["missing"] else it["text"][loc] for loc in locales])

    # Sparkle appcast 片段（签名和下载地址需要自己用 sign_update / generate_appcast 补）
    if a.notes_base_url or a.build:
        base = a.notes_base_url.rstrip("/")
        lines = ['<item xmlns:sparkle="http://www.andymatuschak.org/xml-namespaces/sparkle">', f"  <title>{xml_escape((a.app_name + ' ' + version).strip())}</title>"]
        if a.build:
            lines += [f"  <sparkle:version>{xml_escape(a.build)}</sparkle:version>",
                      f"  <sparkle:shortVersionString>{xml_escape(version)}</sparkle:shortVersionString>"]
        else:
            lines.append(f"  <sparkle:version>{xml_escape(version)}</sparkle:version>")
        if base:
            for loc in locales:
                lines.append(f'  <sparkle:releaseNotesLink xml:lang="{loc}">{xml_escape(base)}/{loc}/release-notes.html</sparkle:releaseNotesLink>')
        else:
            lines.append("  <!-- 没有提供 notes-base-url 参数：请补上各语言的 sparkle:releaseNotesLink，或把说明内嵌到 <description> -->")
        lines.append("  <!-- enclosure：url、length、sparkle:edSignature 用 sign_update 生成后填入 -->")
        lines.append("</item>")
        open(os.path.join(a.out, "sparkle-item.xml"), "w", encoding="utf-8").write("\n".join(lines) + "\n")

    json.dump(report, open(os.path.join(a.out, "report.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

    print(f"范围 {report['range']}：保留 {len(items)} 条，丢弃 {len(dropped)} 条")
    for h, s, r in dropped:
        print(f"  丢弃 {h} [{r}] {s}")
    for h, s in unknown_types:
        print(f"  注意：非约定式提交，已归入「其他更新」，请人工判断 {h} {s}")
    for loc, r in report["per_locale"].items():
        flag = "超长!" if r["over_limit"] else "ok"
        print(f"  [{loc}] What's New {r['whats_new_chars']}/{r['limit']} 字符（{r['whats_new_utf8_bytes']} 字节）{flag}；"
              f"缺译文 {len(r['missing_translations'])} 条；X 草稿加权 {r['x_post_weighted']}/280")
    print(f"输出目录：{a.out}")
    return 1 if (a.strict and problems) else 0


if __name__ == "__main__":
    sys.exit(main())
