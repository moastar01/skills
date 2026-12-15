#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
check_china_metadata.py — 中国大陆 App Store 上架前的元数据与备案一致性检查。
Pre-flight check of App Store metadata for the China mainland storefront,
including consistency between the ICP/APP filing and the Simplified Chinese metadata.

只用 Python 3 标准库（3.8+），macOS / Linux / Windows 都能跑。
Standard library only (Python 3.8+); runs on macOS, Linux and Windows.

输入 / Input（与 app-store-localization 的 metadata 文件格式兼容）：
  CSV : 第一行表头，一行一个语言。含英文逗号的关键词单元格要用英文双引号包起来。
  JSON: [{...}]、{"locales": [...]} 或 {"zh-Hans": {...}, ...}
  字段: locale, name, subtitle, keywords, promotional_text, description, whats_new,
        support_url, marketing_url, privacy_policy_url

示例 / Example:
  python3 check_china_metadata.py metadata.csv --primary zh-Hans \
      --icp-number "京ICP备12345678号-2A" --filed-name "示例架" --category productivity

退出码 / Exit code: 0 = 无错误；1 = 有错误（--strict 时警告也算）；2 = 文件读不了或格式不对。
"""
import argparse
import csv
import io
import json
import re
import sys
import unicodedata

LIMITS = {"name": (2, 30), "subtitle": (0, 30), "promotional_text": (0, 170),
          "description": (0, 4000), "whats_new": (0, 4000)}
KEYWORDS_MAX_BYTES = 100
KEYWORD_MIN_CHARS = 3

ALIASES = {
    "locale": "locale", "language": "locale", "lang": "locale",
    "name": "name", "appname": "name", "title": "name",
    "subtitle": "subtitle",
    "keywords": "keywords", "keyword": "keywords",
    "promotionaltext": "promotional_text", "promo": "promotional_text",
    "description": "description",
    "whatsnew": "whats_new", "whatsnewinthisversion": "whats_new", "releasenotes": "whats_new",
    "supporturl": "support_url", "marketingurl": "marketing_url",
    "privacypolicyurl": "privacy_policy_url", "privacyurl": "privacy_policy_url",
}

# 启发式风险词：命中只代表“需要人工确认”，不等于一定违规。
# 每项：(正则, 级别, 说明)
RISK_RULES = [
    (r"免费|限免|打折|优惠价|最低价|特价|\bfree\b|\bsale\b|無料|無料版|kostenlos|gratis|مجان", "warn",
     "价格/促销词：名称、副标题、关键词等元数据不应包含价格信息（审核指南 2.3.7）"),
    (r"安卓|android|google\s*play|鸿蒙|harmonyos|تطبيقات\s*أندرويد", "warn",
     "其他平台或应用市场的名称：审核指南 2.3.10"),
    (r"vpn|翻墙|科學上網|科学上网|梯子|代理加速|proxy", "warn",
     "VPN/代理类功能在中国大陆受电信业务许可管理，上架中国大陆前需确认资质；没有资质就不要在中国大陆提供"),
    (r"chatgpt|openai|claude|gemini|grok|midjourney|sora|copilot", "warn",
     "提到境外 AI 服务品牌：中国大陆对生成式 AI / 深度合成服务有备案与申报要求（App Store Connect 的 App Compliance），先确认合规"),
    (r"彩票|赌博|博彩|赌场|casino|gambling|betting", "warn",
     "博彩类内容：中国大陆有严格管制，确认类别和资质"),
    (r"破解|外挂|刷单|作弊器|crack(ed)?\b|keygen", "error",
     "疑似侵权或违规用途的词，元数据和功能描述都不要出现"),
    (r"全网最|第一品牌|国家级|最高级|最佳|最好用|全球第一|世界第一|史上最|顶级|极品|绝对",
     "warn", "疑似绝对化用语：中国《广告法》限制使用“国家级”“最高级”“最佳”等用语，建议换成可验证的具体描述"),
    (r"官方推荐|apple\s*官方|苹果官方|app\s*store\s*推荐", "warn",
     "容易被理解为 Apple 背书或官方身份，避免使用"),
]

TRAD_HINT = set("體臺灣軟檔網路資訊視頻遊戲們這個為與學會麼開關電腦數據產業務員圖書東車電話號碼點線價錢買賣")

ICP_APP_RE = re.compile(
    r"^[\u4e00-\u9fff]{1,3}ICP[备证]\d{6,12}号(?:-\d{1,4}[A-Z]?)?$")


def norm_key(k):
    k = (k or "").strip().lstrip("\ufeff").lower()
    k = re.sub(r"[\s_\-]+", "", k)
    return ALIASES.get(k, k)


def nfc(s):
    return unicodedata.normalize("NFC", s or "")


def load(path):
    with open(path, "rb") as f:
        raw = f.read()
    text = raw.decode("utf-8-sig")
    rows = []
    if path.lower().endswith(".json") or text.lstrip()[:1] in "[{":
        data = json.loads(text)
        if isinstance(data, dict) and "locales" in data:
            data = data["locales"]
        if isinstance(data, dict):
            for loc, v in data.items():
                if isinstance(v, dict):
                    d = {norm_key(k): v2 for k, v2 in v.items()}
                    d.setdefault("locale", loc)
                    rows.append(d)
        elif isinstance(data, list):
            rows = [{norm_key(k): v for k, v in d.items()} for d in data if isinstance(d, dict)]
        else:
            raise ValueError("JSON 顶层必须是数组或对象")
    else:
        rdr = csv.DictReader(io.StringIO(text))
        for d in rdr:
            rows.append({norm_key(k): (v or "") for k, v in d.items() if k is not None})
    out = []
    for d in rows:
        out.append({k: ("" if v is None else str(v)) for k, v in d.items()})
    if not out:
        raise ValueError("没有读到任何语言的数据")
    return out


def is_zh_hans(loc):
    l = (loc or "").lower().replace("_", "-")
    return l in ("zh-hans", "zh-cn", "zh-sg", "zh")


def find_row(rows, loc):
    for r in rows:
        if (r.get("locale", "").lower().replace("_", "-")) == loc.lower():
            return r
    return None


def split_keywords(kw):
    return [k.strip() for k in re.split(r"[,，、]", kw or "") if k.strip()]


def strip_brand_suffix(name):
    # 取 “ - ” / “：” / “:” 之前的部分，作为可能的备案名称
    return re.split(r"\s*[-–—:：|｜]\s*", name, maxsplit=1)[0].strip()


class Report:
    def __init__(self):
        self.items = []

    def add(self, level, locale, field, msg):
        self.items.append({"level": level, "locale": locale, "field": field, "message": msg})

    def count(self, level):
        return sum(1 for i in self.items if i["level"] == level)


def check_limits(rep, row):
    loc = row.get("locale", "?")
    for field, (lo, hi) in LIMITS.items():
        val = nfc(row.get(field, "")).strip()
        if not val:
            if field in ("name", "description"):
                rep.add("warn", loc, field, "%s 为空" % field)
            continue
        n = len(val)
        if n > hi:
            rep.add("error", loc, field, "%s 有 %d 个字符，超过上限 %d" % (field, n, hi))
        if lo and n < lo:
            rep.add("error", loc, field, "%s 少于 %d 个字符" % (field, lo))
        if re.search(r"<[^>]+>", val):
            rep.add("warn", loc, field, "%s 里疑似有 HTML 标签（描述只支持纯文本）" % field)
        if re.search(r"\{\{|<[^ >]+>|TODO|待填|xxx", val, re.I):
            rep.add("warn", loc, field, "%s 里可能残留占位符" % field)
    kw = row.get("keywords", "").strip()
    if kw:
        b = len(kw.encode("utf-8"))
        if b > KEYWORDS_MAX_BYTES:
            rep.add("error", loc, "keywords", "关键词共 %d 字节（UTF-8），超过 100 字节" % b)
        if re.search(r"[，、]", kw):
            rep.add("warn", loc, "keywords", "关键词里有全角逗号或顿号，建议用英文逗号分隔")
        for k in split_keywords(kw):
            if len(k) < KEYWORD_MIN_CHARS:
                rep.add("warn", loc, "keywords", "关键词“%s”不超过两个字符，Apple 要求每个关键词多于两个字符" % k)
        name = row.get("name", "").lower()
        for k in split_keywords(kw):
            if len(k) >= 2 and k.lower() in name:
                rep.add("info", loc, "keywords", "关键词“%s”已出现在名称里，名称本身可被搜索，可考虑换成别的词" % k)
    for field in ("support_url", "marketing_url", "privacy_policy_url"):
        u = row.get(field, "").strip()
        if field in ("support_url", "privacy_policy_url") and not u:
            rep.add("warn", loc, field, "%s 为空" % field)
        elif u and not re.match(r"^https?://[^\s/]+\.[^\s]+", u):
            rep.add("error", loc, field, "%s 不是完整网址（要包含 http:// 或 https://）：%s" % (field, u))
        elif u.startswith("http://"):
            rep.add("info", loc, field, "%s 用的是 http，建议改成 https" % field)


def check_risks(rep, row, extra_terms):
    loc = row.get("locale", "?")
    fields = ["name", "subtitle", "keywords", "promotional_text", "description", "whats_new"]
    for field in fields:
        val = row.get(field, "")
        if not val:
            continue
        for pat, level, msg in RISK_RULES:
            for m in re.finditer(pat, val, re.I):
                rep.add(level, loc, field, "命中“%s”：%s" % (m.group(0), msg))
        for t in extra_terms:
            if t and t.lower() in val.lower():
                rep.add("warn", loc, field, "命中自定义风险词“%s”" % t)
        # 双向控制字符：阿拉伯语等 RTL 文本里偶尔混入，可能造成显示或审核时的异常
        if re.search(r"[\u202a-\u202e\u2066-\u2069]", val):
            rep.add("warn", loc, field, "%s 含有双向文本控制字符（U+202A–U+202E / U+2066–U+2069），建议删除" % field)
        if re.search(r"[\u200b\u200e\u200f\ufeff]", val):
            rep.add("info", loc, field, "%s 含有零宽字符或方向标记，建议检查是否多余" % field)


def check_china(rep, rows, opts):
    primary = opts.primary or rows[0].get("locale", "")
    zh = next((r for r in rows if is_zh_hans(r.get("locale"))), None)
    target = zh
    target_label = "zh-Hans"
    if zh is None:
        target = find_row(rows, primary) or rows[0]
        target_label = target.get("locale", "?")
        rep.add("warn", target_label, "locale",
                "没有 zh-Hans 本地化：中国大陆商店默认显示简体中文；没有简体中文时，Apple 按主要语言核对备案信息。建议补上 zh-Hans")
    tname = nfc(target.get("name", "")).strip()

    # 备案号格式
    icp = (opts.icp_number or "").strip().replace(" ", "")
    if not icp:
        if opts.offline_claim:
            rep.add("info", "-", "icp", "未提供备案号，已声明为离线单机应用：需另行向 Apple 确认是否认可为不需要备案的情形，不要自行编造备案号")
        else:
            rep.add("warn", "-", "icp", "没有提供 --icp-number：若应用在中国大陆提供互联网信息服务，需要 APP 备案号")
    else:
        if not ICP_APP_RE.match(icp):
            rep.add("warn", "-", "icp", "备案号“%s”不符合常见格式（如 京ICP备12345678号-2A），请与备案系统里的编号逐字核对" % icp)
        if "ICP备" in icp or "ICP证" in icp:
            tail = icp.split("号")[-1] if "号" in icp else ""
            if not re.search(r"-\d+[A-Z]$", tail):
                rep.add("warn", "-", "icp",
                        "备案号“%s”末尾不是 APP 备案常见的“-数字+字母”形式；网站备案号（如 -1）和 APP 备案号（如 -1A）不同，确认填的是 APP 备案号" % icp)
            if "ICP证" in icp:
                rep.add("warn", "-", "icp", "“ICP证”一般是经营性 ICP 许可证编号，不是备案号，请确认")

    # 名称一致性
    filed = nfc(opts.filed_name or "").strip()
    if filed and tname:
        if filed == tname:
            rep.add("info", target_label, "name", "%s 名称与备案名称完全一致" % target_label)
        elif strip_brand_suffix(tname) == filed:
            rep.add("warn", target_label, "name",
                    "%s 名称“%s”带有后缀，备案名称是“%s”。Apple 要求备案号和元数据与工信部备案信息一致；后缀是否会被判为不一致没有公开说明，最稳妥是名称与备案名称完全相同" % (target_label, tname, filed))
        else:
            rep.add("error", target_label, "name",
                    "%s 名称“%s”与备案名称“%s”不一致（注意空格、符号、大小写、简繁体差异）" % (target_label, tname, filed))
    elif not filed:
        rep.add("info", target_label, "name", "没有提供 --filed-name，跳过名称与备案名称的一致性比对")

    # 简体检查
    if zh is not None:
        for field in ("name", "subtitle", "keywords", "description", "promotional_text"):
            val = zh.get(field, "")
            hits = sorted({c for c in val if c in TRAD_HINT})
            if hits:
                rep.add("warn", "zh-Hans", field, "zh-Hans 的 %s 里疑似有繁体字：%s" % (field, "".join(hits)))

    # 隐私 / 支持链接的语言
    if zh is not None:
        purl = zh.get("privacy_policy_url", "").strip()
        surl = zh.get("support_url", "").strip()
        prim = find_row(rows, primary)
        if prim is not None and prim is not zh:
            if purl and purl == prim.get("privacy_policy_url", "").strip() and not re.search(r"zh|cn|chinese", purl, re.I):
                rep.add("info", "zh-Hans", "privacy_policy_url",
                        "zh-Hans 的隐私政策链接与主要语言相同：确认这个页面有简体中文版（认定方法把“未提供简体中文版”列为隐私政策难以阅读的情形）")
            if surl and surl == prim.get("support_url", "").strip():
                rep.add("info", "zh-Hans", "support_url", "zh-Hans 的支持网址与主要语言相同：确认页面上有中文的联系方式")
        if not purl:
            rep.add("error", "zh-Hans", "privacy_policy_url", "缺少隐私政策链接（iOS 和 macOS 应用必填）")

    # 类别
    cat = (opts.category or "").lower()
    if cat in ("game", "games", "游戏"):
        rep.add("warn", "-", "category", "游戏类：在中国大陆上架游戏需要国家新闻出版署的审批号（版号）及证明材料，缺少时状态会显示 Missing Game registration number")
    if cat in ("book", "books", "图书", "magazine", "magazines", "报刊杂志"):
        rep.add("warn", "-", "category", "图书/杂志内容：中国大陆要求网络出版许可及证明材料")
    if cat in ("news", "新闻"):
        rep.add("warn", "-", "category", "新闻内容：中国大陆要求互联网新闻信息服务许可及证明材料")

    # 其他语言是否照搬了中文或其他语言
    seen = {}
    for r in rows:
        d = r.get("description", "").strip()
        if d:
            seen.setdefault(d, []).append(r.get("locale", "?"))
    for d, locs in seen.items():
        if len(locs) > 1:
            rep.add("warn", ",".join(locs), "description", "这些语言的描述完全相同，可能忘了翻译：%s" % ", ".join(locs))


def main(argv=None):
    ap = argparse.ArgumentParser(description="中国大陆 App Store 上架前元数据与备案一致性检查")
    ap.add_argument("file", help="metadata.csv 或 metadata.json")
    ap.add_argument("--primary", help="主要语言 locale，默认取第一行")
    ap.add_argument("--icp-number", help="APP 备案号，例如 京ICP备12345678号-2A")
    ap.add_argument("--filed-name", help="备案系统里登记的 APP 名称 / 服务名称")
    ap.add_argument("--category", help="App Store 主要类别，例如 games、books、news、productivity")
    ap.add_argument("--offline-claim", action="store_true", help="声明应用为完全离线的单机应用（仍需向 Apple 确认）")
    ap.add_argument("--extra-risk", help="自定义风险词文件，一行一个")
    ap.add_argument("--strict", action="store_true", help="有警告时也返回 1")
    ap.add_argument("--json", action="store_true", help="以 JSON 输出")
    opts = ap.parse_args(argv)

    try:
        rows = load(opts.file)
    except Exception as e:  # noqa
        print("读取失败：%s" % e, file=sys.stderr)
        return 2
    extra = []
    if opts.extra_risk:
        try:
            with open(opts.extra_risk, encoding="utf-8-sig") as f:
                extra = [l.strip() for l in f if l.strip() and not l.startswith("#")]
        except OSError as e:
            print("读取风险词文件失败：%s" % e, file=sys.stderr)
            return 2

    rep = Report()
    for r in rows:
        check_limits(rep, r)
        check_risks(rep, r, extra)
    check_china(rep, rows, opts)

    order = {"error": 0, "warn": 1, "info": 2}
    items = sorted(rep.items, key=lambda i: (order[i["level"]], i["locale"]))
    summary = {k: rep.count(k) for k in ("error", "warn", "info")}
    if opts.json:
        print(json.dumps({"locales": [r.get("locale") for r in rows], "summary": summary, "items": items},
                         ensure_ascii=False, indent=2))
    else:
        tag = {"error": "错误", "warn": "警告", "info": "提示"}
        print("检查了 %d 个语言：%s" % (len(rows), ", ".join(r.get("locale", "?") for r in rows)))
        for i in items:
            print("[%s] %s / %s：%s" % (tag[i["level"]], i["locale"], i["field"], i["message"]))
        print("合计：错误 %d，警告 %d，提示 %d" % (summary["error"], summary["warn"], summary["info"]))
        print("说明：风险词检查是启发式的，结果需要人工判断；法规和 Apple 要求以官方最新页面为准。")
    if summary["error"] or (opts.strict and summary["warn"]):
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
