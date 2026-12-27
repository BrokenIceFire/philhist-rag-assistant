# 稷下书院哲学历史社 AI 助手

面向中学哲学历史社团的 Claude Code Agent：用 **Skills 编排** 承担社团事务与授课，用 **jieba + BM25 检索** 把哲学历史原著变成可检索语料，实现「学科资料补充」与「学科思维补充」。配套一份研究报告。

## 目录结构

| 路径 | 说明 |
|---|---|
| `SKILL.md` | Agent 技能定义：目录地图 + 「任务 → 取用」路由，即系统的**编排层** |
| `book-rag/` | 自包含书籍检索包（jieba + BM25），可复制到任意项目复用 |
| `RAG/` | 早期工作脚本（建索引 / 检索 / 格式转换 / OCR），`book-rag` 的前身 |
| `report/` | 研究报告（LaTeX 源码 + 编译好的 PDF） |

## 快速开始

```bash
# 1. 装检索依赖（只检索；要处理扫描版 PDF 加 --ocr）
cd book-rag && ./install.sh

# 2. 建索引（需先有 corpus/ 下的 .md 语料，见下「未入库的内容」）
python3 rag.py index

# 3. 检索
python3 rag.py search "剩余价值" 5
```

把 `SKILL.md` 放进 Claude Code 项目，并按 `book-rag/README.md` 在技能里配好检索路径，agent 即可自动查书。

## 未入库的内容（版权 / 隐私 / 体积）

以下内容未纳入仓库，clone 后按需自行补齐：

- **版权书籍及衍生**：`books/`（原著 PDF/epub）、`library/`（超星扫描书）、`output_books/`（转换稿）、`book-rag/corpus` 与 `book-rag/index.pkl`、`RAG/bm25.pkl` —— 均为受版权保护书籍的原文或其衍生文本。
- **社团内部资料**：`archive/`（历年成品）、`templates/`（范本）、`reference/`（题库 / 问卷 / 群规 / 手册）—— 含社员个人信息。`SKILL.md` 的「目录地图」指向这些本地目录，放回原位即可恢复。
- **第三方**：`DeepTutor/`（参考项目）、`SJTUThesis/`（LaTeX 模板）。

## 报告

`report/` 为《面向哲学历史学科教学的智能辅助系统研究》，用 XeLaTeX + BibLaTeX 编译：

```bash
cd report && latexmk -xelatex main.tex
```

源码见 `report/main.tex`、`report/contents/*.tex`，文献见 `report/refs.bib`。
