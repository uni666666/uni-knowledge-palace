我这里是纯文字窗口，不能直接生成 PDF 或 PNG，所以下面给你一份可直接运行的源文件和排版说明，用 Edge 或 Chrome 一条命令就能导出印刷级 PDF。

**需要你先确认：开业日期还没给，我没有编造。** 请把代码里的 `【请填开业日期】` 替换成真实日期，替换前不要送印。

## 一、排版说明

| 项目 | 设定 |
|---|---|
| 成品尺寸 | A3 竖版 297×420 mm |
| 含出血 | 303×426 mm（四边各 3 mm），背景铺满出血 |
| 分辨率 | PDF 为矢量，文字和色块不受 dpi 限制；转 PNG 时用 300dpi，即 3579×5031 px |
| 字体 | 思源宋体 Noto Serif SC（免费可商用）。未安装时回退为 Songti SC 或宋体 |
| 店名「一隅」 | 100 mm 字号，竖排，Medium 500 字重，3 米外清晰可读 |
| 口号 | 竖排，7 mm，字距 0.3em，Regular |
| 小字信息 | 6 mm（约 17pt），Regular，行距 2 倍 |
| 米白底 | `#F3EFE6` |
| 深灰绿字 | `#2B332E`，对比度高，隔玻璃也清楚 |
| 灰绿细线 | `#8FA08F`，0.4 mm |
| 淡粉圆 | `#E9CFCB`，直径 46 mm |
| 留白 | 所有元素外框合计约占版面 20%，留白约 80%，高于 50% 的要求 |
| 禁用项 | 无大红大金，无二维码，无电话 |

画面从右到左依次是：「一隅」大字、一条灰绿细竖线、竖排口号。左下角是四行小字信息，左中部有一枚淡粉圆点作点缀。

## 二、poster.html

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<style>
  @page { size: 303mm 426mm; margin: 0; }
  html, body { margin: 0; padding: 0; }
  .page {
    position: relative; width: 303mm; height: 426mm; overflow: hidden;
    background: #F3EFE6; color: #2B332E;
    font-family: "Noto Serif SC","Source Han Serif SC","Songti SC","SimSun",serif;
    -webkit-print-color-adjust: exact; print-color-adjust: exact;
  }
  .abs { position: absolute; }
  .name { left: 178mm; top: 68mm; font-size: 100mm; font-weight: 500;
          line-height: 1; writing-mode: vertical-rl; letter-spacing: 0.05em; }
  .line { left: 166mm; top: 68mm; width: 0.4mm; height: 200mm; background: #8FA08F; }
  .slogan { left: 148mm; top: 68mm; font-size: 7mm; font-weight: 400;
            writing-mode: vertical-rl; letter-spacing: 0.3em; }
  .dot { left: 45mm; top: 110mm; width: 46mm; height: 46mm;
         border-radius: 50%; background: #E9CFCB; }
  .info { left: 30mm; bottom: 46mm; font-size: 6mm; font-weight: 400;
          line-height: 2; letter-spacing: 0.08em; }
</style>
</head>
<body>
<div class="page">
  <div class="abs dot"></div>
  <div class="abs line"></div>
  <div class="abs slogan">花，落在你的一隅</div>
  <div class="abs name">一隅</div>
  <div class="abs info">
    开业周买花送手写卡片<br>
    幸福路 18 号<br>
    营业时间 10:00-21:00<br>
    开业日期 【请填开业日期】
  </div>
</div>
</body>
</html>
```

## 三、导出 PDF（PowerShell）

先把 poster.html 放在一个单独的文件夹里，再运行：

```powershell
& "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --headless --no-pdf-header-footer --print-to-pdf="$PWD\poster.pdf" "file:///$($PWD -replace '\\','/')/poster.html"
```

如果需要 300dpi 的 PNG，可以用 `pdftoppm -r 300 -png poster.pdf poster` 转换。

## 四、验收要点

- **文字**：画面上只有店名、口号、开业周买花送手写卡片、地址、营业时间、开业日期，共 6 项，均照你给的原文，没有增删。
- **印前**：导出后用 PDF 阅读器放大检查，确认页面是 303×426 mm，然后让印刷店按四边 3 mm 裁切。
- **字体**：Noto Serif SC 要先安装到系统，否则会回退成宋体，字重会偏细。
- **口号**：「花，落在你的一隅」是可选的，不想用就删掉 `.slogan` 那一行，画面会更空。

日期定下来发给我，我可以帮你核对最终文字。