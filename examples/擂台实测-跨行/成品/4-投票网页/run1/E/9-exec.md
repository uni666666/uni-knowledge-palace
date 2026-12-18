# 班级毕业旅行投票：Supabase + Cloudflare Pages

你还没给地点名和名单，我先用占位内容。地点在 SQL 里改，名单在 SQL 里粘贴。**没有名单就不粘贴，自动进入「自填学号」模式。**

## 一、推荐方案与理由

**Supabase（后端和数据库）+ Cloudflare Pages（放网页）**，全部 0 元。

| 要点 | 怎么解决 |
|---|---|
| 后端 | Supabase 自带，不用自己架服务器。网页通过它提供的两个函数（`cast_vote` 投票、`get_results` 查票数）和后端交流 |
| 数据库 | Supabase 里的 Postgres，免费额度（500MB）对一个班来说用不完 |
| 去重 | 数据库里 `votes` 表把「学号」设为主键，姓名再加唯一索引。重复插入时数据库自己报错，服务器返回「已投过」。前端怎么改都绕不过去 |
| 防乱投 | 有名单时，学号和姓名必须对得上才能投。投票表禁止网页直接读写，只能走那两个函数 |
| 部署 | 网页只有一个 `index.html` 文件，拖到 Cloudflare Pages 就能上线，不用装任何软件 |

**需要知道的限制：**
- Supabase 免费项目如果 **7 天没人访问会被暂停**，投票期间不会触发，投完后别忘了截图存结果。
- 在国内，`supabase.co` 和 `pages.dev` 偶尔会慢。请务必用手机流量（不连 Wi-Fi）测试一次。如果有同学打不开，把网页换到 Netlify 也能用，代码不用改。

## 二、完整代码

### 1）数据库脚本（在 Supabase 的 SQL Editor 里运行）

```sql
-- ========== 表 ==========
create table places (
  id   serial primary key,
  name text not null unique,
  sort int  not null default 0
);

create table roster (            -- 班级名单；留空 = 自填学号模式
  student_id text primary key,
  name       text not null
);

create table votes (
  student_id text primary key,   -- 学号唯一：一人一票
  voter_name text not null,
  place_id   int  not null references places(id),
  created_at timestamptz not null default now()
);
create unique index votes_name_unique on votes (lower(voter_name)); -- 姓名也唯一

-- ========== 锁死表：网页不能直接读写 ==========
alter table places enable row level security;
alter table roster enable row level security;
alter table votes  enable row level security;
revoke all on places, roster, votes from anon, authenticated;
revoke all on sequence places_id_seq from anon, authenticated;

-- ========== 5 个地点（改成你们的）==========
insert into places (name, sort) values
  ('地点A', 1), ('地点B', 2), ('地点C', 3), ('地点D', 4), ('地点E', 5);

-- ========== 名单（有就粘贴，没有就整段删掉）==========
-- insert into roster (student_id, name) values
--   ('2021001', '张三'),
--   ('2021002', '李四');

-- ========== 查票数 ==========
create or replace function get_results()
returns table(place_id int, place_name text, vote_count bigint)
language sql security definer set search_path = public as $$
  select p.id, p.name, count(v.student_id)
  from places p left join votes v on v.place_id = p.id
  group by p.id, p.name, p.sort
  order by p.sort, p.id;
$$;

-- ========== 投票（去重在这里，由服务器执行）==========
create or replace function cast_vote(p_student_id text, p_name text, p_place_id int)
returns text
language plpgsql security definer set search_path = public as $$
declare
  sid text := lower(trim(coalesce(p_student_id, '')));
  nm  text := trim(coalesce(p_name, ''));
begin
  if sid = '' or nm = '' or length(sid) > 30 or length(nm) > 30 then
    return 'invalid';
  end if;
  if not exists (select 1 from places where id = p_place_id) then
    return 'bad_place';
  end if;
  -- 名单不为空时，学号+姓名必须对得上
  if exists (select 1 from roster)
     and not exists (select 1 from roster r
                     where lower(r.student_id) = sid and r.name = nm) then
    return 'not_in_roster';
  end if;
  insert into votes (student_id, voter_name, place_id) values (sid, nm, p_place_id);
  return 'ok';
exception when unique_violation then
  return 'duplicate';
end $$;

revoke all on function get_results() from public;
revoke all on function cast_vote(text, text, int) from public;
grant execute on function get_results() to anon;
grant execute on function cast_vote(text, text, int) to anon;
```

### 2）网页（保存为 `index.html`）

只需要改最上面两行 `SUPABASE_URL` 和 `SUPABASE_KEY`。

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>毕业旅行投票</title>
<style>
  :root { --main:#2f7df6; --bg:#f4f6fb; --text:#1d2433; }
  * { box-sizing: border-box; }
  body { margin:0; background:var(--bg); color:var(--text);
         font-family:-apple-system,"PingFang SC","Microsoft YaHei",sans-serif; }
  .wrap { max-width:480px; margin:0 auto; padding:20px 16px 40px; }
  h1 { font-size:22px; margin:8px 0 4px; }
  .sub { color:#6b7385; font-size:14px; margin-bottom:16px; }
  .card { background:#fff; border-radius:14px; padding:16px; margin-bottom:14px;
          box-shadow:0 1px 4px rgba(0,0,0,.06); }
  label.field { display:block; font-size:14px; margin-bottom:10px; color:#4a5266; }
  input[type=text] { width:100%; padding:12px; font-size:16px; border:1px solid #d5dae5;
                     border-radius:10px; margin-top:6px; }
  .opt { display:flex; align-items:center; padding:14px; border:2px solid #e3e7f0;
         border-radius:12px; margin-bottom:10px; font-size:17px; cursor:pointer; }
  .opt input { margin-right:12px; width:20px; height:20px; }
  .opt.sel { border-color:var(--main); background:#eef4ff; }
  button { width:100%; padding:14px; font-size:17px; border:0; border-radius:12px;
           background:var(--main); color:#fff; cursor:pointer; }
  button:disabled { background:#a9c4f5; }
  button.ghost { background:#fff; color:var(--main); border:1px solid var(--main); margin-top:10px; }
  .msg { padding:12px; border-radius:10px; margin-bottom:14px; font-size:15px; display:none; }
  .msg.err { display:block; background:#fdecec; color:#b42318; }
  .msg.ok  { display:block; background:#e8f7ee; color:#0a7a3b; }
  .row { margin-bottom:14px; }
  .row .top { display:flex; justify-content:space-between; font-size:15px; margin-bottom:6px; }
  .bar { height:22px; background:#e9edf5; border-radius:11px; overflow:hidden; }
  .bar > div { height:100%; background:var(--main); border-radius:11px;
               transition:width .5s ease; min-width:0; }
  .total { text-align:center; color:#6b7385; font-size:14px; }
  .hidden { display:none; }
</style>
</head>
<body>
<div class="wrap">
  <h1>🎒 毕业旅行投票</h1>
  <div class="sub">单选，一人一票，投完不能修改</div>

  <div id="msg" class="msg"></div>

  <!-- 投票区 -->
  <div id="voteBox">
    <div class="card">
      <label class="field">学号
        <input type="text" id="sid" inputmode="text" autocomplete="off" placeholder="例如 2021001">
      </label>
      <label class="field" style="margin-bottom:0">姓名
        <input type="text" id="sname" autocomplete="off" placeholder="例如 张三">
      </label>
    </div>
    <div class="card">
      <div id="options">加载中…</div>
      <button id="submit" disabled>提交投票</button>
      <button id="viewOnly" class="ghost">只看结果</button>
    </div>
  </div>

  <!-- 结果区 -->
  <div id="resultBox" class="card hidden">
    <h3 style="margin-top:0">📊 当前票数</h3>
    <div id="bars"></div>
    <div class="total" id="total"></div>
    <button id="backBtn" class="ghost hidden">返回</button>
  </div>
</div>

<script>
// ====== 只需要改这两行 ======
const SUPABASE_URL = "https://你的项目ID.supabase.co";
const SUPABASE_KEY = "你的 anon / publishable key";
// ===========================

const $ = id => document.getElementById(id);
let selected = null, timer = null;

async function rpc(fn, body) {
  const r = await fetch(`${SUPABASE_URL}/rest/v1/rpc/${fn}`, {
    method: "POST",
    headers: { "apikey": SUPABASE_KEY, "Content-Type": "application/json" },
    body: JSON.stringify(body || {})
  });
  if (!r.ok) throw new Error("HTTP " + r.status);
  return r.json();
}

function showMsg(text, type) {
  const m = $("msg");
  m.textContent = text;
  m.className = "msg " + type;
}

function esc(s) {
  return String(s).replace(/[&<>"']/g, c =>
    ({ "&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;" }[c]));
}

function renderOptions(list) {
  $("options").innerHTML = list.map(p =>
    `<label class="opt" data-id="${p.place_id}">
       <input type="radio" name="place" value="${p.place_id}">${esc(p.place_name)}
     </label>`).join("");
  document.querySelectorAll(".opt").forEach(el => {
    el.addEventListener("click", () => {
      selected = Number(el.dataset.id);
      document.querySelectorAll(".opt").forEach(o => o.classList.remove("sel"));
      el.classList.add("sel");
      el.querySelector("input").checked = true;
      $("submit").disabled = false;
    });
  });
}

function renderBars(list) {
  const total = list.reduce((s, p) => s + Number(p.vote_count), 0);
  const max = Math.max(1, ...list.map(p => Number(p.vote_count)));
  $("bars").innerHTML = list.map(p => {
    const n = Number(p.vote_count);
    return `<div class="row">
      <div class="top"><span>${esc(p.place_name)}</span><b>${n} 票</b></div>
      <div class="bar"><div style="width:${(n / max) * 100}%"></div></div>
    </div>`;
  }).join("");
  $("total").textContent = `共 ${total} 人已投票`;
}

async function refreshResults() {
  try { renderBars(await rpc("get_results")); } catch (e) {}
}

function showResults(allowBack) {
  $("voteBox").classList.add("hidden");
  $("resultBox").classList.remove("hidden");
  $("backBtn").classList.toggle("hidden", !allowBack);
  refreshResults();
  clearInterval(timer);
  timer = setInterval(refreshResults, 5000);   // 每 5 秒自动刷新
}

$("viewOnly").onclick = () => showResults(true);
$("backBtn").onclick = () => {
  clearInterval(timer);
  $("resultBox").classList.add("hidden");
  $("voteBox").classList.remove("hidden");
};

$("submit").onclick = async () => {
  const sid = $("sid").value.trim(), name = $("sname").value.trim();
  if (!sid || !name) return showMsg("请填写学号和姓名", "err");
  if (!selected) return showMsg("请先选一个地点", "err");
  $("submit").disabled = true; $("submit").textContent = "提交中…";
  try {
    const res = await rpc("cast_vote",
      { p_student_id: sid, p_name: name, p_place_id: selected });
    const text = {
      ok: "投票成功！谢谢参与 🎉",
      duplicate: "该学号或姓名已经投过票了，不能重复投票",
      not_in_roster: "学号和姓名对不上名单，请检查后重试",
      invalid: "学号或姓名格式不对",
      bad_place: "所选地点无效，请刷新页面重试"
    }[res] || "未知错误：" + res;
    if (res === "ok") { showMsg(text, "ok"); showResults(false); }
    else { showMsg(text, "err"); if (res === "duplicate") showResults(true); }
  } catch (e) {
    showMsg("网络出错，请稍后重试", "err");
  }
  $("submit").textContent = "提交投票";
  $("submit").disabled = !selected;
};

(async () => {
  try { renderOptions(await rpc("get_results")); }
  catch (e) { $("options").textContent = "加载失败，请检查网络或配置"; }
})();
</script>
</body>
</html>
```

## 三、部署步骤（点哪里、填什么）

### 第 1 步：建后端和数据库（Supabase）
1. 打开 `supabase.com`，点 **Start your project**，用 GitHub 或邮箱注册登录。
2. 点 **New project**，填写：
   - **Name**：`class-vote`
   - **Database Password**：点 *Generate a password* 并随手保存
   - **Region**：选 **Northeast Asia (Tokyo)** 或 **Southeast Asia (Singapore)**，离国内近
   - 点 **Create new project**，等 1～2 分钟。
3. 左侧菜单点 **SQL Editor** → **New query**。
4. 把上面「数据库脚本」整段粘进去：
   - 把 `地点A…地点E` 换成真实地点名。
   - 有名单的话，把 `-- insert into roster` 那几行前面的 `--` 去掉，改成真实学号和姓名，每人一行，最后一行结尾用分号 `;`，其余行用逗号。
   - 没有名单就保持注释不动，进入自填学号模式。
5. 点右下角 **Run**，看到 *Success* 即可。

### 第 2 步：拿到连接信息并填进网页
1. 左侧点 **Project Settings**（齿轮）→ **API**（新版界面可能叫 **API Keys**）。
2. 复制 **Project URL**，填到 `index.html` 的 `SUPABASE_URL`。
3. 复制 **anon public**（或 **publishable**）key，填到 `SUPABASE_KEY`。**不要用 `service_role` / `secret` key**，那个不能公开。
4. 把文件保存为 `index.html`，单独放进一个空文件夹，例如桌面上的 `vote`。

### 第 3 步：把网页放上网（Cloudflare Pages）
1. 打开 `dash.cloudflare.com`，注册登录。
2. 左侧点 **Workers & Pages** → **Create** → 选 **Pages** → **Upload assets**（直接上传）。
3. **Project name** 填 `class-trip-vote`（只能小写字母、数字、横线），点 **Create project**。
4. 把 `vote` 文件夹拖进上传框，点 **Deploy site**。
5. 部署完成后会显示链接，形如 `https://class-trip-vote.pages.dev`，这就是分享链接。

### 第 4 步：分享给同学
- 把 `https://class-trip-vote.pages.dev` 直接发到班级微信群或 QQ 群。如果微信里打不开，让同学点右上角「…」→「在浏览器打开」。
- 也可以用草料二维码（cli.im）把链接生成二维码，贴到群里或投影。
- 看实时结果：同学可以点「只看结果」。你自己想看明细（谁投了谁），在 Supabase 左侧点 **Table Editor** → `votes` 表。
- 想重新投：SQL Editor 运行 `truncate votes;`。

## 四、验收步骤

| 验收项 | 怎么测 | 预期 |
|---|---|---|
| ① 两台手机票数合并 | 手机 A 用学号 `T001`、姓名「测试甲」投地点A；手机 B（关 Wi-Fi 用流量）用 `T002`、「测试乙」投地点B | 两台手机都显示 A:1、B:1，共 2 人 |
| ② 重复被拒 | 手机 A 再用 `T001` 投一次，或用新学号但姓名仍是「测试甲」 | 红字提示「已经投过票了」，票数不变 |
| ③ 投完立刻看到 | 点「提交投票」 | 1 秒内出现条形图，之后每 5 秒自动刷新 |

测完后，在 SQL Editor 运行 `truncate votes;` 清掉测试票，再发给全班。

**补充说明：**
- 自填学号模式下，防重复靠「学号 + 姓名」两道，但同学可以随便编一个新学号和新姓名再投一次，只能靠班长人工核对 `votes` 表。想严格防刷，请提供名单，并按名单模式部署。
- 名单模式要求学号和姓名与名单完全一致，姓名里别带空格。
- 如果班里有重名的同学，姓名唯一索引会误拒其中一人。把名单里重名者改成「李明1」「李明2」即可。

你把地点名和名单发给我，我可以直接帮你生成填好的 SQL。