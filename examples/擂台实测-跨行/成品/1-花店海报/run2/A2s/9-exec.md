A3 竖版（297×420mm）成品如下。营业时间已填好，其他按原来的风格等比放大，并重新调了版面。放大后文字和枝叶有点挤，我把枝叶上移、拉开了间距。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<title>一隅 · 开业海报 A3</title>
<style>
  @page { size: A3 portrait; margin: 0; }
  * { margin: 0; padding: 0; box-sizing: border-box; }
  body { background: #cfcfcf; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
  @media print { body { background: none; } }
  .poster {
    width: 297mm; height: 420mm; margin: 0 auto; position: relative; overflow: hidden;
    background: #f2ede4; color: #2f3e34;
    font-family: "Noto Serif SC", "Source Han Serif SC", "Songti SC", "STSong", "SimSun", serif;
  }
  .frame { position: absolute; inset: 14mm; border: 0.4mm solid rgba(47,62,52,.45); }
  .sun {
    position: absolute; left: 31mm; top: 64mm; width: 155mm; height: 155mm;
    border-radius: 50%; background: #d9b8a0; opacity: .85;
  }
  .stem { position: absolute; left: 31mm; top: 98mm; width: 150mm; height: 150mm; }
  .name {
    position: absolute; right: 42mm; top: 54mm;
    writing-mode: vertical-rl; font-size: 82mm; font-weight: 600;
    letter-spacing: 11mm; line-height: 1;
  }
  .tag {
    position: absolute; right: 138mm; top: 65mm;
    writing-mode: vertical-rl; font-size: 7mm; letter-spacing: 5mm;
  }
  .open {
    position: absolute; left: 42mm; top: 262mm;
    font-size: 15.5mm; letter-spacing: 5.5mm; font-weight: 600;
  }
  .line { position: absolute; left: 42mm; top: 286mm; width: 34mm; border-top: 0.5mm solid #2f3e34; }
  .promo { position: absolute; left: 42mm; top: 296mm; }
  .promo .big { font-size: 10.6mm; letter-spacing: 2mm; margin-bottom: 6mm; }
  .promo .big b { color: #a8644a; font-weight: 600; }
  .promo .small { font-size: 6mm; letter-spacing: 1.4mm; line-height: 1.9; opacity: .8; }
  .info { position: absolute; left: 42mm; bottom: 34mm; font-size: 6.5mm; letter-spacing: 1.7mm; line-height: 2; }
  .info span { display: inline-block; width: 23mm; opacity: .55; font-size: 5mm; letter-spacing: 1.1mm; }
  .en { position: absolute; right: 42mm; bottom: 34mm; font-size: 4.5mm; letter-spacing: 2mm; opacity: .5; font-family: Georgia, serif; }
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
    <div><span>营业</span>10:00 – 21:00</div>
    <div><span>地址</span>幸福路 18 号</div>
  </div>
  <div class="en">YI YU · FLOWERS</div>
</div>
</body>
</html>
```

**打印步骤：**
1. 粘进文本文件，另存为 `一隅海报A3.html`，编码选 UTF-8。
2. 用 Chrome 或 Edge 打开，按 Ctrl+P。
3. 纸张选 A3，边距选「无」，缩放选 100%，勾选「背景图形」，另存为 PDF。
4. 把 PDF 拿去打印店出 A3。米白或浅杏色的哑面纸最合适。

**几点说明：**
- **开业日期：** 你只说了「下周」，我不确定具体哪天，所以没写日期，用了「开业一周」，这样不会写错。想加日期的话，在 `.info` 里照着营业那行复制一行就行，也可以告诉我日期，我帮你改好。
- **贴玻璃：** 纸是不透明的，要贴在门外侧让路人看到正面。如果只能贴在玻璃内侧，需要用透明贴纸或镜像打印，这个可以跟打印店说。
- **颜色：** 玻璃后面如果很暗，底色米白会很突出。想更融入环境的话，我可以改成透明底、只留字和线条的版本。