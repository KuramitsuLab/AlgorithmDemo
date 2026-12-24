#!/usr/bin/env python3
"""docs/*.html に OGP タグを入れ、サムネイル docs/img/X.png（1200x630）を Chrome ヘッドレスで撮影する。

撮影方法: 一時コピーの </body> 直前に教材ごとの JS（ADVANCE）を差し込んで「少し進めた状態」にし、
ページ全体を縦長ウィンドウで撮ってから、.layout（なければ .stage）の上端から 1200x630 を切り出す。
→ ヘッダ・設定バー・再生ボタンが写らない。

使い方: python3 scripts/make_ogp.py [X ...] [--force]
  --force : og:image が既にあるページも画像を撮り直す（タグは重複して入れない）
"""
import html, re, subprocess, sys, tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
DOCS, IMG = ROOT / "docs", ROOT / "docs" / "img"
BASE = "https://kuramitsulab.github.io/AlgorithmDemo"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SKIP = {"gcd"}  # 未公開・作業中
W, H = 1200, 630

def fr(f):  # frames[] の f 割の位置へ
    return f"stop();goTo(Math.floor(frames.length*{f}));"

# 教材ごとの「少し進めた状態」にする JS。anchor を 0 にすると切り出さず先頭から撮る。
ADVANCE = {
    "sort": fr(0.45), "maze": fr(0.5), "bpe": fr(0.1), "sieve": fr(0.35),
    "beam": fr(0.5), "grad": fr(0.4), "jug": fr(0.4), "markov": fr(0.3), "ngram": "stop();goTo(14);",
    "mnist": fr(0.5), "nw": fr(0.5), "nw2": fr(0.5), "recommend": fr(0.5),
    "euclid": "document.querySelector('button[data-v=rect]').click();stop();goTo(2);",
    "bucket": "[2,6,2,6,3,6].forEach(apply);",
    "root": "hideTip();stop();goTo(4);",
    "bmi": "hideTip();setModel('nn');stop();goTo(Math.floor(frames.length*0.4));",
    "bsearch": "secret=37;[50,25,31].forEach(function(g){document.getElementById('guess').value=g;doGuess();});",
    "monte": "stop();var s=document.getElementById('nmax');s.value='10000';"
             "s.dispatchEvent(new Event('change'));stop();goTo(2000);",
    "ttt": "onCell(4);stop();goTo(Math.floor(frames.length*0.5));",
    "othello": "human=0;for(var k=0;k<4;k++){place(legal(pos,turn)[0]);}human=B;stop();"
               "onCell(legal(pos,turn)[0]);stop();goTo(Math.floor(frames.length*0.5));",
    "hanoi": "goTab('viz');goTo(Math.floor(frames.length*0.4));",
    "logic": "select('xor');Object.keys(state).slice(0,1).forEach(toggle);",
    "adder": "select('full');Object.keys(state).slice(0,2).forEach(toggle);",
    "tm": "['inc','inc','inc','write','right','inc','inc','write','right'].forEach(function(o){"
          "document.querySelector('[data-op='+o+']').click();});",
    "gpa": "",
    "sat": "hideTip();setProblem('k4');setAlg('bt');stop();goTo(Math.floor(frames.length*0.5));"
           "document.getElementById('clauses').parentNode.style.display='none';",
    "prop": "tipOn=false;op='→';p2=true;q2=false;render2();",
    # cooc：ランキングを7行に絞って、下の②③（地図）まで入れる
    "cooc": "document.querySelectorAll('#rank .row').forEach(function(r,i){if(i>6)r.style.display='none'});"
            "document.querySelectorAll('.grid > .card.full .note')[1].style.display='none';",
    "eliza": "send('数学が苦手です');send('部活と両立できるか不安です');",
    # embed：モデルはネット経由で非同期のため、撮影用にグループごとにまとまるダミーのベクトルを差し込む。
    # 描画後にレイアウトが確定するので、切り出し位置 Y は embedAll() 完了後に測り直す。
    "embed": "var _r=1;function rnd(){_r=(_r*16807)%2147483647;return _r/2147483647-.5}"
             "var _c={};pipe=async function(l){var it=parse(),g={};it.forEach(function(x){g[x.t]=x.g});"
             "return{tolist:function(){return l.map(function(t){var k=g[t.replace(/^[^:]*: /,'')]||'-';"
             "if(!_c[k]){_c[k]=[];for(var i=0;i<256;i++)_c[k].push(rnd()*2)}"
             "var v=_c[k].map(function(c){return c+rnd()*2.6}),n=Math.sqrt(v.reduce(function(a,b){return a+b*b},0));"
             "return v.map(function(c){return c/n})})}}};"
             "$('loadBtn').textContent='読み込み済み ✓';"
             "embedAll().then(function(){selA=1;selB=2;renderAll();var e=document.querySelector('#map');"
             "document.title='Y='+Math.round(e.getBoundingClientRect().top+scrollY)});",
    # llmppl：モデルはネット経由なので、実測した値（Qwen3-0.6B q8）を差し込む
    "llmppl": "function G(a){return a.map(function(x,i){var p=Math.pow(2,-x[1]);return{a:i,b:i+1,text:x[0],bits:x[1],p:p,rank:12,first:x[0],top:[{t:'の',p:.23},{t:'大',p:.05},{t:'市',p:.04},{t:'は',p:.01},{t:' ',p:.01}]}})}function R(t,a,pp){var g=G(a),m=g.reduce(function(s,x){return s+x.bits},0)/g.length;return{text:t,n:g.length,groups:g,ppl:pp,bits:m}}results=[R('今日は天気がいいので、公園へ散歩に行きました。',[['今日は',16.7],['天',8.5],['気が',9.1],['いい',2.5],['ので',4.6],['、',1.1],['公園',11.7],['へ',4.5],['散',11.8],['歩',.2],['に行',4.3],['きました',3.3],['。',1.1]],69.3),R('今日は公園がいいので、天気へ散歩に行きました。',[['今日は',16.7],['公園',15.8],['が',7.3],['いい',7.8],['ので',4.7],['、',.2],['天',8.8],['気',.6],['へ',12.8],['散',20.4],['歩',4.4],['に行',7.2],['きました',8.6],['。',2.7]],350.4),R('あいうえおかきくけこさしすせそ',[['あ',19.4],['いう',20.6],['え',7.8],['おか',16.9],['き',7.9],['く',8.7],['け',9.7],['こ',10.5],['さ',10.2],['し',7],['す',7.7],['せ',11.9],['そ',8.7]],2505.7),R('はい、はい、はい、はい、はい、はい、はい、はい、',[['はい',14],['、',3],['はい',3],['、',.3],['はい',.2],['、',.1],['はい',.1],['、',.1],['はい',.1],['、',.1]],3.8)];sel=0;selTok=6;render();document.title='Y='+Math.round(document.querySelector('.scale').getBoundingClientRect().top+scrollY);",
    # llmtoken：トークナイザーはネット経由なので、実測した区切り（Qwen3 の語彙）を差し込む
    "llmtoken": "var D={\"今日は天気がいいので、公園へ散歩に行きました。\\nトークナイザーは文を小さな部品に分けます。\":[[133165,\"ä»ĬæĹ¥ãģ¯\"],[35727,\"å¤©\"],[129486,\"æ°ĹãģĮ\"],[126224,\"ãģĦãģĦ\"],[124378,\"ãģ®ãģ§\"],[5373,\"ãĢģ\"],[117051,\"åħ¬åľĴ\"],[126263,\"ãģ¸\"],[99632,\"æķ£\"],[143852,\"æŃ©\"],[126059,\"ãģ«è¡Į\"],[126438,\"ãģįãģ¾ãģĹãģŁ\"],[8997,\"ãĢĤĊ\"],[137084,\"ãĥĪãĥ¼\"],[28120,\"ãĤ¯\"],[136766,\"ãĥĬãĤ¤\"],[133659,\"ãĤ¶ãĥ¼\"],[15322,\"ãģ¯\"],[16744,\"æĸĩ\"],[29412,\"ãĤĴ\"],[138444,\"å°ıãģķãģª\"],[32948,\"éĥ¨\"],[24442,\"åĵģ\"],[19655,\"ãģ«\"],[137996,\"åĪĨãģĳ\"],[32441,\"ãģ¾ãģĻ\"],[1773,\"ãĢĤ\"]],\"The weather was nice today, so I went for a walk in the park.\":[[785,\"The\"],[9104,\"Ġweather\"],[572,\"Ġwas\"],[6419,\"Ġnice\"],[3351,\"Ġtoday\"],[11,\",\"],[773,\"Ġso\"],[358,\"ĠI\"],[3937,\"Ġwent\"],[369,\"Ġfor\"],[264,\"Ġa\"],[4227,\"Ġwalk\"],[304,\"Ġin\"],[279,\"Ġthe\"],[6118,\"Ġpark\"],[13,\".\"]],\"今天天气很好，所以我去公园散步了。\":[[100644,\"ä»Ĭå¤©\"],[104307,\"å¤©æ°Ķ\"],[101243,\"å¾Īå¥½\"],[3837,\"ï¼Į\"],[107020,\"æīĢä»¥æĪĳ\"],[85336,\"åİ»\"],[102077,\"åħ¬åĽŃ\"],[111261,\"æķ£æŃ¥\"],[34187,\"äºĨ\"],[1773,\"ãĢĤ\"]],\"오늘은 날씨가 좋아서 공원에 산책하러 갔어요.\":[[57268,\"ìĺ¤\"],[127478,\"ëĬĺ\"],[33704,\"ìĿĢ\"],[37195,\"ĠëĤ\"],[254,\"ł\"],[135562,\"ìĶ¨\"],[19969,\"ê°Ģ\"],[138779,\"Ġì¢ĭìķĦ\"],[26698,\"ìĦľ\"],[125466,\"Ġê³µ\"],[54321,\"ìĽĲ\"],[19391,\"ìĹĲ\"],[127165,\"ĠìĤ\"],[108,\"°\"],[126712,\"ì±ħ\"],[16186,\"íķĺ\"],[60294,\"ëŁ¬\"],[16778,\"Ġê°\"],[242,\"Ķ\"],[131355,\"ìĸ´ìļĶ\"],[13,\".\"]],\"今日は天気がいいので、公園へ散歩に行きました。\":[[133165,\"ä»ĬæĹ¥ãģ¯\"],[35727,\"å¤©\"],[129486,\"æ°ĹãģĮ\"],[126224,\"ãģĦãģĦ\"],[124378,\"ãģ®ãģ§\"],[5373,\"ãĢģ\"],[117051,\"åħ¬åľĴ\"],[126263,\"ãģ¸\"],[99632,\"æķ£\"],[143852,\"æŃ©\"],[126059,\"ãģ«è¡Į\"],[126438,\"ãģįãģ¾ãģĹãģŁ\"],[1773,\"ãĢĤ\"]]};tokenize=function(t){return D[t].map(function(x){return{id:x[0],raw:x[1],bytes:rawBytes(x[1]),sp:x[0]>=151643}})};ready=true;render();renderLangs();showNote(true);document.title='Y='+Math.round(document.querySelector('.step:nth-child(2)').getBoundingClientRect().top+scrollY);",
    # llmembed：トークナイザーと表の取得はネット経由なので、同じ構造のダミーのベクトルを差し込む（模様は乱数）
    "llmembed": "var _r=1;function R(){_r=(_r*16807)%2147483647;return _r/2147483647-.5}var SENT=[[133165, \"今日は\"], [35727, \"天\"], [129486, \"気が\"], [126224, \"いい\"], [124378, \"ので\"], [5373, \"、\"], [117051, \"公園\"], [126263, \"へ\"], [99632, \"散\"], [143852, \"歩\"], [126059, \"に行\"], [126438, \"きました\"], [1773, \"。\"]];tokenize=function(t){if(t===PRESETS.ja)return SENT.map(function(x){return{id:x[0],txt:x[1],whole:true,bytes:[],sp:false}});return[]};getRow=async function(id){if(rowCache.has(id))return rowCache.get(id);var v=new Float32Array(1024);for(var i=0;i<1024;i++)v[i]=R()*.07;rowCache.set(id,v);return v};ready=true;$('txt').value=PRESETS.ja;sel=6;run().then(function(){cl=4;renderCtx();document.title='Y='+Math.round(document.querySelector('.step:nth-child(5)').getBoundingClientRect().top+scrollY)});",
    # llmnext：モデルは取得しない。「雪がとけると、」の最初の候補（Qwen3-0.6B q8 の実測値）を差し込む
    "llmnext": "model={};steps=[{logits:null}];promptText='雪がとけると、';path=[];candList=function(){var L=[[\"その\", 4.9], [\"人々\", 2.0], [\"お\", 1.4], [\"や\", 1.3], [\"この\", 0.9], [\"天\", 0.9], [\"街\", 0.9], [\"心\", 0.8], [\"夜\", 0.7], [\"一\", 0.7]];return{list:L.map(function(x,i){return{id:i,t:x[0],p:x[1]/100}}),other:.856}};render();document.title='Y='+Math.round(document.querySelector('.step:nth-child(3)').getBoundingClientRect().top+scrollY);",
    # llmchat：モデルは取得しない。チャット（②）タブに、履歴を覚えているように見える会話の例（UI 見本）を差し込む
    "llmchat": "tab(2);hist=[{role:'user',content:'私の名前は太郎です。覚えておいてください。'},{role:'assistant',content:'はい、覚えました。太郎さん、よろしくお願いします。'},{role:'user',content:'私の名前は何ですか？'},{role:'assistant',content:'あなたの名前は太郎さんです。'}];renderChat();var T='';hist.forEach(function(m){T+='<|im_start|>'+m.role+'\\n'+m.content+'<|im_end|>\\n'});document.getElementById('tpl2').textContent=T+'<|im_start|>assistant\\n<think>\\n\\n</think>\\n\\n';document.title='Y='+Math.round(document.querySelector('.warn').getBoundingClientRect().top+scrollY);",
    # llmattn：データは docs/data/llmattn.js（事前計算済み）。吹き出しだけ消して、既定の見どころ（第21層・ヘッド14）を撮る
    "llmattn": "document.getElementById('tipOk').click();document.title='Y='+Math.round(document.querySelector('.step:nth-child(2)').getBoundingClientRect().top+scrollY);",
    # detectppl：モデルは取得しない。サンプル「Qwen3 が書いた作文」の実測値（分布の形は近似）を差し込む
    "detectppl": "var _r=7;function R(){_r=(_r*16807)%2147483647;return _r/2147483647}var N=167,lp=-Math.log(6.24)*N,mu=lp-4.49*28.5,sims=new Float64Array(1000).map(function(){return mu+28.5*Math.sqrt(-2*Math.log(R()))*Math.cos(6.2832*R())});last={N:N,ppl:6.24,curv:4.49,burst:0.21,nsent:5,lp:lp,sims:sims,groups:[],cut:false};$('oBurst').checked=false;$('oCurve').checked=true;render();document.title='Y='+Math.round(document.getElementById('result').getBoundingClientRect().top+scrollY);",
    # WordNet 系（データ読み込み後に init() が走り終えた状態で実行される）
    "wn": "render('犬');",
    "wnlca": "go('口紅 鉛筆',true);",
    "wnsugoroku": "go('猫 犬',true);stop();goTo(2);",
    "wnsunburst": "var id=W['犬'][0];selected=id;hl=new Set(pathOf(id));zoomTo(pathOf(id)[N[id].d-3],true);"
                  "document.getElementById('cv').style.width='600px';resize();",
}
ANCHOR_SEL = {"detectppl": "#result", "prop": "#s2", "cooc": ".grid", "embed": "#map", "llmppl": ".scale", "llmtoken": ".step:nth-child(2)", "llmembed": ".step:nth-child(5)", "llmnext": ".step:nth-child(3)", "llmattn": ".step:nth-child(2)", "llmchat": ".warn", "hanoi": "#modeViz .layout", "wnlca": "#out .res", "wnsugoroku": "#out"}   # 既定は .layout / .stage 以外を基準にしたい教材
MARGIN = {"detectppl": 4, "cooc": 4, "eliza": 3, "embed": 128, "llmppl": 4, "llmtoken": 4, "llmembed": 4, "llmnext": 4, "llmattn": 4, "llmchat": 4, "hanoi": -4, "wnsunburst": 4}   # 切り出し位置の余白（既定 12px）
EXTRA = {"sat": 80}   # 撮影ウィンドウを切り出しより高くする（最下端の右側が白く抜ける描画不具合の回避）
ANCHOR_TOP = {"logic", "adder", "tm"}   # 再生ボタンが無い対話型：先頭から撮る

def chrome(*args):
    return subprocess.run([CHROME, "--headless", "--disable-gpu", "--hide-scrollbars",
                           "--virtual-time-budget=3000", *args], capture_output=True, text=True)

def shoot(name):
    IMG.mkdir(exist_ok=True)
    src = (DOCS / f"{name}.html").read_text(encoding="utf-8")
    js = ADVANCE.get(name, "")
    sel = ANCHOR_SEL.get(name)
    q = f"document.querySelector('{sel}')" if sel else "(document.querySelector('.layout')||document.querySelector('.stage'))"
    probe = (f"var e={q};"
             "document.title='Y='+Math.round(e?e.getBoundingClientRect().top+scrollY:0);")
    with tempfile.TemporaryDirectory() as d:
        tmp = Path(d) / f"{name}.html"
        # 一時フォルダには data/ が無いので、外出しデータ（wn 系の data/*.js）は元の場所の絶対パスで読む
        src_abs = src.replace('src="data/', f'src="file://{DOCS}/data/')
        tmp.write_text(src_abs.replace("</body>", f"<script>{js}{probe}</script></body>"), encoding="utf-8")
        y = 0
        if name not in ANCHOR_TOP:
            out = chrome(f"--window-size={W},{H}", "--dump-dom", f"file://{tmp}").stdout
            m = re.search(r"<title>Y=(\d+)", out)
            y = max(0, int(m.group(1)) - MARGIN.get(name, 12)) if m else 0
        full = Path(d) / "full.png"
        chrome(f"--window-size={W},{y + H + EXTRA.get(name, 0)}", f"--screenshot={full}", f"file://{tmp}")
        Image.open(full).crop((0, y, W, y + H)).save(IMG / f"{name}.png")

def tags(name, title):
    parts = re.split(r"\s*—\s*", title, maxsplit=1)
    t, d = parts[0], (parts[1] if len(parts) > 1 else parts[0])
    e = lambda s: html.escape(s, quote=True)
    return (f'<meta name="description" content="{e(title)}">\n'
            f'<meta property="og:type" content="website">\n'
            f'<meta property="og:title" content="{e(t)}">\n'
            f'<meta property="og:description" content="{e(d)}">\n'
            f'<meta property="og:url" content="{BASE}/{name}.html">\n'
            f'<meta property="og:image" content="{BASE}/img/{name}.png">\n'
            f'<meta property="og:image:width" content="{W}">\n'
            f'<meta property="og:image:height" content="{H}">\n'
            f'<meta name="twitter:card" content="summary_large_image">')

def main():
    force = "--force" in sys.argv
    names = [a for a in sys.argv[1:] if not a.startswith("--")] or \
            sorted(p.stem for p in DOCS.glob("*.html") if p.stem not in SKIP)
    for n in names:
        p = DOCS / f"{n}.html"
        s = p.read_text(encoding="utf-8")
        if "og:image" in s and not force:
            print(f"skip {n}"); continue
        if "og:image" not in s:
            m = re.search(r"<title>(.*?)</title>", s, re.S)
            p.write_text(s[:m.end()] + "\n" + tags(n, html.unescape(m.group(1).strip())) + s[m.end():],
                         encoding="utf-8")
        shoot(n); print(f"ok   {n}")

main()
