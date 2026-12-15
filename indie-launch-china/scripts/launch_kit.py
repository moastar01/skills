#!/usr/bin/env python3
"""launch_kit.py — 生成中文独立开发者的多语言发布工具包。

输出（写到 --out 目录）：
  timeline.csv / timeline.md   T-14 … T+30 的发布日程（按发布日计算具体日期）
  posts/<locale>/<channel>.md  各渠道、各语言的帖子草稿（模板 + product.json 里的字段）
  campaigns.csv                每个渠道的 App Store campaign token（以及可选的 campaign link）
  metrics.csv                  发布数据跟踪表（每天一行，预填日期与阶段）
  press-kit-checklist.md       媒体资料包检查清单
  retro.md                     发布后复盘模板
  report.json                  长度检查、未填占位符、缺失字段

只用 Python 3.9+ 标准库。支持任何语言，包括中日韩文字和阿拉伯文（RTL）。
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import re
import sys
import unicodedata
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
DEFAULT_TEMPLATES = HERE.parent / "templates" / "post-templates.json"

# ---------------------------------------------------------------- timeline
# (相对发布日的天数, 阶段, 任务, 渠道)
TIMELINE = [
    (-14, "准备", "定发布目标和 1–2 个可量化指标；确认版本已提交审核或留足审核时间", "全部"),
    (-14, "准备", "整理产品信息表 product.json（每种语言一份），准备 press kit 素材", "全部"),
    (-14, "准备", "如希望被 App Store 编辑推荐：在 App Store Connect 提交 Featuring Nomination（Apple 建议至少提前 3 周；能更早就更早，到这一天还没交就马上交）", "App Store"),
    (-12, "准备", "写好各渠道草稿并自己改写一遍；V2EX 要求不要发 AI 生成内容，少数派要求披露 AI 辅助", "V2EX/少数派"),
    (-10, "预热", "少数派：注册并实名认证；如走「投稿编辑部」，确认满足首发要求并预留审阅时间", "少数派"),
    (-10, "预热", "X：开始分享开发过程、截图或 GIF；Product Hunt：完善个人资料，开始正常参与社区讨论", "X/Product Hunt"),
    (-7, "预热", "录制演示 GIF 和 B 站视频；准备小红书封面图（3:4）和配图", "B站/小红书"),
    (-7, "预热", "配置发布优惠：限时价格、订阅/内购优惠码（Offer Codes）；媒体用 Promo Codes", "App Store"),
    (-5, "预热", "即刻：在相关圈子分享开发中的进展或一个具体问题，先参与讨论", "即刻"),
    (-3, "预热", "小红书：发一篇使用场景/开发故事笔记；检查没有放站外联系方式、网址、二维码", "小红书"),
    (-3, "预热", "Product Hunt：建好草稿页，预约发布日（可提前最多 30 天预约）", "Product Hunt"),
    (-1, "预热", "最终检查：下载链接、价格、优惠码可用；App 上线后 Analytics 有数据时生成各渠道 campaign link", "全部"),
    (0, "发布日", "确认 App 已在商店可下载，再用各渠道 campaign link 发帖", "全部"),
    (0, "发布日", "V2EX 分享创造发帖；发布后留意编辑窗口，之后用「附言」补充", "V2EX"),
    (0, "发布日", "少数派发布（社区作品）或确认投稿已处理；即刻、小红书、X 发布", "少数派/即刻/小红书/X"),
    (0, "发布日", "Product Hunt 于太平洋时间 00:01 上线（北京时间夏令时 15:01、冬令时 16:01），全天回复评论", "Product Hunt"),
    (0, "发布日", "B 站发布演示视频；当天在所有渠道回复评论，记录反馈", "B站"),
    (1, "跟进", "回复所有评论；整理 bug 和需求；记录各渠道数据", "全部"),
    (3, "跟进", "发一条进展/答疑帖（不要原样重复发布日内容）", "X/即刻"),
    (7, "跟进", "汇总第一周数据与反馈，排出修复优先级；B 站/小红书可发教程向内容", "全部"),
    (14, "迭代", "发布修复版，并在原帖附言或新帖里说明「根据大家反馈改了什么」", "V2EX/少数派/X"),
    (21, "迭代", "写一篇深度内容（开发复盘、设计取舍），可投少数派", "少数派/B站"),
    (30, "复盘", "填写 retro.md，对比目标；决定下一轮渠道和是否在 Product Hunt 再次发布（大版本更新）", "全部"),
]

CHANNELS = {
    "v2ex": "V2EX",
    "sspai": "少数派",
    "xiaohongshu": "小红书",
    "jike": "即刻",
    "bilibili": "B站",
    "x": "X",
    "x_thread": "X",
    "producthunt": "Product Hunt",
}
CAMPAIGN_CHANNELS = ["v2ex", "sspai", "xiaohongshu", "jike", "bilibili", "x", "producthunt", "website", "newsletter"]
ZH_ONLY = {"v2ex", "sspai", "xiaohongshu", "jike", "bilibili"}

# Product Hunt 字段上限（官方 Launch Guide，按字符数）
PH_LIMITS = {"name": 40, "ph_tagline": 60, "ph_description": 500}
X_MAX_WEIGHTED = 280

PLACEHOLDER_RE = re.compile(r"\{([a-zA-Z0-9_]+)\}")
URL_RE = re.compile(r"https?://[^\s<>\"'，。！？、（）「」『』【】]+", re.I)


# ---------------------------------------------------------------- X weighted length
def _is_emoji_component(cp: int) -> bool:
    return (
        0x1F000 <= cp <= 0x1FAFF
        or 0x2600 <= cp <= 0x27BF
        or 0x2B00 <= cp <= 0x2BFF
        or 0x2300 <= cp <= 0x23FF
        or cp in (0x203C, 0x2049, 0x2122, 0x2139, 0x3030, 0x303D, 0x3297, 0x3299)
    )


def _weight(cp: int) -> int:
    if cp <= 4351 or 8192 <= cp <= 8205 or 8208 <= cp <= 8223 or 8242 <= cp <= 8247:
        return 1
    return 2


def x_weighted_length(text: str) -> int:
    """按 X 官方 twitter-text v3 规则估算加权长度：上限 280；拉丁字母等权重 1，
    中日韩等权重 2；每个 emoji（含肤色、ZWJ 组合）计 2；每个 URL 计 23。"""
    text = unicodedata.normalize("NFC", text)
    urls = URL_RE.findall(text)
    text = URL_RE.sub("\u0000", text)
    total = 23 * len(urls)
    chars = list(text)
    i = 0
    while i < len(chars):
        cp = ord(chars[i])
        if chars[i] == "\u0000":
            i += 1
            continue
        if _is_emoji_component(cp):
            total += 2
            i += 1
            # 吃掉修饰符、变体选择符、键帽和 ZWJ 连接的后续 emoji
            while i < len(chars):
                c = ord(chars[i])
                if c in (0xFE0E, 0xFE0F, 0x20E3) or 0x1F3FB <= c <= 0x1F3FF or 0xE0020 <= c <= 0xE007F:
                    i += 1
                elif c == 0x200D and i + 1 < len(chars) and _is_emoji_component(ord(chars[i + 1])):
                    i += 2
                else:
                    break
            continue
        if cp in (0xFE0E, 0xFE0F, 0x200D):
            i += 1
            continue
        total += _weight(cp)
        i += 1
    return total


# ---------------------------------------------------------------- helpers
CJK_CHARS = "\u3000-\u303f\u3040-\u30ff\u3400-\u9fff\uff00-\uffef"
CJK_GAP_RE = re.compile(f"(?<=[{CJK_CHARS}]) +(?=[{CJK_CHARS}])")
TODO_RE = re.compile(r"\[[^\]\n]{1,20}\]")   # product.json 里留着的 [价格]、[price] 这类待填项


def fill(template: str, data: dict) -> tuple[str, list[str]]:
    missing: list[str] = []

    def rep(m: re.Match) -> str:
        k = m.group(1)
        v = data.get(k)
        if v is None or (isinstance(v, str) and not v.strip() and k != "offer_line"):
            missing.append(k)
            return m.group(0)
        return str(v)

    return PLACEHOLDER_RE.sub(rep, template), sorted(set(missing))


def slug(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = re.sub(r"[^A-Za-z0-9]+", "", s).lower()
    return s


def campaign_token(prefix: str, channel: str, date: dt.date) -> str:
    """token 最长 30 个字符：渠道名和日期完整保留，前缀按需截短。"""
    tail = f"{channel}-{date:%Y%m%d}"
    room = 30 - len(tail) - 1
    prefix = prefix[:room].strip("-") if room > 0 else ""
    return f"{prefix}-{tail}" if prefix else tail


def pt_midnight_in_shanghai(d: dt.date) -> dt.datetime:
    pt = dt.datetime(d.year, d.month, d.day, 0, 1, tzinfo=ZoneInfo("America/Los_Angeles"))
    return pt.astimezone(ZoneInfo("Asia/Shanghai"))


def write_csv(path: Path, header: list[str], rows: list[list]) -> None:
    # utf-8-sig：Excel 直接打开中文不乱码
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


# ---------------------------------------------------------------- main build
def build(args: argparse.Namespace) -> int:
    product = json.loads(Path(args.product).read_text(encoding="utf-8"))
    templates = json.loads(Path(args.templates).read_text(encoding="utf-8"))
    raw_date = args.launch_date or product.get("launch_date", "")
    try:
        launch = dt.date.fromisoformat(raw_date)
    except ValueError:
        raise ValueError(f"发布日“{raw_date}”无效，格式应为 YYYY-MM-DD（例如 2027-01-12），可用 --launch-date 指定")
    locales = [s.strip() for s in args.locales.split(",") if s.strip()] if args.locales else list(product.get("locales", {}))
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    report: dict = {"launch_date": launch.isoformat(), "locales": locales, "warnings": [], "posts": {}}

    # timeline
    rows = []
    for off, phase, task, ch in TIMELINE:
        d = launch + dt.timedelta(days=off)
        label = f"T{off:+d}" if off else "T0"
        rows.append([label, d.isoformat(), "一二三四五六日"[d.weekday()], phase, task, ch, ""])
    write_csv(out / "timeline.csv", ["节点", "日期", "星期", "阶段", "任务", "渠道", "完成"], rows)
    ph_start = pt_midnight_in_shanghai(launch)
    md = [f"# 发布日程（发布日 T0 = {launch.isoformat()}）", "",
          f"Product Hunt 发布日当天在太平洋时间 00:01 上线，即北京时间 {ph_start:%Y-%m-%d %H:%M}。", "",
          "| 节点 | 日期 | 星期 | 阶段 | 任务 | 渠道 |", "|---|---|---|---|---|---|"]
    md += [f"| {r[0]} | {r[1]} | 周{r[2]} | {r[3]} | {r[4]} | {r[5]} |" for r in rows]
    (out / "timeline.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    # posts
    base = product.get("locales", {})
    fallback = "en" if "en" in templates else next(iter(templates))
    for loc in locales:
        data = dict(base.get(loc, {}))
        if not data:
            report["warnings"].append(f"{loc}: product.json 里没有这种语言的内容，帖子会保留占位符")
        data.setdefault("maker", product.get("maker", ""))
        tpl_loc = loc if loc in templates else ("zh-Hans" if loc.startswith("zh") and "zh-Hans" in templates else fallback)
        if tpl_loc != loc:
            report["warnings"].append(f"{loc}: 没有 {loc} 的模板，改用 {tpl_loc} 模板，请人工改写")
        (out / "posts" / loc).mkdir(parents=True, exist_ok=True)
        for ch, tpl in templates[tpl_loc].items():
            fill_data = data
            if ch == "producthunt" and "en" in base:
                # Product Hunt 页面以英文为主：正文内容固定取英文，字段标签仍按模板语言显示
                fill_data = dict(base["en"])
                fill_data.setdefault("maker", product.get("maker", ""))
            text, missing = fill(tpl, fill_data)
            if loc.split("-")[0] in ("zh", "ja"):
                # 模板里「做了个 {name}」这类空格是给拉丁字母产品名留的；产品名是中文/日文时去掉两个汉字之间的空格
                text = CJK_GAP_RE.sub("", text)
            todo = sorted({m for v in fill_data.values() if isinstance(v, str)
                           for m in TODO_RE.findall(v) if m in text})
            note = []
            if loc.split("-")[0] != "zh" and ch in ZH_ONLY:
                note.append(f"> 说明：{CHANNELS[ch]} 以中文用户为主；{loc} 版本只在你确实要面向该语言用户时使用，否则跳过。")
            if ch == "producthunt" and not loc.startswith("en"):
                note.append("> 说明：Product Hunt 读者以英文为主，建议页面用英文；其他语言可放在评论区补充。字符上限按字符数计（不是 X 的加权长度）。")
            body = (f"<!-- {CHANNELS[ch]} / {loc} -->\n" + ("\n".join(note) + "\n\n" if note else "") + text.strip() + "\n")
            (out / "posts" / loc / f"{ch}.md").write_text(body, encoding="utf-8")
            info: dict = {"missing": missing}
            if todo:
                info["todo_placeholders"] = todo
            if ch in ("x", "x_thread"):
                parts = [p for p in re.split(r"\n\s*\n", text.strip())] if ch == "x_thread" else [text.strip()]
                lens = [x_weighted_length(p) for p in parts]
                info["x_weighted_lengths"] = lens
                info["x_over_limit"] = [i + 1 for i, n in enumerate(lens) if n > X_MAX_WEIGHTED]
            if ch == "producthunt":
                src = base.get("en", data)
                info["ph_lengths"] = {k: len(str(src.get(k, ""))) for k in PH_LIMITS}
                info["ph_over_limit"] = [k for k, lim in PH_LIMITS.items() if len(str(src.get(k, ""))) > lim]
                mc = text.split("Maker comment", 1)[-1]
                info["ph_maker_comment_length"] = len(mc)
            report["posts"][f"{loc}/{ch}"] = info

    # campaigns
    raw_prefix = args.campaign_prefix or slug(product.get("locales", {}).get("en", {}).get("name", "")) or "launch"
    # 只用 ASCII 字母、数字和连字符，避免非 ASCII 字符在链接里被转义或在报表里显示异常
    prefix = re.sub(r"[^A-Za-z0-9-]+", "", unicodedata.normalize("NFKD", raw_prefix).encode("ascii", "ignore").decode()).strip("-")
    if not prefix:
        prefix = "launch"
    if prefix != raw_prefix:
        report["warnings"].append(f"campaign 前缀 {raw_prefix!r} 含非 ASCII 字符，已改为 {prefix!r}；建议用 --campaign-prefix 指定英文前缀")
    app_id = str(product.get("app_store_id", "")).strip()
    pt = str(product.get("provider_token", "")).strip()
    # mt（media type token）照抄 App Store Connect 生成的第一条 campaign link 里的值；Apple 的示例是 iOS 的 8，Mac 应用以实际生成的为准
    mt = str(product.get("media_type_token", "8")).strip() or "8"
    crows = []
    for ch in CAMPAIGN_CHANNELS:
        tok = campaign_token(prefix, ch, launch)
        link = ""
        if app_id and pt:
            link = f"https://apps.apple.com/app/apple-store/id{app_id}?pt={pt}&ct={tok}&mt={mt}"
        crows.append([CHANNELS.get(ch, ch), tok, link, "token 最长 30 个字符；provider token(pt) 需先在 App Store Connect Analytics 里生成一次"])
    write_csv(out / "campaigns.csv", ["渠道", "campaign token (ct)", "campaign link", "备注"], crows)

    # metrics
    mrows = []
    for off in range(-7, 31):
        d = launch + dt.timedelta(days=off)
        label = f"T{off:+d}" if off else "T0"
        mrows.append([d.isoformat(), label] + [""] * 12)
    write_csv(out / "metrics.csv", [
        "日期", "节点", "渠道", "帖子链接", "曝光/浏览", "点赞", "评论", "收藏/转发",
        "App Store 产品页浏览(Unique)", "首次下载(First-Time Downloads)", "转化率", "收入/销量", "优惠码兑换", "备注(反馈/bug)"], mrows)

    # checklists
    (out / "press-kit-checklist.md").write_text(PRESS_KIT, encoding="utf-8")
    (out / "retro.md").write_text(RETRO.replace("{launch_date}", launch.isoformat()), encoding="utf-8")

    (out / "report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    problems = [k for k, v in report["posts"].items() if v["missing"] or v.get("x_over_limit") or v.get("ph_over_limit")]
    print(f"已生成发布工具包：{out}")
    print(f"语言：{', '.join(locales)}；帖子 {len(report['posts'])} 份")
    for w in report["warnings"]:
        print("警告：" + w)
    if problems:
        print("需要处理（缺字段或超长）：" + ", ".join(problems))
    todos = sorted({t for v in report["posts"].values() for t in v.get("todo_placeholders", [])})
    if todos:
        print("发帖前记得替换这些待填项（见 report.json 的 todo_placeholders）：" + " ".join(todos))
    return 1 if (problems and args.strict) else 0


PRESS_KIT = """# 媒体资料包（Press Kit）检查清单

放到官网的 /press 页面或一个公开文件夹（网盘链接在部分平台会被视为导流，优先用官网链接）。每种语言各准备一份文字资料。

- [ ] 一句话介绍（≤ 60 字符，说清楚做什么、给谁用）
- [ ] 短介绍（约 100 字）和长介绍（约 300 字）
- [ ] App 图标：1024×1024 PNG，另备透明背景版本
- [ ] 截图：每个主要功能 1 张，真实界面，不放未发布功能
- [ ] 演示视频或 GIF（15–60 秒），以及封面帧
- [ ] 价格、内购/订阅方式、支持的系统版本和设备
- [ ] 下载链接：App Store 链接（可用 campaign link 区分来源）、官网链接
- [ ] 开发者介绍：名字/品牌名、头像、一两句背景
- [ ] 联系邮箱（媒体和合作咨询）
- [ ] 开发故事：为什么做、解决什么问题（3–5 句）
- [ ] 可公开的事实：上线日期、版本号、支持语言；用户数等数字只用真实数据
- [ ] 媒体用兑换码（Promo Codes，如需）：每个版本每个平台最多申请 100 个，生成后 4 周内有效
- [ ] 素材授权说明：允许媒体在报道中使用这些素材
"""

RETRO = """# 发布复盘（发布日 {launch_date}）

## 1. 目标与结果
| 指标 | 目标 | 实际 | 差距原因 |
|---|---|---|---|
| [指标 1，如首次下载] | | | |
| [指标 2，如付费转化] | | | |

## 2. 各渠道表现
| 渠道 | 语言 | 帖子链接 | 浏览 | 评论 | 产品页浏览 | 首次下载 | 转化率 | 结论（继续/调整/放弃） |
|---|---|---|---|---|---|---|---|---|
| V2EX | | | | | | | | |
| 少数派 | | | | | | | | |
| 小红书 | | | | | | | | |
| 即刻 | | | | | | | | |
| B站 | | | | | | | | |
| X | | | | | | | | |
| Product Hunt | | | | | | | | |

## 3. 用户反馈
- 最常被提到的优点：
- 最常被提到的问题 / bug：
- 被问到但没做的功能：
- 误解：大家以为产品能做什么，但其实不能？

## 4. 做得好的
-

## 5. 做得不好的 / 违规或被限流的情况
-

## 6. 下一步（最多 3 件）
1.
2.
3.
"""


def selftest() -> int:
    cases = [
        ("hello", 5),
        ("你好", 4),
        ("こんにちは", 10),
        ("Hi 👋", 5),
        ("👨‍👩‍👧‍👦", 2),
        ("👍🏽", 2),
        ("https://example.com/very/long/path", 23),
        ("看 https://a.bc/x 吧", 2 + 1 + 23 + 1 + 2),
        ("Grüße", 5),
        ("مرحبا", 5),
    ]
    ok = True
    for text, want in cases:
        got = x_weighted_length(text)
        flag = "OK " if got == want else "FAIL"
        if got != want:
            ok = False
        print(f"{flag} {text!r}: {got} (期望 {want})")
    t = "x" * 281
    print("OK  281 个拉丁字符超限" if x_weighted_length(t) > X_MAX_WEIGHTED else "FAIL 超限判断")
    ok = ok and x_weighted_length(t) > X_MAX_WEIGHTED
    print("自检通过" if ok else "自检失败")
    return 0 if ok else 1


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="生成多语言发布工具包（日程、各渠道帖子草稿、campaign token、数据表、press kit 清单、复盘模板）")
    p.add_argument("--product", help="产品信息 JSON（格式见 templates/product.example.json）")
    p.add_argument("--launch-date", help="发布日 YYYY-MM-DD，默认读 product.json 的 launch_date")
    p.add_argument("--locales", help="逗号分隔的语言列表，如 zh-Hans,en,ja,de,ar；默认用 product.json 里的全部语言")
    p.add_argument("--out", default="launch-kit", help="输出目录（默认 launch-kit）")
    p.add_argument("--templates", default=str(DEFAULT_TEMPLATES), help="模板 JSON（默认 templates/post-templates.json）")
    p.add_argument("--campaign-prefix", help="campaign token 前缀，默认用英文产品名")
    p.add_argument("--strict", action="store_true", help="有缺失字段或超长时返回非零退出码")
    p.add_argument("--selftest", action="store_true", help="运行 X 加权字数自检")
    a = p.parse_args(argv)
    if a.selftest:
        return selftest()
    if not a.product:
        p.error("需要 --product")
    try:
        return build(a)
    except (OSError, ValueError, KeyError) as e:
        print(f"错误：{e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
