# endings_1218_stock: 사람 목소리 주식·ETF(나스닥 레버리지) 영상 자막의 문장 끝 분포 — LEV-1 대본 말투 기준(12/18).
#   12/18 코디 지시: 주식 경쟁 채널 사람 목소리 영상으로 따로 재는 게 맞으면 자막으로 재서 근거를 남긴다.
#   py -3.12 endings_1218_stock.py [대본.md ...] → work/data/endings_1218_stock.json(기록용, aitell 관문은 부동산 endings_1218.json 그대로) + 표
#   자막 원문은 loop/subs(커밋 안 함). 셈·분류는 endings_1218.py와 같은 함수.
import sys, os, re, json, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import endings_1218 as E
sys.stdout.reconfigure(encoding='utf-8')

# 후보: ep/LEV-1/compete_1208.json(2026-12-08 검색 'TQQQ·QLD 장기투자' 등) 중 2025-12-18 뒤 올림 · 1시간 안 · 생방송(TQQQ석이 술먹방) 뺌.
# 사람 목소리 확인: 자막에 군말 '어·음'(단독 낱말)이 1,000어절당 0.5번 넘게 나오는 편만 쓴다(BD-1 endings_1218과 같은 기준: '어·음' 0번이면 뺌)(아래 FILLER_MIN). 기계 음성으로 의심되면 뺀다.
CAND = {
    'prPEoEWl_n0': '잼투리 2026-09-09 23.0만', 'd2_oRUcx5Uo': '머니언박싱 2026-09-27 26.9만', 'plJqUoaurSY': '월급쟁이부자들TV 2026-08-22 21.3만',
    'aPQurUnzhTs': '송팀장 2026-06-13 19.5만', '2wQLUV69QwI': '옵티쩡 2026-11-24 13.6만', 'ODOXAZ7EyMI': '똑재TV 2026-10-24 13.3만',
    'vU5AK1FfCqQ': '돈재이 2026-06-15 13.1만', 'IYgRH0NFPTM': 'TQQQ미친놈 2026-01-19 13.9만', 'g10Y6ZA7rng': '올레버 2026-06-02 12.5만',
    'IAX9dIENekc': '김잔잔 2026-05-31 11.9만', 'dQdACzI6nKE': '레버리지 하는 미국회계사 2026-06-20 9.0만', 'lCKG91uLIUQ': '서대리TV 2026-04-04 6.2만',
    '-sdOxZZ-T64': '절세미녀 김희연 회계사 2026-06-15 10.0만', 'eLqylU9ZVK0': '최장투 2026-05-14 3.7만', 'BmNh4lWFoso': '그랜트 투자연구소 2025-12-26 4.3만',
}
FILLER = re.compile(r'(?<![가-힣])(?:어|음)(?![가-힣])')
FILLER_MIN = 0.5


def filler_rate(S):
    t = ' '.join(S); w = max(1, len(t.split()))
    return 1000 * len(FILLER.findall(t)) / w


def main(scripts):
    per, used, dropped = {}, {}, {}
    for v, nm in CAND.items():
        S = E.sub_sents(v)
        if not S: dropped[v] = nm + ' — 자막 없음'; continue
        fr = filler_rate(S)
        if fr < FILLER_MIN: dropped[v] = f'{nm} — 군말 {fr:.1f}/1,000어절(사람 목소리 확인 못 함)'; continue
        per[v] = E.stats(S); per[v]['filler'] = round(fr, 1); used[v] = nm
    keys = E.CATS + ['yo_share']
    rng = {}
    for k in keys:
        vals = [per[v]['share'][k] if k in E.CATS else per[v][k] for v in per]
        q = st.quantiles(vals, n=4)
        rng[k] = dict(min=round(min(vals), 1), q1=round(q[0], 1), med=round(st.median(vals), 1), q3=round(q[2], 1), max=round(max(vals), 1))
    runs = [per[v]['max_run'] for v in per]; yo_runs = [per[v]['yo_max_run'] for v in per]
    out = dict(_rule='12/18 LEV-1 — 사람 목소리 주식·ETF 영상 문장 끝 분포(endings_1218_stock.py). 기록용: aitell script_endings 관문은 부동산 endings_1218.json을 쓴다. 우리 대본이 두 범위에 다 드는지 본다.',
               videos=used, dropped=dropped, n_sents={v: per[v]['n'] for v in per}, filler_per_1000={v: per[v]['filler'] for v in per},
               share_range=rng, max_run_same=dict(min=min(runs), med=st.median(runs), max=max(runs)),
               yo_max_run=dict(min=min(yo_runs), med=st.median(yo_runs), max=max(yo_runs)),
               per_video={v: dict(share={k: round(x, 1) for k, x in per[v]['share'].items()}, max_run=per[v]['max_run_same'], yo_max_run=per[v]['yo_max_run']) for v in per})
    WORK = E.WORK
    json.dump(out, open(os.path.join(WORK, 'data', 'endings_1218_stock.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('쓴 영상', len(used), '문장', sum(per[v]['n'] for v in per))
    for v, why in dropped.items(): print('뺌', v, why)
    re_ = json.load(open(os.path.join(WORK, 'data', 'endings_1218.json'), encoding='utf-8'))['share_range']
    ours = [E.stats(E.script_sents(p)) for p in scripts]
    print('| 끝맺음 | 주식 최소 | 1사분위 | 중앙 | 3사분위 | 주식 최대 | 부동산 최소~최대 | ' + ' | '.join(os.path.basename(p) for p in scripts) + ' |')
    print('|---|---|---|---|---|---|---|' + '---|' * len(scripts))
    for k in keys:
        r = rng[k]; rr = re_[k]
        print(f"| {k if k != 'yo_share' else '…요 합계'} | {r['min']} | {r['q1']} | {r['med']} | {r['q3']} | {r['max']} | {rr['min']}~{rr['max']} | " + ' | '.join(f"{(o['share'][k] if k in E.CATS else o[k]):.1f}" for o in ours) + ' |')
    print(f"| 같은 끝 최대 연속 | {min(runs)} | | {st.median(runs)} | | {max(runs)} | 3~12 | " + ' | '.join(f"{o['max_run_same'][1]}" for o in ours) + ' |')
    print(f"| …요 최대 연속 | {min(yo_runs)} | | {st.median(yo_runs)} | | {max(yo_runs)} | 2~9 | " + ' | '.join(str(o['yo_max_run']) for o in ours) + ' |')
    for v in per: print(v, used[v], per[v]['n'], '군말', per[v]['filler'], {k: round(x) for k, x in per[v]['share'].items() if x >= 1}, per[v]['max_run_same'], per[v]['yo_max_run'])


if __name__ == '__main__': main(sys.argv[1:])
