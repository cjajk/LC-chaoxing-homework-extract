# LC-chaoxing-homework-extract

学习通（超星 chaoxing.com）学习自动化技能集。本仓库现收录 **2 个独立技能**，均只在本**人已登录**的浏览器 / 账号内操作，不破解密码、不绕过登录风控。

| 技能 | 作用 | 依赖 | 加载入口 |
| --- | --- | --- | --- |
| **lc-chaoxing-homework-extract** | 从作答页抓取作业 / 测验 / 复习题，整理成可打印文档 | Python + pymupdf | 仓库根目录 `SKILL.md` |
| **lc-chaoxing-discussion-reply** | 遍历课程讨论区，找出老师发起、本人未回的话题，逐条作答并核验 | 无（仅浏览器 GUI） | `skills/lc-chaoxing-discussion-reply/SKILL.md` |

---

## 技能一：lc-chaoxing-homework-extract（作业题目抓取与整理）

从**已登录**的学习通作答页抓取作业、测验、复习题的题干与选项，按原卷结构（单选 / 判断 / 填空 / 简答）整理成可打印文档。

核心路线：**浏览器打印导出 PDF → 高清渲染识别 → 题号导航回核**，不依赖 Cookie 解密、CDP 抓包或未公开接口。

### 适用场景

- 用户提供 `mooc2-ans.chaoxing.com` / `mooc1.chaoxing.com` 作业链接，要求把题目、选项、复习题整理出来。
- 导出的 PDF 为图片型（无文本层），需要逐页渲染成高清图片供识别。

### 工作流程

1. 在已登录的浏览器中打开作答链接；需要登录时由用户接管完成。
2. `Ctrl+P` 导出 PDF（范围全部），保存到输出目录。
3. 用 `scripts/pdf_render.py` 把指定页（或被遮挡的顶部区域）渲染成高清 PNG。
4. 被页眉 / 导航压住的残缺题干，回作答页点右侧题号导航定位核对，不凭残片推测。
5. 按原卷分部分整理题干与选项，生成可打印文档。
6. 收尾清理临时脚本、图片与依赖目录。

### 安装依赖

```bash
pip install -r requirements.txt
# 或
pip install pymupdf
```

### 渲染 PDF 页面

```bash
# 渲染第 1–4 页整页
python scripts/pdf_render.py homework.pdf --pages 1-4

# 只渲染第 7 页顶部 30%（题干被页眉遮挡时），输出到 ./out
python scripts/pdf_render.py homework.pdf --pages 7 --top-ratio 0.30 --out ./out

# 额外依赖目录（环境禁止全局安装时使用）
python scripts/pdf_render.py homework.pdf --pages 3 --libs-dir ./vendor/libs
```

| 参数 | 说明 |
| --- | --- |
| `pdf_path` | 导出的 PDF 路径 |
| `--pages` | 页码，如 `1-4` 或 `2,5,7`，默认 `1` |
| `--top-ratio` | 只裁顶部比例（0–1），`0` 为整页，默认 `0` |
| `--out` | 输出目录，默认与 PDF 同目录 |
| `--zoom` | 渲染倍率，默认 `3.0` |
| `--libs-dir` | 可选，加入 `sys.path` 的额外依赖目录 |

---

## 技能二：lc-chaoxing-discussion-reply（讨论区批量回复）

遍历已登录课程的话题列表，找出**指定发起人（默认老师）发起、本人尚未回复**的话题，逐条撰写 80–120 字简短作答并提交，提交后必须在详情页核验成功；同学发起的话题跳过。

核心路线：**浏览器 GUI 遍历列表 → 详情页双重核对 → 展开编辑器作答 → 核验本人回复落榜**。

### 适用场景

- 用户给出学习通课程 / 讨论链接，要求帮忙回复未回复的讨论、完成讨论区作答。
- 需要批量回复老师发起的话题，或先盘点「哪些讨论自己还没回」。

### 工作流程

1. **确认环境与登录态**：在本机已登录的桌面浏览器打开链接，先核验当前登录人昵称。
2. **先全量盘点再作答**：列表滚到底，逐条记录 `topicId`、标题、发起人、是否已回，形成固定清单。
3. **逐条闭环**：详情页核对「发起人 = 目标发起人」且「回复列表无本人昵称」→ 展开「回复话题」编辑器 → 粘贴作答正文 → 提交 → 看到「回复发表成功」且本人昵称「刚刚」出现在回复列表底部。
4. **即时落盘**：每完成一条立即记录 topicId + 标题 + 核验结果，供上下文被压缩后恢复。
5. **清理**：收尾删除排障脚本与临时文件。

### 关键判据

- 「已回 / 未回」唯一可靠判据：**进详情页看回复列表里有没有本人昵称**；列表层的「已回复」字样不可靠。
- `topicId` 一律以页面为准：同一题目可能被重复发布，预置清单常与页面错位，必须按「详情页标题 + 发起人」双重确认。
- 全程留在本机已登录浏览器；远程云主机 / 代理出口 IP 易被风控（403、登录页、重定向循环）。
- 不确定是否已回时先回详情页核对，不凭 AX 空值或按钮无反应判定成功，防重复提交。

详细踩坑清单（虚拟化列表与 ID 错位、AX 索引失效、坐标归一化、tooltip 遮挡、iframe 内嵌列表、enc 隐参数必填等）见 [`skills/lc-chaoxing-discussion-reply/references/pitfalls.md`](skills/lc-chaoxing-discussion-reply/references/pitfalls.md)。

---

## 目录结构

```
LC-chaoxing-homework-extract/
├── SKILL.md                                  # 技能一：作业题目抓取与整理
├── README.md                                 # 本文件（仓库介绍与技能索引）
├── LICENSE                                   # MIT License
├── .gitignore
├── requirements.txt                          # pymupdf
├── scripts/
│   └── pdf_render.py                         # PDF 页面高清渲染为 PNG
├── references/
│   └── troubleshooting.md                    # 风控识别、不可行路线与工具约束
└── skills/
    └── lc-chaoxing-discussion-reply/         # 技能二：讨论区批量回复
        ├── SKILL.md
        └── references/
            └── pitfalls.md                   # 踩坑清单、不可行方向、恢复检查清单
```

## 安装到本地技能目录

两个技能均可单独安装，**目录名必须与 `SKILL.md` 里 frontmatter 的 `name` 完全一致**。

| 场景 | 安装方式 |
| --- | --- |
| Windows（豆包本地） | 把技能目录整个复制到 `%USERPROFILE%\Doubao\skills\` |
| 其他本地环境 | 复制到 `~/.doubao/agent_mode/workspace/.user_skills/` |
| 仅用技能一 | 克隆整个仓库，根目录即可直接当作技能目录使用 |
| 仅用技能二 | 只复制 `skills/lc-chaoxing-discussion-reply/` 整个子目录 |

## 合规声明

- 仅用于整理、回复**本人有权限访问**的已登录课程内容。
- 不破解密码、不绕过登录或风控、不抓取未授权内容、不对他人账号操作。
- 讨论区回复仅代表本人作答，不重复提交、不刷屏；提交前双重核对，提交后核验结果。
- 遵守学习通 / 超星的服务条款；题目与讨论内容版权归课程与平台所有。

## 更新日志

- **2026-12-21**：新增技能二 `lc-chaoxing-discussion-reply`（讨论区批量回复 + 踩坑清单），README 改为多技能索引。
- **2026-12-21**：初始版本，作业题目抓取与整理技能。

## 许可

[MIT License](LICENSE)
