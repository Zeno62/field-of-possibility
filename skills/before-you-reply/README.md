# 回话之前 · Before You Reply

午餐时你打断了同事，她随后只回了一个“嗯”。如果你只想道歉，一句“午餐时我打断了你，对不起”就可以停住。这个技能帮你找到自己想说的那句话，也能陪你看看那一个字为什么会在心里待上半天。

If you are rereading a short text, paste the relevant words and say what you need. Ask for a reply, an edit, or one reading about your own reaction. You can omit names and identifying details. The skill includes 26 bilingual readings from Zeno’s *Field of Possibility*.

## 手机上试一下 / Try it on your phone

把下一段复制给你常用的 AI 助手，把最后一句换成自己的事。这段简短提示可以单独用。

> 帮我写一句可以直接发的话。只用我告诉你的事，把对方说过的话和我猜的意思分开。如果我该道歉，就说清我做了什么；如果对方明确说暂时别联系，就提醒我给对方这段时间。事情是：午餐时我打断了同事，她后来只回了个“嗯”。

> Help me draft a reply using only what I tell you. Keep what they said separate from what I think they meant. If I owe an apology, name what I did. If they asked for space, remind me to give them that space. Here’s the exchange: I interrupted a colleague at lunch. She later replied “OK.”

[中文阅读问题](references/zh.md) · [English readings](references/en.md)

## 安装 / Install

For a compatible agent, run this in the project where you want to use the skill, then select your agent when prompted.

```sh
npx skills add Zeno62/field-of-possibility --skill before-you-reply
```

试试问：“对方说‘这周先别联系我’，还要补一句‘我理解’吗？” 小模型有时会忽略明确的界限。如果对方已经提出这个要求，就等到约定的时间。
Try asking, “They asked me not to contact them this week. Should I send a quick acknowledgment?” Smaller models sometimes miss an explicit boundary. In this situation, give the person the time they asked for.

[技能指令 / Full instructions](SKILL.md) · [出处与许可 / Sources and license](LICENSE.md)
