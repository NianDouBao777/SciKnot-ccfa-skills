#!/usr/bin/env bash
# 安装维护门禁钩子(需在 git 仓库内运行;Windows 请在 Git Bash 中执行)
set -e
ROOT=$(git rev-parse --show-toplevel 2>/dev/null || echo "")
if [ -z "$ROOT" ]; then
  echo "当前目录不是 git 仓库,请先 git init 并提交初始内容。"
  exit 1
fi
git config core.hooksPath .githooks
chmod +x "$ROOT/.githooks/pre-commit" 2>/dev/null || true
echo "已启用维护门禁: core.hooksPath=.githooks"
echo "手动等价操作: git config core.hooksPath .githooks"
