我参考了：这次对话。

你说得对，「不加别的信息」是我自己加的限制，不是你说的。已改成加入营业时间 10:00–21:00，其他按我的判断做。

把下面保存成 `yiyu-poster.html`，用浏览器打开，把「日期」那处替换成真实日期。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>一隅 开业海报 A3</title>
<style>
  /* A3 竖版 297×420mm，四边各 3mm 出血 → 303×426mm */
  @page { size: 303mm 426mm; margin: 0; }
  * { margin: 0; padding: 0; box-sizing: border-box; }
  html, body { width: 303mm; height: 426mm; }
  body {
    background: #F5F1EA; color: #4B524A;
    font-family: "Source Han Serif SC","Noto Serif SC","Songti SC","STSong","SimSun",serif;
    -webkit-print-color-adjust: exact; print-color-adjust: exact;
  }
  .poster { position: relative; width: 303mm; height: 426mm; overflow: hidden; background: #F5F1EA; }

  /* 配色只用 3 个：米白底 #F5F1EA / 灰绿墨 #4B524A / 淡粉 #D9B9B1 */
  .bloom { position: absolute; right: -30mm; top: 40mm; width: 150mm; height: 150mm;
           border-radius: 50%; background: #D9B9B1; opacity: .5; }
  .stem  { position: absolute; left: 258mm; top: 190mm; width: .4mm; height: 90mm;
           background: #4B524A; opacity: .35; }

  .name   { position: absolute; left: 60mm; top: 95mm; writing-mode: vertical-rl;
            font-size: 62mm; line-height: 1; letter-spacing: 14mm; font-weight: 400; }
  .slogan { position: absolute; left: 138mm; top: 100mm; writing-mode: vertical-rl;
            font-size: 7mm; letter-spacing: 3mm; opacity: .8; }

  .info { position: absolute; left: 48mm; right: 48mm; bottom: 48mm; }
  .date  { font-size: 9mm; letter-spacing: 2mm; margin-bottom: 6mm; }
  .promo { font-size: 13mm; letter-spacing: 1.5mm; margin-bottom: 14mm; }
  .rule  { width: 20mm; height: .4mm; background: #4B524A; margin-bottom: 8mm; }
  .addr  { font-size: 7mm; letter-spacing: 1.5mm; line-height: 1.8; opacity: .85; }
</style>
</head>
<body>
  <div class="poster">
    <div class="bloom"></div>
    <div class="stem"></div>

    <div class="name">一隅</div>
    <div class="slogan">花开一隅，等你来</div>

    <div class="info">
      <div class="date">开业　<span>[补充：日期]</span></div>
      <div class="promo">开业周 · 买花送手写卡片</div>
      <div class="rule"></div>
      <div class="addr">幸福路 18 号<br>营业时间 10:00–21:00</div>
    </div>
  </div>
</body>
</html>
```

| 项目 | 说明 |
|---|---|
| 我替你定的 | 标语「花开一隅，等你来」、淡粉＋米白＋灰绿配色、竖排店名，都可改 |
| 打印设置 | 浏览器 Ctrl+P，纸张选 A3，边距选「无」，勾选「背景图形」，缩放 100% |
| 出血 | 页面比 A3 每边多 3mm，让打印店按 A3 裁切即可 |
| 贴玻璃 | 颜色淡，白天逆光时字可能偏弱，打印前最好小样试贴（需核实） |

结果出来后说「对账」，我帮你逐项检查，并把这次学到的行话存起来。