import React from 'react';
import {Composition} from 'remotion';
import {GenComps} from './GenComps';   // work/gen/run.py 생성 편 컴포지션(src/GenComps.tsx — 생성기가 만든다)
import {Weekly, WeeklyProps} from './Weekly';
import props from '../props.json';
import {Tour, TourProps, totalFrames, FPS} from './Tour';
import tour from '../tour.json';
import {A1, A1Props, a1Frames} from './A1';
import a1 from '../a1.json';
import {E1, E1Props, e1Frames} from './E1';
import e1 from '../e1.json';
import {D1, D1Props, d1Frames} from './D1';
import d1 from '../d1.json';
import {E2, E2Props, e2Frames} from './E2';
import e2 from '../e2.json';
import {N1, N1Props, n1Frames} from './N1';
import n1 from '../n1.json';
import {R1, R1Props, r1Frames} from './R1';
import r1 from '../r1.json';
import {M1, M1Props, m1Frames} from './M1';
import m1 from '../m1.json';
import {G1, G1Props, g1Frames} from './G1';
import g1 from '../g1.json';
import {C1, C1Props, c1Frames} from './C1';
import c1 from '../c1.json';
import {W1, W1Props, w1Frames} from './W1';
import w1 from '../w1.json';
import {W1016, W1016Props, w1016Frames} from './w1016';
import w1016 from '../w1016.json';
import {H1, H1Props, h1Frames} from './H1';
import h1 from '../h1.json';
import {H2, H2Props, h2Frames} from './H2';
import h2 from '../h2.json';
import {H3, H3Props, h3Frames} from './H3';
import h3 from '../h3.json';
import {J1, J1Props, j1Frames} from './J1';
import j1 from '../j1.json';
import {DETF1, DETF1Props, detf1Frames} from './DETF1';
import detf1 from '../detf1.json';
import {K1, K1Props, k1Frames} from './K1';
import k1 from '../k1.json';
import {P3, P3Props, p3Frames} from './P3';
import p3 from '../p3.json';
import {H4, H4Props, h4Frames} from './H4';
import h4 from '../h4.json';
import {N3, N3Props, n3Frames} from './N3';
import n3 from '../n3.json';
import {JT1, JT1Props, jt1Frames} from './JT1';
import jt1 from '../jt1.json';
import {H5, H5Props, h5Frames} from './H5';
import h5 from '../h5.json';
import {H6, H6Props, h6Frames} from './H6';
import h6 from '../h6.json';
import {NDG1, NDG1Props, ndg1Frames} from './NDG1';
import ndg1 from '../ndg1.json';
import {KOSPI1, KOSPI1Props, kospi1Frames} from './KOSPI1';
import kospi1 from '../kospi1.json';
import {CC1, CC1Props, cc1Frames} from './CC1';
import cc1 from '../cc1.json';
import {NDX1, NDX1Props, ndx1Frames} from './NDX1';
import ndx1 from '../ndx1.json';
import {MD1, MD1Props, md1Frames} from './MD1';
import md1 from '../md1.json';
import {SN1, SN1Props, sn1Frames} from './SN1';
import sn1 from '../sn1.json';
import {BD1, BD1Props, bd1Frames} from './BD1';
import bd1 from '../bd1.json';
import {LEV1, LEV1Props, lev1Frames} from './LEV1';
import lev1 from '../lev1.json';
import {SQ1, SQ1Props, sq1Frames} from './SQ1';
import sq1 from '../sq1.json';
import {P1, P1Props, p1Frames} from './P1';
import p1 from '../p1.json';
import {T1, T1Props, t1Frames} from './T1';
import {N2, N2Props, n2Frames} from './N2';
import n2 from '../n2.json';
import t1 from '../t1.json';
import {X1, X1Props, x1Frames} from './X1';
import x1 from '../x1.json';
import {C2, C2Props, c2Frames} from './C2';
import c2 from '../c2.json';
import {MotionKit} from './MotionKit';
import {M1S, M1SProps, m1sFrames} from './M1S';
import m1s from '../m1s.json';
import {ShortIntro, ShortIntroProps, introFrames} from './motion/ShortIntro';
import introE2 from '../intro_e2_interest.json';
import {ShortIntroBars, ShortIntroBarsProps, introBarsFrames} from './motion/ShortIntroBars';
import introBars from '../intro_bars_template.json';

export const Root: React.FC = () => {
  const p = props as unknown as WeeklyProps;
  const total = p.scenes.reduce((a, s) => a + s.frames, 0);
  const tp = tour as unknown as TourProps;
  const ap = a1 as unknown as A1Props;
  const ep1 = e1 as unknown as E1Props;
  const dp1 = d1 as unknown as D1Props;
  const ep2 = e2 as unknown as E2Props;
  const np1 = n1 as unknown as N1Props;
  const rp1 = r1 as unknown as R1Props;
  const mp1 = m1 as unknown as M1Props;
  const gp1 = g1 as unknown as G1Props;
  const cp1 = c1 as unknown as C1Props;
  const wp1 = w1 as unknown as W1Props;
  const wp2 = w1016 as unknown as W1016Props;
  const hp1 = h1 as unknown as H1Props;
  const hp2 = h2 as unknown as H2Props;
  const hp3 = h3 as unknown as H3Props;
  const jp1 = j1 as unknown as J1Props;
  const detp1 = detf1 as unknown as DETF1Props;
  const kp1 = k1 as unknown as K1Props;
  const pp3 = p3 as unknown as P3Props;
  const hh4 = h4 as unknown as H4Props;
  const nn3 = n3 as unknown as N3Props;
  const jjt1 = jt1 as unknown as JT1Props;
  const hh5 = h5 as unknown as H5Props;
  const hh6 = h6 as unknown as H6Props;
  const nd1 = ndg1 as unknown as NDG1Props;
  const kk1 = kospi1 as unknown as KOSPI1Props;
  const ccq = cc1 as unknown as CC1Props;
  const nx1 = ndx1 as unknown as NDX1Props;
  const mm1 = md1 as unknown as MD1Props;
  const sn1p = sn1 as unknown as SN1Props;
  const bd1p = bd1 as unknown as BD1Props;
  const lev1p = lev1 as unknown as LEV1Props;
  const sqq = sq1 as unknown as SQ1Props;
  const pp1 = p1 as unknown as P1Props;
  const tp1 = t1 as unknown as T1Props;
  const np2 = n2 as unknown as N2Props;
  const xp1 = x1 as unknown as X1Props;
  const cp2 = c2 as unknown as C2Props;
  return (
    <>
    <Composition
      id="Weekly"
      component={Weekly as unknown as React.FC<Record<string, unknown>>}
      durationInFrames={total}
      fps={p.fps}
      width={1920}
      height={1080}
      defaultProps={p as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => {
        const q = pp as unknown as WeeklyProps;
        return {durationInFrames: q.scenes.reduce((a, s) => a + s.frames, 0)};
      }}
    />
    <Composition id="Tour" component={Tour as unknown as React.FC<Record<string, unknown>>} durationInFrames={totalFrames(tp)} fps={FPS}
      width={1920} height={1080} defaultProps={tp as unknown as Record<string, unknown>} />
    <Composition id="A1" component={A1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={a1Frames(ap)} fps={ap.fps}
      width={1920} height={1080} defaultProps={ap as unknown as Record<string, unknown>} />
    <Composition id="E1" component={E1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={e1Frames(ep1)} fps={ep1.fps}
      width={1920} height={1080} defaultProps={ep1 as unknown as Record<string, unknown>} />
    <Composition id="D1" component={D1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={d1Frames(dp1)} fps={dp1.fps}
      width={1920} height={1080} defaultProps={dp1 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: d1Frames(pp as unknown as D1Props)})} />
    <Composition id="E2" component={E2 as unknown as React.FC<Record<string, unknown>>} durationInFrames={e2Frames(ep2)} fps={ep2.fps}
      width={1920} height={1080} defaultProps={ep2 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: e2Frames(pp as unknown as E2Props)})} />
    <Composition id="N1" component={N1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={n1Frames(np1)} fps={np1.fps}
      width={1920} height={1080} defaultProps={np1 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: n1Frames(pp as unknown as N1Props)})} />
    <Composition id="R1" component={R1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={r1Frames(rp1)} fps={rp1.fps}
      width={1920} height={1080} defaultProps={rp1 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: r1Frames(pp as unknown as R1Props)})} />
    <Composition id="M1" component={M1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={m1Frames(mp1)} fps={mp1.fps}
      width={1920} height={1080} defaultProps={mp1 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: m1Frames(pp as unknown as M1Props)})} />
    <Composition id="G1" component={G1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={g1Frames(gp1)} fps={gp1.fps}
      width={1920} height={1080} defaultProps={gp1 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: g1Frames(pp as unknown as G1Props)})} />
    <Composition id="C1" component={C1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={c1Frames(cp1)} fps={cp1.fps}
      width={1920} height={1080} defaultProps={cp1 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: c1Frames(pp as unknown as C1Props)})} />
    <Composition id="W1" component={W1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={w1Frames(wp1)} fps={wp1.fps}
      width={1920} height={1080} defaultProps={wp1 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: w1Frames(pp as unknown as W1Props)})} />
    <Composition id="w1016" component={W1016 as unknown as React.FC<Record<string, unknown>>} durationInFrames={w1016Frames(wp2)} fps={wp2.fps}
      width={1920} height={1080} defaultProps={wp2 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: w1016Frames(pp as unknown as W1016Props)})} />
    <Composition id="H1" component={H1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={h1Frames(hp1)} fps={hp1.fps}
      width={1920} height={1080} defaultProps={hp1 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: h1Frames(pp as unknown as H1Props)})} />
    <Composition id="H2" component={H2 as unknown as React.FC<Record<string, unknown>>} durationInFrames={h2Frames(hp2)} fps={hp2.fps}
      width={1920} height={1080} defaultProps={hp2 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: h2Frames(pp as unknown as H2Props)})} />
    <Composition id="H3" component={H3 as unknown as React.FC<Record<string, unknown>>} durationInFrames={h3Frames(hp3)} fps={hp3.fps}
      width={1920} height={1080} defaultProps={hp3 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: h3Frames(pp as unknown as H3Props)})} />
    <Composition id="J1" component={J1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={j1Frames(jp1)} fps={jp1.fps}
      width={1920} height={1080} defaultProps={jp1 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: j1Frames(pp as unknown as J1Props)})} />
    <Composition id="DETF1" component={DETF1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={detf1Frames(detp1)} fps={detp1.fps}
      width={1920} height={1080} defaultProps={detp1 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: detf1Frames(pp as unknown as DETF1Props)})} />
    <Composition id="K1" component={K1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={k1Frames(kp1)} fps={kp1.fps}
      width={1920} height={1080} defaultProps={kp1 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: k1Frames(pp as unknown as K1Props)})} />
    <Composition id="P3" component={P3 as unknown as React.FC<Record<string, unknown>>} durationInFrames={p3Frames(pp3)} fps={pp3.fps}
      width={1920} height={1080} defaultProps={pp3 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: p3Frames(pp as unknown as P3Props)})} />
    <Composition id="H4" component={H4 as unknown as React.FC<Record<string, unknown>>} durationInFrames={h4Frames(hh4)} fps={hh4.fps}
      width={1920} height={1080} defaultProps={hh4 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: h4Frames(pp as unknown as H4Props)})} />
    <Composition id="N3" component={N3 as unknown as React.FC<Record<string, unknown>>} durationInFrames={n3Frames(nn3)} fps={nn3.fps}
      width={1920} height={1080} defaultProps={nn3 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: n3Frames(pp as unknown as N3Props)})} />
    <Composition id="SQ1" component={SQ1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={sq1Frames(sqq)} fps={sqq.fps}
      width={1920} height={1080} defaultProps={sqq as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: sq1Frames(pp as unknown as SQ1Props)})} />
    <Composition id="LEV1" component={LEV1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={lev1Frames(lev1p)} fps={lev1p.fps}
      width={1920} height={1080} defaultProps={lev1p as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: lev1Frames(pp as unknown as LEV1Props)})} />
    <Composition id="BD1" component={BD1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={bd1Frames(bd1p)} fps={bd1p.fps}
      width={1920} height={1080} defaultProps={bd1p as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: bd1Frames(pp as unknown as BD1Props)})} />
    <Composition id="SN1" component={SN1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={sn1Frames(sn1p)} fps={sn1p.fps}
      width={1920} height={1080} defaultProps={sn1p as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: sn1Frames(pp as unknown as SN1Props)})} />
    <Composition id="MD1" component={MD1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={md1Frames(mm1)} fps={mm1.fps}
      width={1920} height={1080} defaultProps={mm1 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: md1Frames(pp as unknown as MD1Props)})} />
    <Composition id="NDX1" component={NDX1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={ndx1Frames(nx1)} fps={nx1.fps}
      width={1920} height={1080} defaultProps={nx1 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: ndx1Frames(pp as unknown as NDX1Props)})} />
    <Composition id="CC1" component={CC1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={cc1Frames(ccq)} fps={ccq.fps}
      width={1920} height={1080} defaultProps={ccq as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: cc1Frames(pp as unknown as CC1Props)})} />
    <Composition id="KOSPI1" component={KOSPI1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={kospi1Frames(kk1)} fps={kk1.fps}
      width={1920} height={1080} defaultProps={kk1 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: kospi1Frames(pp as unknown as KOSPI1Props)})} />
    <Composition id="NDG1" component={NDG1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={ndg1Frames(nd1)} fps={nd1.fps}
      width={1920} height={1080} defaultProps={nd1 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: ndg1Frames(pp as unknown as NDG1Props)})} />
    <Composition id="H6" component={H6 as unknown as React.FC<Record<string, unknown>>} durationInFrames={h6Frames(hh6)} fps={hh6.fps}
      width={1920} height={1080} defaultProps={hh6 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: h6Frames(pp as unknown as H6Props)})} />
    <Composition id="H5" component={H5 as unknown as React.FC<Record<string, unknown>>} durationInFrames={h5Frames(hh5)} fps={hh5.fps}
      width={1920} height={1080} defaultProps={hh5 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: h5Frames(pp as unknown as H5Props)})} />
    <Composition id="JT1" component={JT1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={jt1Frames(jjt1)} fps={jjt1.fps}
      width={1920} height={1080} defaultProps={jjt1 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: jt1Frames(pp as unknown as JT1Props)})} />
    <Composition id="P1" component={P1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={p1Frames(pp1)} fps={pp1.fps}
      width={1920} height={1080} defaultProps={pp1 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: p1Frames(pp as unknown as P1Props)})} />
    <Composition id="N2" component={N2 as unknown as React.FC<Record<string, unknown>>} durationInFrames={n2Frames(np2)} fps={np2.fps}
      width={1920} height={1080} defaultProps={np2 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: n2Frames(pp as unknown as N2Props)})} />
    <Composition id="T1" component={T1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={t1Frames(tp1)} fps={tp1.fps}
      width={1920} height={1080} defaultProps={tp1 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: t1Frames(pp as unknown as T1Props)})} />
    <Composition id="X1" component={X1 as unknown as React.FC<Record<string, unknown>>} durationInFrames={x1Frames(xp1)} fps={xp1.fps}
      width={1920} height={1080} defaultProps={xp1 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: x1Frames(pp as unknown as X1Props)})} />
    <Composition id="C2" component={C2 as unknown as React.FC<Record<string, unknown>>} durationInFrames={c2Frames(cp2)} fps={cp2.fps}
      width={1920} height={1080} defaultProps={cp2 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: c2Frames(pp as unknown as C2Props)})} />
    <Composition id="ShortIntro" component={ShortIntro as unknown as React.FC<Record<string, unknown>>} durationInFrames={introFrames(introE2 as ShortIntroProps)} fps={30}
      width={1080} height={1920} defaultProps={introE2 as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: introFrames(pp as unknown as ShortIntroProps)})} />
    <Composition id="ShortIntroBars" component={ShortIntroBars as unknown as React.FC<Record<string, unknown>>} durationInFrames={introBarsFrames(introBars as ShortIntroBarsProps)} fps={30}
      width={1080} height={1920} defaultProps={introBars as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: introBarsFrames(pp as unknown as ShortIntroBarsProps)})} />
    <Composition id="M1S" component={M1S as unknown as React.FC<Record<string, unknown>>} durationInFrames={m1sFrames(m1s as unknown as M1SProps)} fps={30}
      width={1080} height={1920} defaultProps={m1s as unknown as Record<string, unknown>}
      calculateMetadata={({props: pp}) => ({durationInFrames: m1sFrames(pp as unknown as M1SProps)})} />
    <Composition id="MotionKit" component={MotionKit} durationInFrames={360} fps={30} width={1920} height={1080} />
    <GenComps />
    </>
  );
};
