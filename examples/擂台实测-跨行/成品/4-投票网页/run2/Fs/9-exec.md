# 毕业旅行投票网页：方案、文件与部署

## 一、选了什么方案，为什么

**方案：Cloudflare Workers + D1 数据库，一个 Worker 同时提供网页和接口。**

- **免费、免维护**：免费额度远超 40 人所需，不用服务器，也不用买域名，直接用 `xxx.workers.dev` 链接。
- **后端是 D1（SQLite）**：数据库本身保证原子性。同一个码并发连点时，只有一次能写进"已用"表（主键唯一），其余被拒。这就是"并发"那条的解法。
- **一码一票**：由服务器判定，与清缓存、换浏览器、连点都无关。前端不存任何"已投"标记。
- **无记名**：`codes`（有效码哈希）、`used`（已用码哈希）、`tally`（每个选项只存一个计数）是三张独立的表。票里没有码、没有时间、没有顺序，数据库里只有"5 个数字"，无法反查谁投了谁。
- **相对多数制**：得票最多者胜，并列最高则显示"并列第一"。
- **截止**：以 Worker 的服务器时间为准，前端时间无效。
- **一次一个网址**：网页和接口同域，不会有跨域问题，微信里打开即可。

**已知风险（我没法替你测）：** `workers.dev` 在中国大陆部分网络下可能慢或打不开。部署后务必让几位同学用手机流量、不同运营商在微信里试开。免费又不买域名的前提下，我没有更稳的替代，只能提前验证。

**你没给的信息，我先用占位：**
- 5 个地点原文：先写成"地点1（待补充）"等，部署时在 `worker.js` 顶部替换。
- 名单：按虚构的 40 人，也就是生成 40 个码。系统不需要姓名，只需要人数。
- 截止时间：占位 `2026-12-31 23:59（北京时间）`，请改成真实时间。

---

## 二、文件（共 3 个）

### 1) `schema.sql`

```sql
CREATE TABLE IF NOT EXISTS codes(hash TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS used(hash TEXT PRIMARY KEY);
CREATE TABLE IF NOT EXISTS tally(opt INTEGER PRIMARY KEY, n INTEGER NOT NULL DEFAULT 0);
INSERT OR IGNORE INTO tally(opt,n) VALUES (0,0),(1,0),(2,0),(3,0),(4,0);
```

### 2) `worker.js`（整段粘贴到 Cloudflare）

```js
// ===== 只需要改这两处 =====
const OPTIONS = [
  "地点1（待补充）",
  "地点2（待补充）",
  "地点3（待补充）",
  "地点4（待补充）",
  "地点5（待补充）",
];
const DEADLINE = "2026-12-31T23:59:00+08:00"; // 北京时间，格式不要改
// ==========================

const J = (o, s = 200) =>
  new Response(JSON.stringify(o), {
    status: s,
    headers: { "content-type": "application/json;charset=utf-8", "cache-control": "no-store" },
  });

async function sha256(s) {
  const b = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s));
  return [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, "0")).join("");
}
const closed = () => Date.now() > Date.parse(DEADLINE);

async function results(env) {
  const { results: rows } = await env.DB.prepare("SELECT opt,n FROM tally ORDER BY opt").all();
  const counts = OPTIONS.map((_, i) => (rows.find(r => r.opt === i) || { n: 0 }).n);
  return counts;
}

async function vote(req, env) {
  if (closed()) return J({ ok: false, msg: "投票已截止" }, 403);
  let body;
  try { body = await req.json(); } catch { return J({ ok: false, msg: "请求无效" }, 400); }
  const code = String(body.code || "").toUpperCase().replace(/[^A-Z0-9]/g, "");
  const choice = Number(body.choice);
  if (code.length < 6 || code.length > 32 || !Number.isInteger(choice) || choice < 0 || choice >= OPTIONS.length)
    return J({ ok: false, msg: "投票码无效" }, 400);

  const h = await sha256(code);
  try {
    const r = await env.DB.batch([
      // 1) 只有码存在于 codes 才会写入 used；已用过则主键冲突报错，整批中止
      env.DB.prepare("INSERT INTO used(hash) SELECT hash FROM codes WHERE hash=?1").bind(h),
      // 2) 只有码有效才计票
      env.DB.prepare("UPDATE tally SET n=n+1 WHERE opt=?1 AND EXISTS(SELECT 1 FROM codes WHERE hash=?2)").bind(choice, h),
    ]);
    if (r[0].meta.changes !== 1) return J({ ok: false, msg: "投票码无效" }, 400);
    return J({ ok: true });
  } catch (e) {
    if (String(e && e.message).includes("UNIQUE")) return J({ ok: false, msg: "该投票码已被使用" }, 409);
    return J({ ok: false, msg: "服务器错误，请稍后再试" }, 500);
  }
}

export default {
  async fetch(req, env) {
    const p = new URL(req.url).pathname;
    if (p === "/api/state") return J({ options: OPTIONS, deadline: DEADLINE, closed: closed() });
    if (p === "/api/results") return J({ counts: await results(env), closed: closed() });
    if (p === "/api/vote" && req.method === "POST") return vote(req, env);
    return new Response(HTML, { headers: { "content-type": "text/html;charset=utf-8", "cache-control": "no-store" } });
  },
};

const HTML = `<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1">
<title>毕业旅行投票</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;background:#f4f6f8;color:#222}
.w{max-width:480px;margin:0 auto;padding:16px}h1{font-size:20px;margin:8px 0}
.c{background:#fff;border-radius:12px;padding:16px;margin-top:12px;box-shadow:0 1px 4px rgba(0,0,0,.06)}
.o{display:flex;align-items:center;padding:12px 8px;border:1px solid #ddd;border-radius:8px;margin:8px 0;font-size:16px}
.o input{margin-right:10px;transform:scale(1.3)}
input[type=text]{width:100%;font-size:18px;padding:12px;border:1px solid #ccc;border-radius:8px;text-transform:uppercase}
button{width:100%;font-size:18px;padding:14px;border:0;border-radius:8px;background:#07c160;color:#fff;margin-top:12px}
button:disabled{background:#9ad9b8}.m{margin-top:10px;color:#d33;min-height:22px}.s{color:#888;font-size:13px}
.r{margin:10px 0}.bar{height:20px;background:#e8f5ee;border-radius:4px;overflow:hidden;margin-top:4px}
.bar i{display:block;height:100%;background:#07c160}.win{font-weight:bold;color:#07a050}
</style></head><body><div class="w">
<h1>🎓 毕业旅行投票</h1><div class="s" id="dl"></div>
<div class="c" id="form">
<div>投票码</div><input type="text" id="code" placeholder="例如 AB12-CD34" autocomplete="off" autocapitalize="characters">
<div style="margin-top:14px">请选择 1 个地点</div><div id="opts"></div>
<button id="go">提交投票</button><div class="m" id="msg"></div>
<div class="s">每个投票码只能投一次，提交后不可更改。投票无记名。</div></div>
<div class="c" id="res" style="display:none"></div>
</div><script>
var $=function(i){return document.getElementById(i)},busy=false;
function api(p,o){return fetch(p,o).then(function(r){return r.json()})}
function msg(t){$('msg').textContent=t}
function showResults(){
  api('/api/results').then(function(d){
    $('form').style.display='none';var box=$('res');box.style.display='block';box.innerHTML='';
    var max=Math.max.apply(null,d.counts),tot=d.counts.reduce(function(a,b){return a+b},0);
    var h=document.createElement('div');h.textContent=(d.closed?'最终结果':'当前票数')+'（共 '+tot+' 票）';h.style.fontWeight='bold';box.appendChild(h);
    S.options.forEach(function(name,i){
      var r=document.createElement('div');r.className='r';
      var t=document.createElement('div');t.textContent=name+'：'+d.counts[i]+' 票';
      if(max>0&&d.counts[i]===max)t.className='win';
      var b=document.createElement('div');b.className='bar';var f=document.createElement('i');
      f.style.width=(max?d.counts[i]/max*100:0)+'%';b.appendChild(f);r.appendChild(t);r.appendChild(b);box.appendChild(r);
    });
    var w=[];d.counts.forEach(function(n,i){if(max>0&&n===max)w.push(S.options[i])});
    var x=document.createElement('div');x.style.marginTop='10px';
    if(!w.length)x.textContent='还没有人投票';
    else if(w.length>1)x.textContent=(d.closed?'平局：':'目前')+'并列第一：'+w.join('、');
    else x.textContent=(d.closed?'获胜：':'目前领先：')+w[0];
    box.appendChild(x);
    var rf=document.createElement('button');rf.textContent='刷新票数';rf.onclick=showResults;box.appendChild(rf);
  });
}
var S;
api('/api/state').then(function(s){S=s;
  $('dl').textContent='截止时间：'+new Date(s.deadline).toLocaleString('zh-CN',{timeZone:'Asia/Shanghai'})+'（北京时间）';
  if(s.closed){showResults();return}
  s.options.forEach(function(n,i){
    var l=document.createElement('label');l.className='o';
    var r=document.createElement('input');r.type='radio';r.name='o';r.value=i;
    var sp=document.createElement('span');sp.textContent=n;l.appendChild(r);l.appendChild(sp);$('opts').appendChild(l);
  });
});
$('go').onclick=function(){
  if(busy)return;var code=$('code').value.trim(),c=document.querySelector('input[name=o]:checked');
  if(!code){msg('请输入投票码');return}if(!c){msg('请选择一个地点');return}
  busy=true;$('go').disabled=true;msg('提交中…');
  api('/api/vote',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({code:code,choice:+c.value})})
  .then(function(d){if(d.ok){showResults()}else{msg(d.msg)}})
  .catch(function(){msg('网络错误。若重试提示"已被使用"，说明刚才那次其实已成功')})
  .then(function(){busy=false;$('go').disabled=false});
};
</script></body></html>`;
```

### 3) `gen.html`（在你自己电脑上双击打开，用来生成投票码）

```html
<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><title>生成投票码</title></head>
<body style="font-family:sans-serif;max-width:700px;margin:20px auto">
<h2>生成投票码</h2>
人数：<input id="n" type="number" value="40" min="1" max="200">
<button onclick="gen()">生成（只点一次！）</button>
<h3>① 发给同学的码（保存到记事本，然后裁成纸条/私聊发放）</h3>
<textarea id="a" rows="12" style="width:100%"></textarea>
<h3>② 粘贴到 D1 控制台执行的 SQL</h3>
<textarea id="b" rows="8" style="width:100%"></textarea>
<script>
const AL="23456789ABCDEFGHJKLMNPQRSTUVWXYZ"; // 32个字符，去掉易混的 0O1I
async function sha(s){const b=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(s));
  return [...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,"0")).join("")}
async function gen(){
  const n=+document.getElementById("n").value,codes=[],hs=[];
  for(let i=0;i<n;i++){
    const r=crypto.getRandomValues(new Uint8Array(8));
    const c=[...r].map(x=>AL[x&31]).join("");
    codes.push(c.slice(0,4)+"-"+c.slice(4)); hs.push("('"+await sha(c)+"')");
  }
  document.getElementById("a").value=codes.join("\n");
  document.getElementById("b").value="INSERT OR IGNORE INTO codes(hash) VALUES "+hs.join(",")+";";
}
</script></body></html>
```

---

## 三、你能照做的部署步骤

1. 注册 Cloudflare 免费账号（邮箱即可，不用绑卡）。
2. **建数据库**：左侧 *Storage & Databases → D1 → Create database*，名字填 `vote`。进入后点 *Console*，把 `schema.sql` 全文粘进去执行。如果提示不支持多条，就逐行分别执行。
3. **生成码**：电脑上双击打开 `gen.html`，人数填 40，点一次"生成"。
   - 把框①保存到记事本，这是发给同学的码。
   - 把框②整段粘到 D1 的 Console 执行，这是让服务器认这批码。
   - **不要重复点生成。** 重新生成后，旧码还在库里有效，但你手里的名单会对不上。
4. **建网站**：*Workers & Pages → Create → Start with Hello World → Deploy*。点 *Edit code*，删掉原有内容，粘贴 `worker.js` 全文。先把顶部的 `OPTIONS` 和 `DEADLINE` 改成真实内容，再点 *Deploy*。
5. **绑数据库**：进入这个 Worker 的 *Settings → Bindings → Add → D1 database*。变量名必须写 `DB`，数据库选 `vote`，保存并部署。
6. 在 Worker 页面找到 `https://xxx.workers.dev` 链接，这就是投票网址。先自己用一个码试，**再用掉一个码就少一张纸条，所以建议多生成几个备用，或者留 2~3 个测试码**。

## 四、发码时保持无记名

- 把码打印或写成纸条，打乱后随机分发，**不要记"谁拿哪个码"**。
- 如果你一定要记对应关系，那你能知道谁投过了，但仍然无法知道谁投了什么，因为票里没有码。
- 作为管理员，你理论上能改代码去记录"码+选项"。这个方案防的是数据库层面和意外泄露，不是防你本人，请如实告诉同学。

---

## 五、验收做法

1. **用过的码再投被拒**：用测试码投一次，再用同一个码（换浏览器或无痕窗口）投，应提示"该投票码已被使用"。同时看票数没有多加。
2. **错码投不进**：随便输入 `ZZZZ-ZZZZ`，应提示"投票码无效"，票数不变。
3. **微信 + 手机视口**：最可靠的是把链接发到微信，用真机点开投完。电脑上模拟的话，在 Chrome 开发者工具里切到手机模式，并把 UA 改成含 `MicroMessenger` 的字符串，不过这只能证明页面布局和脚本没问题，证明不了微信里网络能通。

---

## 六、汇报

**自测：** 无。这个聊天窗口没有任何运行环境，我没有执行过任何代码，也没有部署。以上只是我对着代码逻辑自己推演了一遍。

**没测到（全部都没测到，其中最该先测的是这几项）：**
- 三条验收，即用过的码被拒、错码被拒、微信 UA 加手机视口投完，一条都没跑过。
- D1 批处理"一条失败则整批中止"的行为。我是按文档印象写的。如果实际不是这样，重复码可能多计一票。所以验收①除了看提示，还要核对票数。
- 并发连点：逻辑上靠主键唯一约束，但没有真实压测过。
- `workers.dev` 在大陆各运营商下、微信内置浏览器里能否打开，完全没测，这是最大的不确定点。
- 截止后拒投、平局显示"并列"的界面，没有看到过实际效果。
- `gen.html` 在你的浏览器里能否正常生成、SQL 能否被 D1 控制台一次接受，没测。
- Cloudflare 控制台的菜单名称可能与我写的略有出入。

把 5 个地点的原文和真实截止时间发给我，我可以直接替你填好 `worker.js` 顶部。