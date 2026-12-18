# 毕业旅行 5 选 1 投票：方案、代码、部署步骤

## 先说明三件事

1. **我在这个窗口里没有工具**，不能读 `./input/`、不能运行或测试，也不能上网试表单工具。所以下面的代码**一行都没有跑过**，验收四项全部是「未验证」，需要你按后面的步骤做。
2. **没读到名单、地点、截止时间。** 名单由本地的 `gen.html` 让你粘贴，名单不会离开你的电脑。地点先用「地点A–E」，不编介绍。截止时间在 `gen.html` 里填。
3. **现成表单工具我选择不用。** 这是按功能判断，我没有实际试过。你的硬性要求是一次性码、无记名且可核对谁投过、截止前接口也拿不到票数。常见的问卷和表单工具通常给不了这几项的组合，至少我无法保证，所以直接自己写。

## 方案

- **平台**：Cloudflare Workers + D1 数据库，全程网页点击，免费额度够 40 人用，不用你维护服务器。
- **名单与投票码**：
  - 姓名只存在你电脑上。`gen.html` 在本地生成投票码，服务器只存码的 SHA-256 哈希，不含姓名。
  - 名单外的人没有码，所以投不了。
- **一人一票**：「标记码已用」和「写入选票」在同一个事务里完成，并发连点也只会成功一次。
- **无记名**：
  - `codes` 表只记码是否已用，`votes` 表只记选了什么。
  - 两张表都不存时间、不存关联字段。
  - 你可以查谁的码已用，但查不到他投了什么。
- **截止前拿不到票数**：`/api/results` 需要你的 `ADMIN_KEY`，并且服务器时间过了截止时间才返回，否则一律 403。页面接口里也没有任何计数。
- **相对多数制**：票数最高者胜；并列时接口会列出并列项，但不替你决定怎么办。
- **平局加赛**：新开一轮，只放并列项，重新发码即可。
- **微信**：页面用 ES5 + XHR，不依赖新特性，手机视口，按钮较大。

### 已知局限

- **大陆访问风险**：`workers.dev` 域名在大陆部分网络下可能打不开。部署后第一件事是用手机流量（关 Wi-Fi）在微信里打开。打不开就告诉我，我改成腾讯云开发版本。
- **微信拦截提示**：微信可能对陌生链接弹出风险提示，需要实测。
- **信任问题**：你本人能进 Cloudflare 后台，技术上能查数据库。无记名依赖你不去做「按时间点比对」之类的事，我没有在技术上防你。

---

## 文件 1：`worker.js`（粘贴到 Cloudflare Worker）

```js
// 把下面的名字改成真实地点名；左边的 A–E 不要改
const LABELS = { A: "地点A", B: "地点B", C: "地点C", D: "地点D", E: "地点E" };

function json(o, status) {
  return new Response(JSON.stringify(o), {
    status: status || 200,
    headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" }
  });
}
async function sha256(s) {
  const b = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s));
  return Array.from(new Uint8Array(b)).map(x => x.toString(16).padStart(2, "0")).join("");
}
async function getRound(env, id) {
  if (id) return await env.DB.prepare("SELECT id, options, deadline_ms FROM rounds WHERE id=?1").bind(id).first();
  return await env.DB.prepare("SELECT id, options, deadline_ms FROM rounds ORDER BY id DESC LIMIT 1").first();
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    const p = url.pathname;
    try {
      if (p === "/") {
        return new Response(PAGE, { headers: { "content-type": "text/html; charset=utf-8", "cache-control": "no-store" } });
      }
      if (p === "/api/info") {
        const r = await getRound(env);
        if (!r) return json({ ok: false, msg: "投票尚未开始" }, 503);
        const now = Date.now();
        const opts = JSON.parse(r.options).map(id => ({ id: id, label: LABELS[id] || id }));
        return json({ ok: true, round: r.id, options: opts, deadline_ms: r.deadline_ms, open: now < r.deadline_ms });
      }
      if (p === "/api/vote" && req.method === "POST") {
        const r = await getRound(env);
        if (!r) return json({ ok: false, msg: "投票尚未开始" }, 503);
        if (Date.now() >= r.deadline_ms) return json({ ok: false, msg: "投票已截止" }, 403);
        let b;
        try { b = await req.json(); } catch (e) { return json({ ok: false, msg: "请求格式错误" }, 400); }
        const code = String((b && b.code) || "").toUpperCase().replace(/[^A-Z0-9]/g, "");
        const choice = String((b && b.choice) || "");
        if (JSON.parse(r.options).indexOf(choice) < 0) return json({ ok: false, msg: "请选择一个地点" }, 400);
        if (code.length !== 8) return json({ ok: false, msg: "投票码无效或已使用" }, 403);
        const h = await sha256(code);
        // 同一事务：码未用才写票，再标记已用。票表不含任何码信息、时间信息。
        const res = await env.DB.batch([
          env.DB.prepare("INSERT INTO votes(round,choice) SELECT ?1,?2 FROM codes WHERE round=?1 AND hash=?3 AND used=0").bind(r.id, choice, h),
          env.DB.prepare("UPDATE codes SET used=1 WHERE round=?1 AND hash=?2 AND used=0").bind(r.id, h)
        ]);
        if (res[0].meta.changes === 1 && res[1].meta.changes === 1) return json({ ok: true, msg: "投票成功" });
        return json({ ok: false, msg: "投票码无效或已使用" }, 403);
      }
      if (p === "/api/results") {
        if (!env.ADMIN_KEY || url.searchParams.get("key") !== env.ADMIN_KEY) return json({ ok: false }, 403);
        const rid = parseInt(url.searchParams.get("round") || "", 10);
        const r = await getRound(env, rid || null);
        if (!r) return json({ ok: false, msg: "无此轮次" }, 404);
        if (Date.now() < r.deadline_ms) return json({ ok: false, msg: "未截止，不提供结果" }, 403);
        const rows = (await env.DB.prepare("SELECT choice, COUNT(*) AS n FROM votes WHERE round=?1 GROUP BY choice").bind(r.id).all()).results;
        const t = await env.DB.prepare("SELECT COALESCE(SUM(used),0) AS u, COUNT(*) AS total FROM codes WHERE round=?1").bind(r.id).first();
        const counts = {};
        JSON.parse(r.options).forEach(id => { counts[id] = 0; });
        rows.forEach(x => { counts[x.choice] = x.n; });
        let max = -1;
        Object.keys(counts).forEach(k => { if (counts[k] > max) max = counts[k]; });
        const leaders = Object.keys(counts).filter(k => counts[k] === max);
        return json({ ok: true, round: r.id, counts: counts, labels: LABELS, voted: t.u, codes_issued: t.total, leaders: leaders, tie: leaders.length > 1 });
      }
    } catch (e) {
      return json({ ok: false, msg: "服务器出错，请稍后重试" }, 500);
    }
    return json({ ok: false }, 404);
  }
};

const PAGE = `<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>毕业旅行投票</title>
<style>
body{margin:0;background:#f5f5f5;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;color:#222}
.w{max-width:480px;margin:0 auto;padding:20px 16px}
h1{font-size:22px}
input[type=text]{width:100%;box-sizing:border-box;font-size:20px;padding:12px;border:1px solid #ccc;border-radius:8px;letter-spacing:2px}
.op{display:block;background:#fff;border:2px solid #ddd;border-radius:10px;padding:14px;margin:10px 0;font-size:18px}
.op input{margin-right:10px;transform:scale(1.4)}
button{width:100%;font-size:19px;padding:14px;border:0;border-radius:10px;background:#07c160;color:#fff;margin-top:8px}
button[disabled]{background:#9ad8b6}
.bad{color:#c00}.ok{color:#080}
</style></head><body><div class="w">
<h1>毕业旅行投票</h1>
<p id="st">加载中…</p>
<div id="f" style="display:none">
<p>投票码</p>
<input type="text" id="code" autocomplete="off" autocapitalize="characters" placeholder="XXXX-XXXX">
<p>请选择 1 个地点</p>
<div id="ops"></div>
<button id="go">提交投票</button>
</div>
<p id="msg"></p>
</div>
<script>
var info=null,busy=false;
function $(i){return document.getElementById(i);}
function say(t,bad){var m=$('msg');m.textContent=t;m.className=bad?'bad':'ok';}
function req(method,url,data,cb){
  var x=new XMLHttpRequest();x.open(method,url);
  x.setRequestHeader('Content-Type','application/json');x.timeout=15000;
  x.onload=function(){var j=null;try{j=JSON.parse(x.responseText);}catch(e){}cb(j);};
  x.onerror=function(){cb(null);};x.ontimeout=function(){cb(null);};
  x.send(data?JSON.stringify(data):null);
}
function fmt(ms){var d=new Date(ms+8*3600000);
  return d.getUTCFullYear()+'-'+(d.getUTCMonth()+1)+'-'+d.getUTCDate()+' '+('0'+d.getUTCHours()).slice(-2)+':'+('0'+d.getUTCMinutes()).slice(-2)+'（北京时间）';}
function closed(){$('f').style.display='none';$('st').textContent='投票已截止。';}
function load(){
  req('GET','/api/info',null,function(j){
    if(!j||!j.ok){$('st').textContent=(j&&j.msg)||'加载失败，请刷新重试';return;}
    info=j;
    if(!j.open){closed();return;}
    $('st').textContent='截止时间：'+fmt(j.deadline_ms)+'。每人一票，投出后不能更改。';
    var h=$('ops');h.innerHTML='';
    for(var i=0;i<j.options.length;i++){
      var l=document.createElement('label');l.className='op';
      var r=document.createElement('input');r.type='radio';r.name='c';r.value=j.options[i].id;
      l.appendChild(r);l.appendChild(document.createTextNode(j.options[i].label));h.appendChild(l);
    }
    $('f').style.display='block';
  });
}
$('go').onclick=function(){
  if(busy)return;
  var code=$('code').value,rs=document.getElementsByName('c'),ch='',lab='';
  for(var i=0;i<rs.length;i++){if(rs[i].checked){ch=rs[i].value;lab=rs[i].parentNode.textContent;}}
  if(!code){say('请输入投票码',true);return;}
  if(!ch){say('请选择一个地点',true);return;}
  if(!window.confirm('确认投给「'+lab+'」？提交后不能更改。'))return;
  busy=true;$('go').disabled=true;say('提交中…',false);
  req('POST','/api/vote',{code:code,choice:ch},function(j){
    busy=false;$('go').disabled=false;
    if(j===null){say('网络异常，未能确认结果。可再点一次提交；若再次提示「已使用」，说明刚才那次可能已成功，请联系班委核对（班委只能看到你的码是否已用，看不到你投了谁）。',true);return;}
    if(j.ok){$('f').style.display='none';$('st').textContent='';say('投票成功，感谢参与！',false);}
    else{say(j.msg||'提交失败',true);}
  });
};
load();
</script></body></html>`;
```

## 文件 2：`gen.html`（保存到你电脑，用 Chrome 或 Edge 双击打开）

```html
<!doctype html><meta charset="utf-8"><title>投票码生成（本地）</title>
<body style="font-family:sans-serif;max-width:760px;margin:20px auto">
<h3>投票码生成器（只在本机运行，名单不会上传）</h3>
<p>名单（一行一个姓名）：<button onclick="demo()">填入虚构40人（仅测试用）</button></p>
<textarea id="nm" rows="10" style="width:100%"></textarea>
<p>轮次 <input id="rd" value="1" size="3">
 地点ID <input id="op" value="A,B,C,D,E">
 （加赛时只填并列项，如 B,D，轮次填 2）</p>
<p>截止时间（北京时间）<input type="datetime-local" id="dl"></p>
<p>投票网址 <input id="url" size="50" placeholder="https://xxx.workers.dev/"></p>
<button onclick="gen()">生成</button>
<div id="out"></div>
<script>
const AL="ABCDEFGHJKMNPQRSTUVWXYZ23456789"; // 31 字符，去掉 I L O 0 1
function rc(){let s="";while(s.length<8){const b=new Uint8Array(1);crypto.getRandomValues(b);if(b[0]<248)s+=AL[b[0]%31];}return s;}
async function sha(s){const b=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(s));return Array.from(new Uint8Array(b)).map(x=>x.toString(16).padStart(2,"0")).join("");}
function demo(){let a=[];for(let i=1;i<=40;i++)a.push("同学"+String(i).padStart(2,"0"));document.getElementById("nm").value=a.join("\n");}
async function gen(){
  const names=[...new Set(document.getElementById("nm").value.split(/\r?\n/).map(s=>s.trim()).filter(Boolean))];
  const rd=parseInt(document.getElementById("rd").value,10);
  const opts=document.getElementById("op").value.split(",").map(s=>s.trim()).filter(Boolean);
  let d=document.getElementById("dl").value; if(d.length===16)d+=":00";
  const ms=Date.parse(d+"+08:00");
  if(!names.length||!rd||!opts.length||isNaN(ms)){alert("请填好名单、轮次、地点ID、截止时间");return;}
  const url=document.getElementById("url").value||"（填网址）";
  const used=new Set(),rows=[];
  for(const n of names){let c;do{c=rc();}while(used.has(c));used.add(c);rows.push({n:n,c:c,h:await sha(c)});}
  const fc=c=>c.slice(0,4)+"-"+c.slice(4);
  const sql="INSERT INTO rounds(id,options,deadline_ms) VALUES ("+rd+",'"+JSON.stringify(opts)+"',"+ms+");\n"+
    "INSERT INTO codes(round,hash) VALUES\n"+rows.map(r=>"("+rd+",'"+r.h+"')").join(",\n")+";";
  const csv="\ufeff姓名,投票码\n"+rows.map(r=>r.n+","+fc(r.c)).join("\n");
  const msgs=rows.map(r=>r.n+"，你好！毕业旅行投票码：" + fc(r.c) + "（仅限本人用一次，请勿转发）。投票链接："+url+" ，截止 "+d.replace("T"," ")+"（北京时间）").join("\n");
  const o=document.getElementById("out");
  o.innerHTML="<h4>① 私密保存：姓名↔投票码（不要上传、不要发群）</h4><a id='dlk'>下载 CSV</a><pre id='m' style='white-space:pre-wrap;background:#eee;padding:8px'></pre><h4>② 粘贴到 D1 控制台运行的 SQL（只含哈希，无姓名）</h4><pre id='s' style='white-space:pre-wrap;background:#eee;padding:8px'></pre>";
  document.getElementById("m").textContent=msgs;
  document.getElementById("s").textContent=sql;
  const a=document.getElementById("dlk");a.href=URL.createObjectURL(new Blob([csv],{type:"text/csv"}));a.download="投票码_保密.csv";
}
</script></body>
```

---

## 部署步骤（全程点网页，不写代码）

**A. 建站**
1. 注册 Cloudflare 账号（免费，邮箱即可）。
2. 左侧进入 **Workers & Pages → Create → Hello World**，名字填 `vote`，点 Deploy。
3. 点 **Edit code**，删光原内容，粘贴 `worker.js`，点 Deploy。先把开头 `LABELS` 里的地点名改成真实的。

**B. 建数据库**
4. 左侧 **Storage & Databases → D1 → Create**，名字填 `vote`。
5. 进入它的 **Console** 标签，粘贴下面三句建表语句并运行：
   ```sql
   CREATE TABLE rounds(id INTEGER PRIMARY KEY, options TEXT NOT NULL, deadline_ms INTEGER NOT NULL);
   CREATE TABLE codes(round INTEGER NOT NULL, hash TEXT NOT NULL, used INTEGER NOT NULL DEFAULT 0, PRIMARY KEY(round,hash));
   CREATE TABLE votes(round INTEGER NOT NULL, choice TEXT NOT NULL);
   ```

**C. 连接和密钥**
6. 回到 Worker，进入 **Settings → Bindings → Add → D1 database**，变量名必须写 `DB`，选 `vote`。
7. 进入 **Settings → Variables and Secrets → Add**，类型选 Secret，名字 `ADMIN_KEY`，值填一串长随机字符并自己保存好。
8. 重新 Deploy 一次。

**D. 先做测试轮（用虚构名单）**
9. 打开 `gen.html`：
   - 点「填入虚构40人」。
   - 轮次填 1，地点ID `A,B,C,D,E`。
   - 截止时间填「现在往后 30 分钟」。
   - 网址填你的 `https://vote.xxx.workers.dev/`。
   - 点生成。
10. 把 ② 的 SQL 整段粘到 D1 Console 运行。
11. **先做大陆访问检查**：手机关 Wi-Fi，用流量在微信里打开网址。打不开就停下来告诉我。

**E. 验收通过后清空，再上真实数据**
12. 在 D1 Console 运行：
    ```sql
    DELETE FROM votes; DELETE FROM codes; DELETE FROM rounds;
    ```
13. 在 `gen.html` 粘贴真实名单，填真实截止时间，生成后再运行新的 SQL。

**F. 发码方法**
- 用 CSV 或 ① 里的消息文本，由班委**逐个微信私聊本人**发送。
- 不发群，也不让别人代收。
- 同名同学要在私聊里当面确认是本人。
- 补码规则见待决清单。

**G. 看结果**
- 截止后访问 `https://你的网址/api/results?key=你的ADMIN_KEY`。
- 里面有各项票数、已投人数、`tie`（是否并列）和 `leaders`（领先项）。
- 查谁没投过：在 D1 Console 运行 `SELECT COUNT(*) FROM codes WHERE used=0` 只能看数量。要按人对应，需要你手里保存的 CSV，再比对哪些码的哈希还没被使用。这种比对我没有写成工具，需要的话告诉我。

**H. 加赛（并列时）**
- 在 `gen.html` 里轮次填 2，地点ID只填并列项（如 `B,D`），设新截止时间，重新生成。
- 把新 SQL 运行后，页面自动切换到最新一轮。
- 看第 1 轮结果加 `&round=1`。

---

## 验收（全部待你执行，目前都未验证）

**自测（你自己做）**

| 项 | 做法 | 期望 |
|---|---|---|
| ① 无码或已用码被拒 | 不填码提交；乱填码提交；用一个码投成功后再投；清缓存后再投；换浏览器再投；快速连点提交；开飞行模式提交后恢复再点 | 除第一次成功外全部被拒，或提示网络异常；网络异常后重试若提示「已使用」，说明上次其实已成功 |
| ② 截止后投不进 | 测试轮截止设在 2 分钟后，到点后再提交 | 提示「投票已截止」，`/api/results` 截止前返回 403，截止后加正确 key 才返回票数 |
| ③ 并发 | 在投票页按 F12 → Console，粘贴下面脚本，把 `codes` 换成测试轮里 40 个码（`gen.html` 的 CSV 里） | 成功正好 40，重复码段成功不超过 1 |
| ④ 微信 UA | Chrome F12 → 设备模式选手机，在 Network conditions 里把 UA 改成 `Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/116 Mobile Safari/537.36 MicroMessenger/8.0.40 NetType/4G Language/zh_CN` 后刷新并投一票 | 能完整投完 |

**说明：** UA 模拟不等于真微信，④ 以下面的真机试用为准。

并发自测脚本（Console 里粘贴；它会直接往测试库写票）：

```js
var codes=["XXXX-XXXX" /* 换成40个测试码 */];
Promise.all(codes.map(function(c,i){
  return fetch('/api/vote',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({code:c,choice:'ABCDE'[i%5]})}).then(function(r){return r.json();});
})).then(function(rs){console.log('成功',rs.filter(function(x){return x.ok;}).length,'/',rs.length);});
// 同码并发：把同一个未用过的码重复 10 次放进数组，成功应只有 1
```

截止后看 `/api/results`，每项应是 8 票，总数 40，与脚本成功数一致。

**真机试用（3–5 位同学，用测试码）**
1. 请不同手机的同学：至少 1 个 iPhone、1 个安卓，网络分 Wi-Fi 和流量。
2. 你私聊发给每人一个测试码和链接，让他们**在微信里直接点开**。
3. 让他们依次记录：
   - 链接是否被微信拦截或弹提示。
   - 页面是否完整显示，是否要横向滚动。
   - 输码是否方便，大小写、有无横线是否都能输。
   - 选地点、确认弹窗、提交是否顺利，成功页是否出现。
   - 投完后再点一次或返回重投，是否被拒。
   - 其中一人故意在提交时开飞行模式，再恢复重试，看提示是否看得懂。
4. 让其中一人截止后再打开，应看到「投票已截止」。
5. 全部试完后按 E 步骤清空，再用真实数据上线。

---

## 待我决定的清单（占位，我没有替你定）

- 【待定】**结果算不算数**：【此处填写，例如最低参与人数或比例】。
- 【待定】**仍并列怎么办**：加赛后仍并列时，【此处填写，例如抽签、班委裁决、再投一轮】。
- 【待定】**能否改票**：当前实现是**一人一票、投出不能改**。要允许改票需要改代码，并且会削弱无记名，决定前请先告诉我。
- 【待定】**结果公布方式**：【此处填写，例如班委在群里发文字、截图，是否公布各项票数、投票率】。
- 【待定】**补码规则**：码丢了、发错了、「网络异常后显示已使用」，【此处填写，例如班委核对该码是否已用、再决定是否补发】。
- 【待定】**加赛时谁能投**：全员重新发码，还是只发给部分人。

---

要我做的下一步：你把真实地点名、截止时间告诉我，我可以把 `LABELS` 和说明替你填好。若第 11 步手机流量打不开，我改成腾讯云开发版本。