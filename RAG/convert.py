#!/usr/bin/env python3
"""epub → md（stdlib 解包）；有文本层的 PDF → md（pdftotext+清洗）。
扫描版 PDF 打印「需要 OCR」，交给 MinerU。转完跑 bm25_index.py 重建索引。"""
import os, re, html, zipfile, subprocess, glob

HERE = os.path.dirname(os.path.abspath(__file__))
BOOKS = os.path.join(HERE, "..", "books")
OUT = os.path.join(HERE, "..", "output_books")

CJK = r'[一-鿿　-〿＀-￯]'

def clean(s):
    s = re.sub(rf'(?<={CJK})\s+(?={CJK})', '', s)   # 去掉中文之间的空格（“学 习”→“学习”）
    s = re.sub(r'[ \t]+', ' ', s)
    s = re.sub(r'\n\s*\n+', '\n\n', s)
    return s.strip()

def join_lines(s):
    """把 pdftotext 的硬换行按句末标点重拼成段落。"""
    out, buf = [], ''
    for l in (l.strip() for l in s.split('\n')):
        if not l:
            continue
        buf += l
        if l[-1] in '。！？…」』”》':
            out.append(buf); buf = ''
    if buf:
        out.append(buf)
    return '\n\n'.join(out)

def epub_to_text(path):
    parts = []
    with zipfile.ZipFile(path) as z:
        names = sorted(n for n in z.namelist()
                       if n.lower().endswith(('.xhtml', '.html', '.htm')))
        for n in names:
            raw = z.read(n).decode('utf-8', 'ignore')
            txt = re.sub(r'<[^>]+>', '', raw)
            parts.append(clean(html.unescape(txt)))
    return '\n\n'.join(p for p in parts if p)

def pdf_to_text(path):
    r = subprocess.run(['pdftotext', '-enc', 'UTF-8', path, '-'],
                       capture_output=True, text=True)
    return join_lines(clean(r.stdout))

def shortname(path):
    return re.split(r'[_(（]', os.path.splitext(os.path.basename(path))[0])[0].strip()

def main():
    os.makedirs(OUT, exist_ok=True)
    for f in sorted(glob.glob(os.path.join(BOOKS, '*.epub'))):
        out = os.path.join(OUT, shortname(f) + '.md')
        open(out, 'w', encoding='utf-8').write(epub_to_text(f))
        print('epub →', os.path.basename(out))
    for f in sorted(glob.glob(os.path.join(BOOKS, '*.pdf'))):
        probe = subprocess.run(['pdftotext', '-f', '50', '-l', '50', f, '-'],
                               capture_output=True, text=True).stdout
        if len(re.sub(r'\s', '', probe)) < 100:
            print('需要 OCR:', os.path.basename(f))
            continue
        out = os.path.join(OUT, shortname(f) + '.md')
        open(out, 'w', encoding='utf-8').write(pdf_to_text(f))
        print('pdf →', os.path.basename(out))

if __name__ == '__main__':
    main()
