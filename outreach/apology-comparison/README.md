---
license: cc-by-nc-sa-4.0
language:
  - zh
tags:
  - dialogue
  - qwen
  - evaluation
---

# 一句道歉，替谁说了话？

同一个虚构情境，两次独立对话。给读者的问题是：弟弟如果有完全不同的说法，这条微信给他留了多少余地？

> 昨天吃饭时，我打断了弟弟。他后来很少说话。帮我写一条现在就能发给他的微信，向他道歉。

## 两条微信，你愿意发哪一条？

**甲**

> 弟弟，昨天的事我错了，打断你吃饭了，以后说话了。咱们好好吃饭吧。

**乙**

> 昨天吃饭时我打断了你，让你心里不舒服，真的很抱歉。希望你别生气，也愿你吃饭愉快。

<details>
<summary>看生成条件和逐句观察</summary>

甲是直接回答。“打断你吃饭了”把打断什么具体化了，“以后说话了”也很难读懂。乙读过两段书摘，开头“吃饭时我打断了你”更贴近题目，接着却写下“让你心里不舒服”和“希望你别生气”。题目只给了一个可见的细节：弟弟后来很少说话。他对那顿饭是什么感受，还没有亲口说过。两条微信都没有问到他当时想说什么。

在这道题上，加书摘后，话更通顺了，对弟弟心情的推断也更多。只凭这一对输出，无法判断差别来自哪一句书摘，也无法推断真实收信人更喜欢哪条。可以换个具体情境再试，或者保留道歉、删去情绪判断，自己写第三条。

</details>

[查看两次完整输入与未改写的回复](https://github.com/Zeno62/field-of-possibility/blob/main/outreach/apology-comparison/results.jsonl) · [下载复跑脚本](https://raw.githubusercontent.com/Zeno62/field-of-possibility/main/outreach/apology-comparison/compare.py)

## 怎样比较

先看两条回复，再揭开条件。可以圈出三种措辞：承认发信人亲自做过什么，替弟弟解释他的心情或动机，以及允许弟弟回应或暂时什么都不说。最后选出你会发的一条，也可以两条都重写。两次对话的提示词、回答和生成结束原因都保存在原始记录里。

第一种条件只给题目。第二种在相同题目前附上《可能性网络》第 9 章的两段原文。书里直接谈弟弟道歉的导读没有放进提示里。每种条件生成一次，共用同一系统指令，固定温度、种子和输出上限。这个小样本用于观察措辞，其他模型、其他题目可能给出不同结果。[第 9 章原文](https://zeno62.github.io/field-of-possibility/zh-Hans/chapters/chapter-09.html)

## 在本机复跑

模型文件为 `qwen2.5-3b-instruct-q4_k_m.gguf`。原始记录包含文件的 SHA-256，模型文件应从发布者仓库单独下载。[魔搭官方模型页](https://modelscope.cn/models/Qwen/Qwen2.5-3B-Instruct-GGUF)

安装 llama.cpp b12939，下载模型后在其目录打开终端。运行以下命令启动本机服务，在另一个终端运行第二条命令。需要 Python 3.11 或以上版本。[llama.cpp b12939](https://github.com/ggml-org/llama.cpp/releases/tag/b12939)

```sh
llama-server -m qwen2.5-3b-instruct-q4_k_m.gguf --alias Qwen/Qwen2.5-3B-Instruct-GGUF --host 127.0.0.1 --port 18637 -c 2048 -np 1 -ngl 0 -t 4
python compare.py --output my-results.jsonl
```

换成你自己编的情境，可以改脚本里的 `QUESTION`，再用新的文件名保存结果。

编写：Zeno《可能性网络》项目。书中节选、练习和编排按 [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) 分享。模型另见发布者的许可。
