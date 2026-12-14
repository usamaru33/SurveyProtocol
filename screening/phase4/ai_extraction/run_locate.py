"""Phase 4 該当箇所の抜き出し(テスト用)。

`fulltext/txt/<record_id>.txt` を 1 件ずつ LLM に渡し、17 列の該当箇所(原文の引用と頁)を
JSON で受け取って保存する。判定・分類はさせない。v0.9(Rev.35)からは、事実の列に限って実験ごとの値も書かせる。

プロンプト: 既定は英語版 prompt_v0.6.txt(2026-12-01)。中身の指示は v0.5 と同じで、トークンを減らすために
  - 論文を先、指示を後に置く(論文の部分がキャッシュの共通部分になる。長い文書を先に置く書き方でもある)
  - 参考文献の一覧を渡さない(trim_references。末尾の付録・補足資料は残し、頁の印 [p.N] も残す)
を変えた。照合(verify_locate.py / build_result_xlsx.py)は削る前の全文に対して行うので、照合の規則は変わらない。
v0.2(日本語)〜v0.5 は、論文を末尾に置き、全文をそのまま渡す。再現するときは --prompt v0.2 など。

使い方:
    python -X utf8 run_locate.py <ids.txt> <run 番号 | 1,2,3> [--workers N] [--prompt v0.2|…|v0.9.1]

run 番号を「1,2,3」のように並べると、論文ごとに 1 回目を終えてから残りを同時に回す。2 回目以降は
1 回目が書いたキャッシュを読むので、入力のトークンは 1 論文あたりほぼ 1 回分で済む(キャッシュは結果を変えない)。

出力: runs/<model>/run<k>/<record_id>.json(v0.2)、runs/<model>_<版>/run<k>/(v0.3 以降)。
CLI の応答そのまま。プロンプトのファイル名・システムプロンプト・モデル ID・実行日時・削った字数を含む。
照合は verify_locate.py に <model>_<版> を渡す。
"""
import json, re, subprocess, sys, tempfile, datetime, pathlib, concurrent.futures as cf

HERE = pathlib.Path(__file__).resolve().parent
TXT = HERE.parents[2] / 'fulltext' / 'txt'
MODEL = 'claude-sonnet-5-5'
SYS_EN = 'You extract specified passages, verbatim, from papers in a systematic review.'
SYS_V09 = 'You extract specified passages, verbatim, and record specified factual values, from papers in a systematic review.'
# 版 → (プロンプトのファイル, システムプロンプト, runs/ の下のフォルダ名, 参考文献を削るか)
PROMPTS = {
    'v0.2': ('prompt_v0.2.txt', 'あなたは、系統的レビューの文献から指定された箇所を原文のまま抜き出す作業を行います。', MODEL, False),
    'v0.3': ('prompt_v0.3.txt', SYS_EN, f'{MODEL}_v0.3', False),
    'v0.4': ('prompt_v0.4.txt', SYS_EN, f'{MODEL}_v0.4', False),
    'v0.5': ('prompt_v0.5.txt', SYS_EN, f'{MODEL}_v0.5', False),
    'v0.6': ('prompt_v0.6.txt', SYS_EN, f'{MODEL}_v0.6', True),
    'v0.7': ('prompt_v0.7.txt', SYS_EN, f'{MODEL}_v0.7', True),   # 2026-12-01。未テスト(既定にはしない)
    'v0.8': ('prompt_v0.8.txt', SYS_EN, f'{MODEL}_v0.8', True),   # 2026-12-03。v0.7 の attribution_quote だけ直した。12/03 に本番の版に決定
    'v0.9': ('prompt_v0.9.txt', SYS_V09, f'{MODEL}_v0.9', True),  # 2026-12-10(Rev.35)。v0.8 の引用 + 実験ごとの事実の列の値。12/10 に 5 件 × 3 回で試した
    'v0.9.1': ('prompt_v0.9.1.txt', SYS_V09, f'{MODEL}_v0.9.1', True),  # 2026-12-14。操作は変えた量ごと / social の NR をやめる / 刺激の調整だけの個人差は数えない / 倍率の換算を厳しく
}
DEFAULT_PROMPT = 'v0.6'

REF_HEAD = re.compile(r'(?im)^[ \t]*(?:\d+\.?\s*|[IVX]+\.\s*)?'
                      r'(references|bibliography|literature cited|references and notes|works cited)[ \t]*$')
AFTER_REF = re.compile(r'(?im)^[ \t]*(appendix\b|appendices\b|supplementary (material|information)\b)')
PAGE = re.compile(r'\[p\.\d+\]')


def trim_references(text):
    """最後の参考文献の見出しから、次の付録・補足資料の見出し(無ければ末尾)までを削る。

    見出しが後半に無い論文はそのまま。削った範囲の [p.N] は残す(後ろの付録の頁を正しく読ませるため)。
    戻り値: (渡す本文, 削った字数)
    """
    heads = list(REF_HEAD.finditer(text))
    if not heads or heads[-1].start() < len(text) // 2:
        return text, 0
    s = heads[-1].start()
    m = AFTER_REF.search(text, heads[-1].end())
    e = m.start() if m else len(text)
    marks = ' '.join(PAGE.findall(text[s:e]))
    keep = '[The reference list has been removed.]\n' + (marks + '\n' if marks else '')
    return text[:s] + keep + text[e:], (e - s) - len(keep)


def run_one(rid, outdir, cwd, prompt_file, system, trim):
    out = outdir / f'{rid}.json'
    if out.exists():
        return rid, outdir.name, 'skip'
    text = (TXT / f'{rid}.txt').read_text(encoding='utf-8')
    removed = 0
    if trim:
        text, removed = trim_references(text)
    prompt = (HERE / prompt_file).read_text(encoding='utf-8')
    prompt = prompt.replace('{record_id}', rid).replace('{full_text}', text)
    cmd = ['claude', '-p', '--model', MODEL, '--system-prompt', system, '--tools', '',
           '--strict-mcp-config', '--setting-sources', '', '--no-session-persistence',
           '--disable-slash-commands', '--output-format', 'json']
    started = datetime.datetime.now().isoformat(timespec='seconds')
    p = subprocess.run(cmd, input=prompt.encode('utf-8'), capture_output=True, cwd=cwd, timeout=1500)
    stdout = p.stdout.decode('utf-8', errors='replace')
    try:
        resp = json.loads(stdout)
    except Exception:
        resp = {'raw_stdout': stdout}
    rec = {'record_id': rid, 'prompt_file': prompt_file, 'system_prompt': system, 'model_requested': MODEL, 'started': started,
           'references_removed_chars': removed,
           'returncode': p.returncode, 'stderr': p.stderr.decode('utf-8', errors='replace')[-2000:],
           'response': resp}
    if p.returncode != 0:   # 失敗(使用量の上限など)は保存しない。もう一度実行すれば、その分だけやり直す
        return rid, outdir.name, f'rc={p.returncode} (not saved) {rec["stderr"][-200:]}'
    out.write_text(json.dumps(rec, ensure_ascii=False, indent=1), encoding='utf-8')
    return rid, outdir.name, 'ok'


def run_paper(rid, outdirs, cwd, prompt_file, system, trim):
    """1 回目を終えてから残りを同時に回す(残りは 1 回目のキャッシュを読む)。"""
    res = [run_one(rid, outdirs[0], cwd, prompt_file, system, trim)]
    if len(outdirs) > 1:
        with cf.ThreadPoolExecutor(len(outdirs) - 1) as ex:
            res += list(ex.map(lambda d: run_one(rid, d, cwd, prompt_file, system, trim), outdirs[1:]))
    return res


def main():
    ids = [x.strip() for x in open(sys.argv[1], encoding='utf-8') if x.strip()]
    runs = sys.argv[2].split(',')
    workers = int(sys.argv[sys.argv.index('--workers') + 1]) if '--workers' in sys.argv else 3
    ver = sys.argv[sys.argv.index('--prompt') + 1] if '--prompt' in sys.argv else DEFAULT_PROMPT
    prompt_file, system, sub, trim = PROMPTS[ver]
    outdirs = [HERE / 'runs' / sub / f'run{k}' for k in runs]
    for d in outdirs:
        d.mkdir(parents=True, exist_ok=True)
    cwd = tempfile.mkdtemp(prefix='p4locate_')   # 空のフォルダで実行し、CLAUDE.md などを読ませない
    with cf.ThreadPoolExecutor(workers) as ex:
        for res in ex.map(lambda r: run_paper(r, outdirs, cwd, prompt_file, system, trim), ids):
            for rid, run, st in res:
                print(rid, run, st, flush=True)


if __name__ == '__main__':
    main()
