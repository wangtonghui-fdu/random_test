#!/bin/bash
echo "changing $1 to $3 with $2 as template"
{
	chmod a+w "$1"
    cat "$2"                      # 写入模板内容
    tail -n +12 "$1"             # 追加原文件第12行后
} > "$3"
