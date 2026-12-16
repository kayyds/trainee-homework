#!/usr/bin/env bash

# 默认统计当前目录，若传入参数则统计指定目录
TARGET_DIR="${1:-.}"

# 检查目录是否存在
if [ ! -d "$TARGET_DIR" ]; then
  echo "错误：目录 '$TARGET_DIR' 不存在"
  exit 1
fi

# 统计目标文件夹内（不含子目录）的 .txt 文件数量；如需递归统计子目录，去掉 -maxdepth 1 即可
COUNT=$(find "$TARGET_DIR" -maxdepth 1 -type f -name "*.txt" | wc -l | tr -d ' ')

echo "目录 '$TARGET_DIR' 中共有 $COUNT 个 .txt 文件"
