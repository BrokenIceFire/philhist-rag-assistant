#!/usr/bin/env python3
"""查书：python3 bm25_search.py "<问题>" [top_k]"""
import os, sys, pickle, jieba

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "bm25.pkl")
docs, bm25 = pickle.load(open(OUT, "rb"))
q = list(jieba.cut_for_search(sys.argv[1]))
k = int(sys.argv[2]) if len(sys.argv) > 2 else 5
for d in bm25.get_top_n(q, docs, n=k):
    print(f"\n== {d['source']} ==")
    print(d["text"][:1500])
