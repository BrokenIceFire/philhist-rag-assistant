#!/usr/bin/env bash
# 加新书：自动识别 epub / 文本层PDF / 扫描版PDF，转成 md 进 corpus，再重建索引。
# 用法: ./add-book.sh 书.pdf 另一本.epub ...
set -e
cd "$(dirname "$0")"

[ $# -gt 0 ] || { echo "用法: ./add-book.sh <书.pdf|书.epub> [...]"; exit 1; }

# 选对 python：装了 .venv 就用它，否则系统 python3
PY=python3
[ -x .venv/bin/python ] && PY=.venv/bin/python

mkdir -p sources

for f in "$@"; do
  [ -f "$f" ] || { echo "✗ 找不到: $f"; continue; }
  case "$f" in
    *.epub)
      cp "$f" sources/; echo "✓ epub: $(basename "$f")"
      ;;
    *.pdf)
      # 探测第 50 页文本层：>100 个非空白字符 = 有文本层（可 pdftotext）
      n=$(pdftotext -f 50 -l 50 "$f" - 2>/dev/null | tr -d '[:space:]' | wc -m)
      if [ "$n" -gt 100 ]; then
        cp "$f" sources/; echo "✓ 文本层PDF: $(basename "$f")"
      else
        echo "→ 扫描版PDF，走 OCR: $(basename "$f")"
        if [ -x .venv-ocr/bin/python ]; then
          .venv-ocr/bin/python ocr_pdf.py "$f"
        else
          echo "✗ 没有 OCR 环境，先跑: ./install.sh --ocr"; exit 1
        fi
      fi
      ;;
    *)
      echo "✗ 跳过(仅支持 epub/pdf): $f"
      ;;
  esac
done

# 把 sources/ 里的 epub + 文本层PDF 转进 corpus
$PY rag.py convert
# 重建索引
$PY rag.py index
echo "✓ 完成，索引已重建"
