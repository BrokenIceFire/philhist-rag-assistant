# book-rag：专业书籍检索包（jieba + BM25）

把一批专业书籍（Markdown 语料）变成可被任意 Claude Code agent 检索的知识库。
关键词检索，零模型、零 GPU、秒级索引，适合几十本以内、术语稳定的专业文本。

## 目录结构

```
book-rag/
  rag.py        核心：index / search / convert 三个子命令
  install.sh    一键配置依赖（--ocr 再装 OCR 依赖）
  add-book.sh   加新书一条命令：自动识别类型→转→重建索引
  ocr_pdf.py    add-book.sh 内部调用，一般不用手动跑
  corpus/       语料（.md，一本一个文件）
  index.pkl     建好的索引（search 直接用；换机器/换书后重跑 index）
  sources/      中转目录，add-book 把 epub/文本PDF 丢这里再转
```

## 快速开始

```bash
# 1. 配置（一次）。只检索就够；要处理扫描版 PDF 加 --ocr
./install.sh
# ./install.sh --ocr

# 2. 搜索
python3 rag.py search "剩余价值" 5

# 3. 加新书（自动识别 epub / 文本PDF / 扫描PDF，转完自动重建索引）
./add-book.sh 一本书.pdf 另一本.epub
```

（若 install.sh 把核心依赖装进了 `.venv`，把 `python3` 换成 `.venv/bin/python`；`add-book.sh` 会自己选对 python，不用管。）

## 接到你的 agent（SKILL.md）

在 agent 的 SKILL.md 里加一条，agent 自己就会查书：

```markdown
| 查原著/引用原文 | 先 `python3 <包路径>/rag.py search "<关键词>"`；搜不到再 grep 语料目录 |
```

把 `<包路径>` 换成实际路径。之后你说「引用《资本论》里剩余价值的论述」，agent 会先搜再答。

## 加新书类型对照

| 书的类型 | 命令 | 说明 |
|---|---|---|
| epub | `./add-book.sh 书.epub` | 自动解包 |
| 有文本层的 PDF | `./add-book.sh 书.pdf` | 自动用 pdftotext |
| 扫描版 PDF（图片） | `./add-book.sh 书.pdf` | 自动走 OCR（需先 `./install.sh --ocr`） |

一次可以传多本：`./add-book.sh 书1.pdf 书2.epub 书3.pdf`。

`add-book.sh` 每加完都会自动跑 `rag.py index` 刷新索引，无需手动。

## 已知边界

- 关键词检索吃「固定术语」，适合哲学/专业概念这类术语稳定的文本。
- **换说法 / 同义改写搜不到**（如原文写「异化劳动」，你问「人创造的东西反过来统治人」）——那才是该上向量库做语义检索的时机，本包不覆盖。
- `convert` 会自动清掉中文之间的空格（「学 习」→「学习」），避免分词被拆断。
