# LC-chaoxing-homework-extract

从**已登录**的学习通（超星 chaoxing.com）作答页抓取作业、测验、复习题的题干与选项，按原卷结构（单选 / 判断 / 填空 / 简答）整理成可打印文档。

核心路线：**浏览器打印导出 PDF → 高清渲染识别 → 题号导航回核**，不依赖 Cookie 解密、CDP 抓包或未公开接口。

## 适用场景

- 用户提供 `mooc2-ans.chaoxing.com` / `mooc1.chaoxing.com` 作业链接，要求把题目、选项、复习题整理出来。
- 导出的 PDF 为图片型（无文本层），需要逐页渲染成高清图片供识别。

## 工作流程

1. 在已登录的浏览器中打开作答链接；需要登录时由用户接管完成。
2. `Ctrl+P` 导出 PDF（范围全部），保存到输出目录。
3. 用 `scripts/pdf_render.py` 把指定页（或被遮挡的顶部区域）渲染成高清 PNG。
4. 被页眉 / 导航压住的残缺题干，回作答页点右侧题号导航定位核对，不凭残片推测。
5. 按原卷分部分整理题干与选项，生成可打印文档。
6. 收尾清理临时脚本、图片与依赖目录。

## 目录结构

```
LC-chaoxing-homework-extract/
├── SKILL.md                  # Agent 加载用的技能说明
├── README.md                 # 本文件（仓库介绍）
├── LICENSE                   # MIT License
├── .gitignore
├── requirements.txt          # pymupdf
├── scripts/
│   └── pdf_render.py         # PDF 页面高清渲染为 PNG
└── references/
    └── troubleshooting.md    # 风控识别、不可行路线与工具约束
```

## 快速开始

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

参数：

| 参数 | 说明 |
| --- | --- |
| `pdf_path` | 导出的 PDF 路径 |
| `--pages` | 页码，如 `1-4` 或 `2,5,7`，默认 `1` |
| `--top-ratio` | 只裁顶部比例（0–1），`0` 为整页，默认 `0` |
| `--out` | 输出目录，默认与 PDF 同目录 |
| `--zoom` | 渲染倍率，默认 `3.0` |
| `--libs-dir` | 可选，加入 `sys.path` 的额外依赖目录 |

## 合规声明

- 仅用于整理**本人有权限访问**的已登录课程题目。
- 不破解密码、不绕过登录或风控、不抓取未授权内容。
- 遵守学习通 / 超星的服务条款；题目版权归课程与平台所有。

## 许可

[MIT License](LICENSE)
