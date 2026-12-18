// BD-1 견본 카드(12/18): 큰 숫자 하나 + 그 숫자가 무엇인지 한 줄 + 그림 하나. 토큰 parts/fm.tsx(바탕·카드·잉크·주황).
import React from 'react';
import {AbsoluteFill, useCurrentFrame, interpolate, Easing} from 'remotion';
import {T, F, FONT_CSS, CL} from '../parts/fm';

const GREY = '#d3d7de'; // 비교 대상 막대(무채색)
// 글자 폭 어림(em): 한글 1 · 숫자·% 0.62 · 빈칸 0.28 · 점 0.3 → 왼쪽 칸 820px에 맞는 크기(최대 200)
const emW = (t: string) => [...t].reduce((a, c) => a + (/[가-힣]/.test(c) ? 1 : c === ' ' ? 0.28 : c === '.' ? 0.3 : 0.62), 0);
const bigPx = (t: string) => Math.min(200, Math.floor(800 / emW(t)));
const up = (f: number, a: number, d = 18) => interpolate(f, [a, a + d], [0, 1], {...CL, easing: Easing.out(Easing.cubic)});

export type CardData = {kind: 'pair' | 'deals'; chip: string; big: string; label: string; source: string;
  bars?: {name: string; n: string; v: number; on: boolean}[]; deals?: {when: string; amt: string; v: number; on: boolean}[]};

const Frame: React.FC<{d: CardData; children: React.ReactNode}> = ({d, children}) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: T.bg}}>
      <style>{FONT_CSS}</style>
      <div style={{position: 'absolute', left: 96, top: 64, ...F, fontWeight: 700, fontSize: 32, color: T.ink2}}>{d.chip}</div>
      <div style={{position: 'absolute', left: 96, right: 96, top: 136, bottom: 136, background: T.surface, borderRadius: 32, overflow: 'hidden'}}>
        <div style={{position: 'absolute', left: 96, top: 0, bottom: 0, width: 820, display: 'flex', flexDirection: 'column', justifyContent: 'center', opacity: up(f, 0)}}>
          <div style={{...F, fontWeight: 700, fontSize: bigPx(d.big), lineHeight: `${bigPx(d.big) + 10}px`, color: T.accent, letterSpacing: -4, whiteSpace: 'nowrap'}}>{d.big}</div>
          <div style={{...F, fontWeight: 500, fontSize: 48, lineHeight: '64px', color: T.ink, marginTop: 28}}>{d.label}</div>
        </div>
        <div style={{position: 'absolute', left: 960, right: 80, top: 72, bottom: 72}}>{children}</div>
      </div>
      <div style={{position: 'absolute', left: 96, right: 96, bottom: 64, ...F, fontWeight: 500, fontSize: 26, color: T.ink3}}>{d.source}</div>
    </AbsoluteFill>
  );
};

export const PairCard: React.FC<{d: CardData}> = ({d}) => {
  const f = useCurrentFrame();
  const bars = d.bars!; const max = Math.max(...bars.map((b) => b.v));
  const H = 480, BW = 200;
  return (
    <Frame d={d}>
      <div style={{position: 'absolute', left: 40, right: 0, bottom: 110, height: H + 90, display: 'flex', alignItems: 'flex-end', gap: 120}}>
        {bars.map((b, i) => {
          const p = up(f, 10 + i * 6, 26);
          return (
            <div key={b.name} style={{width: BW, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
              <div style={{...F, fontWeight: 700, fontSize: 60, lineHeight: '72px', color: b.on ? T.accent : T.ink2, opacity: p}}>{b.v.toFixed(1)}%</div>
              <div style={{width: BW, height: (b.v / max) * H * p, background: b.on ? T.accent : GREY, borderRadius: '16px 16px 0 0', marginTop: 12}} />
            </div>
          );
        })}
      </div>
      <div style={{position: 'absolute', left: 40, right: 0, bottom: 108, height: 3, background: T.ink, opacity: 0.85}} />
      <div style={{position: 'absolute', left: 40, right: 0, bottom: 0, height: 96, display: 'flex', gap: 120}}>
        {bars.map((b) => (
          <div key={b.name} style={{width: BW, textAlign: 'center', ...F}}>
            <div style={{fontWeight: 700, fontSize: 30, lineHeight: '42px', color: T.ink, whiteSpace: 'nowrap'}}>{b.name}</div>
            <div style={{fontWeight: 500, fontSize: 26, lineHeight: '36px', color: T.ink3}}>{b.n}</div>
          </div>
        ))}
      </div>
    </Frame>
  );
};

export const DealsCard: React.FC<{d: CardData}> = ({d}) => {
  const f = useCurrentFrame();
  const ds = d.deals!; const max = Math.max(...ds.map((x) => x.v));
  const W = 620;
  return (
    <Frame d={d}>
      <div style={{position: 'absolute', left: 40, right: 0, top: 0, bottom: 0, display: 'flex', flexDirection: 'column', justifyContent: 'center', gap: 72}}>
        {ds.map((x, i) => {
          const p = up(f, 10 + i * 14, 26);
          return (
            <div key={x.when} style={{opacity: interpolate(p, [0, 0.3], [0, 1], CL)}}>
              <div style={{display: 'flex', alignItems: 'baseline', gap: 20, ...F}}>
                <div style={{fontWeight: 500, fontSize: 34, color: T.ink2}}>{x.when}</div>
                <div style={{fontWeight: 700, fontSize: 48, color: x.on ? T.accent : T.ink}}>{x.amt}</div>
              </div>
              <div style={{width: (x.v / max) * W * p, height: 72, background: x.on ? T.accent : GREY, borderRadius: 14, marginTop: 16}} />
            </div>
          );
        })}
      </div>
    </Frame>
  );
};
