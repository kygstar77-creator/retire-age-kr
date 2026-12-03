# 기존 관문을 그대로 부른다(고치지 않음, 도장 안 찍음, 발행 안 함). naverpost.pending_block은 칸 시각 전이면 '코너 시각 전'에서 먼저 돌아가므로
#   그 안에서 부르는 검사를 하나씩 직접 부른다(naverpost.py pending_block 937~968행·cafe 발행 2040~2083행 순서).
#   py -3.12 work/gen/cafe/gates.py <pkg>
import os, re, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, WORK)


def run(pkg):
    import editgate, research_gate, aitell
    pkg = os.path.abspath(pkg); rd = os.path.dirname(pkg); out = []
    def add(name, bad): out.append((name, bad if isinstance(bad, list) else ([bad] if bad else [])))
    uf = os.path.join(rd, 'understand.md')
    ut = open(uf, encoding='utf-8').read().strip().splitlines() if os.path.exists(uf) else []
    add('naverpost.understand_block', [] if ut and ut[-1].strip() == '판정: 통과' else ["understand.md 마지막 '판정: 통과' 없음"])
    add('editgate.cover_check', editgate.cover_check(pkg))
    add('research_gate.research_check(strict)', research_gate.research_check(os.path.join(rd, 'research.md'), strict=True))
    add('research_gate.cafe_bench_check', research_gate.cafe_bench_check(os.path.join(rd, 'bench.md')))
    add('research_gate.prepublish_check(strict)', research_gate.prepublish_check(os.path.join(rd, 'research.md'), days=1, strict=True))
    order = open(os.path.join(pkg, 'order.txt'), encoding='utf-8').read().splitlines()
    imgs = [l.strip() for l in order if l.strip().startswith('img/')]
    add('naverpost 사진 3장', [] if len(imgs) >= 3 else [f'사진 {len(imgs)}/3장'])
    try:
        from PIL import Image
        w, h = Image.open(os.path.join(pkg, imgs[0])).size
        add('naverpost 대표사진 정사각형', [] if 0.9 <= w / h <= 1.1 and min(w, h) >= 800 else [f'{w}x{h}'])
    except Exception as e:
        add('naverpost 대표사진 정사각형', [f'못 봄 {type(e).__name__}'])
    r = subprocess.run([sys.executable, os.path.join(WORK, 'readcheck.py'), pkg], capture_output=True, text=True, encoding='utf-8', errors='replace')
    cr = os.path.join(pkg, 'check_read.txt')
    add('readcheck(check_read.txt)', [l for l in open(cr, encoding='utf-8').read().splitlines() if l.strip() and not l.startswith('지적 없음')] if os.path.exists(cr) else ['check_read.txt 없음'])
    ok, msg, hits = aitell.gate_pkg(pkg)
    add('aitell.gate_pkg', [] if ok else [msg])
    print('aitell:', msg)
    e_ok, why = editgate.check(pkg)
    add('editgate.check', [] if e_ok is not False else [why])
    add('editgate.disclaim_check', editgate.disclaim_check(pkg))
    add('editgate.calc_check', editgate.calc_check(pkg))
    add('editgate.sise_source_check', editgate.sise_source_check(pkg))
    add('editgate.compare_check', editgate.compare_check(pkg))
    add('editgate.premise_check', editgate.premise_check(pkg))
    # 옛 담당 장점(CUTOVER D5·B42, legacy 이식 af2401e): 구어 아닌 말·가상 인물. 검사가 예외로 못 돌면 통과가 아니라 걸림(관문을 약하게 하지 않음)
    try:
        (os.path.dirname(HERE) in sys.path or sys.path.append(os.path.dirname(HERE)))
        add('legacy.cafecheck(구어·가상 인물)', __import__('legacy.cafecheck', fromlist=['x']).check(pkg))
    except Exception as e:
        print('  legacy.cafecheck 예외:', repr(e)[:200]); add('legacy.cafecheck(구어·가상 인물)', [f'검사 실패 {type(e).__name__}: {str(e)[:80]}'])
    return out


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    res = run(sys.argv[1]); n = 0
    for name, bad in res:
        print(('통과 ' if not bad else '걸림 ') + name + ('' if not bad else ' — ' + ' / '.join(str(b)[:160] for b in bad)))
        n += bool(bad)
    print(f'관문 {len(res)}개 중 걸림 {n}')
    sys.exit(1 if n else 0)
