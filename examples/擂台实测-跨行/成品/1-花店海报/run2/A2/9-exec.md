A3 竖版成品如下，已按你的要求改好：

- 纸张改为 A3（297×420mm），所有尺寸按比例放大重排。
- 营业时间是 10:00 – 21:00。
- 开业日期留成两条空横线，打印后可以手写，也可以以后直接改代码。
- 没有二维码。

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
  .poster {
    width: 297mm; height: 420mm; margin: 0 auto; position: relative; overflow: hidden;
    background: #f2ede4; color: #2f3e34;
    font-family: "Noto Serif SC", "Source Han Serif SC", "Songti SC", "STSong", "SimSun", serif;
  }
  .frame { position: absolute; inset: 14mm; border: 0.4mm solid rgba(47,62,52,.45); }
  .sun {
    position: absolute; left: 31mm; top: 64mm; width: 156mm; height: 156mm;
    border-radius: 50%; background: #d9b8a0; opacity: .85;
  }
  .stem { position: absolute; left: 31mm; top: 135mm; width: 120mm; height: 120mm; }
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
  .line { position: absolute; left: 42mm; top: 285mm; width: 34mm; border-top: 0.5mm solid #2f3e34; }
  .promo { position: absolute; left: 42mm; top: 296mm; }
  .promo .big { font-size: 10.6mm; letter-spacing: 2mm; margin-bottom: 6mm; }
  .promo .big b { color: #a8644a; font-weight: 600; }
  .promo .small { font-size: 6mm; letter-spacing: 1.4mm; line-height: 1.9; opacity: .8; }
  .info { position: absolute; left: 42mm; bottom: 30mm; font-size: 6.5mm; letter-spacing: 1.7mm; line-height: 1.9; }
  .info span.k { display: inline-block; width: 23mm; opacity: .55; font-size: 5mm; letter-spacing: 1.1mm; }
  .blank { display: inline-block; width: 15mm; border-bottom: 0.4mm solid #2f3e34; margin: 0 1mm; height: 1em; vertical-align: baseline; }
  .en { position: absolute; right: 42mm; bottom: 30mm; font-size: 4.5mm; letter-spacing: 2mm; opacity: .5; font-family: Georgia, serif; }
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
    <div><span class="k">开业</span><span class="blank"></span>月<span class="blank"></span>日 起</div>
    <div><span class="k">营业</span>10:00 – 21:00</div>
    <div><span class="k">地址</span>幸福路 18 号</div>
  </div>
  <div class="en">YI YU · FLOWERS</div>
</div>
</body>
</html>
```

**打印步骤：**
1. 把代码存成 `一隅海报.html`，编码选 UTF-8，用 Chrome 或 Edge 打开。
2. 按 Ctrl+P，目标选「另存为 PDF」。纸张选 A3，边距选「无」，勾选「背景图形」，缩放选 100%。
3. 把 PDF 拿到打印店出 A3。

**贴玻璃的小提醒：**
- 如果从店内往外贴，让路人从外面看到正面，普通纸就行，用透明胶或可移除的双面胶固定。
- 如果想贴在玻璃外侧，建议选防水的材质，比如不干胶，或者打印后过一层哑膜。
- 米白底色在玻璃上会比较实，白天从店内看会有点挡光。想通透一点，可以只在门玻璃的一侧贴。

**日期填写：**
- 日期确定后，可以直接手写在两条横线上。
- 也可以把代码里的 `<span class="blank"></span>月<span class="blank"></span>日` 改成 `12月28日` 这样的具体日期，再重新导出。