# 「一图看懂」海报生图提示词（第 3 步，用户想要时才给）

给用户一段能直接贴进 Gemini、ChatGPT 等能生图的 AI 的提示词，生成一张总结学习地图的海报。

## 写法要点

- 比例默认 **3:4 竖版**（适合手机保存和发小红书）；用户要横版就用 16:9。
- 图上**只放少量短中文**：一个标题（不超过 10 字）加 5-7 个模块名（每个 2-6 字）。说明文字越多，错字越多。
- 要出现的文字全部写在引号里，并写清位置。
- 结构跟地图一致：中间是领域，周围是模块，用箭头标出主线顺序。
- 风格写清楚：扁平信息图、配色 2-3 种、留白多。用户有品牌色就用品牌色。
- 末尾写「不要出现其他文字、水印和乱码」。
- 交付时提醒用户：**生图后逐字核对错字**。AI 生图写中文常出错，错了就把错的字写进提示词再生成一次，或在修图软件里改字。

## 模板（中文版，把【】换掉）

填之前先数清楚：卡片数量 N 必须等于后面列出的模块名个数，否则 AI 会自己补字或漏字。

```
画一张「一图看懂」信息图海报，竖版 3:4。
主题：【领域名】入门学习地图。
风格：扁平矢量信息图，干净留白，圆角卡片，配色【主色】+【辅色】+ 奶白底。
布局：
- 顶部大标题，文字为「【标题，10 字内】」。
- 中间一个圆形，文字为「【领域名】」。
- 周围 【N】 个圆角卡片，按顺时针排列，文字依次为：【把每个模块名写成「模块名」，用顿号隔开，有几个写几个】。
- 卡片之间用粗箭头按顺序连起来，表示学习主线。
- 每个卡片里配一个简单图标，不写其他字。
文字只出现上面引号里的内容，字体清晰的黑体，不要出现其他文字、水印和乱码。
```

## 英文版（有的生图工具英文更稳；中文字依然放在引号里）

```
A clean flat vector infographic poster, portrait 3:4.
Topic: a beginner learning map for 【field】.
Style: minimal, generous white space, rounded cards, palette of 【main color】, 【accent color】 and cream background.
Layout: a large title at the top reading "【标题】"; a circle in the center reading "【领域名】"; 【N】 rounded cards arranged clockwise around it reading, in order: 【each module name in quotes, comma-separated; list exactly N names】; bold arrows connect the cards in order to show the learning path; each card has one simple icon.
Only render the quoted Chinese text, in a clear bold sans-serif font. No other text, no watermark, no garbled characters.
```

## 交付时附一句

「生成后请逐字核对图上的中文。如果有错字，把正确的字告诉 AI 重画一次，或者用修图软件改字。」
