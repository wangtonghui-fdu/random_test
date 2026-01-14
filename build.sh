#!/usr/bin/env bash
# build_test.sh – 在 Linux 下编译、链接并生成 qx320f 8‑slot DSP 可执行文件
#
# 用法：
#   ./build_test.sh -t <test_name> [-d <toolchains_root>]
#
# 示例：
#   ./build_test.sh -t test          # 使用默认 /mnt/e/dsp/toolchains
#   ./build_test.sh -t fir -d ~/dsp/toolchains
#
# 依赖：
#   1. Bash 4.x+
#   2. clang.bin、ld.bin、Python3 等工具已位于给定 toolchains 目录
#   3. 当前工作目录含有 ./test 及 ./tmp 子目录（若无自动创建）

set -euo pipefail

########################
# 解析命令行参数
########################
TOOLCHAIN_DIR="/mnt/e/dsp/toolchains"
TEST_NAME=""

print_help() {
    echo "用法: $0 -t <test_name> [-d <toolchains_root>]"
    exit 1
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        -d|--dir)
            TOOLCHAIN_DIR="$2"; shift 2 ;;
        -t|--test)
            TEST_NAME="$2"; shift 2 ;;
        -h|--help)
            print_help ;;
        *)
            echo "未知参数: $1"; print_help ;;
    esac
done

[[ -z "$TEST_NAME" ]] && { echo "必须指定 -t/--test"; print_help; }

########################
# 路径与文件准备
########################
BIN_DIR="${TOOLCHAIN_DIR}/bin"
LIB_DIR="${TOOLCHAIN_DIR}/lib/qx320f"
SCRIPT_DIR="${TOOLCHAIN_DIR}/test/scripts"
TOOLS_DIR="${TOOLCHAIN_DIR}/tools"

SRC_FILE="./test/${TEST_NAME}.s"
OBJ_FILE="./tmp/${TEST_NAME}.o"
OUT_FILE="./tmp/${TEST_NAME}.out"

mkdir -p ./tmp

########################
# 执行并打印命令的函数
########################
execute_cmd() {
    "$@"
}

########################
# 汇编
########################
echo "=========================="
echo "# 汇编"
echo "=========================="
COMPILE_CMD=("${BIN_DIR}/as.bin" \
    -c "${SRC_FILE}" \
    -o "${OBJ_FILE}")
echo "${COMPILE_CMD[@]}"
echo "=========================="
execute_cmd "${COMPILE_CMD[@]}"

########################
# 链接
########################
echo "=========================="
echo "# 链接"
echo "=========================="
LINK_CMD=("${BIN_DIR}/ld.bin" \
    -T "${LIB_DIR}/link_8slots.ld" \
    -L "${LIB_DIR}/fp64/" \
    "${OBJ_FILE}" \
    -o "${OUT_FILE}" \
    -lm -lc -lrt -ldspsim -ldbgsim)
echo "${LINK_CMD[@]}"
echo "=========================="
execute_cmd "${LINK_CMD[@]}"

########################
# 生成目标数据
########################
echo "=========================="
echo "# 生成.dat文件"
echo "=========================="
DATA_CMD=("python3" "${SCRIPT_DIR}/trobjdat_8slot.py" "${OUT_FILE}" "${TOOLS_DIR}")
echo "${DATA_CMD[@]}"
echo "=========================="
execute_cmd "${DATA_CMD[@]}"

echo "✅ 构建完成"
