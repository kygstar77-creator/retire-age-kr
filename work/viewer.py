# 기계 시청자 — 완성된 우리 영상을 '이 제목을 처음 클릭한 30~50대 시청자'(대리 시청자)처럼 처음부터 끝까지 보고 듣게 한다(2026-12-02).
#   py -3.12 work/viewer.py <편>                       예) py -3.12 work/viewer.py CC-1
#   py -3.12 work/viewer.py <편> --rival <videoId>     같은 주제 경쟁 영상을 유튜브 URL로 같이 보게 해 나란히 비교(남의 영상 다운로드 안 함)
#                                                      A·B 순서를 바꿔 두 번 묻고 합친다(Paper2Video PresentArena 방식, 아래 출처 [P2V])
#   py -3.12 work/viewer.py <편> --calibrate [videoId] 공개된 편: 실제 시청 지속 곡선(ytanalytics)과 기계 예측을 나란히
#   기타: --video <mp4>(기본 meta.json의 video → work/video/out/<편 소문자>.mp4) · --res high|default(우리 영상 화면 해상도, 기본 high)
#         --one-order(경쟁 비교를 한 순서만 — 할당량 아낄 때) · --no-quiz(이해 시험 빼기)
# 출력: work/research/longform/ep/<편>/check/viewer_<MMDD>.md, 첫 줄 'VIEWER: 공개 가능' 또는 'VIEWER: 고칠 것 N개'.
#
# 왜: 사장님 12/2 "사람이 보는 눈과 똑같이 시청하는 기계, 듣는 귀 … 100% 기계화". 대본·숫자·서명은 서로 검수하지만 완성본을 처음부터 끝까지
#   보고 듣는 단계가 없었다. 12/2 사장님 "니가 알아서 법칙 만들지 말고 논문·AI 생성기·툴을 파서 찾아라" → 묻는 항목·판정 규칙을 아래 공개 출처에서 가져왔다.
#   (1판 12/2 23시 질문 항목은 우리가 지어낸 것이었다. 그 결과 CC-1/check/viewer_1202.md·SQ-1/check/viewer_1202.md는 그대로 둔다.)
#
# 출처 — 항목마다 어디서 왔나(모두 12/2 원문 열람). 우리가 정한 것은 [우리]로 따로 표시.
#  [YT]   유튜브 고객센터 '시청자 유지율의 주요 순간' https://support.google.com/youtube/answer/9314415
#         - Intro = 첫 30초 뒤 남은 비율, 높으면 첫머리가 제목·썸네일 기대와 맞았다는 뜻 → 프롬프트 1번 '첫 30초가 제목·썸네일 기대와 맞나'
#         - Top moments(거의 아무도 안 나감) · Spikes(다시 보거나 공유 — 더 흥미롭거나, 헷갈려서 다시 봄) · Dips(건너뛰거나 그만 봄)
#           · 서서히 내려감(시간이 갈수록 관심을 잃음) · 평평함(그 부분을 처음부터 끝까지 봄) → 30초 구간마다 이 다섯 중 하나로 예측
#  [C2V]  Code2Video(showlab, MIT 라이선스) https://github.com/showlab/Code2Video · 논문 https://arxiv.org/abs/2510.01174
#         - prompts/stage5_eva.py get_prompt_aes: 5차원 각 20점 — Element Layout · Attractiveness · Logic Flow · Accuracy and Depth · Visual Consistency
#           (하위 항목을 우리말로 옮김, MIT라 옮겨 씀) → 프롬프트 2번
#         - prompts/stage4.py get_prompt4_layout_feedback(렌더된 영상을 보는 비평가): Obstruction·Overlap·Off-screen·사라져야 할 요소가 안 사라짐,
#           '시각 경험을 가장 해치는 문제 최대 3개' → 프롬프트 3번. 원문은 코드 줄을 짚으라고 시각을 쓰지 말라 하지만, 우리는 코드 줄 대신 시각으로 짚는다.
#  [P2V]  Paper2Video(showlab) https://arxiv.org/abs/2510.05096 · https://github.com/showlab/Paper2Video
#         - 영상 이해 모델을 '대리 시청자(proxy audience)'로 둔다 → 이 도구의 역할 설정
#         - PresentArena: 두 영상을 쌍으로 비교, (A,B)·(B,A) 두 순서로 묻고 평균(위치 쏠림 줄임), 자신 없으면 'Same'.
#           판정 기준 Content Clarity · Speaker Delivery(자신 있고 매끄럽고 끌어당기나) · Visual Aids · Structure & Pacing · Audience Engagement → 경쟁 비교
#         - PresentQuiz: 원자료로 4지선다 문제를 만들고, 영상을 본 모델이 풀어 맞힌 비율로 '전달됐나'를 잰다 → 이해 시험(대본에서 문제를 만들고 시청자는 대본 없이 풂)
#  [OM]   OpenMontage(AGPL-3.0 — 코드·문장은 안 옮기고 항목 이름·개념만 씀) https://github.com/OpenMontageInc/OpenMontage
#         - lib/slideshow_risk.py: 슬라이드쇼 위험 6차원 각 0~5(낮을수록 좋음) — repetition · decorative_visuals · weak_motion · weak_shot_intent
#           · typography_overreliance · unsupported_cinematic_claims, 평균 <2 strong · <3 acceptable · <4 revise · ≥4 fail → 프롬프트 4번.
#           원본은 장면 계획 자료로 계산하지만 우리는 완성 영상을 보고 매기게 한다(차이 있음).
#         - skills/meta/reviewer.md: 지적 규칙 Accurate(어디인지 못 짚으면 추측이니 쓰지 말 것)·Complete(한 문제를 찾으면 같은 종류를 끝까지 더 찾음)
#           ·Constructive(치명 지적엔 구체적 고칠 방법, 못 내면 'investigation'), 결정 규칙 '치명 0개 = 통과, 1개 이상 = 고침',
#           슬라이드쇼 위험 평균 ≥4 = 치명 → 결정 규칙만 씀. 12/3부터 슬라이드쇼 위험은 참고만(아래 [TEA] — 사람과 맞는다는 측정 없음)
#         - delivery promise(약속 위반이면 렌더 막음) · schemas/artifacts/final_review.schema.json의 audio_spotcheck·subtitle_check
#           → 프롬프트 5번 '제목·썸네일 약속을 지켰나'(YT Intro와 같은 뜻), 6번 소리 점검
#  [UV]   'Understanding Virality: A Rubric based VLM Framework for Short-Form Edutainment Evaluation' https://arxiv.org/abs/2512.21402
#         - 참여와 관련된 상위 요인(SHAP): 소리 에너지 변화 · 화면 변화·움직임 세기 · 말과 화면 글자의 대비 · 장면 전환 빈도, 참여 낮은 무리는 느린 속도·멈춘 화면
#           → 프롬프트 6번(소리 에너지·말과 글자 대비)·7번(장면 전환·멈춘 화면). 쇼츠(90초 미만) 연구라 롱폼에는 참고만.
#  [TEA]  TheoremExplainAgent https://arxiv.org/abs/2502.19400 · https://github.com/TIGER-AI-Lab/TheoremExplainAgent (MIT)
#         - Table 4 자동 채점과 사람 판단의 Spearman: 시각 관련성(Visual Relevance) 0.72 · 배치 0.42 · 정확성 0.14 · 흐름 0.16 · 시각 일관성 0.17
#           → 사람과 맞는 것만 판정에 넣는다(12/3, work/research/quality/survey-video-1202.md 평가 줄): 화면 결함[C2V 비평가 — 빼면 −6.5/−21.3]
#             · 시각 관련성(말하는 것과 화면이 맞나) · 배치(글자·도표가 읽히나). 내용 정확·흐름·시각 일관성·끌림·슬라이드쇼 위험·약속·소리·속도·
#             시청 지속 예측·이해 시험은 '참고만'(사람과 맞는다는 근거 없음 또는 0.14~0.17). 판정 줄 N = 판정 종류의 치명 지적 수.
#         - 소리+화면 예측이 화면만보다 사람 지표와 더 맞음(0.71 vs 0.62, [UV] Table 4) → mp4를 소리째 넣는다(화면만 따로 보지 않음).
#  [우리] 30~50대 첫 클릭 시청자 설정(채널 대상층), 구간 30초(YT Intro 단위에 맞춤), '나갈 사람 %' 어림(ytanalytics audienceWatchRatio와 맞대려는
#         측정 단위일 뿐 판정 기준 아님), 출력 형식·JSON.
#
# 어떻게: 우리 mp4는 제미나이 Files API로 올린다(재개 업로드 → ACTIVE 대기). 경쟁 영상은 ytbreak.py처럼 file_data.file_uri에 유튜브 URL.
#   부르기 ⓪ 이해 시험 문제 만들기(글만, 대본→4지선다) ① 우리 영상만(화면 고해상도 — 글자 읽힘을 보려고, 대본은 안 줌 — 시청자는 대본이 없다)
#   ② --rival이면 우리+경쟁(기본 해상도)을 A·B 두 순서로.
# 한도(ytbreak.py 주석 그대로): 무료 등급 유튜브 영상 하루 8시간, 요청·토큰 한도는 프로젝트 단위이고 같은 키를 대본 검증·목소리(TTS)도 쓴다.
#   그래서 하루 VIEW_CAP편·경쟁 RIVAL_CAP번까지만, 429면 다음 모델, 다 막히면 멈추고 종료코드 3(다음 회차로).
#   제미나이 우선순위: 대본 검증 > 목소리 > 영상 쪼개기·기계 시청.
# 렌더 중인 mp4는 건드리지 않는다: work/.render_lock 라벨에 이 편이 있거나 파일이 3분 안에 바뀌었거나 크기가 변하는 중이면 종료코드 75.
import datetime, json, os, re, sys, time, urllib.error, urllib.request
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
HERE = os.path.dirname(os.path.abspath(__file__))
EP = os.path.join(HERE, 'research', 'longform', 'ep')
LOOP = os.path.join(HERE, 'research', 'longform', 'loop')
STATE = os.path.join(HERE, 'research', 'longform', 'viewer_state.jsonl')   # 사용량·올린 파일 기록(커밋 안 함)
KEY = [l.split('=', 1)[-1].strip() for l in open(r'C:\Users\강영준\Documents\gemini_key.txt', encoding='utf-8-sig') if l.strip()][0]
API = 'https://generativelanguage.googleapis.com'
MODELS = ['gemini-3-flash-preview', 'gemini-3.8-flash', 'gemini-3.7-flash', 'gemini-3.6-flash', 'gemini-3.5-flash', 'gemini-2.5-flash']   # ytbreak.py 순서 + 3.6(12/2 모델 목록에 있음). 2.5는 12/2 '새 사용자에게 더는 안 됨' 404
# 12/2 실측 한도: 무료 등급은 모델마다 하루 20번(429 quotaId GenerateRequestsPerDayPerProjectPerModel-FreeTier, 17시(한국) 전후 풀림)이고
#   같은 키를 대본 검증·목소리도 쓴다. 한 편 = 문제 만들기 1 + 시청 1 + 경쟁 2(두 순서) = 4번. 그래서 하루 3편·경쟁 2번(한 편 두 순서)까지만.
#   영상 15만 토큰을 연달아 보내면 분당 토큰으로도 429가 나서 영상 부르기 사이를 65초 띄운다(ask).
VIEW_CAP = 3     # 하루 기계 시청 편수
RIVAL_CAP = 2    # 하루 경쟁 영상(유튜브 URL) 부르기 수 — 20분짜리 2번 = 40분. ytbreak DAY_CAP 6편(약 1.7시간)과 합쳐도 하루 8시간의 3분의 1 아래
BUSY = 75


def log(rec):
    rec['at'] = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    with open(STATE, 'a', encoding='utf-8') as f: f.write(json.dumps(rec, ensure_ascii=False) + '\n')


def state():
    if not os.path.exists(STATE): return []
    out = []
    for l in open(STATE, encoding='utf-8'):
        try: out.append(json.loads(l))
        except ValueError: pass
    return out


def today_count(kind):
    d = datetime.date.today().isoformat()
    return sum(1 for r in state() if r.get('kind') == kind and r.get('at', '').startswith(d))


# ---------- 렌더 중인지 ----------
def render_busy(code, path):
    lock = os.path.join(HERE, '.render_lock')
    if os.path.exists(lock):
        try: lab = json.load(open(lock, encoding='utf-8')).get('label', '')
        except (ValueError, OSError): lab = ''
        stem = os.path.basename(path).split('.')[0].split('_')[0].lower()
        if code.lower() in lab.lower() or code.replace('-', '').lower() in lab.lower() or stem in lab.lower():
            return f"렌더 잠금 '{lab}'이 이 편을 렌더 중"
    if time.time() - os.path.getmtime(path) < 180: return '파일이 3분 안에 바뀜(렌더 끝난 직후거나 쓰는 중)'
    s1 = os.path.getsize(path); time.sleep(5)
    if os.path.getsize(path) != s1: return '파일 크기가 변하는 중'
    return None


# ---------- Files API: 재개 업로드 → ACTIVE 대기 ----------
def req(url, data=None, headers=None, method=None, timeout=300):
    r = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    return urllib.request.urlopen(r, timeout=timeout)


def get_file(name):
    return json.load(req(f'{API}/v1beta/{name}?key={KEY}', timeout=60))


def upload(path, label):
    st = os.stat(path); sig = f'{os.path.abspath(path)}|{st.st_size}|{int(st.st_mtime)}'
    for r in reversed(state()):   # 46시간 안에 같은 파일(경로·크기·수정시각)을 올렸으면 다시 안 올림(파일은 48시간 뒤 지워짐)
        if r.get('kind') == 'upload' and r.get('sig') == sig and time.time() - r.get('ts', 0) < 46 * 3600:
            try:
                f = get_file(r['name'])
                if f.get('state') == 'ACTIVE': print('  올린 파일 재사용', r['name']); return f
            except Exception: pass
            break
    size = st.st_size
    h = req(f'{API}/upload/v1beta/files?key={KEY}', json.dumps({'file': {'display_name': label}}).encode(),
            {'X-Goog-Upload-Protocol': 'resumable', 'X-Goog-Upload-Command': 'start', 'X-Goog-Upload-Header-Content-Length': str(size),
             'X-Goog-Upload-Header-Content-Type': 'video/mp4', 'Content-Type': 'application/json'}, 'POST', 60)
    up = h.headers['X-Goog-Upload-URL']; gran = int(h.headers.get('X-Goog-Upload-Chunk-Granularity') or 8388608)
    chunk = gran * max(1, (32 * 1024 * 1024) // gran)
    off, t0, res = 0, time.time(), None
    with open(path, 'rb') as fp:
        while off < size:
            fp.seek(off); buf = fp.read(chunk); last = off + len(buf) >= size
            for tryn in range(5):
                try:
                    r = req(up, buf, {'Content-Length': str(len(buf)), 'X-Goog-Upload-Offset': str(off),
                                      'X-Goog-Upload-Command': 'upload, finalize' if last else 'upload'}, 'POST', 600)
                    if last: res = json.load(r)
                    break
                except Exception as e:
                    print('  업로드 재시도', tryn + 1, str(e)[:80]); time.sleep(5 * (tryn + 1))
                    try:   # 서버가 받은 만큼부터 다시
                        q = req(up, b'', {'X-Goog-Upload-Command': 'query'}, 'POST', 60)
                        got = int(q.headers.get('X-Goog-Upload-Size-Received') or off)
                        if got != off: off = got; fp.seek(off); buf = fp.read(chunk); last = off + len(buf) >= size
                    except Exception: pass
            else:
                raise RuntimeError('업로드 5번 실패')
            off += len(buf)
            print(f'  업로드 {off / size * 100:5.1f}%  ({off / 1e6:.0f}/{size / 1e6:.0f}MB, {time.time() - t0:.0f}초)', flush=True)
    f = res['file']
    while f.get('state') == 'PROCESSING':
        time.sleep(10); f = get_file(f['name'])
    if f.get('state') != 'ACTIVE': raise RuntimeError(f"파일 처리 실패: {f.get('state')} {f.get('error')}")
    log({'kind': 'upload', 'sig': sig, 'name': f['name'], 'uri': f['uri'], 'ts': time.time(), 'sec_upload': round(time.time() - t0)})
    print('  ACTIVE', f['name'], f'({time.time() - t0:.0f}초)')
    return f


# ---------- 제미나이 부르기(429면 다음 모델) ----------
class AllBlocked(RuntimeError):
    pass


LAST_VIDEO = [0.0]


def ask(parts, res=None, max_out=32000):
    if any('file_data' in p for p in parts):   # 12/2 실측: 15만 토큰 영상 부르기 바로 뒤 두 번째 영상 부르기가 429(분당 토큰) → 영상 부르기 사이 65초
        gap = time.time() - LAST_VIDEO[0]
        if gap < 65: time.sleep(65 - gap)
        LAST_VIDEO[0] = time.time()
    gc = {'maxOutputTokens': max_out, 'temperature': 0.4}
    if res: gc['mediaResolution'] = res
    body = json.dumps({'contents': [{'parts': parts}], 'generationConfig': gc}).encode()
    codes = []
    for m in MODELS:
        for tryn in range(3):   # 503(사람 몰림, 구글 문구 '보통 잠깐')은 같은 모델을 30·60초 뒤 다시, 429는 바로 다음 모델
            t0 = time.time()
            try:
                r = json.load(req(f'{API}/v1beta/models/{m}:generateContent?key={KEY}', body, {'Content-Type': 'application/json'}, 'POST', 1200))
                c = r.get('candidates') or [{}]
                txt = ''.join(p.get('text', '') for p in (c[0].get('content') or {}).get('parts', []) if not p.get('thought'))
                if not txt.strip(): print(' ', m, '빈 답', c[0].get('finishReason')); codes.append('empty'); break
                return m, txt, r.get('usageMetadata', {}), round(time.time() - t0), c[0].get('finishReason')
            except urllib.error.HTTPError as e:
                msg = e.read().decode('utf-8', 'replace')[:300]
                print(' ', m, e.code, ' '.join(msg.replace(KEY, '***').split())[:160]); codes.append(e.code)
                if e.code == 503 and tryn < 2: time.sleep(30 * (tryn + 1)); continue
                time.sleep(5); break
            except Exception as e:
                print(' ', m, str(e)[:120]); codes.append('err'); break
    if codes and all(c in (429, 503, 404) for c in codes):   # 429 한도·503 사람 몰림·404 못 쓰는 모델뿐 = 지금은 못 봄 → 멈추고 다음 회차로
        raise AllBlocked(f"모든 모델이 막힘(429 {codes.count(429)} · 503 {codes.count(503)} · 404 {codes.count(404)}) — 멈추고 다음 회차로")
    raise RuntimeError(f'모든 모델 실패: {codes}')


# ---------- 묻는 말(출처는 맨 위 주석 [YT]·[C2V]·[P2V]·[OM]·[UV]) ----------
WHO = ('당신은 이 영상의 대리 시청자입니다[P2V]. 유튜브에서 아래 제목과 썸네일을 보고 이 주제를 처음 클릭한 30~50대 한국인이고[우리], '
       '재테크에 관심은 있지만 전문가는 아닙니다.')

RULES = """지적 규칙[OM reviewer]:
- 정확: 모든 지적에 [분:초]와 그때 실제로 들린 말·보인 화면을 짚으세요. 어디인지 짚지 못하면 추측이니 쓰지 마세요. 모르면 '모름'.
- 완전: 문제 하나를 찾으면 같은 종류가 다른 시각에도 있는지 영상 끝까지 다시 훑어 모두 적으세요.
- 건설적: '치명' 지적에는 무엇을 어떻게 바꿀지 구체적인 방법을 붙이세요. 방법을 못 내면 '치명'이 아니라 '조사'로 적으세요.
- 등급: 치명 = 시청자를 실제로 나가게 하거나 잘못 알아듣게 만드는 것 · 제안 = 나아지지만 없어도 되는 것 · 조사 = 문제 같지만 확신이나 고칠 방법이 없는 것."""

ASK_OURS = """{who}
클릭한 제목: "{title}"
썸네일 글자: "{thumb}"

이 영상을 처음부터 끝까지 실제로 보고 들은 대로만, 한국어로 답하세요.
{rules}

## 1. 시청 지속 예측[YT]
(가) 첫 30초: 첫머리가 제목·썸네일로 기대한 것과 맞나? 맞지 않으면 무엇이 어긋났나.
(나) 0:00부터 끝까지 30초 구간마다 한 줄. 유튜브가 시청자 유지율에서 쓰는 다섯 가지 중 하나로 예측하세요.
  평평(그 구간을 처음부터 끝까지 봄) · 최고(거의 아무도 안 나감) · 급등(다시 보거나 공유 — 더 흥미롭거나, 헷갈려서 다시 봄 — 어느 쪽인지 밝힐 것)
  · 급락(건너뛰거나 그만 봄) · 서서히(시간이 갈수록 관심을 잃음)
  형식: - [0:00~0:30] 급락 | 나갈 사람 약 N% | 이유(그 구간의 말·화면을 짚어서)
  '나갈 사람 N%'는 그 구간 시작까지 남아 있던 사람 가운데 그 30초 안에 끄거나 건너뛸 사람의 어림입니다. 구간마다 차이가 드러나게 어림하세요.

## 2. 다섯 차원 평가[C2V stage5_eva] — 차원마다 0~20점과, 점수를 깎은 이유를 [분:초]로
1) 화면 배치(Element Layout): 글자·도표가 또렷이 읽히나, 크기·위치, 여백과 시선 순서, 글자 크기·색·위치의 일관성
2) 끌림(Attractiveness): 색 조화, 디자인 완성도, 움직임 방식, 비유·그림의 창의성, 주의를 붙잡고 유지하나
3) 흐름(Logic Flow): 도입·전개·결론이 분명한가, 순서, 장 사이 전환, 이해에 맞는 속도, 말과 화면의 연결, 쉬운 데서 어려운 데로 쌓아 가나
4) 정확·깊이(Accuracy and Depth): 사실이 맞나, 주제에 맞는 깊이, 핵심 개념을 다 다루나, 설명·용어 정의가 분명한가, 예시가 도움 되나
5) 시각 일관성(Visual Consistency): 스타일·색·글꼴·움직임 타이밍이 처음부터 끝까지 한결같나
6) 시각 관련성(Visual Relevance)[TEA]: 화면이 지금 말하는 내용을 보여 주나 — 말한 숫자와 화면 숫자가 같은가, 말하는 대상과 화면에 나온 대상이 같은가, 말이 넘어갔는데 화면이 앞 내용에 머무는 곳

## 3. 화면 결함[C2V stage4 비평가] — 시청 경험을 가장 해치는 것 최대 3개, [분:초]와 위치(화면 위/아래/왼쪽/오른쪽)
- 가림: 그림이 글자나 중요한 내용을 가림
- 겹침: 글자·숫자·도형끼리 겹침
- 잘림: 화면 밖으로 잘리거나 넘침(특히 긴 글자)
- 안 사라짐: 사라져야 할 요소가 다음 내용 위에 남아 있음
없으면 '없음'.

## 4. 슬라이드쇼 위험 6항목[OM] — 각 0~5(낮을수록 좋음)와 근거 [분:초]
반복(같은 배치·배경·화면 문법이 되풀이) · 장식용 그림(전달하지 않고 꾸미기만 하는 장면) · 목적 없는 움직임(움직이지만 이야기상 이유가 없음)
· 장면 의도 없음(왜 이 화면·이 순서로 보여 주는지 안 보임) · 글자 의존(영상 대부분이 글자·숫자 카드라 움직이는 슬라이드 같음)
· 근거 없는 영상미(영화처럼 꾸몄다고 하나 구조가 없음 — 그런 주장이 없으면 0)

## 5. 약속을 지켰나[OM delivery promise·YT Intro]
제목·썸네일이 약속한 답이 영상에 나왔나, 몇 분 몇 초에, 그 답이 제목의 질문에 정확히 답하나.

## 6. 소리[P2V Speaker Delivery·OM audio_spotcheck·UV]
- 말하는 목소리가 자신 있고 매끄럽고 끌어당기나(Speaker Delivery). 어색한 억양·끊어 읽기·발음이 이상하게 들린 낱말[분:초 들린 소리]
- 소리 에너지 변화: 처음부터 끝까지 높낮이·세기가 단조로운가, 어디서 처지나
- 말과 화면 글자의 대비: 화면 글자가 말을 그대로 되풀이만 하나, 말이 못 하는 걸 보태나
- 내레이션·배경음이 들리나, 끊김·잡음·음량 튐·배경음이 말을 덮는 곳

## 7. 속도[UV·C2V Logic Flow]
장면이 바뀌는 빈도, 화면이 멈춰 있는(움직임 없는) 구간[분:초~분:초], 숫자가 몰려 귀·눈으로 못 따라가는 곳.

## 8. 지적 목록[OM reviewer] — 위 1~7에서 나온 것을 모아 등급과 종류를 붙이세요
종류: 화면결함(3번 가림·겹침·잘림·안 사라짐) · 시각관련성(2번 6) 말과 화면 어긋남) · 배치(글자·도표가 안 읽힘) · 소리 · 내용 · 흐름 · 기타
- [분:초] 치명 | 종류 | 무엇 → 어떻게 고칠지
- [분:초] 제안 | 무엇 → 어떻게
- [분:초] 조사 | 무엇
{quiz}
맨 끝에 위 내용과 같은 것을 ```json 블록으로 붙이세요(시각은 "분:초"):
{{"intro_match": true, "windows": [{{"t": "0:00", "type": "급락", "out": 30}}],
 "aes": {{"layout": 0, "attractiveness": 0, "logic_flow": 0, "accuracy_depth": 0, "visual_consistency": 0, "visual_relevance": 0}},
 "slideshow": {{"repetition": 0, "decorative_visuals": 0, "weak_motion": 0, "weak_shot_intent": 0, "typography_overreliance": 0, "unsupported_cinematic_claims": 0}},
 "promise_kept": true, "promise_t": "0:20",
 "findings": [{{"t": "0:42", "severity": "치명", "kind": "시각관련성", "what": "무엇", "fix": "어떻게"}}],
 "quiz": ["A", "C"]}}
"windows"는 모든 30초 구간, "findings"는 8번 전부, "quiz"는 이해 시험 답(문제가 없으면 빈 목록)."""

QUIZ_BLOCK = """
## 9. 이해 시험[P2V PresentQuiz] — 영상에서 보고 들은 것만으로 고르세요(영상에 안 나왔으면 '모름')
{qs}
답은 9번에 '1) A' 꼴로, JSON "quiz"에도 순서대로 넣으세요.
"""

ASK_QUIZ = """아래는 유튜브 영상 대본입니다. Paper2Video의 PresentQuiz 방식대로, 이 영상을 본 시청자가 가져가야 할 핵심(제목의 질문에 대한 답,
그 답의 근거 숫자, 결론·주의점)을 묻는 4지선다 문제 5개를 만드세요. 대본에 분명히 나온 내용만, 보기는 그럴듯하게, 정답은 하나.
제목: "{title}"
대본:
{script}
```json 블록 하나로만 답하세요: {{"q": [{{"question": "...", "options": {{"A": "...", "B": "...", "C": "...", "D": "..."}}, "answer": "B"}}]}}"""

ASK_RIVAL = """{who}
같은 주제로 영상 두 편을 봤습니다. 처음 준 영상이 영상 A, 두 번째가 영상 B입니다. {which}
두 영상을 처음부터 끝까지 실제로 보고 들은 대로만, 한국어로 답하세요. 모든 지적에 [A 분:초] 또는 [B 분:초]를 붙이세요. 모르면 '모름'.
{rules}

## 1. 다섯 기준 쌍 비교[P2V PresentArena] — 기준마다 A·B·같음 중 하나와 이유. 자신 없으면 '같음'.
- 내용 명료성(Content Clarity): 핵심 생각과 결과가 분명히 설명되나
- 말하기(Speaker Delivery): 자신 있고 매끄럽고 끌어당기나
- 시각 자료(Visual Aids): 화면·그림이 또렷하고 말과 잘 맞물리나
- 구성·속도(Structure & Pacing): 논리적으로 짜였고 속도가 알맞나
- 붙잡기(Audience Engagement): 주의를 붙잡아 두나
- 종합: A·B·같음
## 2. 첫 30초[YT Intro]: A·B 각각 첫 문장 그대로 인용, 제목에서 기대한 것과 맞나.
## 3. 진 기준마다 우리 영상이 못한 점(최대 3개): [상대 분:초]에 상대는 이렇게 했는데 [우리 분:초]에 우리는 이랬다 → 우리를 어떻게 바꾸면 되나(구체적으로)

맨 끝에 ```json 블록: {{"criteria": {{"clarity": "A", "delivery": "B", "visual_aids": "같음", "structure_pacing": "A", "engagement": "B"}}, "overall": "A",
 "worse": [{{"what": "...", "rival_t": "분:초", "ours_t": "분:초", "how": "..."}}]}}"""

AES_KEYS = [('layout', '화면 배치'), ('attractiveness', '끌림'), ('logic_flow', '흐름'), ('accuracy_depth', '정확·깊이'), ('visual_consistency', '시각 일관성'), ('visual_relevance', '시각 관련성')]
JUDGE_AES = ('layout', 'visual_relevance')        # [TEA] Table 4: 사람과 맞는 자동 점수(0.42·0.72). 나머지는 참고만
JUDGE_KINDS = ('화면결함', '시각관련성', '배치')   # [C2V] 비평가 + [TEA] 시각 관련성·배치 — 이 종류의 치명만 판정에 셈
SS_KEYS = [('repetition', '반복'), ('decorative_visuals', '장식용 그림'), ('weak_motion', '목적 없는 움직임'), ('weak_shot_intent', '장면 의도 없음'),
           ('typography_overreliance', '글자 의존'), ('unsupported_cinematic_claims', '근거 없는 영상미')]
CRIT_KEYS = [('clarity', '내용 명료성'), ('delivery', '말하기'), ('visual_aids', '시각 자료'), ('structure_pacing', '구성·속도'), ('engagement', '붙잡기')]


def ss_verdict(avg):   # [OM] lib/slideshow_risk.py 문턱
    return 'strong' if avg < 2 else 'acceptable' if avg < 3 else 'revise' if avg < 4 else 'fail'


def jblock(txt):
    m = re.findall(r'```json\s*(\{.*?\})\s*```', txt, re.S)
    for s in reversed(m):
        try: return json.loads(s)
        except ValueError: continue
    return {}


def strip_json(txt):
    return re.sub(r'```json\s*\{.*?\}\s*```', '', txt, flags=re.S).rstrip()


def secs(t):
    m = re.match(r'\s*(\d+):(\d{1,2})', str(t))
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None


def mmss(s):
    return f'{int(s) // 60}:{int(s) % 60:02d}'


def script_lines(d):
    p = os.path.join(d, 'voice.json')
    if not os.path.exists(p): return ''
    v = json.load(open(p, encoding='utf-8')); out = []
    for s in v.get('sections', []):
        out.append(s.get('title', ''))
        out += [l.get('text', '') for l in s.get('lines', [])]
    return '\n'.join(x for x in out if x)


def find_video(code, meta, arg):
    if arg: return arg
    cands = [meta.get('video'), os.path.join(HERE, 'video', 'out', code.replace('-', '').lower() + '.mp4')]
    for c in cands:
        if c and os.path.exists(c): return c
    return None


def find_vid(code):
    p = os.path.join(LOOP, 'uploads.jsonl'); vid = None
    if os.path.exists(p):
        for l in open(p, encoding='utf-8'):
            try: r = json.loads(l)
            except ValueError: continue
            if r.get('ep') == code and r.get('videoId'): vid = r['videoId']
    return vid


# ---------- 보정: 실제 시청 지속 곡선 vs 기계 '나감' ----------
def spearman(x, y):
    def rk(v):
        o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]: j += 1
            for k in range(i, j + 1): r[o[k]] = (i + j) / 2
            i = j + 1
        return r
    if len(x) < 3: return None
    a, b = rk(x), rk(y); ma, mb = sum(a) / len(a), sum(b) / len(b)
    num = sum((p - ma) * (q - mb) for p, q in zip(a, b)); den = (sum((p - ma) ** 2 for p in a) * sum((q - mb) ** 2 for q in b)) ** 0.5
    return num / den if den else None


def calibrate(vid, dur, leave, out=None):
    sys.path.insert(0, HERE)
    import ytanalytics
    r = ytanalytics.q('audienceWatchRatio,relativeRetentionPerformance', dims='elapsedVideoTimeRatio', filters='video==' + vid)
    rows = r.get('rows') or []
    if not rows: return None, '실제 곡선 없음(조회가 적거나 아직 집계 전)'
    pts = [(0.0, 1.0)] + [(x[0] * dur, x[1]) for x in rows]   # 0초=100%로 둔다

    def at(t):
        for (t0, a0), (t1, a1) in zip(pts, pts[1:]):
            if t0 <= t <= t1: return a0 + (a1 - a0) * ((t - t0) / (t1 - t0) if t1 > t0 else 0)
        return pts[-1][1]
    wins = []
    t = 0
    while t < dur:
        e = min(t + 30, dur); a, b = at(t), at(e)
        wins.append({'t': t, 'e': e, 'a': a, 'b': b, 'drop': a - b})
        t += 30
    for w in wins: w['rate'] = w['drop'] * 30 / max(1, w['e'] - w['t'])   # 마지막 짧은 구간도 30초 기준으로 맞춤
    rank = sorted(range(len(wins)), key=lambda i: -wins[i]['rate'])
    mid = [i for i in rank if 0 < i < len(wins) - 1]   # 첫 30초(누구나 많이 빠짐)·마지막 구간(끝맺음)은 따로 본다
    top = set(mid[:3])
    lw = set()
    for s in leave:
        x = secs(s)
        if x is not None: lw.add(min(int(x // 30), len(wins) - 1))
    po = {}
    for k, v in (out or {}).items():
        x = secs(k)
        try: po[min(int(x // 30), len(wins) - 1)] = float(v)
        except (TypeError, ValueError): pass
    for i, w in enumerate(wins): w['real_out'] = (1 - w['b'] / w['a']) * 100 if w['a'] > 0 else 0   # 그 구간 시작 시청자 중 빠진 비율(실제)
    lines = ['| 구간 | 기계 판정 | 기계 어림 나갈 % | 실제 빠진 %(그 구간 시작 대비) | 실제 남은 비율(시작→끝) | 빠진 폭(%p, 30초 환산) | 많이 빠진 순위(처음·끝 구간 뺌) |', '|---|---|---|---|---|---|---|']
    for i, w in enumerate(wins):
        rk = '처음' if i == 0 else '끝' if i == len(wins) - 1 else str(mid.index(i) + 1) + (' ★' if i in top else '')
        lines.append(f"| {mmss(w['t'])}~{mmss(w['e'])} | {'**나감**' if i in lw else '계속'} | {(f'{po[i]:.0f}%' if i in po else '-')} | {w['real_out']:.0f}% | {w['a'] * 100:.0f}% → {w['b'] * 100:.0f}% | "
                     f"{w['rate'] * 100:+.1f} | {rk} |")
    near = lambda i, S, k: any(abs(i - j) <= k for j in S)
    hit0 = [i for i in lw if i in top]; hit1 = [i for i in lw if near(i, top, 1)]
    caught0 = [i for i in top if i in lw]; caught1 = [i for i in top if near(i, lw, 1)]
    summ = [f'- 실제로 가장 많이 빠진 구간(처음·끝 구간 빼고 상위 3): ' + ', '.join(f"{mmss(wins[i]['t'])}~{mmss(wins[i]['e'])}({wins[i]['rate'] * 100:.1f}%p)" for i in sorted(top)),
            f"- 처음 30초: {wins[0]['a'] * 100:.0f}% → {wins[0]['b'] * 100:.0f}% (기계 판정: {'나감' if 0 in lw else '계속'}) · "
            f"끝 구간 {mmss(wins[-1]['t'])}~: {wins[-1]['a'] * 100:.0f}% → {wins[-1]['b'] * 100:.0f}%",
            f"- 기계가 '나감'이라 한 구간: " + (', '.join(mmss(wins[i]['t']) for i in sorted(lw)) or '없음'),
            f'- 같은 구간으로 맞음: 기계 나감 {len(lw)}곳 중 {len(hit0)}곳 · 실제 상위 3 중 {len(caught0)}곳을 기계가 잡음',
            f'- ±30초 허용: 기계 나감 {len(lw)}곳 중 {len(hit1)}곳 · 실제 상위 3 중 {len(caught1)}곳 (구간 {len(wins)}개라 ±30초는 우연히도 맞기 쉬움 — 같은 구간 기준을 먼저 본다)',
            f"- 실제 끝까지 남은 비율 {pts[-1][1] * 100:.0f}% · 영상 중간(50%) {at(dur / 2) * 100:.0f}%",
            f"- 모양 맞음(순위 상관, 처음·끝 구간 뺌): 기계 어림 나갈 % vs 실제 빠진 % = " + (lambda r: f'{r:+.2f}' if r is not None else '계산 못 함(어림 없음)')(spearman([po[i] for i in range(1, len(wins) - 1) if i in po], [wins[i]['real_out'] for i in range(1, len(wins) - 1) if i in po])) + ' (1에 가까울수록 기계가 실제로 빠지는 곳을 맞힘, 0 근처면 못 맞힘)',
            f"- 크기 맞음: 처음 30초 기계 {po.get(0, float('nan')):.0f}% vs 실제 {wins[0]['real_out']:.0f}% · 처음~끝 기계 누적 남음 " + (lambda r: f'{r * 100:.0f}%')(__import__('functools').reduce(lambda acc, i: acc * (1 - po.get(i, 0) / 100), range(len(wins)), 1.0)) + f" vs 실제 {pts[-1][1] * 100:.0f}%",
            '- 주의: audienceWatchRatio는 다시 보기 때문에 구간 중간에 올라갈 수 있다(빠진 폭이 음수). 조회가 적으면 곡선이 거칠다.']
    return {'wins': len(wins), 'leave': sorted(lw), 'top': sorted(top), 'hit': len(hit0), 'caught': len(caught0)}, '\n'.join(summ + ['', *lines])


def make_quiz(title, script):
    if not script: return []
    try:
        m, t, u, s, fin = ask([{'text': ASK_QUIZ.format(title=title, script=script)}], max_out=8000)
    except Exception as e:
        print('  이해 시험 문제 못 만듦:', str(e)[:100]); return []
    log({'kind': 'quiz', 'model': m, 'usage': u, 'sec': s})
    return [q for q in (jblock(t).get('q') or []) if q.get('question') and q.get('answer')]


def rival_once(vpart, rival, title, ours_first):
    yt = {'file_data': {'file_uri': f'https://www.youtube.com/watch?v={rival}'}}
    which = ('A가 우리 영상, B가 같은 주제로 조회가 많이 나온 경쟁 영상입니다.' if ours_first else
             'A가 같은 주제로 조회가 많이 나온 경쟁 영상, B가 우리 영상입니다.')
    parts = [vpart, yt] if ours_first else [yt, vpart]
    m, t, u, s, fin = ask(parts + [{'text': ASK_RIVAL.format(who=WHO, which=which, rules=RULES)}])
    log({'kind': 'rival', 'rival': rival, 'model': m, 'usage': u, 'sec': s})
    j = jblock(t)
    flip = lambda v: v if ours_first or v not in ('A', 'B') else {'A': 'B', 'B': 'A'}[v]   # 결과를 늘 '우리=A'로 맞춤
    j['criteria'] = {k: flip(v) for k, v in (j.get('criteria') or {}).items()}; j['overall'] = flip(j.get('overall'))
    return m, t, u, s, j


def main(a):
    if not a or a[0].startswith('-'): print(open(__file__, encoding='utf-8').read().split('import datetime')[0]); return 2
    code = a[0].upper()
    opt = lambda k, d=None: (a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) and not a[a.index(k) + 1].startswith('--') else d)
    d = os.path.join(EP, code)
    if not os.path.isdir(d): print('편 폴더 없음:', d); return 2
    meta = json.load(open(os.path.join(d, 'meta.json'), encoding='utf-8'))
    path = find_video(code, meta, opt('--video'))
    if not path: print('최종 mp4 없음 — meta.json video·work/video/out 확인:', meta.get('video')); return 2
    busy = render_busy(code, path)
    if busy: print('렌더 중이라 건드리지 않음:', busy); return BUSY
    rival = opt('--rival'); cal = '--calibrate' in a
    cal_vid = (opt('--calibrate') or find_vid(code)) if cal else None
    if cal and not cal_vid: print('공개 videoId를 못 찾음 — --calibrate <videoId>'); return 2
    if today_count('view') >= VIEW_CAP: print(f'오늘 기계 시청 {VIEW_CAP}편 다 씀 — 다음 날'); return 3
    orders = [True] if '--one-order' in a else [True, False]
    if rival and today_count('rival') + len(orders) > RIVAL_CAP: print(f'오늘 경쟁 영상 {RIVAL_CAP}번 다 씀 — 경쟁 비교 없이 진행'); rival = None
    res = {'high': 'MEDIA_RESOLUTION_HIGH', 'default': None}[opt('--res', 'high')]
    title = meta.get('title', '')
    T0 = time.time()
    quiz = [] if '--no-quiz' in a else make_quiz(title, script_lines(d))
    if quiz: print(f'  ⓪ 이해 시험 {len(quiz)}문제 만듦')
    print(f'[{code}] {os.path.basename(path)} ({os.path.getsize(path) / 1e6:.0f}MB) 올리는 중')
    f = upload(path, f'{code} {os.path.basename(path)}')
    dur = float(str((f.get('videoMetadata') or {}).get('videoDuration', '0s')).rstrip('s') or 0)
    vpart = {'file_data': {'mime_type': 'video/mp4', 'file_uri': f['uri']}}
    qs = '\n'.join(f"{i}) {q['question']}  " + '  '.join(f'{k}. {v}' for k, v in q['options'].items()) for i, q in enumerate(quiz, 1))
    prompt = ASK_OURS.format(who=WHO, rules=RULES, title=title, thumb=(meta.get('thumb_text_top', '') + ' / ' + meta.get('thumb_text', '')).strip(' /'),
                             quiz=QUIZ_BLOCK.format(qs=qs) if quiz else '')
    print(f'  ① 우리 영상 보는 중({mmss(dur)}, 화면 {res or "기본"})')
    try:
        m1, t1, u1, s1, fin1 = ask([vpart, {'text': prompt}], res)
    except AllBlocked as e:
        print('멈춤:', e); log({'kind': 'blocked', 'ep': code}); return 3
    log({'kind': 'view', 'ep': code, 'model': m1, 'usage': u1, 'sec': s1})
    j1 = jblock(t1)
    finds = j1.get('findings') or []
    crit_all = [x for x in finds if '치명' in str(x.get('severity', ''))]
    kind = lambda x: str(x.get('kind', '')).replace(' ', '')
    crit = [x for x in crit_all if kind(x) in JUDGE_KINDS]      # 판정에 세는 것([TEA]·[C2V])
    ref = [x for x in crit_all if kind(x) not in JUDGE_KINDS]   # 치명이라 했지만 사람과 맞는다는 근거 없는 종류 → 참고만
    ss = {k: float(v) for k, v in (j1.get('slideshow') or {}).items() if isinstance(v, (int, float))}
    ss_avg = sum(ss.values()) / len(ss) if ss else None   # [OM] 슬라이드쇼 위험 — 12/3부터 참고만(판정에 안 셈)
    qa = j1.get('quiz') or []
    q_ok = sum(1 for q, ans in zip(quiz, qa) if str(ans).strip()[:1].upper() == q['answer'].strip()[:1].upper())

    rv = []   # 경쟁 비교 — 실패해도 ① 결과는 남긴다
    if rival:
        for of in orders:
            print('  ② 경쟁 영상과 나란히', rival, '(우리=A)' if of else '(우리=B)')
            try: rv.append((of,) + rival_once(vpart, rival, title, of))
            except AllBlocked as e: print('경쟁 비교 멈춤:', e); log({'kind': 'blocked', 'ep': code, 'rival': rival}); break
            except Exception as e: print('경쟁 비교 실패:', str(e)[:200]); rv.append((of, '-', f'(실패: {str(e)[:200]})', {}, 0, {})); break
    cal_out = None
    if cal:
        print('  ③ 실제 시청 지속 곡선과 맞대는 중', cal_vid)
        wins = j1.get('windows') or []
        leave = [w.get('t') for w in wins if str(w.get('type', '')) in ('급락', '서서히')]
        out = {w.get('t'): w.get('out') for w in wins if w.get('t') is not None}
        try: cal_out = calibrate(cal_vid, dur, leave, out)
        except Exception as e: cal_out = (None, f'곡선 받기 실패: {str(e)[:200]}')
    wall = round(time.time() - T0)

    verdict = 'VIEWER: 공개 가능' if not crit else f'VIEWER: 고칠 것 {len(crit)}개'
    tok = lambda u: f"입력 {u.get('promptTokenCount', 0):,} · 출력 {u.get('candidatesTokenCount', 0):,} · 생각 {u.get('thoughtsTokenCount', 0):,} · 합계 {u.get('totalTokenCount', 0):,}"
    aes = j1.get('aes') or {}
    L = [verdict, '',
         f"# 기계 시청자(2판 — 공개 출처 기준) — {code} 「{title}」",
         f"- 본 파일: `{os.path.relpath(path, os.path.dirname(HERE)).replace(os.sep, '/')}` ({mmss(dur)}, {os.path.getsize(path) / 1e6:.0f}MB, 수정 {datetime.datetime.fromtimestamp(os.path.getmtime(path)):%m-%d %H:%M})",
         f"- 공개 예정: {meta.get('publishAt', '?')} · 돌린 때: {datetime.datetime.now():%Y-%m-%d %H:%M} · 걸린 시간 {wall // 60}분 {wall % 60}초",
         f"- ① 우리 영상: {m1} · 화면 {res or '기본'} · {s1}초 · {tok(u1)}{'' if fin1 == 'STOP' else ' · 끝난 이유 ' + str(fin1)}",
         "- 판정 규칙[OM reviewer 결정 규칙 + TEA Table 4]: 화면결함·시각관련성·배치 종류의 치명 지적 0개 = 공개 가능, 1개 이상 = 고칠 것 N개. 나머지(내용·흐름·소리·슬라이드쇼 위험·시청 지속 예측·이해 시험)는 사람 판단과 맞는다는 근거가 없어 참고만. 기계 판정이므로 PD가 그 시각을 열어 확인한 뒤 고친다.",
         '- 출처: 유튜브 고객센터 9314415[YT] · Code2Video stage4·stage5_eva[C2V] · Paper2Video PresentArena·PresentQuiz[P2V] · OpenMontage slideshow_risk·reviewer[OM] · arXiv 2512.21402[UV] — URL은 work/viewer.py 맨 위', '',
         '## 한눈에',
         f"- 첫 30초가 제목·썸네일 기대와 맞나[YT Intro]: {j1.get('intro_match', '?')} · 약속한 답이 나왔나[OM]: {j1.get('promise_kept', '?')} ({j1.get('promise_t', '?')})",
         '- 판정에 쓰는 점수[TEA 사람 상관 0.72·0.42, 각 20점]: ' + ' · '.join(f"{n} {aes.get(k, '?')}" for k, n in AES_KEYS if k in JUDGE_AES),
         '- 참고만 점수[C2V, 각 20점 — TEA 사람 상관 0.14~0.17 또는 측정 없음]: ' + ' · '.join(f"{n} {aes.get(k, '?')}" for k, n in AES_KEYS if k not in JUDGE_AES),
         '- (참고) 슬라이드쇼 위험[OM, 0~5 낮을수록 좋음]: ' + ' · '.join(f"{n} {ss.get(k, '?')}" for k, n in SS_KEYS) + (f" → 평균 {ss_avg:.2f} {ss_verdict(ss_avg)}" if ss_avg is not None else ''),
         f"- (참고) 이해 시험[P2V PresentQuiz]: {q_ok}/{len(quiz)} 맞힘" if quiz else '- 이해 시험: 안 함',
         f"- 지적: 치명(판정) {len(crit)} · 치명(참고) {len(ref)} · 제안 {sum(1 for x in finds if '제안' in str(x.get('severity', '')))} · 조사 {sum(1 for x in finds if '조사' in str(x.get('severity', '')))}", '']
    if crit:
        L += ['## 공개 전에 꼭 고칠 것(치명 — 화면결함·시각관련성·배치)', *[f"{i}. [{x.get('t', '?')}] {x.get('kind', '')} | {x.get('what', '')} → {x.get('fix', '')}" for i, x in enumerate(crit, 1)], '']
    if ref:
        L += ['## 참고만(기계가 치명이라 했지만 사람과 맞는다는 근거 없는 종류)', *[f"- [{x.get('t', '?')}] {x.get('kind', '?')} | {x.get('what', '')} → {x.get('fix', '')}" for x in ref], '']
    if quiz:
        L += ['## 이해 시험 채점', *[f"{i}) {q['question']} — 정답 {q['answer']} · 기계 답 {qa[i - 1] if i - 1 < len(qa) else '없음'}" for i, q in enumerate(quiz, 1)], '']
    L += ['## 기계 시청자 보고(원문)', '', strip_json(t1), '']
    if rv:
        L += [f'## 경쟁 영상과 나란히[P2V PresentArena] — https://www.youtube.com/watch?v={rival}']
        ok = [r for r in rv if r[5]]
        if ok:
            L += ['| 기준 | ' + ' | '.join('우리=A 순서' if r[0] else '우리=B 순서' for r in ok) + ' | 합친 결과 |', '|---|' + '---|' * (len(ok) + 1)]
            def comb(vs):
                s = sum(1 if v == 'A' else -1 if v == 'B' else 0 for v in vs)
                return '우리' if s > 0 else '경쟁' if s < 0 else '같음'
            name = lambda v: '우리' if v == 'A' else '경쟁' if v == 'B' else (v or '?')
            for k, n in CRIT_KEYS + [('overall', '종합')]:
                vs = [(r[5].get('criteria') or {}).get(k) if k != 'overall' else r[5].get('overall') for r in ok]
                L.append(f'| {n} | ' + ' | '.join(name(v) for v in vs) + f' | {comb(vs)} |')
            L.append('')
        for r in rv:
            L += [f"### {'우리=A' if r[0] else '우리=B(경쟁=A)'} 순서 — {r[1]} · {r[4]}초 · {tok(r[3])}", '', strip_json(r[2]), '']
    if cal:
        L += [f'## 보정 — 기계 예측 vs 실제 시청 지속(https://www.youtube.com/watch?v={cal_vid}, ytanalytics audienceWatchRatio, {datetime.date.today()} 기준)',
              "기계 '나감' = 1번에서 급락·서서히로 예측한 구간[YT 용어].", '', cal_out[1], '']
    L += ['## 기계가 남긴 JSON', '```json', json.dumps(j1, ensure_ascii=False, indent=1), '```']
    os.makedirs(os.path.join(d, 'check'), exist_ok=True)
    base = os.path.join(d, 'check', f'viewer_{datetime.date.today():%m%d}'); out = base + '.md'; k = 0
    while os.path.exists(out): k += 1; out = f'{base}_{chr(97 + k)}.md'
    open(out, 'w', encoding='utf-8').write('\n'.join(L) + '\n')
    print(verdict); print('저장', out, f'· {wall}초')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
