#!/usr/bin/env zsh

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR/reports/lab1"

if command -v tectonic >/dev/null 2>&1; then
  tectonic --keep-logs --keep-intermediates report.tex
  exit 0
fi

if command -v xelatex >/dev/null 2>&1; then
  xelatex -interaction=nonstopmode report.tex
  xelatex -interaction=nonstopmode report.tex
  exit 0
fi

echo "Не найден ни tectonic, ни xelatex. Установите tectonic через Homebrew или любой TeX-движок."
exit 1
