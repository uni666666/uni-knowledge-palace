我参考了：这次对话里定稿的提示词和你补充的信息（五个地点先用占位、同学都在国内、微信里打开）。

## 先说一个风险（需核实）
下面方案的后端用 Supabase，我没法在这里测试它在国内手机上稳不稳，免费静态托管也一样。**部署后先让两三个同学在微信里点开试试**。如果打不开，最省事的备选是**腾讯问卷的「投票」类型**：不用写代码，能限制每个微信只填一次，提交后能看统计（功能细节需核实）。

## 第一步：建票箱（Supabase，免费额度需核实）
注册并新建项目，进入 SQL Editor，粘贴运行：

```sql
create table votes (
  id bigint generated always as identity primary key,
  device_id text not null unique,
  choice int not null check (choice between 0 and 4),
  created_at timestamptz default now()
);
alter table votes enable row level security;
create policy "anyone can insert" on votes for insert to anon with check (true);
create policy "anyone can read" on votes for select to anon using (true);
```

然后到 Project Settings → API，复制 **Project URL** 和 **anon public key**，填进下面代码的两处。

## 第二步：网页代码
存成 `index.html`：

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>毕业旅行投票</title>
<style>
  body{font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif;margin:0;background:#f5f6f8;color:#222}
  .box{max-width:480px;margin:0 auto;padding:20px}
  h1{font-size:22px;text-align:center}
  .opt{display:block;background:#fff;border:2px solid #e3e5e8;border-radius:10px;padding:14px;margin:10px 0;font-size:17px}
  .opt input{margin-right:10px}
  button{width:100%;padding:14px;font-size:18px;border:0;border-radius:10px;background:#07c160;color:#fff;margin-top:8px}
  button:disabled{background:#aaa}
  .row{margin:12px 0}
  .bar{height:22px;background:#07c160;border-radius:6px;min-width:2px;transition:width .4s}
  .msg{text-align:center;color:#d33;min-height:22px}
  .hint{text-align:center;color:#888;font-size:13px}
</style>
</head>
<body>
<div class="box">
  <h1>🎓 毕业旅行，去哪玩？</h1>
  <div id="vote">
    <div id="options"></div>
    <button id="btn">投票</button>
  </div>
  <p class="msg" id="msg"></p>
  <div id="result" style="display:none"><h3>当前票数</h3><div id="bars"></div>
    <p class="hint">匿名投票，每台设备限投一次</p></div>
</div>
<script>
// ===== 只需要改这里 =====
const SUPABASE_URL = "https://你的项目.supabase.co";   // [补充：Project URL]
const SUPABASE_KEY = "你的anon public key";            // [补充：anon key]
const PLACES = ["厦门", "成都", "青岛", "西安", "大理"]; // 占位，自己改（必须刚好5个）
// =======================

const H = {apikey:SUPABASE_KEY, Authorization:"Bearer "+SUPABASE_KEY, "Content-Type":"application/json"};
const $ = id => document.getElementById(id);

function deviceId(){
  let id = localStorage.getItem("deviceId");
  if(!id){
    id = (crypto.randomUUID ? crypto.randomUUID() : Date.now()+"-"+Math.random().toString(16).slice(2));
    localStorage.setItem("deviceId", id);
  }
  return id;
}

PLACES.forEach((p,i)=>{
  const l = document.createElement("label"); l.className="opt";
  const r = document.createElement("input"); r.type="radio"; r.name="c"; r.value=i;
  l.append(r, document.createTextNode(p)); $("options").append(l);
});

async function showResult(){
  $("vote").style.display="none";
  $("result").style.display="block";
  try{
    const res = await fetch(SUPABASE_URL+"/rest/v1/votes?select=choice",{headers:H});
    if(!res.ok) throw 0;
    const rows = await res.json();
    const n = PLACES.map((_,i)=>rows.filter(r=>r.choice===i).length);
    const max = Math.max(1,...n);
    $("bars").innerHTML="";
    PLACES.forEach((p,i)=>{
      const d = document.createElement("div"); d.className="row";
      const t = document.createElement("div"); t.textContent = p+"：" + n[i] + " 票";
      const b = document.createElement("div"); b.className="bar"; b.style.width = (n[i]/max*100)+"%";
      d.append(t,b); $("bars").append(d);
    });
  }catch(e){ $("msg").textContent="票数加载失败，请刷新重试"; }
}

$("btn").onclick = async ()=>{
  const sel = document.querySelector("input[name=c]:checked");
  if(!sel){ $("msg").textContent="请先选一个地方"; return; }
  $("btn").disabled = true; $("msg").textContent="";
  try{
    const res = await fetch(SUPABASE_URL+"/rest/v1/votes",{
      method:"POST", headers:{...H, Prefer:"return=minimal"},
      body: JSON.stringify({device_id:deviceId(), choice:+sel.value})
    });
    if(res.ok || res.status===409){            // 409 = 这台设备已投过
      localStorage.setItem("voted","1");
      if(res.status===409) $("msg").textContent="这台设备已经投过啦，下面是当前票数";
      showResult();
    } else throw 0;
  }catch(e){ $("msg").textContent="提交失败，请检查网络后重试"; $("btn").disabled=false; }
};

if(localStorage.getItem("voted")){ showResult(); setInterval(showResult,10000); }
else { $("btn").addEventListener("click",()=>setInterval(showResult,10000)); }
</script>
</body>
</html>
```

## 第三步：放到网上
把 `index.html` 放到免费静态托管，拿到链接发班群。可选 GitHub Pages、Netlify、国内的腾讯云静态网站托管，哪个在国内微信里稳定**需核实**，请三个都不要预设，先试一个。

## 验收对照
| 验收项 | 怎么测 |
|---|---|
| ①两台手机各投一票，票数合并 | 两台手机分别投，看票数是否各加 1 |
| ②同一设备再投被拦 | 投完刷新或再点投票，应提示已投过 |
| ③显示 5 个地点的票数 | 投完看柱状条 + 数字 |

## 已知局限
| 问题 | 说明 |
|---|---|
| 限一次是按设备 | 换浏览器、清缓存、用别人的手机都能再投；要严格一人一票得加学号校验 |
| 密钥公开 | anon key 在网页里本来就是公开的，懂行的人可直接调用接口刷票；班级内部投票通常够用 |
| 我没测试过 | 上面代码和 SQL 我没法运行，部署后请按验收表实测 |

你出结果后可以说「对账」，我帮你逐项核对。