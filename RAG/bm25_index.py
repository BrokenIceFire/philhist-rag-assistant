#!/usr/bin/env python3
"""重扫 output_books/*.md，建 BM25 索引存 bm25.pkl。加新书后重跑即可。"""
import os, glob, pickle, jieba
from rank_bm25 import BM25Okapi

HERE = os.path.dirname(os.path.abspath(__file__))
BOOKS = os.path.join(HERE, "..", "output_books")
OUT = os.path.join(HERE, "bm25.pkl")

docs, corpus = [], []
for f in sorted(glob.glob(os.path.join(BOOKS, "*.md"))):
    text = open(f, encoding="utf-8").read()
    for i, p in enumerate(text.split("\n\n")):
        p = p.strip()
        if len(p) < 50:
            continue
        docs.append({"source": os.path.basename(f), "idx": i, "text": p})
        corpus.append(list(jieba.cut_for_search(p)))

pickle.dump((docs, BM25Okapi(corpus)), open(OUT, "wb"))
print("索引段落数", len(docs))
