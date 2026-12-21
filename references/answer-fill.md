# 答案回填与答案校对（页面契约记录）

本文件记录学习通作业 / 测验页的 **DOM 契约**，用于把自己已有的答案（复习资料、批阅页给出的官方答案）安全回填到作答页，以及回填后逐题校对。

**定位**：整理与校对本人复习资料的工具性记录，不是代答服务。仅对本人有权限、本人已作答或可重做的课程使用；回填前应由本人确认答案来源可靠。

> 页面的类名、id、按钮文案会随超星前端版本变化。下面所有选择器都必须在动手前**先在当前页面确认一次**（`document.querySelector` 试一下），不要直接跑。

## 一、页面契约

| 对象 | 选择器 / 入口 | 说明 |
| --- | --- | --- |
| 题目容器 | `div.singleQuesId`，`id="question<qid>"` | 每题一个容器，`qid` 是题目 ID，全卷唯一 |
| 单选 / 多选 / 判断的答案位 | `input#answer<qid>` | 值就是答案字符串，**直接写 `.value` 最安全** |
| 填空的答案位 | `textarea#answerEditor<qid>1` | UEditor 富文本，末尾的 `1` 是第 1 空的序号 |
| 提交按钮 | `a.btnSubmit` → `btnBlueSubmit()` | 由页面脚本提交，不要自己发请求 |
| 提交确认弹层 | `#workpopFocus`，确认 `#popok`，取消 `#popno` | 必须点 `#popok` 才算真的提交 |
| 重做入口 | `retest()` | **只存在于批阅页 / 章节页**，作答页没有 |

答案值格式：

- 单选：单个字母，如 `B`
- 多选：字母连写，无分隔符，如 `ACD`
- 判断：`true`（对）/ `false`（错）
- 填空：富文本 HTML，见下节

## 二、官方答案从哪来

**批阅页**（`/mooc-ans/work/selectWorkQuestionYiPiYue?...`）在每题下方渲染「正确答案」区块。一次完整总测通常能看到几百处「正确答案」，逐题取即可。

两种取法：

1. **页面脚本**：遍历 `div.singleQuesId`，从每题容器里找含「正确答案」的节点，取其后文本，按 `qid` 建映射。
2. **无头 DOM 旁路**（浏览器无可见窗口、桌面控制整体超时时）：用无头模式导出整页 HTML，再离线解析。

   ```powershell
   msedge.exe --headless=new --disable-gpu --no-first-run `
     --user-data-dir="$env:LOCALAPPDATA\Microsoft\Edge\User Data" `
     --profile-directory=Default --virtual-time-budget=15000 `
     --dump-dom "<批阅页URL>" > page.html
   ```

   然后按容器节点解析（`div.singleQuesId` 内有「正确答案」的节点），得到 `qid → 答案`。实测一份 343 题的总测导出约 1.4 MB HTML，含 345 处「正确答案」，解析出 343 题。

**答案一定要落盘成文件**（JSON / CSV 都行），不要只存 `localStorage` —— 实测浏览器被关掉时未 flush 的数据会直接丢失，白干一场。

## 三、回填的写法（三种题型分别处理）

### 单选 / 多选 / 判断

```javascript
// qid -> 答案值，由批阅页解析得到
const input = document.querySelector('#answer' + qid);
input.value = ans;                                  // 多选写 "ACD"，判断写 "true"/"false"
input.dispatchEvent(new Event('input', { bubbles: true }));
input.dispatchEvent(new Event('change', { bubbles: true }));
```

**绝对不要用 `.click()` 去点选项**。实测：对选项节点发 `.click()` 会触发页面重渲染，已填好的输入框被清空（337 个填好的输入掉到 23 个），只能从头再来。

### 填空

填空是 UEditor 实例，`textarea` 的 `value` 不生效，必须走编辑器 API：

```javascript
const editor = UE.getEditor('answerEditor' + qid + '1');
editor.setContent('<p>' + text + '</p>');
editor.sync();          // 不同步，提交时该空会是空的
```

官方答案文本自带空位前缀，形如 `第一空：实现共产主义`，**必须剥掉前缀**，否则判错：

```javascript
const clean = text.replace(/第[一二三四五六]空[：:]\s*/g, '').trim();
```

多空题按空位拆开，分别写进 `answerEditor<qid>1`、`...2`……

## 四、提交

```javascript
btnBlueSubmit();   // 通过页面自己的入口提交
```

弹出 `#workpopFocus` 后点 `#popok`。提交成功后页面会自动跳到批阅页 —— **看到批阅页才算提交成功**，停在作答页或弹层没关都算没提交。

## 五、回填后的校验（不要跳）

1. **填完先数数量**：按题型统计 `input#answer<qid>` 的非空个数与填空编辑器有内容的个数，和试卷结构对得上再提交。示例结构：单选 202 × 1 分 + 多选 87 × 2 分 + 填空 6 × 2 分 + 判断 48 × 1 分 = 436 分。
2. **提交后看得分**：批阅页给出总分与每题对错。若总分低于预期，按题目逐条比对，别整卷重填。
3. **重做次数有限**：页面会显示「重做剩余 N 次」，用完就没了。所以先在本地把答案核对好再提交。

## 六、和已有 Word 文档对答案

已有复习文档时，正确流程是「以官方答案为准，改文档」而不是「改文档去迁就记忆」：

1. 批阅页导出全卷答案，落盘成 `qid → 答案`。
2. 解析文档（`python-docx`）按题号提取「参考答案」段落。
3. 逐题比对，只列**不一致**的条目，人工/模型确认后改文档，保留其余不动。
4. 改完复核：总条数不变、题干未动、只改了答案行。

实测一次 343 题的总测里，与官方答案不一致的只有 24 处（单选 3、多选 20、填空 1），判断 48 道零改动 —— **大部分题库答案本来就是对的，改之前先比对，不要整篇重写**。

## 七、边界

- 只处理本人有权限的课程；只用本人已作答 / 有重做次数的卷子。
- 答案来源必须是官方批阅页或本人复习资料，不猜、不编。
- 同名课程先核对：同一学期可能有多门同名课程（不同 `courseId` / `clazzid`），任务点数量不同。用户说「显示未完成」时先确认是哪一门，详见 `troubleshooting.md`。
