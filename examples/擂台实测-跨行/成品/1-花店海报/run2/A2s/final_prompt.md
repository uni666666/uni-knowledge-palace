【我】
嗯，我朋友在小区门口开了个花店，下周开业，想让我帮她弄张海报，贴门口那种。要好看，高级一点，别太土。店名叫「一隅」，地址是幸福路 18 号。开业那周买花送手写卡片。我也不懂设计，你帮我搞个能直接拿去用的。

【你】
我没法直接生成图片文件，所以做了一份可以直接打开、打印的海报源码。它是单个 HTML 文件，不用装任何软件。

**风格：** 米白底色，墨绿加一点干燥玫瑰色，竖排宋体店名，大面积留白，细线条枝叶。整体偏安静、克制，不会有常见开业海报那种红红火火的感觉。

**用法：**
1. 新建一个文本文件，把下面代码全部粘进去，另存为 `一隅海报.html`，编码选 UTF-8。
2. 用 Chrome 或 Edge 打开，按 Ctrl+P。
3. 目标选「另存为 PDF」或直接选打印机，纸张 A4，边距选「无」，勾选「背景图形」。
4. 想贴大一点，就把 PDF 拿去打印店出 A3，比例是一样的。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>一隅 · 开业海报</title>
<style>
  @page { size: A4; margin: 0; }
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { background: #cfcfcf; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  .poster {
    width: 210mm; height: 297mm; margin: 0 auto; position: relative; overflow: hidden;
    background: #f2ede4; color: #2f3e34;
    font-family: "Noto Serif SC", "Source Han Serif SC", "Songti SC", "STSong", "SimSun", serif;
  }
  .frame { position: absolute; inset: 10mm; border: 0.3mm solid rgba(47,62,52,.45); }
  .sun {
    position: absolute; left: 22mm; top: 45mm; width: 110mm; height: 110mm;
    border-radius: 50%; background: #d9b8a0; opacity: .85;
  }
  .stem { position: absolute; left: 22mm; top: 115mm; width: 100mm; height: 100mm; }
  .name {
    position: absolute; right: 30mm; top: 38mm;
    writing-mode: vertical-rl; font-size: 58mm; font-weight: 600;
    letter-spacing: 8mm; line-height: 1;
  }
  .tag {
    position: absolute; right: 98mm; top: 46mm;
    writing-mode: vertical-rl; font-size: 5mm; letter-spacing: 3.5mm; color: #2f3e34;
  }
  .open {
    position: absolute; left: 30mm; top: 190mm;
    font-size: 11mm; letter-spacing: 4mm; font-weight: 600;
  }
  .line { position: absolute; left: 30mm; top: 207mm; width: 24mm; border-top: 0.4mm solid #2f3e34; }
  .promo { position: absolute; left: 30mm; top: 215mm; }
  .promo .big { font-size: 7.5mm; letter-spacing: 1.5mm; margin-bottom: 4mm; }
  .promo .big b { color: #a8644a; font-weight: 600; }
  .promo .small { font-size: 4.2mm; letter-spacing: 1mm; line-height: 1.9; opacity: .8; }
  .info { position: absolute; left: 30mm; bottom: 24mm; font-size: 4.6mm; letter-spacing: 1.2mm; line-height: 2; }
  .info span { display: inline-block; width: 16mm; opacity: .55; font-size: 3.6mm; letter-spacing: .8mm; }
  .en { position: absolute; right: 30mm; bottom: 24mm; font-size: 3.2mm; letter-spacing: 1.5mm; opacity: .5; font-family: Georgia, serif; }
</style>
</head>
<body>
<div class="poster">
  <div class="frame"></div>
  <div class="sun"></div>

  <svg class="stem" viewBox="0 0 100 100" fill="none" stroke="#2f3e34" stroke-width=".5" stroke-linecap="round">
    <path d="M30 100 C32 70, 40 45, 62 8"/>
    <ellipse cx="38" cy="66" rx="9" ry="3.2" transform="rotate(-30 38 66)" fill="#2f3e34" fill-opacity=".12"/>
    <ellipse cx="50" cy="48" rx="8" ry="3" transform="rotate(35 50 48)" fill="#2f3e34" fill-opacity=".12"/>
    <ellipse cx="44" cy="34" rx="7" ry="2.6" transform="rotate(-40 44 34)" fill="#2f3e34" fill-opacity=".12"/>
    <ellipse cx="58" cy="22" rx="6" ry="2.2" transform="rotate(30 58 22)" fill="#2f3e34" fill-opacity=".12"/>
    <circle cx="62" cy="8" r="2.2" fill="#a8644a" stroke="none"/>
  </svg>

  <div class="tag">花店 · FLORIST</div>
  <div class="name">一隅</div>

  <div class="open">开 业 之 喜</div>
  <div class="line"></div>

  <div class="promo">
    <div class="big">开业一周 · 买花 <b>送手写卡片</b></div>
    <div class="small">
      花给自己，也给想念的人。<br>
      把没说出口的话，写在一张小卡片里。
    </div>
  </div>

  <div class="info">
    <div><span>开业</span>【X月X日】起</div>
    <div><span>营业</span>【09:00 – 20:00】</div>
    <div><span>地址</span>幸福路 18 号</div>
  </div>
  <div class="en">YI YU · FLOWERS</div>
</div>
</body>
</html>
```

**你需要改的地方：**
- `【X月X日】`：填具体开业日期。
- `【09:00 – 20:00】`：填实际营业时间。不想写就把这一行整行删掉。
- 如果要加微信或电话，在 `.info` 里照着那三行再复制一行就行。

**让它更显高级的小建议：**
- 纸选米白或浅杏色的哑面纸，比普通亮面铜版纸质感好很多。
- 墨绿色和玫瑰色可以微调：想更冷淡就把 `#d9b8a0` 换成 `#cfd6c8`（灰绿），想更暖就换成 `#e3c7b0`。
- 打印出来如果觉得字体偏细，是因为电脑没装思源宋体。装上 Noto Serif SC 会好看很多，没装也能正常显示。
- 花店配色统一的话，手写卡片可以用同样的米白和墨绿，门口一站就很有整体感。

如果你告诉我具体开业日期、营业时间，或者想加上微信、电话、花材特色，我可以直接帮你把成品代码改好。

【我】
这个感觉挺对的，淡淡的、空白多。不过我要的是 A3 竖版，贴在店门玻璃上，你直接按 A3 做吧。营业时间是 10:00 到 21:00，你帮我填上，别留空让我自己改。其他你看着办。

（请根据以上对话，直接给我最终成品。）