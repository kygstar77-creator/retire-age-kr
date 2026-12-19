// 쪽 넘김 순서 페이드(12/19 코디 급건, BD-1 프레임 7200 '전용 84㎡ 실거래'와 '11월 전용 84㎡ 거래 세 건' 겹침).
//   옛 방식: 옛 쪽이 [b, b+10] 동안 사라지는 사이 새 쪽도 같은 10프레임 동안 나타나 두 쪽이 반씩 겹쳐 보였다.
//   지금: 옛 쪽이 [b, b+5]에 다 사라진 뒤 새 쪽이 [b+5, b+10]에 나타난다. 바뀜 전체 10프레임은 그대로라 새 쪽이 다 보이는 때(b+10)도 같다.
//   손품(bd1s/Sonpum)·LEV-1 손품(parts/lev1kit LSonpum)이 같이 쓰고, ovcheck.mjs가 쪽 바뀜 프레임을 여기서 구해 한 프레임씩 잰다.
//   ovcheck는 node로 이 파일을 바로 읽는다(타입만 벗겨 실행) — 다른 파일 import·enum·namespace를 넣지 않는다.
export const PAGE_FADE = 5;
const ramp = (f: number, a: number, d: number) => Math.min(1, Math.max(0, (f - a) / d));
// 쪽 i의 보이는 정도: a = 이 쪽이 시작하는 프레임, b = 다음 쪽이 시작하는 프레임(없으면 null)
export const pageWin = (f: number, a: number, b: number | null, first: boolean) =>
  (first ? 1 : ramp(f, a + PAGE_FADE, PAGE_FADE)) * (b == null ? 1 : 1 - ramp(f, b, PAGE_FADE));

export type PK = 'A' | 'B' | 'C';
export const pageOf = (key: string): PK | null => key.startsWith('f') ? 'A' : key === 'chart' ? 'B' : key === 'areas' || key === 'recent' ? 'C' : null;
// 손품 쪽 나누기: hi 순서대로 쪽을 넘기고, hi에 없는 쪽은 마지막 쪽 시간을 나눠 그 앞에
export const sonpumSeg = (d: {hi?: {key: string; at: number}[]; chart?: unknown; areas?: unknown; recent?: unknown}, beats: number[], total: number) => {
  const have: PK[] = ['A', ...(d.chart ? ['B' as PK] : []), ...(d.areas || d.recent ? ['C' as PK] : [])];
  const seg: {p: PK; a: number}[] = [{p: 'A', a: 0}];
  for (const h of d.hi ?? []) { const pk = pageOf(h.key); if (!pk || !have.includes(pk)) continue; if (seg[seg.length - 1].p !== pk) seg.push({p: pk, a: beats[h.at] ?? 1e9}); }
  const miss = have.filter((pk) => !seg.some((x) => x.p === pk));
  if (miss.length && seg.length === 1) {   // hi로 넘기는 쪽이 없으면: 칸이 열린 뒤(64) 남은 시간을 쪽 수로 나눔
    const span = (total - 64) / (1 + miss.length); miss.forEach((pk, i) => seg.push({p: pk, a: Math.round(64 + span * (i + 1))}));
  } else if (miss.length) {                // 마지막 쪽 시간을 나눠 빠진 쪽을 그 앞에
    const last = seg.pop()!; const span = (total - last.a) / (miss.length + 1);
    miss.forEach((pk, i) => seg.push({p: pk, a: Math.round(last.a + span * i)})); seg.push({p: last.p, a: Math.round(last.a + span * miss.length)});
  }
  return seg;
};
// LEV-1 손품 쪽 시작 프레임: pages = 각 쪽이 시작하는 말 줄 번호(없으면 [0, 2, 3])
export const lspPageStarts = (lines: {frames: number}[], pages?: number[]) => {
  const st: number[] = []; let a = 0; for (const l of lines) { st.push(a); a += l.frames; }
  return (pages ?? [0, 2, 3]).map((k) => st[Math.min(k, st.length - 1)] ?? 0);
};
