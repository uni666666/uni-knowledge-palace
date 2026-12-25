我参考了：这次对话里的定稿提示词和你的回答，没找到旧资料库。
下面的代码我没法实际运行，没有实测，请按最后的验收三条自己测一遍。

## 一、整体做法（用的行话）

| 部分 | 用什么 | 说明 |
|---|---|---|
| 网页托管 | Netlify Drop 或 GitHub Pages | 免费，送你一个子网址，不用买域名（免费政策需核实） |
| 存票 | Firebase Firestore（云数据库） | 免费额度，全班用够了（需核实） |
| 一人一票 | 一次性口令 + 安全规则（后端校验） | 规则在云端，改网页代码也绕不过 |
| 匿名 | 票里只存「选了第几项」 | 你发口令时别记谁拿了哪个，就是匿名 |

## 二、云端安全规则
在 Firebase 的 Firestore → 规则里整段粘贴，把邮箱换成你自己的：

```
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    match /codes/{code} {
      allow read, write: if request.auth != null
        && request.auth.token.email == "[补充：班长邮箱]";
    }
    match /votes/{code} {
      allow read: if true;
      allow create: if exists(/databases/$(database)/documents/codes/$(code))
        && request.resource.data.keys().hasOnly(['choice'])
        && request.resource.data.choice is int
        && request.resource.data.choice >= 0
        && request.resource.data.choice < 5;
      allow update, delete: if false;
    }
  }
}
```

## 三、网页文件
存成 `index.html`：

```html
<!doctype html>
<html lang="zh">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>毕业旅行投票</title>
<style>
body{font-family:system-ui,sans-serif;max-width:480px;margin:0 auto;padding:16px;background:#f5f7fa;color:#222}
h1{font-size:22px;text-align:center}
.card{background:#fff;border-radius:12px;padding:16px;margin:12px 0;box-shadow:0 1px 4px #0001}
label.opt{display:block;padding:12px;border:2px solid #e3e6ea;border-radius:10px;margin:8px 0}
label.opt:has(input:checked){border-color:#3b82f6;background:#eff6ff}
input[type=text],input[type=email],input[type=password],input[type=number]{width:100%;padding:12px;font-size:16px;box-sizing:border-box;margin:6px 0;border:1px solid #ccc;border-radius:8px}
button{width:100%;padding:12px;font-size:16px;border:0;border-radius:10px;background:#3b82f6;color:#fff;margin-top:8px}
button:disabled{background:#9ca3af}
.bar{background:#e5e7eb;border-radius:6px;height:22px;margin:4px 0 12px}
.bar>div{background:#3b82f6;height:100%;border-radius:6px;color:#fff;font-size:12px;line-height:22px;padding-left:6px;box-sizing:border-box;white-space:nowrap}
.msg{color:#d33;min-height:1.2em}
pre{white-space:pre-wrap;word-break:break-all}
</style>
</head>
<body>
<h1>🎓 毕业旅行投票</h1>

<div id="voteView">
  <div class="card" id="formCard">
    <div id="opts"></div>
    <input id="code" type="text" placeholder="输入你的口令（6位）" autocomplete="off">
    <button id="submit">提交投票</button>
    <div class="msg" id="msg"></div>
  </div>
  <div class="card" id="resCard" hidden>
    <h3>当前结果（共 <span id="total">0</span> 票）</h3>
    <div id="bars"></div>
  </div>
</div>

<div id="adminView" hidden>
  <div class="card">
    <h3>班长后台：生成口令</h3>
    <input id="em" type="email" placeholder="班长邮箱">
    <input id="pw" type="password" placeholder="密码">
    <input id="n" type="number" value="40" min="1" max="400" placeholder="生成几个口令">
    <button id="gen">登录并生成</button>
    <pre id="out"></pre>
  </div>
</div>

<script type="module">
import {initializeApp} from "https://www.gstatic.com/firebasejs/10.12.2/firebase-app.js";
import {getFirestore,doc,setDoc,collection,onSnapshot,writeBatch} from "https://www.gstatic.com/firebasejs/10.12.2/firebase-firestore.js";
import {getAuth,signInWithEmailAndPassword} from "https://www.gstatic.com/firebasejs/10.12.2/firebase-auth.js";

// [补充：把 Firebase 给你的配置粘贴到这里]
const firebaseConfig={
  apiKey:"[补充]",
  authDomain:"[补充]",
  projectId:"[补充]",
  appId:"[补充]"
};
// 占位地点，请替换（必须保持 5 个）
const PLACES=["青岛（占位）","成都（占位）","厦门（占位）","西安（占位）","大理（占位）"];

const $=id=>document.getElementById(id);
const app=initializeApp(firebaseConfig);
const db=getFirestore(app);
const auth=getAuth(app);

$("opts").innerHTML=PLACES.map((p,i)=>
  `<label class="opt"><input type="radio" name="c" value="${i}"> ${p}</label>`).join("");

let counts=PLACES.map(()=>0);
function render(){
  const t=counts.reduce((a,b)=>a+b,0);
  $("total").textContent=t;
  $("bars").innerHTML=PLACES.map((p,i)=>{
    const pc=t?Math.round(counts[i]/t*100):0;
    return `<div>${p}：${counts[i]} 票</div><div class="bar"><div style="width:${Math.max(pc,3)}%">${pc}%</div></div>`;
  }).join("");
}
function showAfterVote(){$("formCard").hidden=true;$("resCard").hidden=false}
if(localStorage.getItem("voted")==="1") showAfterVote();

onSnapshot(collection(db,"votes"),s=>{
  counts=PLACES.map(()=>0);
  s.forEach(d=>{const c=d.data().choice;if(counts[c]!==undefined)counts[c]++});
  render();
});

$("submit").onclick=async()=>{
  const r=document.querySelector('input[name=c]:checked');
  const code=$("code").value.trim().toUpperCase();
  if(!r||!code){$("msg").textContent="请选一个地点并输入口令";return}
  if(!/^[A-Z0-9]{6}$/.test(code)){$("msg").textContent="口令应为6位字母数字";return}
  $("submit").disabled=true;
  try{
    await setDoc(doc(db,"votes",code),{choice:Number(r.value)});
    localStorage.setItem("voted","1");
    showAfterVote();
  }catch(e){
    $("msg").textContent="口令无效或已被使用";
  }
  $("submit").disabled=false;
};

// 班长后台：网址后面加 #admin
if(location.hash==="#admin"){$("voteView").hidden=true;$("adminView").hidden=false}
$("gen").onclick=async()=>{
  try{
    await signInWithEmailAndPassword(auth,$("em").value,$("pw").value);
    const n=Math.min(Number($("n").value)||40,400);
    const chars="23456789ABCDEFGHJKLMNPQRSTUVWXYZ";
    const set=new Set();
    while(set.size<n){
      const a=crypto.getRandomValues(new Uint8Array(6));
      set.add([...a].map(x=>chars[x%chars.length]).join(""));
    }
    const b=writeBatch(db);
    set.forEach(c=>b.set(doc(db,"codes",c),{}));
    await b.commit();
    $("out").textContent=[...set].join("\n");
  }catch(e){
    $("out").textContent="失败："+e.message;
  }
};
</script>
</body>
</html>
```

## 四、你要做的步骤（点哪里）

1. 打开 Firebase 控制台，用 Google 账号新建项目，选免费的 Spark 方案（需核实）。
2. 左边「Firestore Database」→ 创建数据库 → 选「生产模式」，地区随便选。
3. 左边「Authentication」→ 开始 → 启用「电子邮件/密码」→ 添加用户（你的邮箱和密码，只有你用）。
4. Firestore →「规则」→ 粘贴第二部分的规则（换成你的邮箱）→ 发布。
5. 项目设置 → 「你的应用」→ 点网页图标 `</>` → 注册 → 把给你的 `firebaseConfig` 四项抄进代码。
6. 把代码存成 `index.html`，放进一个空文件夹。
7. 发布：用 Netlify Drop 把文件夹拖进去，或用 GitHub Pages，拿到网址（是否要注册账号需核实）。
8. 在网址后加 `#admin`，登录后生成口令。**一人发一个口令，别记谁拿了哪个**，这样才匿名。
9. 把网址发到群里，口令私发给每个人。

## 五、验收对照

| 验收 | 怎么测 |
|---|---|
| 两部手机合计票数一致 | 用两个口令各投一次，看两边票数是否同步 |
| 同口令第二次被拒 | 再用同一个口令提交，应提示「口令无效或已被使用」 |
| 全程免费 | 步骤中没有付费页面；额度政策以官网为准（需核实） |

## 六、两点提醒
- 「投完才能看结果」只是网页层面的显示控制，懂技术的同学理论上能提前读到票数，班级投票影响不大。
- 要换地点，只改 `PLACES` 那一行。数量固定 5 个，要改数量的话规则里的 `< 5` 也要一起改。

出了问题把报错截图或文字发我。结果出来后可以说「对账」，我帮你核对哪些行话和必须项真的做到了。