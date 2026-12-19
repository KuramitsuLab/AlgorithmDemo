#!/usr/bin/env python3
"""qwen3attn.html 用データ docs/data/qwen3attn.js を作る。

Qwen/Qwen3-0.6B（PyTorch・float32・eager attention）に例文を通して、全層×全ヘッドの
注意の重み（softmax 後。後ろの語は因果マスクで 0）を取り出す。
形式: A = uint8 の配列 [層][ヘッド][見る側 i][見られる側 j]、値は sqrt 符号化（p = (q/255)^2）。
先頭には文頭トークン <|endoftext|>（表示は「文頭」）を置く。注意の「逃げ場」(attention sink) になる。

使い方: python3 scripts/make_attn_data.py   （初回はモデル約1.2GBをダウンロード）
必要: torch, transformers, numpy
"""
import base64, json, os, sys
import numpy as np
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM

MODEL = "Qwen/Qwen3-0.6B"
BOS = 151643
OUT = os.path.join(os.path.dirname(__file__), "..", "docs", "data", "qwen3attn.js")

# id, 表示名, 文, 見る側の初期位置（None=最後）, ヒント用 (着目先のトークン位置のリスト, 説明)
SENTENCES = [
    dict(id="cap", label="日本の首都は東京です。フランスの首都は", text="日本の首都は東京です。フランスの首都は",
         q=None, targets=[8, 10], target_name="フランス・首都"),
    dict(id="neko", label="猫は魚が好きです。猫は", text="猫は魚が好きです。猫は",
         q=None, targets=[3], target_name="魚"),
    dict(id="animal", label="The animal didn't cross the street because it was too tired.", text="The animal didn't cross the street because it was too tired.",
         q="it", targets=[2], target_name="animal"),
    dict(id="calc", label="3 + 4 = 7, 5 + 2 =", text="3 + 4 = 7, 5 + 2 =",
         q=None, targets=[13], target_name="2"),
]


def main():
    tok = AutoTokenizer.from_pretrained(MODEL)
    model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.float32, attn_implementation="eager").eval()
    cfg = model.config
    L, H = cfg.num_hidden_layers, cfg.num_attention_heads
    out = dict(model=MODEL, layers=L, heads=H, sentences=[])
    for s in SENTENCES:
        ids = [BOS] + tok.encode(s["text"], add_special_tokens=False)
        with torch.no_grad():
            r = model(input_ids=torch.tensor([ids]), output_attentions=True)
        A = torch.stack([a[0] for a in r.attentions]).numpy().astype(np.float32)   # L,H,n,n
        n = len(ids)
        toks = ["[文頭]"] + [tok.decode([i]) for i in ids[1:]]
        assert A.shape == (L, H, n, n)
        q = n - 1 if s["q"] is None else toks.index(" " + s["q"]) if (" " + s["q"]) in toks else toks.index(s["q"])
        Q = np.round(np.sqrt(np.clip(A, 0, 1)) * 255).astype(np.uint8)
        out["sentences"].append(dict(id=s["id"], label=s["label"], tokens=toks, n=n, q=q,
                                     targets=s["targets"], targetName=s["target_name"],
                                     A=base64.b64encode(Q.tobytes()).decode()))
        print(s["id"], n, toks, "query", toks[q], file=sys.stderr)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("// 自動生成: scripts/make_attn_data.py（Qwen/Qwen3-0.6B の注意の重み。sqrt 符号化 uint8、[層][ヘッド][見る側][見られる側]）\n")
        f.write("window.ATTN = " + json.dumps(out, ensure_ascii=False, separators=(",", ":")) + ";\n")
    print("wrote", os.path.getsize(OUT), "bytes", file=sys.stderr)


if __name__ == "__main__":
    main()
