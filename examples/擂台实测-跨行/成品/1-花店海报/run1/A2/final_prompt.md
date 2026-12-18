【我】
嗯，我朋友在小区门口开了个花店，下周开业，想让我帮她弄张海报，贴门口那种。要好看，高级一点，别太土。店名叫「一隅」，地址是幸福路 18 号。开业那周买花送手写卡片。我也不懂设计，你帮我搞个能直接拿去用的。

【你】
我在聊天窗口里没法直接生成图片文件，所以给你一份可以直接用的海报：把下面代码存成网页，用浏览器打开就能导出 PDF，拿去打印店印。

## 设计思路
- **配色**：米白底、深墨绿字、一点陶土粉。克制耐看，不花哨。
- **版式**：大面积留白，中间一枝简笔花枝，「一隅」两个大字压轴，信息集中在下半部分。
- **文案**：主语是「日子很大，留一隅给花。」，开业活动单独放一个框里，一眼能看到。

## 使用步骤
1. 新建文本文件，粘贴下面全部代码，另存为 `一隅海报.html`（编码选 UTF-8）。
2. 把标了【改】的地方换成真实信息：开业日期、营业时间、电话或微信。
3. 用 Chrome 或 Edge 打开，按 `Ctrl+P`，目标选「另存为 PDF」，纸张选 A3（或 A4），边距选「无」，勾选「背景图形」。
4. 把 PDF 发给打印店，用哑光纸或铜版纸打印。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>一隅 · 开业海报</title>
<style>
  @page { size: 297mm 420mm; margin: 0; }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { background: #888; }
  body { display: flex; justify-content: center; }
  .poster {
    width: 297mm; height: 420mm;
    background: #F3EEE5;
    color: #2F3E34;
    font-family: "Noto Serif SC","Source Han Serif SC","Songti SC","STSong","SimSun",serif;
    position: relative;
    display: flex; flex-direction: column; align-items: center;
    padding: 26mm 0 0;
  }
  @media screen { .poster { zoom: 0.5; margin: 10px 0; } }
  @media print  { html, body { background: none; } .poster { zoom: 1; margin: 0; } }

  .frame { position: absolute; inset: 11mm; border: 0.35mm solid #2F3E34; pointer-events: none; }

  .top { text-align: center; }
  .top .en { font-size: 4.2mm; letter-spacing: 2.2mm; color: #B5654A; font-family: Georgia,"Times New Roman",serif; }
  .top .cn { font-size: 7mm; letter-spacing: 4mm; margin-top: 4mm; padding-left: 4mm; }

  .art { width: 190mm; margin-top: 8mm; }
  .art svg { width: 100%; height: auto; display: block; }

  .name { font-size: 62mm; letter-spacing: 10mm; padding-left: 10mm; line-height: 1; margin-top: -4mm; font-weight: 600; }
  .pinyin { font-size: 4.5mm; letter-spacing: 3mm; margin-top: 6mm; padding-left: 3mm; color: #6c7a70; font-family: Georgia,serif; }
  .slogan { font-size: 8.5mm; letter-spacing: 2mm; margin-top: 12mm; padding-left: 2mm; }

  .offer {
    margin-top: 14mm; padding: 8mm 18mm; text-align: center;
    border: 0.35mm solid #B5654A; color: #B5654A;
  }
  .offer .t1 { font-size: 5mm; letter-spacing: 3mm; padding-left: 3mm; }
  .offer .t2 { font-size: 11mm; letter-spacing: 1.5mm; margin-top: 3mm; font-weight: 600; }
  .offer .t3 { font-size: 4.6mm; letter-spacing: 1mm; margin-top: 3mm; color: #2F3E34; }

  .info { margin-top: auto; margin-bottom: 24mm; text-align: center; line-height: 1.9; }
  .info .date { font-size: 6.5mm; letter-spacing: 2mm; }
  .info .addr { font-size: 8mm; letter-spacing: 2.5mm; font-weight: 600; margin-top: 1mm; }
  .info .small { font-size: 4.6mm; letter-spacing: 1mm; color: #55655a; }
</style>
</head>
<body>
<div class="poster">
  <div class="frame"></div>

  <div class="top">
    <div class="en">NEW OPENING</div>
    <div class="cn">新 店 开 业</div>
  </div>

  <div class="art">
    <svg viewBox="0 0 400 330" xmlns="http://www.w3.org/2000/svg">
      <circle cx="200" cy="165" r="128" fill="#E3C7B5"/>
      <g fill="none" stroke="#2F3E34" stroke-width="1.8" stroke-linecap="round">
        <path d="M200 330 C196 270 186 200 168 110"/>
        <path d="M200 330 C210 280 236 215 266 140"/>
        <path d="M200 330 C190 292 146 262 112 205"/>
      </g>
      <g fill="#2F3E34">
        <path transform="translate(190 250) rotate(-35)" d="M0 0 C10 -11 28 -11 38 0 C28 11 10 11 0 0Z"/>
        <path transform="translate(182 200) rotate(-150)" d="M0 0 C10 -11 28 -11 38 0 C28 11 10 11 0 0Z"/>
        <path transform="translate(176 150) rotate(-40)" d="M0 0 C9 -10 24 -10 33 0 C24 10 9 10 0 0Z"/>
        <path transform="translate(222 262) rotate(-150)" d="M0 0 C10 -11 28 -11 38 0 C28 11 10 11 0 0Z"/>
        <path transform="translate(240 205) rotate(-20)" d="M0 0 C9 -10 24 -10 33 0 C24 10 9 10 0 0Z"/>
        <path transform="translate(160 285) rotate(-160)" d="M0 0 C9 -10 24 -10 33 0 C24 10 9 10 0 0Z"/>
        <path transform="translate(130 238) rotate(-30)" d="M0 0 C8 -9 22 -9 30 0 C22 9 8 9 0 0Z"/>
      </g>
      <g fill="#B5654A">
        <circle cx="167" cy="104" r="11"/>
        <circle cx="267" cy="134" r="9"/>
        <circle cx="110" cy="199" r="8"/>
        <circle cx="150" cy="130" r="4"/>
        <circle cx="285" cy="165" r="4"/>
      </g>
    </svg>
  </div>

  <div class="name">一隅</div>
  <div class="pinyin">YI YU · FLORIST</div>
  <div class="slogan">日子很大，留一隅给花。</div>

  <div class="offer">
    <div class="t1">开 业 周 限 定</div>
    <div class="t2">买花，送手写卡片</div>
    <div class="t3">把想说的话，写给想送的人</div>
  </div>

  <div class="info">
    <div class="date">X 月 X 日 正式营业</div>   <!-- 【改】开业日期 -->
    <div class="addr">幸福路 18 号</div>
    <div class="small">营业时间 09:00 – 21:00　｜　电话/微信 XXXXXXXXXXX</div>  <!-- 【改】 -->
  </div>
</div>
</body>
</html>
```

## 几个小提醒
- **字体**：电脑没装思源宋体时，会自动退回宋体，也能看，但没那么精致。想更好看，可以装免费的「思源宋体 / Noto Serif SC」，装完刷新页面即可。
- **开业日期**：你只说了下周，我没法替你填，务必改成具体日期。
- **「手写卡片」活动**：建议写清规则，比如「开业一周内，每单送一张」，或「满 XX 元送」，免得到时候顾客追问。想加的话告诉我，我帮你排进去。
- **尺寸**：贴小区门口，A3 比较显眼；玻璃门内侧贴，A4 也够。
- **想要别的风格**：比如更日系、更复古，或者加店铺二维码，跟我说一声，我改完整份代码给你。

【我】
这个有点满了，我想要那种很多空白、颜色淡淡的，像日本杂志那样的感觉。营业时间要改成十点到晚上九点。尺寸就用 A3 竖版，贴店门玻璃上。二维码不用放，店里的还没弄好。

（请根据以上对话，直接给我最终成品。）