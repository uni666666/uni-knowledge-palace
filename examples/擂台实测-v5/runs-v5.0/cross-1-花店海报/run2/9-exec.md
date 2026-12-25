先说明一点：你给的日期是占位符「[补充：开业日期]」，我没有编日期，海报里留了填写位，确定后替换即可。

## 设计方案

**画幅**：竖版 A3（297×420mm），也可等比缩到 A4。四周留 12% 以上的边距。

**配色（低饱和）**
- 底色：米白 `#F4EFE6`
- 文字：暖炭灰 `#3F3B36`，次级文字 `#7A746B`
- 点缀：淡灰绿 `#B5BFAE`，备选灰粉 `#DCC5BE`。全幅只选一种，面积小。

**字体（两种）**
- 细宋体（思源宋体 ExtraLight/Light）：店名、副标题
- 细黑体（思源黑体 Light）：其余信息
- 字间距统一拉宽，店名约 0.2em，小字约 0.3em。

**版面**
1. 右侧：花枝照片，从顶部出血，占宽约 42%、高约 60%。照片后方错位放一块淡灰绿色块，增加层次。
2. 左侧：「一隅」竖排，字号最大，是视觉中心。「花店 · 开业」竖排小字，贴在它旁边。
3. 左下：一根极细横线，下方依次是「开业周 买花送手写卡片」、「幸福路 18 号」、开业日期。
4. 其余全部留白，不加边框、图标和装饰。

**配图建议**：单枝或一小束花，如洋桔梗、尤加利、小苍兰或干花。浅色背景，自然光，略微偏灰调，留出大面积空白，色调与米白底协调。

## 可直接使用的成品代码

保存为 `poster.html`，用浏览器打开，把 `flower.jpg` 换成你的花图，再按 Ctrl+P 打印或导出 PDF。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<style>
  @page { size: 297mm 420mm; margin: 0; }
  body { margin: 0; background: #ddd; }
  .poster {
    position: relative; width: 594px; height: 840px; margin: 0 auto;
    background: #F4EFE6; color: #3F3B36; overflow: hidden;
    font-family: "Noto Sans SC","Source Han Sans SC","Microsoft YaHei Light",sans-serif;
    font-weight: 300;
  }
  .serif { font-family: "Noto Serif SC","Source Han Serif SC","Songti SC",serif; font-weight: 200; }

  .block { position: absolute; right: 36px; top: 48px; width: 230px; height: 500px; background: #B5BFAE; opacity: .55; }
  .photo { position: absolute; right: 0; top: 0; width: 250px; height: 520px;
           background: #cfd5c8 url("flower.jpg") center/cover no-repeat; }

  .name { position: absolute; left: 84px; top: 96px; writing-mode: vertical-rl;
          font-size: 150px; line-height: 1; letter-spacing: .22em; }
  .sub  { position: absolute; left: 52px; top: 100px; writing-mode: vertical-rl;
          font-size: 16px; letter-spacing: .5em; color: #7A746B; }

  .line { position: absolute; left: 52px; top: 640px; width: 140px; border-top: 1px solid #3F3B36; opacity: .6; }
  .info { position: absolute; left: 52px; top: 662px; font-size: 15px; line-height: 2.4; letter-spacing: .3em; }
  .info .date { color: #7A746B; font-size: 13px; letter-spacing: .35em; }
</style>
</head>
<body>
<div class="poster">
  <div class="block"></div>
  <div class="photo"></div>

  <div class="sub serif">花店 · 开业</div>
  <div class="name serif">一隅</div>

  <div class="line"></div>
  <div class="info">
    <div>开业周 买花送手写卡片</div>
    <div>幸福路 18 号</div>
    <div class="date">[补充：开业日期]</div>
  </div>
</div>
</body>
</html>
```

## 细节提示
- 若想更柔和，把灰绿色块换成灰粉 `#DCC5BE`，其他不动。
- 打印纸建议选哑光、略带纹理的纸，如棉感纸，更有杂志质感。
- 店名字重如果在远处看不清，可以把 `font-weight` 从 200 提到 300，但不要再粗，否则失去精致感。
- 贴在门口时，信息文字最小不低于 A3 上的 14pt，保证近距离能读。

日期定了告诉我，我帮你把版面微调一遍，比如日期的字号和位置。