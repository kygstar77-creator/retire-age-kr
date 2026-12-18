// 그래프 화면 틀: 흰 바탕 한 장 → 왼쪽 위 주황 띠 → 제목(결론 한 문장) → 부제(무엇을, 단위, 기간) → 그래프 → 출처.
// 카드·그림자·둥근 모서리·제목 위 꼬리표 글자 없음(tokens.md 1절). 글자는 모두 props.
import React from 'react';
import {AbsoluteFill, useCurrentFrame} from 'remotion';
import {C, FONT, T, Layout, Orient, Rect, layout, lines, plotTop, prog, useGfxFont, GfxSample, titleLayout, useT} from './tokens';

export type GfxCtx = {lo: Layout; plot: Rect; orient: Orient; f: number; start: number};
export const Ctx = React.createContext<GfxCtx | null>(null);
export const useGfx = () => {
  const c = React.useContext(Ctx);
  if (!c) throw new Error('gfx 부품은 <Frame> 안에서만 쓴다');
  return c;
};

// SVG 글자: PIL 기준점(la·ls·lm·ma·ms·rm…)과 같은 뜻으로 맞춘다.
export const Tx: React.FC<{x: number; y: number; s: React.ReactNode; size: number; w?: number; fill?: string; a?: string; op?: number}> =
  ({x, y, s, size, w = 500, fill = C.ink, a = 'ls', op = 1}) => {
    const h = a[0] === 'l' ? 'start' : a[0] === 'm' ? 'middle' : 'end';
    const v = a[1] === 's' ? 'alphabetic' : a[1] === 'm' ? 'central' : a[1] === 'a' ? 'text-before-edge' : 'alphabetic';
    return <text x={x} y={y} fontFamily={FONT} fontSize={size} fontWeight={w} fill={fill} textAnchor={h} dominantBaseline={v} opacity={op}>{s}</text>;
  };

export type FrameProps = {
  orient?: Orient;
  title: string | string[];   // 결론 문장. 'N장 · …' 꼬리표만 두면 gfxgate가 막는다
  sub?: string | string[];    // 정의·단위·기간
  source?: string;            // '출처: '는 부품이 붙인다. 질문(ask) 장면만 비워도 된다(gfxgate)
  brand?: string;             // 오른쪽 아래 이름(기본 '파이어맵')
  start?: number;             // 이 장면 안에서 그래프 움직임이 시작하는 프레임(기본 0)
  children?: React.ReactNode;
};

export const Frame: React.FC<FrameProps> = ({orient = 'h', title, sub, source, brand = '파이어맵', start = 0, children}) => {
  useGfxFont();
  const f = useCurrentFrame();
  const sm = React.useContext(GfxSample), Z = useT();   // 견본 시트만 다름(기본은 T·layout 그대로)
  const tpx = sm.titlePx ?? Z.title[0];
  const lo = {...titleLayout(layout(orient), tpx), ...(sm.lo ?? {})};
  const tl = lines(title), sl = lines(sub);
  const top = plotTop(lo, tl.length, sl.length);
  const plot = {...lo.plot, y0: top};
  const subY = lo.titleY + (tl.length - 1) * lo.titleLH + lo.subGap;
  const op = prog(f, start, 8);
  const src = source ? '출처: ' + source : '';
  return (
    <AbsoluteFill style={{background: C.bg}}>
      <svg width={lo.W} height={lo.H} viewBox={`0 0 ${lo.W} ${lo.H}`} style={{position: 'absolute', inset: 0}}>
        <rect x={lo.L} y={lo.markY} width={72} height={10} fill={C.acc} />
        {tl.map((t, i) => <Tx key={'t' + i} x={lo.L} y={lo.titleY + i * lo.titleLH} s={t} size={tpx} w={T.title[1]} />)}
        {sl.map((t, i) => <Tx key={'s' + i} x={lo.L} y={subY + i * lo.subLH} s={t} size={Z.sub[0]} w={Z.sub[1]} fill={C.tx2} />)}
        <Ctx.Provider value={{lo, plot, orient, f, start}}>{children}</Ctx.Provider>
        <g opacity={op}>
          {orient === 'h'
            ? <>{src && <Tx x={lo.L} y={lo.srcY} s={src} size={T.source[0]} w={T.source[1]} fill={C.tx3} />}
                <Tx x={lo.R} y={lo.srcY} s={brand} size={T.source[0]} w={700} fill={C.tx2} a="rs" /></>
            : <><Tx x={lo.L} y={lo.srcY} s={brand} size={T.source[0]} w={700} fill={C.tx2} />
                {src && <foreignObject x={lo.L} y={lo.srcY + 14} width={lo.R - lo.L} height={120}>
                  <div style={{fontFamily: FONT, fontSize: T.source[0], fontWeight: T.source[1], color: C.tx3, lineHeight: 1.45}}>{src}</div>
                </foreignObject>}</>}
        </g>
      </svg>
    </AbsoluteFill>
  );
};
