"""プロンプトの版どうしで、該当箇所を拾う率(回収率の目安)を比べる(決定論的。AI は使わない)。

正解データ(人が決めた答えの箇所)はまだ無いので、「どれかの版が 3 回とも挙げた箇所」を答えである可能性が
高い箇所とみなし、各版の 1 回の実行がその箇所(文字単位)をどれだけ含むかを測る。照合と位置の特定は
build_result_xlsx.py と同じ規則。引用の多い版ほど有利になる測り方なので、引用数と並べて読む。

使い方: python -X utf8 recall_compare.py claude-sonnet-5-5 claude-sonnet-5-5_v0.3 claude-sonnet-5-5_v0.4
"""
import collections
import pathlib
import sys

AE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AE))
SRC = (AE / "build_result_xlsx.py").read_text(encoding="utf-8")
CORE = SRC[:SRC.index("wb = Workbook()")]
RUNS = "123"


def load(model_dir):
    g = {"__name__": "x"}
    exec(CORE.replace("MODEL = 'claude-sonnet-5-5'", f"MODEL = {model_dir!r}"), g)
    return g


def per_run(g):
    R = collections.defaultdict(set)
    for rid, f, k, pg, q, st, iv in g["quotes"]:
        if iv:
            R[rid, f, k].update(range(*iv))
    return R


def analyse(models):
    G = {m: load(m) for m in models}
    F, ids = G[models[0]]["FIELDS"], G[models[0]]["ids"]
    R = {m: per_run(G[m]) for m in models}
    core = {m: {(r, f): set.intersection(*(R[m][r, f, k] for k in RUNS)) for r in ids for f in F} for m in models}
    ref = {(r, f): set().union(*(core[m][r, f] for m in models)) for r in ids for f in F}

    def rate(m, fields):
        tot = sum(len(ref[r, f]) for r in ids for f in fields)
        if not tot:
            return None
        return sum(len(ref[r, f] & R[m][r, f, k]) for r in ids for f in fields for k in RUNS) / (3 * tot)

    def touch(m):  # 基準の箇所がある組で、1 回の実行がそこに少しでも触れる割合
        n = h = 0
        for r in ids:
            for f in F:
                if ref[r, f]:
                    for k in RUNS:
                        n += 1
                        h += bool(ref[r, f] & R[m][r, f, k])
        return h / n

    out = {"ref_chars": sum(len(v) for v in ref.values()), "models": {}}
    for m in models:
        out["models"][m] = dict(
            quotes=len(G[m]["quotes"]),
            empty_all=sum(c["empty_all"] for c in G[m]["cell"].values()),
            recall=rate(m, F), touch=touch(m),
            by_field={f: rate(m, [f]) for f in F},
            cost=sum((x["response"].get("total_cost_usd") or 0) for x in G[m]["meta"].values()),
        )
    return out, F


if __name__ == "__main__":
    models = sys.argv[1:]
    res, F = analyse(models)
    print(f"基準の箇所(どれかの版が 3 回とも挙げた範囲): {res['ref_chars']:,} 字")
    print(f"{'':20s}" + "".join(f"{m[-12:]:>14s}" for m in models))
    for key, fmt in (("quotes", "{:>14,}"), ("empty_all", "{:>14}"), ("recall", "{:>14.0%}"), ("touch", "{:>14.0%}"),
                     ("cost", "{:>14.1f}")):
        print(f"{key:20s}" + "".join(fmt.format(res["models"][m][key]) for m in models))
    print("列ごとの回収率")
    for f in F:
        print(f"  {f:18s}" + "".join(f"{res['models'][m]['by_field'][f]:>14.2f}" for m in models))
