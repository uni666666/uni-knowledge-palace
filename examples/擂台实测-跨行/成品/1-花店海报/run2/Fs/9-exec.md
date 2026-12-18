我这里没有工具，没法导出 PDF 或 PSD，所以给你一份可直接预览的 SVG 设计稿。把下面代码存成 `yiyu-poster.svg`，用浏览器打开即可看到效果。

```svg
<svg xmlns="http://www.w3.org/2000/svg"
     width="303mm" height="426mm" viewBox="-3 -3 303 426">
  <!-- 画布含 3mm 出血；成品 297×420，坐标原点 = 成品左上角 -->

  <!-- 底色（出血铺满） -->
  <rect x="-3" y="-3" width="303" height="426" fill="#F5F0E6"/>
  <!-- 底部浅灰绿色带（出血铺满） -->
  <rect x="-3" y="325" width="303" height="98" fill="#DDE5DC"/>

  <g font-family="'Source Han Serif SC','Noto Serif SC','Songti SC',SimSun,serif">
    <!-- 第一层：店名 -->
    <text x="30" y="150" font-size="110" font-weight="300"
          letter-spacing="16" fill="#3F4A44">一隅</text>
    <text x="34" y="182" font-size="22" font-weight="400"
          letter-spacing="12" fill="#3F4A44">花店</text>

    <!-- 细分隔线 -->
    <line x1="30" y1="215" x2="70" y2="215" stroke="#9DB0A0" stroke-width="0.6"/>

    <!-- 第二层：优惠 -->
    <text x="31" y="262" font-size="26" font-weight="400"
          letter-spacing="6" fill="#B5707C">开业周</text>
    <text x="30" y="302" font-size="34" font-weight="400"
          letter-spacing="3" fill="#3F4A44">买花送手写卡片</text>

    <!-- 第三层：地址、时间 -->
    <text x="30" y="352" font-size="24" font-weight="400"
          letter-spacing="4" fill="#3F4A44">幸福路 18 号</text>
    <text x="30" y="372" font-size="18" font-weight="400"
          letter-spacing="3" fill="#3F4A44">营业时间 10:00–21:00</text>

    <!-- 缺失信息占位（定稿前必须替换并删除色块） -->
    <rect x="30" y="380" width="152" height="24" fill="#FFE600" stroke="#E6007E" stroke-width="0.8"/>
    <text x="34" y="397" font-size="16" font-weight="700" fill="#E6007E">[补充：开业日期]</text>
  </g>

  <!-- 参考线：交付前删除整个 g -->
  <g id="guides" fill="none" stroke-width="0.3" stroke-dasharray="2 1.5">
    <rect x="0" y="0" width="297" height="420" stroke="#00AEEF"/>   <!-- 裁切线 -->
    <rect x="10" y="10" width="277" height="400" stroke="#EC008C"/> <!-- 安全边距 10mm -->
  </g>
</svg>
```

**配色与字体说明：** 米白底（CMYK 约 C3 M4 Y10 K0）配浅灰绿色带（约 C18 M6 Y18 K0），店名和正文用深灰绿（约 C60 M40 Y55 K50），“开业周”用灰粉（约 C20 M65 Y35 K10），全程不用大红大金。字体用细宋体（思源宋体 Light），字距放宽。

**层级和尺寸（成品毫米）：**
- 店名“一隅”字高约 110 mm，“花店”22 mm。
- 优惠“买花送手写卡片”34 mm，“开业周”26 mm。
- 地址 24 mm，营业时间 18 mm。
- 3 米外读店名和优惠没有问题。地址 24 mm 在 3 米外也基本能读，营业时间偏小，近看再读。

**留白：** 版面右侧和店名与优惠之间大面积留空，估计空白占 50% 左右。

**验收对照：**
1. 店名、优惠、地址三项齐全，除“营业时间”标签外没有素材以外的文字，也没有二维码和电话。
2. 缺失的开业日期用亮黄加品红框的 [补充：开业日期] 占位，定稿时替换文字并去掉色块。
3. 没有花的图片，所以只做了文字版，没有画任何花形。

**需要你确认或注意：**
- **颜色：** SVG 只能预览 RGB。CMYK 数值是我估算的目标值，出印刷文件时请在 Illustrator 或 Affinity 里按这些值重设，并用 CMYK 模式导出 PDF。占位色块是临时的，不用转。
- **字体：** 如果电脑没装思源宋体，浏览器会换成别的字体，字宽会略有出入。交付前请先把文字转曲。
- **尺寸：** A3 是暂定，如果最后改尺寸，我可以按比例重排。