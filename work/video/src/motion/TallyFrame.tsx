// Tally 움직임 부품 ① 장면 틀 — 제목·형광 부제·흰 보드·정확한 값 칩([자막])·말 자막·출처를 안전 구역 안에만 둔다(2026-10-03 cloud/r1-remake-1003)
// 안전 구역: 오른쪽 아래 25%×20%(x>1440·y>864, 유튜브 끝 화면·구독 버튼 자리)와 맨 아래 5%(y>1026)에는 글자·그림을 두지 않는다.
// 보드(흰 판)는 x 100~1820 · y 236~852, 말 자막은 가운데 · 아래 끝 y 1024(1줄 60px, 한 쪽 18자), 출처 y 864~886. 토큰은 parts/fm(T·F)과 같다.
// 자막 규격 근거 research/longform/caption-spec-1011.md(상위 26편 실측, 10/11 순돌이 지시). 끝 화면 구간은 capX=760으로 옮겨 오른쪽 아래 금지 구역을 비운다.
// ── 10/17 롱폼 화면 기준(work/research/longform/visual-gap-1017.md 7절, 관문 work/bgcheck.py) ──
//   · 제목은 위 가운데 큰 글씨(최대 110px). 관문 잣대(426×240 줄였다 키운 OCR 상자)로 100px = 8.96%, 110px ≈ 9.8%. 판의 가장 큰 글자가 9% 이상(수페 9.1~9.6%, 우리 5.4~6.7%였다).
//     제목이 길어 줄면(한글 13자 넘음) 판 안 핵심 숫자를 110px 이상으로 둔다. 판 하나의 글자 줄은 8줄 이하(수페 7~9, 우리 10~13).
//   · art: 판마다 아이콘·사람 그림·사진 중 하나(수페 도식 화면 대부분). 무료 출처만, license 칸 필수. 실존 인물 얼굴·상표 금지.
//       icon = lucide-react 이름(ISC, 예 'PiggyBank') · src = public 아래 그림/사진(Pexels 등, credits.json에 출처)
//       국기는 node_modules/flag-icons/flags/4x3/<코드>.svg(MIT)를 public/flags/로 복사해 src로(kind 'flag')
//   · 같은 판은 20초까지. 판↔꽉 찬 실사(TallyBroll·StockShot)↔표를 번갈아 화면 전체 컷이 분당 3회 이상 나게 한다.
//   · bg(판 뒤에 어둡게 깐 실사)는 10/17부터 기본 아님 — 경쟁 롱폼 '배경 실사 5/5'는 대담 영상이라서였다. 실사는 판 뒤가 아니라 화면을 꽉 채운 장면으로.
import React from 'react';
import {AbsoluteFill, interpolate, useCurrentFrame, Easing, OffthreadVideo, Img, staticFile} from 'remotion';
import * as Lucide from 'lucide-react';
import {T, F, CL, FONT_CSS, Flame} from '../parts/fm';
import {PaperBg} from '../parts/human';
import {wordTimings, paginate, activeWord, pageOf, CaptionPage} from '../motion-proto/captionTiming';

export const SAFE = {W: 1920, H: 1080, left: 120, textRight: 1400, brX: 1440, brY: 864, bottom: 1026};
export const BOARD = {x: 100, y: 236, w: 1720, h: 616};

// ── 10/19 '클로드 티' 빼기(work/research/visual/no-claude-look-1019.md, 사장님 '내용 영상도 클로드 티를 벗어야 해') ──
//   · 바탕 = 구겨진 종이(PaperBg) 화면 전체. 흰 둥근 보드(테두리 2px·모서리 24)는 그리지 않는다(boardCard=true일 때만, 옛 편 호환).
//   · 제목 옆 lucide 아이콘 + 연주황 둥근 칸은 뺀다(아이콘 세트 티). art.src(자체 그림 art/obj/*.svg)만 칸 없이 그린다.
//   · '정확한 값' 검은 알약 꼬리표 → 출처 위 작은 글자 한 줄(상자 없음). 작은 글자 줄은 출처 포함 2줄까지.
//   · 장 칩(주황 알약) → 글자만. 말 자막은 반투명 짙은 띠(모서리 6, 수페·지식한입 꼴).
// ── 10/16 디자인 기준 v3: 장면 뒤 실사 사진·영상 — 10/17부터 롱폼 기본 아님(위 머리말). 쓰던 편 호환으로 남김 ──
// bg를 주면 화면 전체에 깔고(천천히 확대), 위를 어둡게 덮어 제목·부제·브랜드를 흰 글자로, 보드는 흰 카드로 띄운다. src = work/video/public 기준 경로.
export type TallyBg = {src: string; start?: number; kind?: 'video' | 'image'; x?: number};
const TallyBgLayer: React.FC<{bg: TallyBg}> = ({bg}) => {
  const f = useCurrentFrame();
  const z = 1.03 + Math.min(0.09, f * 0.00025);
  const st: React.CSSProperties = {position: 'absolute', left: 0, top: 0, width: 1920, height: 1080, objectFit: 'cover', objectPosition: `${bg.x ?? 50}% 50%`, transform: `scale(${z})`};
  const vid = bg.kind === 'video' || /\.mp4$/i.test(bg.src);
  return (
    <>
      {vid ? <OffthreadVideo src={staticFile(bg.src)} muted startFrom={Math.round((bg.start ?? 0) * 30)} style={st} /> : <Img src={staticFile(bg.src)} style={st} />}
      <div style={{position: 'absolute', inset: 0, background: 'rgba(8,9,12,0.38)'}} />
      <div style={{position: 'absolute', left: 0, top: 0, width: 1920, height: 300, background: 'linear-gradient(rgba(0,0,0,0.72), rgba(0,0,0,0))'}} />
      <div style={{position: 'absolute', left: 0, bottom: 0, width: 1920, height: 260, background: 'linear-gradient(rgba(0,0,0,0), rgba(0,0,0,0.6))'}} />
    </>
  );
};
const SH = '0 2px 0 rgba(0,0,0,0.6), 0 0 18px rgba(0,0,0,0.55)';

// 판마다 그림 하나(10/17) — kind는 무엇을 넣었는지(관문·기록용), license는 출처·라이선스 한 줄(예 'lucide ISC', 'Pexels 12345 무료', '자체 제작')
export type TallyArt = {kind: 'icon' | 'person' | 'photo' | 'flag'; license: string; icon?: string; src?: string; color?: string; size?: number};
export const TallyArtView: React.FC<{art: TallyArt; size?: number; dark?: boolean}> = ({art, size, dark}) => {
  const z = size ?? art.size ?? 104;
  if (art.icon && !art.src) return null;   // 10/19: lucide 아이콘 세트는 쓰지 않는다(클로드 티)
  if (art.icon) {
    const I = (Lucide as unknown as Record<string, React.FC<{size?: number; color?: string; strokeWidth?: number}>>)[art.icon];
    if (!I) throw new Error(`TallyArt: lucide 아이콘 이름 없음 '${art.icon}'`);
    return <div style={{width: z, height: z, borderRadius: z * 0.28, background: dark ? 'rgba(255,255,255,0.12)' : T.soft, display: 'flex', alignItems: 'center', justifyContent: 'center', flex: 'none'}}>
      <I size={z * 0.62} color={art.color ?? T.accent} strokeWidth={2.2} /></div>;
  }
  if (art.src) return <Img src={staticFile(art.src)} style={{width: art.kind === 'photo' ? z * 1.5 : z, height: z, objectFit: art.kind === 'photo' ? 'cover' : 'contain', borderRadius: art.kind === 'photo' ? 16 : 0, flex: 'none'}} />;
  throw new Error('TallyArt: icon·src 중 하나가 있어야 한다');
};

// 제목 크기: 한글 1em, 공백 0.3em, 그 밖 0.56em로 어림해 (1560 − 그림 칸) 안에 한 줄로. 최대 110px(관문 9%는 101px 이상), 최소 60px
export const titleSize = (t: string, room = 1560) => { const u = [...t].reduce((a, c) => a + (/[ㄱ-힝]/.test(c) ? 1 : /\s/.test(c) ? 0.3 : 0.56), 0); return Math.max(60, Math.min(110, Math.floor(room / Math.max(1, u)))); };

export type TallyLine = {text: string; cap?: string | null; frames: number};
export const tallyStarts = (lines: TallyLine[]) => { const out: number[] = []; let a = 0; for (const l of lines) { out.push(a); a += l.frames; } return out; };
export const tallyAt = (lines: TallyLine[], i: number | null | undefined) => (i == null || i < 0 || i >= lines.length) ? 1e9 : tallyStarts(lines)[i];
export const tallyIdx = (lines: TallyLine[], f: number) => { const st = tallyStarts(lines); let k = -1; st.forEach((a, i) => { if (f >= a) k = i; }); return k; };

// 출처는 자르지 않고 글자를 줄여 한 줄(x 120~1400)에 넣는다 — 한글 1em, 영문·숫자 0.56em로 어림
export const srcSize = (src: string) => { const u = [...('출처 ' + src)].reduce((a, c) => a + (/[ㄱ-힝]/.test(c) ? 1 : 0.56), 0); return Math.max(13, Math.min(19, Math.floor((SAFE.textRight - SAFE.left) / u))); };
// 11/8 motion: 출처 위 작은 줄(cap)도 같은 법 — 22px 고정·nowrap·overflow hidden이 긴 근거를 오른쪽에서 잘랐다(H-3 v5 30곳↑, PD 알림).
//   한 줄에 들게 22px에서 줄이고 하한은 출처와 같은 13px(새 기준 아님). 13px로도 넘치면 잘리지 않게 두 줄로 접고 위로 한 줄 올린다(작은 글자 출처 포함 2줄 규칙 —
//   이 경우 3줄이 되므로 capfit.py가 렌더 전에 '대본·props에서 줄여라'로 잡는다).
export const SMALL_MIN = 13;
export const smallUnits = (t: string) => [...t].reduce((a, c) => a + (/[ㄱ-힝]/.test(c) ? 1 : /\s/.test(c) ? 0.3 : 0.56), 0);
export const capLineSize = (cap: string) => Math.max(SMALL_MIN, Math.min(22, Math.floor((SAFE.textRight - SAFE.left) / Math.max(1, smallUnits(cap)))));
export const capFits = (cap: string) => smallUnits(cap) * SMALL_MIN <= SAFE.textRight - SAFE.left;

// 말 자막 쪽 나누기: 한 쪽 공백 뺀 18자, 5자 이하로 남는 꼬리 쪽은 앞 쪽에 붙인다(caption-spec 4장)
const CAP_MAX = 18, CAP_TAIL = 5;
const nsp = (t: string) => t.replace(/\s/g, '').length;
// 12/19 LEV-1(새 심사관 9장 비교): 18자 꽉 채워 자르면 '원금이 거의 / …', '있어서, 앞으로도 그렇게 갈지는 지난'처럼 쪽이 문장 중간 조각이 됐다.
//   쪽이 넘칠 때 ① 넘치는 단어가 쉼표·마침표로 끝나면 4자까지 더 담아 그 마디에서 끊고 ② 아니면 이 쪽 안의 마지막 쉼표·마침표(앞 쪽 7자 이상)에서 끊는다.
const CAP_SLACK = 4, CAP_MINP = 7, CAP_END = /[,.?!]$/;
const clausePages = (words: string[]): CaptionPage[] => {
  const pages: CaptionPage[] = []; let first = 0, len = 0, i = 0;
  const push = (a: number, b: number) => pages.push({first: a, last: b, text: words.slice(a, b + 1).join(' ')});
  while (i < words.length) {
    const l = words[i].length;
    if (i > first && len + l > CAP_MAX) {
      if (CAP_END.test(words[i]) && len + l <= CAP_MAX + CAP_SLACK) { push(first, i); first = ++i; len = 0; continue; }
      let cut = i - 1;
      for (let j = i - 2; j >= first; j--) if (CAP_END.test(words[j]) && words.slice(first, j + 1).join('').length >= CAP_MINP) { cut = j; break; }
      push(first, cut); first = cut + 1; len = words.slice(first, i).join('').length; continue;
    }
    len += l; i++;
  }
  if (first < words.length) push(first, words.length - 1);
  return pages;
};
export const capPages = (text: string): CaptionPage[] => {
  const words = text.split(/\s+/).filter(Boolean);
  const pages = clausePages(words);
  // 10/25 J-1 746초: '…조금 나오고, 안 / 사는 집은 한꺼번에' — 쪽 끝 부정 부사(안·못)는 다음 쪽으로 넘긴다(뒤 쪽만 보면 뜻이 뒤집힘)
  for (let k = 0; k < pages.length - 1; k++) {
    const p = pages[k];
    if (p.last > p.first && /^(안|못|한|두|세|네)$/.test(words[p.last])) {   // 11/28 PD CC-1: '주식 한 / 주로 보면'이 '주로(mainly)'로 읽힘(motion 심사 B·C) — 수 관형사도 다음 쪽으로
      const n = pages[k + 1];
      pages[k] = {first: p.first, last: p.last - 1, text: words.slice(p.first, p.last).join(' ')};
      pages[k + 1] = {first: p.last, last: n.last, text: words.slice(p.last, n.last + 1).join(' ')};
    }
  }
  if (pages.length > 1 && nsp(pages[pages.length - 1].text) <= CAP_TAIL) { const b = pages.pop() as CaptionPage; const a = pages.pop() as CaptionPage; pages.push({first: a.first, last: b.last, text: a.text + ' ' + b.text}); }
  return pages;
};
// 한 줄(nowrap)이 상자 maxWidth 1400 안에 들도록: 한글 1em, 그 밖 0.56em, 공백 0.3em로 어림해 60px에서 줄인다
const capSize = (t: string) => { const u = [...t].reduce((a, c) => a + (/[ㄱ-힝]/.test(c) ? 1 : /\s/.test(c) ? 0.3 : 0.56), 0); return Math.min(60, Math.floor(1330 / Math.max(1, u))); };

// 말 자막(가운데·아래 끝 y 1024, 한 쪽 18자) — TallyFrame·TallyBroll이 같이 쓴다
export const TallyCaption: React.FC<{lines: TallyLine[]; capX?: number}> = ({lines, capX = 960}) => {
  const f = useCurrentFrame();
  const k = tallyIdx(lines, f);
  const line = k >= 0 ? lines[k] : null; if (!line || !line.text.trim()) return null;
  const st = tallyStarts(lines)[k];
  const lo = interpolate(f, [st, st + 5], [0, 1], CL);
  const pages = capPages(line.text); const tm = wordTimings(line.text, line.frames, 0.92);
  const page = pages[pageOf(pages, Math.max(0, activeWord(tm, f - st)))]?.text ?? line.text;
  return (
    <div style={{position: 'absolute', left: capX - 700, width: 1400, bottom: 56, display: 'flex', justifyContent: 'center', opacity: lo}}>
      <div style={{...F, fontWeight: 700, fontSize: capSize(page), lineHeight: 1.25, color: '#fff', background: 'rgba(32,33,38,0.86)', padding: '10px 40px', borderRadius: 6, whiteSpace: 'nowrap', maxWidth: 1400}}>{page}</div>
    </div>
  );
};

export const TallyFrame: React.FC<{title: string; sub?: string | null; source?: string | null; chapter?: string | null; lines: TallyLine[]; children?: React.ReactNode; board?: boolean; boardCard?: boolean; capX?: number; bg?: TallyBg | null; art?: TallyArt | null; capTop?: number; plain?: boolean}> =
  ({title, sub, source, chapter, lines, children, board = true, boardCard = false, capX = 960, bg = null, art = null, capTop = 830, plain = false}) => {   // plain(12/18 채택안): 흰 바탕, 종이 질감·크림 없음   // capTop(10/20 PD X-1): 그래프 아래 날짜 글자와 [정확한 값] 띠가 겹치는 판은 띠를 제목 아래로
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 10], [0, 1], CL);
  const hl = interpolate(f, [6, 22], [0, 1], {...CL, easing: Easing.out(Easing.cubic)});
  const k = tallyIdx(lines, f);
  let cap: string | null = null; let capAt = 0;
  for (let i = 0; i <= k; i++) if (lines[i]?.cap) { cap = lines[i].cap as string; capAt = tallyStarts(lines)[i]; }
  const co = interpolate(f, [capAt, capAt + 8], [0, 1], CL);
  return (
    <AbsoluteFill style={{background: bg ? '#000' : plain ? '#fff' : T.bg}}>
      <style>{FONT_CSS}</style>
      {bg ? <TallyBgLayer bg={bg} /> : boardCard || plain ? null : <PaperBg />}
      {/* 10/17: 브랜드·장 칩은 왼쪽 위 작게, 제목은 위 가운데 크게(최대 110px), 그림(art)은 제목 왼쪽 */}
      <div style={{position: 'absolute', left: SAFE.left, top: 18, display: 'flex', alignItems: 'center', gap: 10, opacity: o}}>
        <Flame size={20} /><span style={{...F, fontWeight: 700, fontSize: 22, color: bg ? '#fff' : T.ink2, textShadow: bg ? SH : undefined}}>파이어맵</span>
        {chapter ? <div style={{...F, fontWeight: 700, fontSize: 22, color: bg ? '#fff' : T.accent, marginLeft: 10, textShadow: bg ? SH : undefined}}>{chapter}</div> : null}
      </div>
      <div style={{position: 'absolute', left: 180, width: 1560, top: sub ? 36 : 70, display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: o}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 24}}>
          {art ? <TallyArtView art={art} size={Math.min(112, titleSize(title, 1430) + 2)} dark={!!bg} /> : null}
          <div style={{...F, fontWeight: 700, fontSize: titleSize(title, art ? 1430 : 1560), color: bg ? '#fff' : T.ink, lineHeight: 1.1, letterSpacing: -2, whiteSpace: 'nowrap', textShadow: bg ? SH : undefined}}>{title}</div>
        </div>
        {sub ? (
          <div style={{position: 'relative', display: 'inline-block', marginTop: 8}}>
            <div style={{position: 'absolute', left: -6, top: 4, bottom: 2, width: `calc(${hl * 100}% + 12px)`, background: T.soft, borderRadius: 6}} />
            {/* 12/19 최소 글자 54px(B-61): 부제 30→54. 제목 묶음 위 끝 50→36으로 올려 아래 그림 자리를 덜 먹게 — 부제를 쓰는 옛 편은 그림 위쪽과 겹치는지 다시 봐야 함(BD-1 mo 장면은 부제 없음) */}
            <div style={{...F, position: 'relative', fontWeight: 700, fontSize: 54, color: T.ink2, whiteSpace: 'nowrap'}}>{sub}</div>
          </div>
        ) : null}
      </div>
      {board && (boardCard || bg) ? <div style={{position: 'absolute', left: BOARD.x, top: BOARD.y, width: BOARD.w, height: BOARD.h, background: bg ? 'rgba(255,255,255,0.96)' : '#fff', border: bg ? 'none' : `2px solid ${T.line}`, borderRadius: 24, opacity: o, boxShadow: bg ? '0 20px 60px rgba(0,0,0,0.45)' : undefined}} /> : null}
      {children}
      {cap ? <div style={{position: 'absolute', left: SAFE.left, top: capFits(cap) ? capTop : capTop - Math.round(SMALL_MIN * 1.3), width: SAFE.textRight - SAFE.left, opacity: co, ...F, fontWeight: 700, fontSize: capLineSize(cap), lineHeight: 1.3, color: bg ? '#f2f3f5' : T.ink2, whiteSpace: capFits(cap) ? 'nowrap' : 'normal', wordBreak: 'keep-all', textShadow: bg ? SH : undefined}}>{cap}</div> : null}
      <TallyCaption lines={lines} capX={capX} />
      {source ? <div style={{...F, fontWeight: 500, fontSize: srcSize(source), color: bg ? '#e8eaee' : T.ink3, textShadow: bg ? SH : undefined, position: 'absolute', left: SAFE.left, top: 864, whiteSpace: 'nowrap'}}>출처 {source}</div> : null}
    </AbsoluteFill>
  );
};
