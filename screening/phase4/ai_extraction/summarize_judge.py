"""judge_values.py の結果を集計する(参考用。メインの判断には使わない)。
使い方: python -X utf8 summarize_judge.py <judge_values.json>
"""
import json, sys, collections

d = json.load(open(sys.argv[1], encoding='utf-8'))
cells = [x for c in d.values() for x in c]
print('papers', len(d), 'cells', len(cells))

def table(keyf, title):
    t = collections.defaultdict(collections.Counter)
    for x in cells:
        t[keyf(x)][x.get('verdict') or 'missing'] += 1
    print(f'\n== {title} ==')
    print(f'{"":22s} {"n":>5s} {"correct":>8s} {"incorrect":>9s} {"cannot":>7s} {"miss":>5s} {"%correct":>8s}')
    for k in sorted(t, key=str):
        c = t[k]; n = sum(c.values())
        print(f'{str(k):22s} {n:5d} {c["correct"]:8d} {c["incorrect"]:9d} {c["cannot_tell"]:7d} {c["missing"]:5d} {100*c["correct"]/n:7.1f}%')

table(lambda x: x['agreement'], 'by agreement')
table(lambda x: x['column'], 'by column')
table(lambda x: (x['column'] if x['agreement'] == 'agree3' else None), 'agree3 only, by column')
