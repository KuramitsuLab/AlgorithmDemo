#!/usr/bin/env python3
"""llmembed.html ④用データ docs/data/llmembed_ctx.js を作る。

Qwen/Qwen3-Embedding-0.6B（PyTorch・float32）に例文を通し、同じトークン（同じ ID）の
各層（0=埋め込み表そのまま, 7, 14, 21, 28=最終層）での隠れ状態ベクトルを取り出す。
- 表示用: 長さ 1 に正規化 → ±0.15 で int8 に量子化（32×32 の色格子）。
- 類似度: 量子化前の float でコサインを計算し、層ごとの n×n 行列として保存。
注意: 文頭のトークンは「注意の逃げ場」になって極端な値になるので、対象語は文頭に置かない。

使い方: python3 scripts/make_ctx_data.py   必要: torch, transformers, numpy
"""
import base64, json, os, sys
import numpy as np
import torch
from transformers import AutoTokenizer, AutoModel

MODEL = "Qwen/Qwen3-Embedding-0.6B"
LAYERS = [0, 7, 14, 21, 28]
OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "data", "llmembed_ctx.js")
SCALE = 0.15

# 語、先頭の空白の有無で1トークンになる表記、(文, 意味ラベル)
GROUPS = [
    dict(id="bank", label="bank（銀行／土手）", word=" bank", sentences=[
        ("I sat on the river bank.", "土手"), ("We had a picnic on the bank of the lake.", "土手"),
        ("I deposited money at the bank.", "銀行"), ("The bank approved my loan.", "銀行")]),
    dict(id="te", label="手（からだの手／人手）", word="手", sentences=[
        ("彼は手を洗った。", "からだの手"), ("彼の手は大きい。", "からだの手"),
        ("今は人手が足りない。", "人手（働き手）"), ("人手不足が続いている。", "人手（働き手）")]),
]


def main():
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModel.from_pretrained(MODEL, dtype=torch.float32).eval()
    out = dict(model=MODEL, layers=LAYERS, scale=SCALE, groups=[])
    for g in GROUPS:
        wid = tok.encode(g["word"], add_special_tokens=False)
        assert len(wid) == 1, g["word"]
        sents, vecs = [], []
        for text, sense in g["sentences"]:
            ids = tok.encode(text, add_special_tokens=False)
            pos = [i for i, x in enumerate(ids) if x == wid[0]]
            assert pos and pos[0] > 0, (text, pos)          # 文頭は不可
            with torch.no_grad():
                hs = model(input_ids=torch.tensor([ids]), output_hidden_states=True).hidden_states
            vecs.append(np.stack([hs[L][0, pos[0]].numpy() for L in LAYERS]))   # 層, 1024
            sents.append(dict(text=text, sense=sense, tokens=[tok.decode([i]) for i in ids], pos=pos[0]))
        V = np.stack(vecs)                                   # 文, 層, 1024
        U = V / np.linalg.norm(V, axis=2, keepdims=True)
        cos = [np.round(U[:, k] @ U[:, k].T, 3).tolist() for k in range(len(LAYERS))]
        Q = np.clip(np.round(U / SCALE * 127), -127, 127).astype(np.int8)
        out["groups"].append(dict(id=g["id"], label=g["label"], tokenId=wid[0], word=g["word"], sentences=sents,
                                  cos=cos, norm=np.round(np.linalg.norm(V, axis=2), 1).tolist(),
                                  V=base64.b64encode(Q.tobytes()).decode()))
        print(g["id"], wid, [s["tokens"][s["pos"]] for s in sents], file=sys.stderr)
        for k, L in enumerate(LAYERS):
            c = np.array(cos[k]); print("  L", L, np.round(c[np.triu_indices(4, 1)], 2), file=sys.stderr)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("// 自動生成: scripts/make_ctx_data.py（Qwen/Qwen3-Embedding-0.6B の隠れ状態。V=int8[文][層][1024]、cos=[層][文][文]）\n")
        f.write("window.CTX = " + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n")
    print("wrote", os.path.getsize(OUT), "bytes", file=sys.stderr)


if __name__ == "__main__":
    main()
