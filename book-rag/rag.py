#!/usr/bin/env python3
"""专业书籍检索包（jieba + BM25）。自包含，复制本目录到任意项目即可用。

用法:
  python3 rag.py index                    # 从 corpus/*.md 重建索引
  python3 rag.py search "关键词" [top_k]  # 检索，默认 top 5
  python3 rag.py convert                  # 把 sources/ 里的 epub+文本PDF 转进 corpus/

依赖: jieba rank_bm25（见 setup.sh）
"""
import os, sys, re, glob, pickle, html, zipfile, subprocess
import jieba
from rank_bm25 import BM25Okapi

HERE = os.path.dirname(os.path.abspath(__file__))
CORPUS = os.path.join(HERE, "corpus")
SOURCES = os.path.join(HERE, "sources")
INDEX = os.path.join(HERE, "index.pkl")
CJK = r'[一-鿿　-〿＀-￯]'   # 中日韩统一表意 + 全角标点


def chunks():
    """扫 corpus/*.md，按空行切段，返回 (docs, 分词后的段列表)。"""
    docs, toks = [], []
    for f in sorted(glob.glob(os.path.join(CORPUS, "*.md"))):
        text = open(f, encoding="utf-8").read()
        for p in text.split("\n\n"):
            p = p.strip()
            if len(p) < 50:
                continue
            docs.append({"source": os.path.basename(f), "text": p})
            toks.append(list(jieba.cut_for_search(p)))
    return docs, toks


def cmd_index():
    docs, toks = chunks()
    pickle.dump((docs, BM25Okapi(toks)), open(INDEX, "wb"))
    n = len(set(d["source"] for d in docs))
    print(f"索引完成: {len(docs)} 段 / {n} 本 → {INDEX}")


def cmd_search(q, k=5):
    if not os.path.exists(INDEX):
        sys.exit("没有索引，先跑: python3 rag.py index")
    docs, bm25 = pickle.load(open(INDEX, "rb"))
    for d in bm25.get_top_n(list(jieba.cut_for_search(q)), docs, n=k):
        print(f"\n== {d['source']} ==")
        print(d["text"][:1500])


# ---- convert：加新书用（epub 解包 / 文本层 PDF 用 pdftotext）----

def clean(s):
    s = re.sub(rf'(?<={CJK})\s+(?={CJK})', '', s)   # 去掉中文之间空格（“学 习”→“学习”）
    s = re.sub(r'[ \t]+', ' ', s)
    s = re.sub(r'\n\s*\n+', '\n\n', s)
    return s.strip()


def join_lines(s):
    """把 pdftotext 的硬换行按句末标点重拼成段落。"""
    out, buf = [], ''
    for l in (l.strip() for l in s.split("\n")):
        if not l:
            continue
        buf += l
        if l[-1] in '。！？…」』”》':
            out.append(buf)
            buf = ''
    if buf:
        out.append(buf)
    return '\n\n'.join(out)


def shortname(path):
    return re.split(r'[_(（]', os.path.splitext(os.path.basename(path))[0])[0].strip()


def cmd_convert():
    os.makedirs(CORPUS, exist_ok=True)
    for f in sorted(glob.glob(os.path.join(SOURCES, "*.epub"))):
        parts = []
        with zipfile.ZipFile(f) as z:
            names = sorted(x for x in z.namelist()
                           if x.lower().endswith((".xhtml", ".html", ".htm")))
            for n in names:
                raw = z.read(n).decode("utf-8", "ignore")
                parts.append(clean(html.unescape(re.sub(r'<[^>]+>', '', raw))))
        out = os.path.join(CORPUS, shortname(f) + ".md")
        open(out, "w", encoding="utf-8").write("\n\n".join(p for p in parts if p))
        print("epub →", os.path.basename(out))
    for f in sorted(glob.glob(os.path.join(SOURCES, "*.pdf"))):
        probe = subprocess.run(["pdftotext", "-f", "50", "-l", "50", f, "-"],
                               capture_output=True, text=True).stdout
        if len(re.sub(r'\s', '', probe)) < 100:
            print("需要 OCR（扫描版，见 ocr_pdf.py）:", os.path.basename(f))
            continue
        r = subprocess.run(["pdftotext", "-enc", "UTF-8", f, "-"],
                           capture_output=True, text=True)
        out = os.path.join(CORPUS, shortname(f) + ".md")
        open(out, "w", encoding="utf-8").write(join_lines(clean(r.stdout)))
        print("pdf →", os.path.basename(out))


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    cmd = sys.argv[1]
    if cmd == "index":
        cmd_index()
    elif cmd == "search":
        q = sys.argv[2] if len(sys.argv) > 2 else ""
        k = int(sys.argv[3]) if len(sys.argv) > 3 else 5
        cmd_search(q, k)
    elif cmd == "convert":
        cmd_convert()
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
