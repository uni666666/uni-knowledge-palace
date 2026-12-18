我这边没法替你注册账号或上线，所以下面是完整的成品：一份数据库脚本、一个网页文件和部署步骤。照着做大约 15 分钟，全程免费，不需要服务器和域名，也不用绑银行卡。

## 方案怎么防刷票

微信群里的链接谁都能转发，只靠"姓名"防刷是不可靠的，别人可以冒名投票。所以我的做法是：

- 你给每位同学生成一个专属投票码，只在私聊里发给本人。
- 每个码只能投一次，由数据库判断，改网页也绕不过。
- 数据库禁止网页直接读写票数，只允许"投票"和"看结果"两个动作。
- 没投过票的人看不到结果，投完才显示各地点票数。

## 第 1 步：建数据库（Supabase）

1. 打开 supabase.com，用邮箱或 GitHub 注册，点 **New project**。
2. 项目名随便填，设置一个数据库密码并保存好。**Region 选 Singapore 或 Tokyo**，国内访问更快。
3. 等 1～2 分钟建好后，左侧点 **SQL Editor → New query**，粘贴下面整段，点 **Run**：

```sql
create table voters (
  code text primary key default substr(md5(random()::text || clock_timestamp()::text), 1, 8),
  name text not null,
  choice int check (choice between 0 and 4),
  voted_at timestamptz
);

-- 开启行级安全且不加任何策略：网页无法直接读写这张表
alter table voters enable row level security;

-- 投票：每个码只能成功一次
create or replace function cast_vote(p_code text, p_choice int)
returns text language plpgsql security definer set search_path = public as $$
declare n int;
begin
  if p_choice is null or p_choice < 0 or p_choice > 4 then
    return 'bad_choice';
  end if;
  update voters set choice = p_choice, voted_at = now()
   where code = lower(trim(p_code)) and choice is null;
  get diagnostics n = row_count;
  if n = 1 then return 'ok'; end if;
  if exists (select 1 from voters where code = lower(trim(p_code))) then
    return 'already';
  end if;
  return 'invalid';
end $$;

-- 看结果：只有已投过票的码才能看
create or replace function get_results(p_code text)
returns table(opt int, cnt bigint) language plpgsql security definer set search_path = public as $$
begin
  if not exists (select 1 from voters where code = lower(trim(p_code)) and voted_at is not null) then
    raise exception 'not_voted';
  end if;
  return query
    select v.choice, count(*) from voters v where v.choice is not null group by v.choice;
end $$;

grant execute on function cast_vote(text, int) to anon;
grant execute on function get_results(text) to anon;
```

看到 "Success" 就行。

## 第 2 步：录入全班名单，生成投票码

新建一个 query，把名字换成你们班的真实名单（逗号分隔，每个名字一组括号），点 Run：

```sql
insert into voters(name) values
('张三'),('李四'),('王五');
```

然后运行下面这句，查看每个人的投票码：

```sql
select name, code from voters order by name;
```

把结果复制出来，**私聊发给每位同学**（发到群里就等于没防刷了）。

## 第 3 步：拿到两个值

在 Supabase 左侧 **Project Settings → API**（或 Connect 按钮）里复制：

- **Project URL**，形如 `https://xxxx.supabase.co`
- **Publishable key**（旧版叫 anon public key）

这两个值公开在网页里是安全的，因为第 1 步的权限已经锁死了。**千万不要用 `service_role` / secret key**，那个能绕过所有限制。

## 第 4 步：网页文件

新建一个文件夹，里面放一个文件，命名为 `index.html`，内容如下。只需要改最上面标了"改这里"的三处：

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>毕业旅行投票</title>
<style>
  * { box-sizing: border-box; }
  body { font-family: -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif; background:#f4f6fa; margin:0; padding:16px; color:#222; }
  .box { max-width:480px; margin:0 auto; background:#fff; border-radius:14px; padding:22px; box-shadow:0 2px 10px rgba(0,0,0,.08); }
  h1 { font-size:21px; text-align:center; margin:0 0 16px; }
  label.opt { display:flex; align-items:center; gap:10px; padding:14px; margin:8px 0; border:1px solid #ddd; border-radius:10px; font-size:17px; }
  label.opt:has(input:checked) { border-color:#3b6cf6; background:#eef3ff; }
  input[type=text] { width:100%; padding:12px; margin-top:8px; border:1px solid #ddd; border-radius:10px; font-size:16px; }
  button { width:100%; padding:13px; margin-top:14px; background:#3b6cf6; color:#fff; border:0; border-radius:10px; font-size:17px; }
  button:disabled { background:#9db3f5; }
  button.ghost { background:#fff; color:#3b6cf6; border:1px solid #3b6cf6; }
  .bar-row { margin:14px 0; font-size:16px; }
  .bar { background:#e6ebf5; border-radius:6px; overflow:hidden; height:24px; margin-top:4px; }
  .bar div { background:#3b6cf6; height:100%; color:#fff; font-size:12px; line-height:24px; padding-left:6px; white-space:nowrap; min-width:2px; }
  .bar-row.top .bar div { background:#f59e0b; }
  #msg { text-align:center; min-height:22px; margin-top:10px; color:#d33; }
  #msg.ok { color:#2a9d4b; }
  .hide { display:none; }
</style>
</head>
<body>
<div class="box">
  <h1>🎒 毕业旅行去哪儿？</h1>

  <div id="formArea">
    <div id="options"></div>
    <input type="text" id="code" placeholder="请输入班长私发给你的投票码" autocomplete="off" autocapitalize="off">
    <button id="btn" onclick="submitVote()">提交投票</button>
  </div>

  <div id="msg"></div>

  <div id="resultArea" class="hide">
    <h2 style="font-size:18px;margin-bottom:0">当前结果</h2>
    <div id="results"></div>
    <button class="ghost" onclick="showResults()">刷新结果</button>
  </div>
</div>

<script>
  // ===== 改这里 1：Supabase 的网址和 key =====
  const SUPABASE_URL = "https://你的项目.supabase.co";
  const SUPABASE_KEY = "你的 publishable key";
  // ===== 改这里 2：5 个候选地点（数量必须是 5 个）=====
  const places = ["三亚", "成都", "厦门", "西安", "青岛"];

  const $ = id => document.getElementById(id);

  async function rpc(fn, args) {
    const r = await fetch(SUPABASE_URL + "/rest/v1/rpc/" + fn, {
      method: "POST",
      headers: { "apikey": SUPABASE_KEY, "Content-Type": "application/json" },
      body: JSON.stringify(args)
    });
    if (!r.ok) throw new Error(await r.text());
    return r.json();
  }

  function getCode() { return $("code").value.trim().toLowerCase(); }
  function setMsg(t, ok) { $("msg").textContent = t; $("msg").className = ok ? "ok" : ""; }

  function renderOptions() {
    $("options").innerHTML = places.map((p, i) =>
      `<label class="opt"><input type="radio" name="place" value="${i}"> ${p}</label>`).join("");
  }

  async function showResults() {
    const code = getCode();
    try {
      const rows = await rpc("get_results", { p_code: code });
      const counts = places.map(() => 0);
      rows.forEach(r => { counts[r.opt] = Number(r.cnt); });
      const total = counts.reduce((a, b) => a + b, 0);
      const max = Math.max(...counts);
      $("results").innerHTML = places.map((p, i) => {
        const pct = total ? Math.round(counts[i] / total * 100) : 0;
        const top = max > 0 && counts[i] === max ? " top" : "";
        return `<div class="bar-row${top}">${p}：${counts[i]} 票
          <div class="bar"><div style="width:${pct}%">${pct}%</div></div></div>`;
      }).join("") + `<div style="text-align:center;color:#888">共 ${total} 人已投票</div>`;
      $("formArea").classList.add("hide");
      $("resultArea").classList.remove("hide");
    } catch (e) {
      setMsg("暂时无法获取结果，请稍后再试", false);
    }
  }

  async function submitVote() {
    const code = getCode();
    const sel = document.querySelector('input[name="place"]:checked');
    if (!sel) { setMsg("请先选择一个地点", false); return; }
    if (!code) { setMsg("请输入你的投票码", false); return; }
    $("btn").disabled = true;
    setMsg("提交中…", true);
    try {
      const res = await rpc("cast_vote", { p_code: code, p_choice: Number(sel.value) });
      if (res === "ok" || res === "already") {
        localStorage.setItem("vote_code", code);
        setMsg(res === "ok" ? "投票成功，谢谢！" : "你已经投过票了，不能重复投", res === "ok");
        await showResults();
      } else if (res === "invalid") {
        setMsg("投票码不正确，请核对后再试", false);
      } else {
        setMsg("提交失败，请重试", false);
      }
    } catch (e) {
      setMsg("网络出错了，请换个网络或稍后重试", false);
    }
    $("btn").disabled = false;
  }

  // 启动：支持 ?c=投票码 的专属链接，或使用上次保存的码；已投过则直接看结果
  (async function init() {
    renderOptions();
    const fromUrl = new URLSearchParams(location.search).get("c");
    const saved = fromUrl || localStorage.getItem("vote_code") || "";
    if (saved) {
      $("code").value = saved;
      await showResults();
      if (!$("resultArea").classList.contains("hide")) setMsg("你已经投过票了", true);
      else setMsg("", false);
    }
  })();
</script>
</body>
</html>
```

## 第 5 步：免费发布成网址（Cloudflare Pages）

1. 注册 dash.cloudflare.com，只需邮箱，不用绑卡。
2. 进入 **Workers & Pages → Create → Pages → Upload assets**。
3. 项目名随便起，比如 `class-trip`，把装着 `index.html` 的文件夹拖进去，点 Deploy。
4. 得到一个网址，形如 `https://class-trip.pages.dev`。

备选：用 Netlify 的 app.netlify.com/drop，同样是把文件夹拖进去就生成网址。

## 第 6 步：发给同学

**更省事的做法是发专属链接。** 同学点开就自动带好投票码，不用输入。回到 Supabase 运行下面这句（换成你的真实网址），把结果私发给每个人：

```sql
select name, 'https://class-trip.pages.dev/?c=' || code as link from voters order by name;
```

不想一个个发的话，也可以在群里只发网址，再私发各人的投票码。

## 正式发布前请先测试

1. 用自己的码在手机上投一票，再投一次，确认提示"已经投过票"。
2. 用微信打开链接，分别试 Wi-Fi 和流量。
3. 测试完清空测试数据：
   ```sql
   update voters set choice = null, voted_at = null;
   ```

## 需要提前知道的几点

- **国内访问**：Supabase 和 Cloudflare 的服务器都在境外，多数情况下能正常打开，但个别网络可能偏慢。所以一定要用同学的真实手机测一下。
- **微信拦截**：如果微信提示链接有风险，让同学点右上角"在浏览器打开"，或者把网址做成二维码再发。
- **休眠**：Supabase 免费项目一周没人访问会暂停，投票期间不会有问题。若暂停了，在后台点 Restore 即可。
- **匿名性**：你在 Supabase 后台能看到每个人投了谁。如果想对同学保证匿名，别去翻那张表。
- **改候选地点数量**：现在固定是 5 个。要改的话，SQL 里的 `between 0 and 4` 和 `p_choice > 4` 也要跟着改（数量减 1）。

如果中间哪一步卡住了，把报错或截图描述发给我，我帮你排查。