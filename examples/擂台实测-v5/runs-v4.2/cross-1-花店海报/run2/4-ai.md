我出不了图片文件，这是我在聊天里能给的最接近成品的东西：一份 SVG 代码，花和字都画好了，淡色大留白，已含出血（303×426mm）。

**用法**
1. 新建文本文件，粘贴代码，存成 `yiyu.svg`。
2. 用 Chrome 打开就能看到海报。
3. 把「＿月＿日」改成开业日期，定了再改。
4. 想改字，用记事本打开直接改。

```svg
<svg xmlns="http://www.w3.org/2000/svg" width="303mm" height="426mm" viewBox="0 0 303 426">
  <defs>
    <g id="f">
      <g fill="#E6CFC8" opacity="0.9">
        <ellipse cx="0" cy="-9" rx="4.5" ry="9"/>
        <ellipse cx="0" cy="-9" rx="4.5" ry="9" transform="rotate(72)"/>
        <ellipse cx="0" cy="-9" rx="4.5" ry="9" transform="rotate(144)"/>
        <ellipse cx="0" cy="-9" rx="4.5" ry="9" transform="rotate(216)"/>
        <ellipse cx="0" cy="-9" rx="4.5" ry="9" transform="rotate(288)"/>
      </g>
      <circle r="3" fill="#D9C7A8"/>
    </g>
  </defs>

  <rect width="303" height="426" fill="#F5F1EA"/>

  <!-- 花：左下角，小面积 -->
  <g fill="none" stroke="#B7C2B0" stroke-width="1" stroke-linecap="round">
    <path d="M62 405 C64 360 58 325 62 290"/>
    <path d="M92 405 C90 375 96 350 90 330"/>
  </g>
  <g fill="#B7C2B0" opacity="0.8">
    <ellipse cx="72" cy="345" rx="3" ry="8" transform="rotate(40 72 345)"/>
    <ellipse cx="82" cy="372" rx="3" ry="7" transform="rotate(-40 82 372)"/>
  </g>
  <use href="#f" transform="translate(62 288)"/>
  <use href="#f" transform="translate(90 328) scale(0.8)"/>

  <g font-family="'Noto Serif SC','Source Han Serif SC','Songti SC',SimSun,serif" fill="#4A4A48" text-anchor="middle">
    <!-- 店名 -->
    <text x="240" y="85" font-size="40" font-weight="300">一</text>
    <text x="240" y="132" font-size="40" font-weight="300">隅</text>
  </g>

  <g font-family="'Noto Serif SC','Source Han Serif SC','Songti SC',SimSun,serif" fill="#4A4A48" text-anchor="end">
    <text x="263" y="190" font-size="11">买花，送一张手写卡片</text>
    <text x="263" y="206" font-size="8.5" fill="#7A7873">开业 · ＿月＿日</text>
    <text x="263" y="402" font-size="6.5" fill="#7A7873">幸福路 18 号</text>
  </g>
</svg>
```

**注意**
- **字体**：打印店电脑可能没有宋体类字体，会换成别的字体。最稳是导出 PDF 时把文字转曲，或让店家用你电脑导出。
- **花**：这版是简单画的，想要更像水彩，用上一条的 AI 提示词出花图，替换左下角那组即可。
- **未做**：电话和副标没放，二维码也没放。

出完图后可以说「对账」。