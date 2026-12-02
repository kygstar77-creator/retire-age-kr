"""칸 장부(research/slots.json)에 앞으로 N일치 빈 칸을 cadence 그대로 만든다.

2026-12-02 사장님 승인으로 전체 회의(firemap-meeting, 매일 21:15)를 껐다. 회의가 하던 일 중
'다음 날 칸 만들기'만 기계로 남긴다. 편(item)은 정하지 않는다 — 'TBD'로 두면 칸 담당 회차가
SKILL 절차대로 비축분에서 채우거나 새로 만든다. 이미 있는 칸(같은 at·kind)은 건드리지 않는다.

  py -3.12 work/slotfill.py           # 모자란 칸만 보여 준다
  py -3.12 work/slotfill.py --fix     # 만든다 (여러 번 돌려도 같은 결과)
"""
import datetime, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(HERE, 'research', 'slots.json')
DAYS = 3
# 지금 장부의 담당 배치 그대로(12/3·12/4 칸 실측): :40 칸은 write-b, :10 칸과 12:40·18:40은 write.
CAFE_OWNER = {'07:40': 'firemap-write-b', '10:10': 'firemap-write', '12:40': 'firemap-write',
              '16:10': 'firemap-write-b', '18:40': 'firemap-write', '22:40': 'firemap-write-b'}
OWNER = {'shorts': 'firemap-video-producer', 'long': 'firemap-youtube-loop'}


def wanted(S, today):
    cad = S.get('cadence', {})
    every = int(S.get('long_every_days') or 1)
    anchor = datetime.date.fromisoformat(S.get('long_anchor') or today.isoformat())
    for d in range(DAYS + 1):
        day = today + datetime.timedelta(days=d)
        for kind in ('cafe', 'shorts', 'long'):
            if kind == 'long' and (day - anchor).days % every:
                continue
            for hm in cad.get(kind, []):
                own = CAFE_OWNER.get(hm, 'firemap-write') if kind == 'cafe' else OWNER[kind]
                yield f'{day.isoformat()} {hm}', kind, own


def main(fix):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    S = json.load(open(F, encoding='utf-8'))
    now = datetime.datetime.now()
    have = {(s.get('at'), s.get('kind')) for s in S.get('slots', [])}
    stamp = now.strftime('%Y-%m-%d %H:%M')
    add = []
    for at, kind, own in wanted(S, now.date()):
        if at <= stamp or (at, kind) in have:
            continue
        add.append({'at': at, 'kind': kind, 'item': 'TBD', 'owner': own, 'gates_ok': None,
                    'note': f'slotfill {stamp}: cadence 빈 칸 자동 생성(회의 폐지 12/2) — 담당 회차가 비축분·편성 절차로 채움'})
    for a in add:
        print('없음 →', a['at'], a['kind'], a['owner'])
    if not add:
        print('빈 칸 없음')
        return 0
    if fix:
        S['slots'].extend(add)
        S['slots'].sort(key=lambda s: s.get('at') or '')
        tmp = F + '.tmp'
        # 장부 원래 꼴(indent 1 · CRLF · 끝 줄바꿈 없음)을 지켜 diff를 새 칸만으로 둔다.
        with open(tmp, 'wb') as fh:
            fh.write(json.dumps(S, ensure_ascii=False, indent=1).replace('\n', '\r\n').encode('utf-8'))
        os.replace(tmp, F)
        print(f'{len(add)}칸 만듦')
    return 0


if __name__ == '__main__':
    sys.exit(main('--fix' in sys.argv))
