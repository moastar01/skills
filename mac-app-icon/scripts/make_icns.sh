#!/usr/bin/env bash
# 仅限 macOS：用系统自带的 sips + iconutil 从一张 1024x1024 PNG 生成 .icns。
# macOS only: build an .icns from one 1024x1024 PNG with the built-in sips and iconutil.
# 本脚本未在 macOS 上实测；在 Linux 上请改用 pack_icns.py。
#
# 用法 / Usage:
#   ./make_icns.sh <source-1024.png> [output.icns]
#   ./make_icns.sh --from-iconset <folder.iconset|AppIcon.appiconset> [output.icns]
set -euo pipefail

usage() {
  sed -n '2,8p' "$0" | sed 's/^# \{0,1\}//'
  exit 2
}

if [[ "$(uname -s)" != "Darwin" ]]; then
  echo "错误：make_icns.sh 只能在 macOS 上运行（需要 sips 和 iconutil）。Linux 上请用：python3 pack_icns.py ..." >&2
  exit 2
fi
for tool in sips iconutil; do
  command -v "$tool" >/dev/null 2>&1 || { echo "错误：找不到 $tool" >&2; exit 2; }
done

[[ $# -ge 1 ]] || usage

WORK="$(mktemp -d "${TMPDIR:-/tmp}/make_icns.XXXXXX")"
trap 'rm -rf "$WORK"' EXIT
ICONSET="$WORK/AppIcon.iconset"
mkdir -p "$ICONSET"

NAMES=(icon_16x16.png icon_16x16@2x.png icon_32x32.png icon_32x32@2x.png icon_128x128.png \
       icon_128x128@2x.png icon_256x256.png icon_256x256@2x.png icon_512x512.png icon_512x512@2x.png)
PIXELS=(16 32 32 64 128 256 256 512 512 1024)

if [[ "$1" == "--from-iconset" ]]; then
  [[ $# -ge 2 ]] || usage
  SRC_DIR="$2"
  OUT="${3:-AppIcon.icns}"
  [[ -d "$SRC_DIR" ]] || { echo "错误：找不到目录 $SRC_DIR" >&2; exit 2; }
  for n in "${NAMES[@]}"; do
    if [[ -f "$SRC_DIR/$n" ]]; then cp "$SRC_DIR/$n" "$ICONSET/$n"; fi
  done
  if [[ -z "$(ls -A "$ICONSET")" ]]; then
    echo "错误：$SRC_DIR 中没有 icon_*.png 文件" >&2; exit 2
  fi
else
  SRC="$1"
  OUT="${2:-AppIcon.icns}"
  [[ -f "$SRC" ]] || { echo "错误：找不到源图 $SRC" >&2; exit 2; }
  W="$(sips -g pixelWidth "$SRC" | awk '/pixelWidth/ {print $2}')"
  H="$(sips -g pixelHeight "$SRC" | awk '/pixelHeight/ {print $2}')"
  if [[ "$W" != "1024" || "$H" != "1024" ]]; then
    echo "错误：源图必须是 1024x1024，实际为 ${W}x${H}" >&2; exit 2
  fi
  for i in "${!NAMES[@]}"; do
    px="${PIXELS[$i]}"
    if [[ "$px" == "1024" ]]; then
      sips -s format png "$SRC" --out "$ICONSET/${NAMES[$i]}" >/dev/null
    else
      sips -s format png -z "$px" "$px" "$SRC" --out "$ICONSET/${NAMES[$i]}" >/dev/null
    fi
  done
fi

iconutil -c icns "$ICONSET" -o "$OUT"
echo "已生成 $OUT"
