#!/usr/bin/env bash
set -euo pipefail

SRC_DIR="./test"
TMP_DIR="./tmp"
ERROR_DIR="./ERROR"
TIMESTAMP="$(date +'%Y%m%d_%H%M%S')"

mkdir -p "$ERROR_DIR"

# 取去后缀的文件名（排除 .gitignore 这类以点开头被误判）
basename_stem() {
  local fname="$1"
  local stem="$fname"
  if [[ "$fname" == *.* && "$fname" != .* ]]; then
    stem="${fname%.*}"
  fi
  printf '%s' "$stem"
}

# 选出 test 里“最新修改”的文件（GNU find）
latest_file="$(
  find "$SRC_DIR" -maxdepth 1 -type f -printf '%T@ %p\n' \
    | sort -n \
    | tail -n 1 \
    | cut -d' ' -f2-
)"

if [[ -z "${latest_file:-}" || ! -f "$latest_file" ]]; then
  echo "No file found in $SRC_DIR" >&2
  exit 1
fi

test_name="$(basename -- "$latest_file")"
test_stem="$(basename_stem "$test_name")"

# 目录名：去后缀文件名 + 时间戳（位于 ERROR 下）
dest_dir="$ERROR_DIR/${test_stem}_${TIMESTAMP}"
mkdir -p "$dest_dir"

# 先放入 test 的最新文件
cp -- "$latest_file" "$dest_dir/"
# 放入gr测试报告
cp -- gr_trace.txt "$dest_dir/"
# 放入simulator测试报告
cp -- simulator.log "$dest_dir/"


# 在 tmp 中寻找“同名（不含后缀）相同”的所有文件（后缀不限）
find "$TMP_DIR" -maxdepth 1 -type f -print0 | while IFS= read -r -d '' tmp_file; do
  tmp_name="$(basename -- "$tmp_file")"
  tmp_stem="$(basename_stem "$tmp_name")"

  if [[ "$tmp_stem" == "$test_stem" ]]; then
    # 若与已存在文件同名，给 tmp 的副本加 __tmp 后缀避免覆盖
    if [[ -e "$dest_dir/$tmp_name" ]]; then
      # 取扩展名（若有）
      tmp_ext=""
      if [[ "$tmp_name" == *.* && "$tmp_name" != .* ]]; then
        tmp_ext="${tmp_name##*.}"
      fi
      alt="$dest_dir/${tmp_stem}__tmp"
      [[ -n "$tmp_ext" ]] && alt="$alt.$tmp_ext"
      cp -- "$tmp_file" "$alt"
    else
      cp -- "$tmp_file" "$dest_dir/"
    fi
  fi
done

report_file="$dest_dir/report.txt"
# 读取并写入出错位置
echo "请输入出错位置（simulation cycle）："
read error_location
echo "出错位置simulation cycle: $error_location" > "$report_file"

# 读取并写入对应汇编行数
echo "请输入对应汇编行数："
read assembly_line
echo "对应汇编行数: $assembly_line" >> "$report_file"

# 读取并写入错误说明
echo "请输入错误说明："
read error_description
echo "错误说明: $error_description" >> "$report_file"

# 完成提示
echo "======================================="
echo "报告已保存到 $report_file"
nvim "$dest_dir/"report.txt
echo "Created: $dest_dir (from latest: $test_name)"
