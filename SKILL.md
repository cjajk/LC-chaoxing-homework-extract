---
name: lc-chaoxing-homework-extract
description: 抓取并整理学习通（超星 chaoxing.com，含 mooc2-ans / mooc1 域）已登录作答页的作业、测验、复习题题干与选项，按原卷结构生成可打印文档。当用户给出学习通作业链接、要求把里面的题目、选项、复习题整理出来，或需要从超星作答页批量导出题目时使用。仅整理本人有权限访问的内容，不做密码破解、不绕过登录风控。
---

# 学习通（超星）作业题目抓取与整理

## Overview

从已登录的学习通作答页抓取题干与选项，按原卷结构（单选 / 判断 / 填空 / 简答）整理成可打印文档。核心路线是「浏览器打印导出 PDF → 高清渲染识别 → 题号导航回核」，不依赖 Cookie 解密、CDP 抓包或未公开接口。

## 适用前提

- 当前桌面浏览器已登录本人学习通账号；用户提供 `mooc2-ans.chaoxing.com` / `mooc1.chaoxing.com` 作业链接，要求整理题目。
- 作答页 URL 常见参数：`courseid`、`clazzid`、`cpi`、`enc`；作答页 `work/dowork?` 下另有 `courseId`、`classId`、`cpi`、`workId`、`answerWeld`、`standardEnc`。

## 工作流程

1. **打开链接**：在已登录的浏览器中导航到给定 URL。若跳到登录页，用 `interaction.request_action`（type=`pipControl`）请用户接管完成登录，不要反复替用户点登录。
2. **导出 PDF**：在作答页按 `Ctrl+P` 调出打印对话框，选择导出 PDF（或「另存为 PDF」），页面范围全部，保存到用户指定的输出目录。若保存对话框点「保存」按钮未触发，改用键盘回车提交。
3. **渲染识别**：导出的 PDF 多为图片型（文本层为空，`get_text()` 无输出）。用 `scripts/pdf_render.py` 把指定页（或被遮挡的顶部区域）渲染成高清 PNG，逐页辨认题干、选项字母、判断题「A 对 / B 错」。
4. **回核存疑项**：被粘性页眉 / 顶部导航压住的题干（矩阵、标题行残缺），回浏览器作答页点右侧题号导航按钮跳转到该题，截图核对；禁止凭 PDF 残片推测选项。单选、判断、填空、简答逐类过一遍。
5. **整理交付**：按原卷分部分，保留题干 + 全部选项；数学符号按原文转写，如 Aᵀ、A⁻¹、A²、|A|、r(A)、tr(A)、αᵀ、diag、Rⁿ。生成可打印文档（Word 或按用户要求的格式）保存到输出目录。
6. **清理**：任务收尾删除排障脚本、临时图、临时依赖库；Agent 框架监控目录（`poll-monitors/`、`scratch/`、`socket/`、`system/`）保留。

## 关键判断

- **远程云主机 / 代理出口 IP 易被超星风控拦截**。命中风控就切回已登录的本机桌面浏览器，不要在远程环境反复抓包或直连 HTTP。现象与识别见 `references/troubleshooting.md`。
- **CDP 读取 DOM 与 Cookie 解密路线在本机浏览器环境已验证不可行**，不要重试，清单见 `references/troubleshooting.md`。

## 依赖安装

脚本只依赖 PyMuPDF（pymupdf）。跨平台安装：

```bash
pip install -r requirements.txt
# 或
pip install pymupdf
```

若运行环境禁止全局 / 用户目录安装，可建虚拟环境，或用 `pip install --target=<临时目录> pymupdf` 后在脚本里 `sys.path.insert(0, 临时目录)`；任务结束后删除该临时目录。

## Resources

- `scripts/pdf_render.py`：用 PyMuPDF 渲染 PDF 指定页（可裁剪顶部区域）为高清 PNG，供识别；支持 `--libs-dir` 加载额外依赖目录。
- `references/troubleshooting.md`：风控现象与识别、已验证不可行的踩坑清单、环境与工具约束。
- `references/answer-fill.md`：作业 / 测验页的 DOM 契约与答案回填写法（题目容器、答案输入位、填空编辑器、提交入口），以及把官方答案校对进已有文档的流程。需要回填或核对答案时先读这里。
