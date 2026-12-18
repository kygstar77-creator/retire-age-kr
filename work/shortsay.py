# 쇼츠 말 관문 (12/18 진행 담당 지시 (a)) — 녹음 전·렌더 전에 말 줄 전체를 aitell script로 잰다. exit 0이 아니면 녹음·렌더를 하지 않는다.
#   py -3.12 work/shortsay.py props <편>            # work/video/<편>.json 말 줄(렌더 전 — bundle_lib.sh fm_bundle이 부름)
#   py -3.12 work/shortsay.py texts <파일.json|txt>  # 녹음 전: 말 줄 목록(json 리스트 또는 {키: {text}} 또는 줄마다 한 줄)
# 12/18 sn1s_half v2: 영상 관문(빈 곳·안전 영역·배경·음량)은 다 통과했는데 편집 담당의 aitell script에서 [정밀 숫자]로 반려
#   ('1억이 3억 666만 원이 됐어요') — 녹음·렌더 길목에서 아무도 aitell script를 돌리지 않았다.
import os, sys, json, tempfile, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def check(texts, label=''):
    """→ (exit 코드, 출력). aitell script와 같은 판정(0이면 통과)."""
    import aitell
    d = tempfile.mkdtemp(prefix='shortsay_')
    p = os.path.join(d, 'say.txt')
    open(p, 'w', encoding='utf-8').write('\n'.join(t.strip() for t in texts if t and t.strip()) + '\n')
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf): code = aitell.main(['script', p])
    finally:
        try: os.remove(p); os.rmdir(d)
        except OSError: pass
    return code, buf.getvalue()


def props_texts(name):
    pj = os.path.join(HERE, 'video', name + '.json')
    p = json.load(open(pj, encoding='utf-8'))
    return [l['text'] for s in p.get('scenes', []) for l in s.get('lines', []) if l.get('text')]


def file_texts(f):
    if f.endswith('.json'):
        x = json.load(open(f, encoding='utf-8'))
        if isinstance(x, dict): return [v['text'] if isinstance(v, dict) else str(v) for v in x.values()]
        return [v['text'] if isinstance(v, dict) else str(v) for v in x]
    return [l for l in open(f, encoding='utf-8').read().splitlines() if l.strip()]


def gate(texts, label):
    code, out = check(texts, label)
    bad = [l for l in out.splitlines() if l.strip() and not l.lstrip().startswith('[기록]')]
    if code:
        print(f'말 관문 걸림({label}) — aitell script exit {code}: 녹음·렌더하지 않는다')
        for l in bad: print('  ', l)
    else:
        print(f'말 관문 통과({label}) — aitell script exit 0 · 말 {len(texts)}줄')
    import aitell   # 12/18 sn1s_peak '0.94억였습니다' — 받침 있는 숫자·단위 뒤 '였'·'예요'(녹음 전에도 막는다)
    js = [h for t in texts for h in aitell.num_josa(t)]
    if js:
        print(f'숫자 뒤 조사 틀림({label}) — 녹음·렌더하지 않는다: ' + ' · '.join(f'{b} → {f}' for b, f in js))
        return code or 8
    return code


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    a = sys.argv[1:]
    if len(a) != 2 or a[0] not in ('props', 'texts'): print(__doc__ or open(__file__, encoding='utf-8').read().split('import')[0]); sys.exit(2)
    if a[0] == 'props':
        pj = os.path.join(HERE, 'video', a[1] + '.json')
        if not os.path.exists(pj): print('말 관문: props 없음', pj); sys.exit(3)
        sys.exit(gate(props_texts(a[1]), a[1]))
    sys.exit(gate(file_texts(a[1]), os.path.basename(a[1])))
