#!/usr/bin/env bash
# 一键配置。用法:
#   ./install.sh          只装检索依赖(jieba + rank_bm25)
#   ./install.sh --ocr    再装 OCR 依赖(rapidocr，仅扫描版 PDF 需要)
set -e
cd "$(dirname "$0")"

MIRROR="https://pypi.tuna.tsinghua.edu.cn/simple"   # 境外机器可删掉 -i 段

# 核心依赖：系统 pip 优先，被 PEP668 拦了就逐级降级，最后建 .venv
if python3 -c "import jieba, rank_bm25" 2>/dev/null; then
  echo "✓ 核心依赖已在系统 python"
elif pip3 install --break-system-packages jieba rank_bm25 2>/dev/null; then
  echo "✓ 核心依赖已装到系统 python"
elif pip3 install --user jieba rank_bm25 2>/dev/null; then
  echo "✓ 核心依赖已装到 user site"
else
  echo "PEP668 全拦，改走 .venv ..."
  python3 -m venv .venv
  .venv/bin/pip install jieba rank_bm25
  echo "✓ 核心依赖已装进 .venv（请用 .venv/bin/python 跑 rag.py）"
fi

if [ "${1:-}" = "--ocr" ]; then
  echo "== 装 OCR 依赖 rapidocr-onnxruntime =="
  python3 -m venv .venv-ocr
  .venv-ocr/bin/pip install -i "$MIRROR" rapidocr-onnxruntime
  echo "✓ OCR 就绪: .venv-ocr/bin/python ocr_pdf.py 书.pdf"
fi

echo "✓ 配置完成"
