"""抽出の担当を 3 人に均等に割り当てる(Rev.37 追記。決定論的。LLM は使わない)。

対象: AI 抽出(v0.9.1)の結果がある Include の論文。Phase 4 本体の 53 本 + 体形の追加分で両者 Include の 9 本。
担当は、その論文を判定したペアのどちらか(判定で全文を読んだ人)。
論文数・実験数・操作数(AI の抽出の行の枠)の 3 つの、最大と最小の差の合計が小さくなるように割り当てる:
実験 + 操作の多い順に、負荷の小さいほうへ入れ、そのあと 1 本ずつの付け替えと 2 本の入れ替えで差が縮まらなくなるまで直す。

使い方: python -X utf8 make_extraction_assignment.py <model_dir>
出力: ../extraction/extraction_assignment.csv
"""
import csv, sys, itertools, collections
from verify_locate import HERE
from build_overview_xlsx import gather

W = ['author', 'kataoka', 'watanabe']
A = HERE.parent / 'assignment.csv'
B = HERE.parents[1] / 'phase4_bodyshape' / 'assignment.csv'
OUT = HERE.parent / 'extraction' / 'extraction_assignment.csv'


def main():
    exps, mans, quotes, _ = gather(sys.argv[1])
    a = {r['record_id']: r for r in csv.DictReader(open(A, encoding='utf-8-sig'))}
    b = {r['record_id']: r for r in csv.DictReader(open(B, encoding='utf-8-sig'))}
    ids = sorted(quotes)
    src = {i: ('bodyshape', b[i]) if i in b else ('phase4', a[i]) for i in ids}
    ne = collections.Counter(x['record_id'] for x in exps)
    no = collections.Counter(x['record_id'] for x in mans)
    pair = {i: [src[i][1]['reviewer_a'], src[i][1]['reviewer_b']] for i in ids}

    def loads(asg):
        L = {w: [0, 0, 0] for w in W}
        for i, w in asg.items():
            L[w][0] += 1
            L[w][1] += ne[i]
            L[w][2] += no[i]
        return L

    def cost(asg):
        L = loads(asg)
        return sum(max(L[w][k] for w in W) - min(L[w][k] for w in W) for k in range(3))

    other = lambda i, w: pair[i][1] if w == pair[i][0] else pair[i][0]
    asg = {}
    for i in sorted(ids, key=lambda i: (-(ne[i] + no[i]), i)):
        L = loads(asg)
        asg[i] = min(pair[i], key=lambda w: (L[w][1] + L[w][2], L[w][0], w))
    best = cost(asg)
    improved = True
    while improved:
        improved = False
        for i in ids:
            o = asg[i]
            asg[i] = other(i, o)
            c = cost(asg)
            if c < best:
                best, improved = c, True
            else:
                asg[i] = o
        for i, j in itertools.combinations(ids, 2):
            oi, oj = asg[i], asg[j]
            asg[i], asg[j] = other(i, oi), other(j, oj)
            c = cost(asg)
            if c < best:
                best, improved = c, True
            else:
                asg[i], asg[j] = oi, oj

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['record_id', 'source', 'pair', 'reviewer_a', 'reviewer_b', 'extractor_before', 'extractor', 'n_exp', 'n_op', 'doi', 'title'])
        for i in ids:
            s, r = src[i]
            w.writerow([i, s, r['pair'], r['reviewer_a'], r['reviewer_b'], r['extractor'], asg[i], ne[i], no[i], r['doi'], r['title']])
    L = loads(asg)
    for k in W:
        print(k, 'papers', L[k][0], 'experiments', L[k][1], 'operations', L[k][2])
    print('changed from extractor_before:', sum(asg[i] != src[i][1]['extractor'] for i in ids), '/', len(ids), '->', OUT)


if __name__ == '__main__':
    main()
