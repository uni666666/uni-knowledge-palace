# uni-learning-map 学习地图

**先学会行话，再写出好提示词。**

普通人和内行用 AI 的差距，很多时候就差在几个专业名词。内行一开口就知道该要什么、做到什么程度算好。这个 Skill 陪你用 10-20 分钟看清一个陌生领域，学会最关键的那几个词，再把你的大白话需求变成一份能直接执行的提示词。

## 5 步流程

1. **说出来**：用大白话或语音说你想学什么、想做成什么。
2. **反问并复述**：AI 最多问 3 题，每题先猜再给 A/B/C；问完用它自己的话复述你的目标，你确认了再往下走。说「直接做」可以跳过。
3. **学习地图 + 真实案例 + 插图**：四层地图（全局、模块、关系、路径）；能联网就附 2-3 个真实案例和链接，不能联网就标「示意案例」；插图一张只讲一层、逐步叠加，另给一段「一图看懂」海报生图提示词。
4. **行话表 + 改写**：8-12 个专业名词按影响排序，每个配白话解释和一句「而且……」示范；再用行话把你一开始的话改写一遍，前后对照。
5. **描述效果，反问补全，出提示词**：你说想要什么效果，AI 反问补缺口，再用「补深度四问」把提示词做深，最后给你可复制的提示词和成功标准。定稿后开新窗口执行。

## 三种用法

**最简单的用法（推荐先试这个）**：什么都不用装，打开 [`paste-version.md`](paste-version.md)，复制整段提示词，贴进 Gemini、ChatGPT、Claude、豆包任意一个，把第一格换成你想学的东西。

想每次一句话就触发，再装成 Skill：

| 你用的工具 | 怎么装 |
|---|---|
| Claude 网页版 / App | 把 `uni-learning-map` 文件夹打包成 zip，在设置里的 Skills 上传（具体入口待核实，以当前界面为准） |
| Claude Code | 把 `uni-learning-map` 文件夹放进 `~/.claude/skills/`（个人）或项目里的 `.claude/skills/` |
| Codex | 把文件夹放进 `~/.codex/skills/`（路径待核实，以 Codex 当前文档为准） |

装好以后，说「我想入门 XX」「XX 该先学什么」「我想写好 XX 的提示词」就会触发。

**拿到网页代码怎么打开**：在 Claude、Gemini、ChatGPT 里点代码块上方的预览（Artifacts 或 Canvas）；或者全选复制，存成 `学习地图-主题.html`，双击用浏览器打开。

## 文件说明

```
uni-learning-map/
├── SKILL.md               Skill 本体（5 步流程）
├── paste-version.md       通用粘贴版，任何 AI 都能用
├── references/
│   ├── domains.md         领域起步包：常见领域的行话、必问、常见坑
│   ├── html-spec.md       网页版规格（内置 SVG 逐层插图）
│   └── poster-prompt.md   「一图看懂」海报生图提示词模板
├── examples/
│   ├── 提示词入门.md       实跑样例：提示词入门
│   ├── 提示词入门.html     样例网页版，双击打开
│   └── 卡片笔记法.md       实跑样例：卡片笔记法（「直接做」模式，带真实案例）
├── CHANGELOG.md
├── LICENSE
└── README.md
```

## 几条原则

- 不编数据、引用、案例和链接；容易变的信息标「需核实」。
- 涉及法律、医疗、财务、心理的领域，只做入门导航，具体决定请问专业人士。
- 地图只负责导航，真正学会还得靠练。

## 致谢

- 学习地图的四层结构，参考了 Jingwen Wu 的 knowledge-map。
- 「复述确认」「逐步画图」「行话改写」「补深度四问」，参考了 Lauren Tan（@poteto）开源的 pstack（MIT 许可）：<https://github.com/cursor/plugins/tree/main/pstack>
- 「一次只问一题」「先判断要不要进入教学」，参考了 Jane Street 的 socratic-tutor（MIT）：<https://github.com/janestreet/agent_skills>
- 「先学 / 先跳过」和「做完这段，你能……」，参考了 learn-anything-roadmap（MIT）：<https://github.com/mohitagw15856/pm-claude-skills>
- 提示词的「中心和边界」、用占位符代替编造，参考了 wagnersza 的 prompt-improver（README 写明 MIT）：<https://github.com/wagnersza/prompt-improver>

我们是用中文重新写的，没有照搬原文。

## 许可证

[MIT](LICENSE)。借鉴思路的几个项目各自保留原许可证，见上面的致谢。

---

海胆 Uni · 把好奇心，接入行动。
