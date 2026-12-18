**方案和限制：** 用 Cloudflare Pages 托管网页和后端，用 Cloudflare D1 数据库存票，不需要信用卡，也不用买服务器和域名。限制有三点。

1. **国内可访问性无法保证。** `*.pages.dev` 在大陆多数网络能打开，但不同运营商、不同时段可能抽风，微信也可能弹出"非微信官方网页"提示。这是不买域名时的固有风险，部署后要用手机流量实测（见第 7 步）。
2. **防刷靠名单对照。** 谁知道同学的学号和姓名，就能替他投票。
3. **数据库里为了判重存了学号，** 页面不会显示，但你登录后台能看到。

**免费额度（凭记忆，以官网为准）：** Workers/Pages Functions 约每天 10 万次请求，D1 每天约 500 万次读、10 万次写，存储 5GB。全班几十人投一次票只有几百次请求，远远够用。

---

## 一、完整代码

整个项目只有一个文件 `_worker.js`，网页、后端和判重都在里面。

我用示例数据占位。你只需要改最上面标了"改这里"的三处。

```js
// ============ 改这里（只改这三处）============
const TITLE = "毕业旅行投票";                       // ① 页面标题
const OPTIONS = ["地点A", "地点B", "地点C", "地点D", "地点E"]; // ② 五个地点名
const ROSTER = `
2024001 张三
2024002 李四
2024003 王五
`;                                                   // ③ 名单：每行"学号 姓名"
// ============ 下面不要动 ============

const norm = s => String(s ?? "").normalize("NFKC").replace(/\s+/g, "");
const ROSTER_MAP = new Map();
for (const line of ROSTER.split("\n")) {
  const m = line.trim().match(/^([^\s,，]+)[\s,，]+(.+)$/);
  if (m) ROSTER_MAP.set(norm(m[1]).toUpperCase(), norm(m[2]));
}

const json = (o, status = 200) =>
  new Response(JSON.stringify(o), {
    status,
    headers: { "content-type": "application/json;charset=utf-8", "cache-control": "no-store" },
  });

async function init(env) {
  await env.DB.prepare(
    "CREATE TABLE IF NOT EXISTS votes (sid TEXT PRIMARY KEY, choice INTEGER NOT NULL, ts INTEGER NOT NULL)"
  ).run();
}

async function results(env) {
  await init(env);
  const { results: rows } = await env.DB.prepare(
    "SELECT choice, COUNT(*) AS c FROM votes GROUP BY choice"
  ).all();
  const counts = OPTIONS.map(() => 0);
  let total = 0;
  for (const r of rows) {
    if (r.choice >= 0 && r.choice < counts.length) { counts[r.choice] = r.c; total += r.c; }
  }
  return { title: TITLE, options: OPTIONS, counts, total, classSize: ROSTER_MAP.size };
}

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    try {
      if (url.pathname === "/api/results") {
        return json(await results(env));
      }

      if (url.pathname === "/api/vote" && req.method === "POST") {
        let b;
        try { b = await req.json(); } catch { return json({ ok: false, msg: "请求格式错误" }, 400); }
        const sid = norm(b.sid).toUpperCase();
        const name = norm(b.name);
        const choice = Number(b.choice);

        if (!Number.isInteger(choice) || choice < 0 || choice >= OPTIONS.length)
          return json({ ok: false, msg: "请先选择一个地点" }, 400);
        if (!ROSTER_MAP.has(sid) || ROSTER_MAP.get(sid) !== name)
          return json({ ok: false, msg: "学号和姓名与班级名单不匹配" }, 403);

        await init(env);
        try {
          await env.DB.prepare("INSERT INTO votes (sid, choice, ts) VALUES (?, ?, ?)")
            .bind(sid, choice, Date.now()).run();
        } catch (e) {
          const t = String(e && e.message);
          if (t.includes("UNIQUE") || t.includes("constraint"))
            return json({ ok: false, msg: "这个学号已经投过票了，不能重复投", results: await results(env) }, 409);
          throw e;
        }
        return json({ ok: true, msg: "投票成功！", results: await results(env) });
      }

      return new Response(PAGE, {
        headers: { "content-type": "text/html;charset=utf-8", "cache-control": "no-store" },
      });
    } catch (e) {
      return json({ ok: false, msg: "服务器出错：" + (e && e.message) }, 500);
    }
  },
};

const PAGE = `<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>投票</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#f2f5fa;font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;color:#222}
.card{max-width:520px;margin:16px auto;background:#fff;border-radius:14px;padding:20px;box-shadow:0 2px 10px #0001}
h1{font-size:20px;margin:0 0 14px;text-align:center}
label.f{display:block;font-size:14px;margin:12px 0 4px;color:#555}
input[type=text]{width:100%;padding:11px;font-size:16px;border:1px solid #ccd;border-radius:8px}
.opt{display:block;padding:12px;margin:8px 0;border:1px solid #dde;border-radius:8px;font-size:16px}
.opt input{margin-right:8px}
button{width:100%;padding:13px;font-size:17px;border:0;border-radius:8px;background:#2f7cf6;color:#fff;margin-top:14px}
button:disabled{background:#9bbcf0}
button.ghost{background:#fff;color:#2f7cf6;border:1px solid #2f7cf6;margin-top:10px}
#msg{margin-top:12px;text-align:center;font-size:15px;min-height:20px}
.ok{color:#188a3a}.err{color:#d33}
#resBox{display:none;margin-top:18px;border-top:1px solid #eee;padding-top:14px}
.lab{display:flex;justify-content:space-between;font-size:15px;margin-top:10px}
.bar{height:20px;background:#eef1f7;border-radius:10px;overflow:hidden;margin-top:4px}
.fill{height:100%;background:#2f7cf6;border-radius:10px;transition:width .5s}
#sum{text-align:center;color:#777;font-size:13px;margin-top:12px}
</style></head><body>
<div class="card">
  <h1 id="t">加载中…</h1>
  <label class="f">学号</label><input type="text" id="sid" autocomplete="off">
  <label class="f">姓名</label><input type="text" id="name" autocomplete="off">
  <label class="f">请选择一个地点（只能选一个）</label>
  <div id="opts"></div>
  <button id="btn" onclick="submitVote()">提交投票</button>
  <button class="ghost" onclick="showResults()">只看结果</button>
  <div id="msg"></div>
  <div id="resBox"><div id="res"></div><div id="sum"></div></div>
</div>
<script>
function $(i){return document.getElementById(i)}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return {"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]})}
function api(p,b){
  var o=b?{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(b)}:{};
  return fetch(p,o).then(function(r){return r.json()});
}
function msg(t,ok){var m=$("msg");m.textContent=t;m.className=ok?"ok":"err"}
function render(d){
  var h="";
  for(var i=0;i<d.options.length;i++){
    var pct=d.total?Math.round(d.counts[i]*100/d.total):0;
    h+='<div class="lab"><span>'+esc(d.options[i])+'</span><b>'+d.counts[i]+' 票（'+pct+'%）</b></div>'
      +'<div class="bar"><div class="fill" style="width:'+pct+'%"></div></div>';
  }
  $("res").innerHTML=h;
  $("sum").textContent="已投 "+d.total+" / 共 "+d.classSize+" 人";
  $("resBox").style.display="block";
}
function showResults(){
  api("/api/results").then(function(d){render(d);msg("",true)}).catch(function(){msg("网络错误，请重试",false)});
}
function submitVote(){
  var c=document.querySelector("input[name=c]:checked");
  var sid=$("sid").value.trim(),name=$("name").value.trim();
  if(!sid||!name){msg("请填写学号和姓名",false);return}
  if(!c){msg("请先选择一个地点",false);return}
  $("btn").disabled=true;msg("提交中…",true);
  api("/api/vote",{sid:sid,name:name,choice:Number(c.value)}).then(function(d){
    $("btn").disabled=false;
    msg(d.msg,d.ok);
    if(d.results)render(d.results);
  }).catch(function(){$("btn").disabled=false;msg("网络错误，请重试",false)});
}
api("/api/results").then(function(d){
  $("t").textContent=d.title;document.title=d.title;
  var h="";
  for(var i=0;i<d.options.length;i++){
    h+='<label class="opt"><input type="radio" name="c" value="'+i+'">'+esc(d.options[i])+'</label>';
  }
  $("opts").innerHTML=h;
}).catch(function(){$("t").textContent="加载失败，请刷新"});
</script></body></html>`;
```

---

## 二、零基础分步操作

### 第 1 步：注册 Cloudflare（免费，不用绑卡）
1. 电脑浏览器打开 `https://dash.cloudflare.com/sign-up`。
2. 填邮箱和密码，点注册。
3. 去邮箱点验证邮件里的链接。

### 第 2 步：建数据库
1. 登录后，左侧菜单点 **Storage & Databases（存储和数据库）**，再点 **D1 SQL Database**。
2. 点 **Create Database（创建数据库）**。
3. 名字填 `vote-db`，点创建。不用建表，代码会自动建。

### 第 3 步：准备文件
1. 桌面新建一个文件夹，叫 `vote`。
2. 在文件夹里新建文本文档，把全部代码复制进去。
3. 改最上面三处：
   - `TITLE` 是标题。
   - `OPTIONS` 里的五个地点名，保留引号和逗号。
   - `ROSTER` 里一行一人，格式是 `学号 空格 姓名`。可以直接从 Excel 复制两列粘贴进来。
4. 点"文件 → 另存为"，保存类型选 **所有文件**，文件名写 `_worker.js`，编码选 **UTF-8**，保存到 `vote` 文件夹。
5. 确认文件名不是 `_worker.js.txt`。如果是，在资源管理器"查看"里勾选"文件扩展名"后改名。

### 第 4 步：上传网页
1. 回到 Cloudflare，左侧点 **Workers & Pages**，点 **Create application（创建应用）**。
2. 找 **Pages** 选项，选 **Upload assets / Direct Upload（直接上传）**。
3. 项目名随便填，比如 `class-vote`，点创建。
4. 把整个 `vote` 文件夹拖进上传框，点 **Deploy（部署）**。
5. 部署完会给你一个链接，形如 `https://class-vote.pages.dev`。

> Cloudflare 的界面经常改版，按钮名称可能略有不同，找意思相近的即可。

### 第 5 步：把数据库绑到网页（最容易漏）
1. 进入刚创建的 Pages 项目，点 **Settings（设置）**，再点 **Bindings（绑定）**。
2. 点 **Add（添加）**，选 **D1 database**。
3. **Variable name（变量名）必须填大写 `DB`**，数据库选 `vote-db`，点保存。

### 第 6 步：重新部署一次（绑定才生效）
1. 进项目的 **Deployments（部署）** 页，点 **Create new deployment / 上传新版本**。
2. 把 `vote` 文件夹再拖一次，点部署。

### 第 7 步：测试后再发群
1. 用手机关掉 WiFi，用流量打开链接，确认不翻墙能打开。最好找不同运营商的同学也试试。
2. 在微信里给自己或文件传输助手发链接，点开确认正常。如果微信拦截，点"继续访问"，或右上角选"在浏览器打开"。
3. 清掉测试票：Cloudflare 里进 **D1 → vote-db → Console（控制台）**，输入 `DELETE FROM votes;` 后执行。
4. 把链接发到班级群。

---

## 三、验收对照

| 验收项 | 怎么验 | 预期 |
|---|---|---|
| 1. 两部手机票数合并 | 两部手机用名单里两个不同的学号和姓名各投一票 | 两边都看到合计 2 票 |
| 2. 同学号再投被拒 | 用同一学号再投（换手机、换选项也一样） | 提示"这个学号已经投过票了"。数据库里学号是主键，由后端强制判重，前端改不了 |
| 3. 微信正常、不付费 | 在微信里打开并投票 | 全程没有付款入口，Cloudflare 免费计划不需要绑卡 |

学号写错或姓名对不上，会提示"与班级名单不匹配"，也投不进去。

**如果第 7 步发现大陆打不开：** 这个方案本身没问题，是 `pages.dev` 域名的网络问题。这时有两条路：
- 买一个便宜域名绑到 Cloudflare 上，但这样就不是完全免费了。
- 改用国内云厂商的免费云开发服务。我无法联网核实它们现在的免费条款，而且部分服务要求实名或备案，你可以再问我，我帮你改写代码。