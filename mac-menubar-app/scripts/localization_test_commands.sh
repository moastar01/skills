#!/usr/bin/env bash
# localization_test_commands.sh — 打印（或执行）按语言测试菜单栏应用的命令。仅适用于 macOS。
#
# 用法：
#   bash localization_test_commands.sh "MyApp" zh-Hans en ja de ar        # 只打印命令
#   bash localization_test_commands.sh --run "MyApp" de ar               # 逐个语言启动（每个语言测完请退出应用再按回车）
#
# 说明：
#   open -n -a App --args -AppleLanguages '(de)'  以指定语言启动已打包的应用（另一个 skill 在 macOS 27.2.1 上实测有效）
#   加 -NSDoubleLocalizedStrings YES            把本地化字符串加倍变长，检查长文本布局
#   加 -NSForceRightToLeftWritingDirection YES -AppleTextDirection YES   在 Mac 上模拟右到左布局
set -u

RUN=0
if [ "${1:-}" = "--run" ]; then RUN=1; shift; fi
if [ $# -lt 2 ]; then
  echo "用法: bash $0 [--run] <应用名> <语言...>" >&2
  exit 2
fi
APP="$1"; shift
if [ "$RUN" = 1 ] && [ "$(uname -s)" != "Darwin" ]; then
  echo "--run 只能在 macOS 上使用；这里只打印命令。" >&2
  RUN=0
fi

# 应用名里若有双引号或反斜杠，转义后再放进命令
APP_Q=${APP//\\/\\\\}
APP_Q=${APP_Q//\"/\\\"}

echo "# 应用: $APP"
echo "# 每次测试前先退出应用；-n 会新开一个实例"
for LANG_ID in "$@"; do
  echo
  echo "## $LANG_ID"
  printf 'open -n -a "%s" --args -AppleLanguages "(%s)"\n' "$APP_Q" "$LANG_ID"
  printf 'open -n -a "%s" --args -AppleLanguages "(%s)" -NSDoubleLocalizedStrings YES\n' "$APP_Q" "$LANG_ID"
  case "$LANG_ID" in
    ar*|he*|fa*|ur*)
      printf 'open -n -a "%s" --args -AppleLanguages "(%s)" -NSForceRightToLeftWritingDirection YES -AppleTextDirection YES\n' "$APP_Q" "$LANG_ID"
      ;;
  esac
  if [ "$RUN" = 1 ]; then
    open -n -a "$APP" --args -AppleLanguages "($LANG_ID)"
    printf '检查完 %s 后退出应用，然后按回车继续...' "$LANG_ID"
    read -r _
  fi
done

echo
echo "## 伪本地化（不需要先翻译）"
printf 'open -n -a "%s" --args -NSDoubleLocalizedStrings YES\n' "$APP_Q"
printf 'open -n -a "%s" --args -NSForceRightToLeftWritingDirection YES -AppleTextDirection YES\n' "$APP_Q"
