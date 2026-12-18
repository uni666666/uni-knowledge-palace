这版去掉了边框和色块，只留一枝细线花枝、竖排店名和大片留白。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>一隅 · 开业海报 A3</title>
<style>
  @page { size: 297mm 420mm; margin: 0; }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { background: #999; }
  body { display: flex; justify-content: center; }

  .poster {
    width: 297mm; height: 420mm;
    background: #F6F3EC;
    color: #5E6A60;
    font-family: "Noto Serif SC","Source Han Serif SC","Songti SC","STSong","SimSun",serif;
    position: relative;
    overflow: hidden;
  }
  @media screen { .poster { zoom: 0.5; margin: 10px 0; } }
  @media print  { html, body { background: none; } .poster { zoom: 1; margin: 0; } }

  /* 左上角小标 */
  .en {
    position: absolute; left: 34mm; top: 34mm;
    font-family: Georgia,"Times New Roman",serif;
    font-size: 3.6mm; letter-spacing: 2.4mm; color: #A39B91;
  }

  /* 竖排店名 */
  .name {
    position: absolute; right: 38mm; top: 44mm;
    writing-mode: vertical-rl;
    font-size: 34mm; letter-spacing: 8mm; font-weight: 400;
    color: #4F5C52; line-height: 1;
  }
  .slogan {
    position: absolute; right: 88mm; top: 50mm;
    writing-mode: vertical-rl;
    font-size: 5mm; letter-spacing: 3.2mm; color: #7C877E;
    line-height: 1;
  }
  .pinyin {
    position: absolute; right: 42mm; top: 150mm;
    writing-mode: vertical-rl;
    font-family: Georgia,serif;
    font-size: 3.2mm; letter-spacing: 2.4mm; color: #A8B0A9;
  }

  /* 花枝插画 */
  .art { position: absolute; left: 44mm; top: 118mm; width: 104mm; }
  .art svg { width: 100%; height: auto; display: block; }

  /* 底部信息 */
  .info { position: absolute; left: 34mm; bottom: 34mm; width: 150mm; }
  .info .label {
    font-family: Georgia,serif; font-size: 3.2mm; letter-spacing: 2.2mm;
    color: #C4A08F;
  }
  .info .offer { font-size: 5.6mm; letter-spacing: 1.6mm; margin-top: 4mm; color: #4F5C52; }
  .info .line { width: 14mm; height: 0.25mm; background: #C4A08F; margin: 10mm 0 8mm; }
  .info .addr { font-size: 4.6mm; letter-spacing: 2mm; color: #4F5C52; }
  .info .small { font-size: 3.5mm; letter-spacing: 1.2mm; color: #8A948C; margin-top: 3.2mm; line-height: 1.9; }
</style>
</head>
<body>
<div class="poster">

  <div class="en">NEW OPENING</div>

  <div class="slogan">日子很大，留一隅给花。</div>
  <div class="name">一隅</div>
  <div class="pinyin">YI YU — FLORIST</div>

  <div class="art">
    <svg viewBox="0 0 200 340" xmlns="http://www.w3.org/2000/svg">
      <circle cx="128" cy="100" r="62" fill="#EADCD0" opacity="0.7"/>
      <g fill="none" stroke="#7C877E" stroke-width="0.9" stroke-linecap="round" stroke-linejoin="round">
        <path d="M100 340 C98 270 104 190 118 62"/>
        <path d="M101 248 C112 230 136 214 150 172"/>
        <path d="M102 292 C80 282 66 264 62 246 C84 250 98 268 102 292Z"/>
        <path d="M101 232 C118 228 134 216 140 200 C122 200 106 212 101 232Z"/>
        <path d="M108 190 C90 184 80 170 78 156 C94 160 106 172 108 190Z"/>
        <path d="M113 128 C128 124 140 112 144 98 C128 98 116 110 113 128Z"/>
      </g>
      <circle cx="118" cy="54" r="8" fill="#D2B3A3"/>
      <circle cx="150" cy="168" r="5" fill="#D2B3A3"/>
      <circle cx="84" cy="212" r="2.4" fill="#D2B3A3"/>
    </svg>
  </div>

  <div class="info">
    <div class="label">OPENING WEEK</div>
    <div class="offer">开业一周，买花即赠手写卡片</div>
    <div class="line"></div>
    <div class="addr">幸福路 18 号</div>
    <div class="small">
      X 月 X 日 开业　｜　每日 10:00 – 21:00<br>   <!-- 【改】开业日期 -->
      电话 / 微信　XXXXXXXXXXX                      <!-- 【改】联系方式 -->
    </div>
  </div>

</div>
</body>
</html>
```

**使用步骤**
1. 把代码存成 `一隅海报.html`，编码选 UTF-8。
2. 把两处【改】换成真实的开业日期和电话/微信。
3. 用 Chrome 或 Edge 打开，按 `Ctrl+P`，目标选「另存为 PDF」，纸张选 A3，边距选「无」，勾选「背景图形」。
4. 把 PDF 发给打印店，建议用哑光纸，质感更接近杂志。

**几点说明**
- 营业时间已改为 10:00 – 21:00，没有放二维码，尺寸是 A3 竖版。
- 颜色很淡，贴在玻璃上时，背后如果是深色店内，字会不清楚。建议让打印店用不透明的白底纸，或者从店内侧用背面能透出正面的透明贴纸打印，别直接打在透明材质上。
- 想更高级，可以装免费的「思源宋体 / Noto Serif SC」，不装也会自动用系统宋体。
- 开业日期我没法替你填，打印前记得改。
- 「手写卡片」我写成了「开业一周，买花即赠」。如果有金额门槛，比如满多少元，可以告诉我，我帮你加进去。