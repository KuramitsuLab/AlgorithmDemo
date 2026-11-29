#!/usr/bin/env python3
"""日本語 WordNet (wnjpn.db) から docs/data/wnjpn.js を生成する。

使い方: python3 scripts/make_wn_data.py [wnjpn.db のパス]
  db が無ければ http://compling.hss.ntu.edu.sg/wnja/ の配布物（GitHub release）から取得する。
出力: window.WNJPN = {s:[synset...]}
  synset = [pos, 日本語語, 英語語, 日本語定義, 英語定義(日本語定義が無いときだけ), 例文(日), 上位[idx], その他関係[[link,idx]...]]
  サイズ削減のため、逆向きの関係（hypo/hasi/mprt/mmem/msub/dmtc/dmtr/dmtu）と見出し語の索引は収録しない。
  wn.html が読み込み時に、正方向の関係と日本語語から復元する。
日本語の語を1つ以上持つ名詞 synset だけを収録する（関係先もその範囲内のみ。動詞・形容詞・副詞は対象外）。

併せて docs/data/wn_tree.js（ゲーム用の軽量版：名詞のみ）も出力する。
  window.WNTREE = {s:[[日本語語[], 親[idx], (日本語が無いときだけ)英語名[]]...]}  親 = 上位語(hype) + 個別例の上位(inst)
  idx は名詞 synset（日本語を持つ名詞とその全祖先）だけで振り直した番号。定義・例文などは含まない。
"""
import gzip, json, os, shutil, sqlite3, sys, urllib.request
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'docs', 'data', 'wnjpn.js')
OUT_TREE = os.path.join(HERE, '..', 'docs', 'data', 'wn_tree.js')
# 逆向きの関係（正方向から復元できる）。hype は別枠、hypo も復元対象
DROP = {'hype', 'hypo', 'hasi', 'mprt', 'mmem', 'msub', 'dmtc', 'dmtr', 'dmtu'}
URL = 'https://github.com/bond-lab/wnja/releases/download/v1.1/wnjpn.db.gz'

def get_db():
    if len(sys.argv) > 1:
        return sys.argv[1]
    p = os.path.join(HERE, 'wnjpn.db')
    if not os.path.exists(p):
        print('downloading', URL)
        gz = p + '.gz'
        urllib.request.urlretrieve(URL, gz)
        with gzip.open(gz) as f, open(p, 'wb') as g:
            shutil.copyfileobj(f, g)
        os.remove(gz)
    return p

def main():
    db = sqlite3.connect(get_db())
    q = lambda sql: db.execute(sql).fetchall()

    # synset ごとの語（sense の出現順 = 頻度順に近い）
    words = {'jpn': defaultdict(list), 'eng': defaultdict(list)}
    for syn, lang, lemma in q("select s.synset, s.lang, w.lemma from sense s join word w using(wordid) order by s.rowid"):
        if lemma not in words[lang][syn]:
            words[lang][syn].append(lemma)
    pos = dict(q("select synset, pos from synset"))
    ids = [s for s in sorted(words['jpn']) if pos[s] == 'n']   # 日本語の語を持つ「名詞」synset（動詞・形容詞・副詞は収録しない）
    idx = {s: i for i, s in enumerate(ids)}

    defs = {'jpn': defaultdict(list), 'eng': defaultdict(list)}
    for syn, lang, d, sid in q("select synset, lang, def, sid from synset_def where lang in ('jpn','eng') order by synset, cast(sid as integer)"):
        defs[lang][syn].append(d)
    exs = {'jpn': defaultdict(list), 'eng': defaultdict(list)}
    for syn, lang, d, sid in q("select synset, lang, def, sid from synset_ex where lang in ('jpn','eng') order by synset, cast(sid as integer)"):
        exs[lang][syn].append(d)

    rel = defaultdict(lambda: defaultdict(list))
    for a, b, link in q("select synset1, synset2, link from synlink"):
        if a in idx and b in idx:
            rel[a][link].append(idx[b])

    S = []
    for syn in ids:
        r = rel[syn]
        other = [[k, v] for k, v in sorted(r.items()) if k not in DROP]
        S.append([
            pos[syn],
            words['jpn'][syn],
            words['eng'].get(syn, []),
            '；'.join(defs['jpn'].get(syn, [])),
            '' if defs['jpn'].get(syn) else '; '.join(defs['eng'].get(syn, [])),
            exs['jpn'].get(syn, []),
            r.get('hype', []),
            other,
        ])

    data = {'s': S}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write('window.WNJPN=')
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
        f.write(';\n')
    # ゲーム用の軽量版（名詞のみ）。日本語の無い祖先（feline 等）も、家系図が途切れないよう英語名で残す
    par = defaultdict(list)
    for a_, b_, link in q("select synset1, synset2, link from synlink where link in ('hype','inst')"):
        if pos.get(a_) == 'n' and pos.get(b_) == 'n':
            par[a_].append(b_)
    keep, stack = set(), [syn for syn in ids if pos[syn] == 'n']
    while stack:
        x = stack.pop()
        if x in keep:
            continue
        keep.add(x)
        stack.extend(par[x])
    nouns = sorted(keep)
    nidx = {syn: k for k, syn in enumerate(nouns)}
    T = []
    for syn in nouns:
        ja = words['jpn'].get(syn, [])
        row = [ja, sorted({nidx[x] for x in par[syn]})]
        if not ja:
            row.append(words['eng'].get(syn, [])[:3])   # 日本語が無いときだけ英語名
        T.append(row)
    with open(OUT_TREE, 'w', encoding='utf-8') as f:
        f.write('window.WNTREE=')
        json.dump({'s': T}, f, ensure_ascii=False, separators=(',', ':'))
        f.write(';\n')
    print(len(T), 'noun synsets (tree),', os.path.getsize(OUT_TREE) // 1024, 'KB')
    print(len(S), 'synsets,', os.path.getsize(OUT) // 1024, 'KB')

main()
