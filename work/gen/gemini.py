# gen 공용 Gemini 부르기 + 하루 한도 기록(2026-12-03 지휘자: "LLM 호출 수를 줄여라 · 한도면 깔끔하게 멈추고 다음 실행에서 이어 가라").
#   plan.llm · cafe/llm._gemini · screen.ask · optimize.optimizer_llm이 이 call()을 쓴다. 키는 second_opinion.KEY(파일에서 읽음) — 출력하지 않는다.
# 부르는 순서·재시도는 새로 정하지 않고 work/viewer.py ask()를 옮겼다: 모델 목록 차례로, 503은 같은 모델 30·60초 뒤 다시(구글 문구 '보통 잠깐'),
#   429는 바로 다음 모델. 바꾼 것 하나: 429 응답 본문의 quotaId가 하루 한도(…PerDay…)면 그 모델을 state/gemini_quota.json에
#   '다음 태평양 자정까지 막힘'으로 적고, 그동안은 부르지 않는다(429 확인 요청도 안 보냄). 모든 모델이 그렇게 막히면 Exhausted —
#   run.py가 그 단계에서 멈추고 state/run.json에 적어 다음 실행이 그 단계부터 이어 간다.
#   리셋 시각: Gemini API 문서 rate-limits "Requests per day (RPD) quotas reset at midnight Pacific time".
#   (second_opinion.py:66 12/2 실측 "17시(한국) 전후 풀림"과 같다 — PST 자정 = KST 17시)
import datetime, json, os, sys, threading, time, urllib.error, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = os.path.dirname(HERE)
STATE = os.path.join(HERE, 'state', 'gemini_quota.json')
API = 'https://generativelanguage.googleapis.com/v1beta/models/'
_LOCK = threading.Lock()


class Exhausted(RuntimeError):
    """쓸 수 있는 모든 모델이 하루 한도에 걸림 — 다음 리셋까지 이 단계는 못 한다."""


def _reset_after(now_utc):
    """다음 태평양 자정(UTC). tzdata가 없으면 PST(UTC−8) 고정 — 여름(PDT)엔 한 시간 늦게 잡혀 덜 부르는 쪽."""
    try:
        from zoneinfo import ZoneInfo
        la = now_utc.astimezone(ZoneInfo('America/Los_Angeles'))
        nxt = (la + datetime.timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
        return nxt.astimezone(datetime.timezone.utc)
    except Exception:
        pst = datetime.timezone(datetime.timedelta(hours=-8))
        la = now_utc.astimezone(pst)
        return (la + datetime.timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0).astimezone(datetime.timezone.utc)


def _load():
    try: return json.load(open(STATE, encoding='utf-8'))
    except Exception: return {}


def _save(d):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    tmp = STATE + '.tmp'; json.dump(d, open(tmp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); os.replace(tmp, STATE)


def blocked_until(m):
    u = _load().get(m, {}).get('until')
    if not u: return None
    t = datetime.datetime.fromisoformat(u)
    return t if t > datetime.datetime.now(datetime.timezone.utc) else None


def live(models):
    return [m for m in models if not blocked_until(m)]


def mark(m, quota_id):
    with _LOCK:
        d = _load(); now = datetime.datetime.now(datetime.timezone.utc)
        d[m] = {'until': _reset_after(now).isoformat(timespec='minutes'), 'at': now.isoformat(timespec='minutes'), 'quotaId': quota_id}
        _save(d)


def status(models):
    out = []
    for m in models:
        u = blocked_until(m)
        out.append(f"{m} {'막힘 ~' + u.astimezone(datetime.timezone(datetime.timedelta(hours=9))).strftime('%m-%d %H:%M KST') if u else '열림(기록상)'}")
    return out


def _quota_id(body):
    try:
        for det in json.loads(body).get('error', {}).get('details', []):
            for v in det.get('violations', []) or []:
                if v.get('quotaId'): return v['quotaId']
    except Exception: pass
    return 'PerDay' if 'PerDay' in body else ''


def call(parts, models, gen_config=None, tag='', timeout=600):
    """→ (모델, 응답 json). 하루 한도로 막힌 모델은 건너뛰고, 다 막히면 Exhausted. 그 밖의 실패만이면 RuntimeError."""
    sys.path.insert(0, WORK); import second_opinion as so
    body = {'contents': [{'parts': parts}]}
    if gen_config: body['generationConfig'] = gen_config
    body = json.dumps(body).encode()
    use = live(models); codes = []
    if not use: raise Exhausted(f'{tag}: Gemini 하루 한도 — ' + ' · '.join(status(models)))
    for m in use:
        for tryn in range(3):
            try:
                r = json.load(urllib.request.urlopen(urllib.request.Request(API + f'{m}:generateContent?key={so.KEY}', data=body,
                                                                            headers={'Content-Type': 'application/json'}), timeout=timeout))
                return m, r
            except urllib.error.HTTPError as e:
                msg = e.read().decode('utf-8', 'replace'); codes.append(e.code)
                if e.code == 429:
                    q = _quota_id(msg)
                    if 'PerDay' in q: mark(m, q); print(f'  [{tag}] {m} 429 하루 한도({q}) — 리셋까지 안 부름', flush=True)
                    else: print(f'  [{tag}] {m} 429 {q or "분당"}', flush=True); time.sleep(5)
                    break
                print(f'  [{tag}] {m} {e.code}', flush=True)
                if e.code == 503 and tryn < 2: time.sleep(30 * (tryn + 1)); continue
                break
            except Exception as e:
                print(f'  [{tag}] {m} {type(e).__name__} {str(e)[:80]}', flush=True); codes.append('err'); break
    if not live(models): raise Exhausted(f'{tag}: Gemini 하루 한도 — ' + ' · '.join(status(models)))
    raise RuntimeError(f'{tag}: Gemini 모든 모델 실패 {codes}')


def text_of(r, i=0):
    c = (r.get('candidates') or [{}])[i]
    return ''.join(p.get('text', '') for p in (c.get('content') or {}).get('parts', []) if not p.get('thought')), c.get('finishReason')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.path.insert(0, WORK); import second_opinion as so
    print('\n'.join(status(list(dict.fromkeys(so.MODELS + ['gemini-3.6-flash', 'gemini-3.5-flash', 'gemini-3.5-flash-lite', 'gemini-3.1-flash-lite'])))))
