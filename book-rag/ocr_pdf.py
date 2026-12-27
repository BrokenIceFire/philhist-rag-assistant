#!/usr/bin/env python3
"""扫描版（图片）PDF → md，写进 corpus/。可选工具，仅加新扫描书时用。

依赖 rapidocr-onnxruntime（较重），装法见 README「装 OCR 依赖」。
用法:  .venv-ocr/bin/python ocr_pdf.py 书.pdf [另一本.pdf ...]
"""
import os, re, sys, subprocess, tempfile, glob
from rapidocr_onnxruntime import RapidOCR

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "corpus")


def shortname(path):
    return re.split(r'[_(（]', os.path.splitext(os.path.basename(path))[0])[0].strip()


def natural_key(p):
    return int(re.search(r'(\d+)', os.path.basename(p)).group(1))


def ocr_pdf(pdf, dpi=200):
    ocr = RapidOCR()
    with tempfile.TemporaryDirectory() as d:
        subprocess.run(["pdftoppm", "-r", str(dpi), "-png", pdf, os.path.join(d, "p")],
                       check=True, capture_output=True)
        pages = sorted(glob.glob(os.path.join(d, "p-*.png")), key=natural_key)
        texts = []
        for i, p in enumerate(pages):
            result, _ = ocr(p)
            lines = [r[1] for r in result] if result else []
            texts.append("\n".join(lines))
            if (i + 1) % 20 == 0:
                print(f"    {os.path.basename(pdf)}: {i+1}/{len(pages)} 页", flush=True)
        return "\n\n".join(texts)


def main():
    os.makedirs(OUT, exist_ok=True)
    for pdf in sys.argv[1:]:
        print("OCR:", os.path.basename(pdf), flush=True)
        text = ocr_pdf(pdf)
        out = os.path.join(OUT, shortname(pdf) + ".md")
        open(out, "w", encoding="utf-8").write(text)
        print("  →", os.path.basename(out), f"({len(text)} 字)", flush=True)


if __name__ == "__main__":
    main()
