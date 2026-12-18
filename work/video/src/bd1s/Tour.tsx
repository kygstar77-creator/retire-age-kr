// BD-1 견본 지도 이동(12/18): OpenFreeMap 분당 전체 → 선도지구 세 구역(샛별·양지·시범)에 차례로 다가가 구역을 칠하고 핀 → 빠지며 추가 선정 다섯 구역(청록).
// 구역 경계 = OSM 단지 경계(ODbL, Overpass 2026-12-18) — 구역 구성은 S1 국토부(2024-11-27)·S2 성남시(2026-09-29)·S5.
import React from 'react';
import {AbsoluteFill, useCurrentFrame, interpolate, Easing} from 'remotion';
import {T, F, FONT_CSS, CL} from '../parts/fm';
import {FrameMap, CreditBar, MapChip, camAt, project, fitCam, CamKey, Cam} from '../parts/map';
import {TEAL} from '../motion/DongMap';
import {pathOf, camFor, hideAllText} from './geo';
const PREP = hideAllText;   // 12/19 지도 타일 글자 끔(54px 미만) — 구역 이름은 아래 라벨

type Zone = {id: string; name: string; polys: number[][][]; lng: number; lat: number};
export type TourData = {z1: Zone[]; z2: Zone[]; start: Cam; chips: [string, string, string]; tag: string; legend: [string, string]; note: string};
// beats: [줄1 시작, 줄2 시작(세 구역 이름), 줄3 시작(추가 선정)] · total = 장면 길이. 화면 글자는 전부 d(props)에서 온다.
const SIDE: Record<string, [number, number]> = { // 라벨 상자 왼쪽 위(구역 가운데 기준 px) — 견본 화면 보고 손으로 고름
  saet: [40, -30], yang: [-250, -30], sib2: [40, -90], imae1: [-210, -24], sib1: [-230, -60], park: [-210, 6], pureun: [30, 20], hansol2: [-250, -10],
};
export const TOUR_FRAMES = 540;

export const Tour: React.FC<{d: TourData; beats?: number[]; total?: number}> = ({d, beats, total = TOUR_FRAMES}) => {
  const f = useCurrentFrame();
  const size = {w: 1920, h: 1080};
  const all = [...d.z1, ...d.z2];
  // 마지막 화면: 이매촌1(북쪽 끝 37.4053)~한솔마을2(남쪽 끝 37.3636)가 위 칩(y≈145) 아래·자막(y≈860) 위로 다 들어오게.
  // 12/18 본 렌더 관문: 12.4(끝 12.52)에서는 남쪽 끝 푸른마을·한솔마을2가 자막에 가려짐 → 끝 줌 12.2에서 세로 약 700px, 가운데 y≈480
  const endCam = camFor(127.1235, 37.38445, 12.08, 1000, 485);
  // 견본 박자(540프레임: 세 구역 90·195·300 도착, 405 빠짐)를 말 줄에 맞춘다 — 세 구역은 둘째 줄 안에서, 빠지며 추가 선정은 셋째 줄 시작에
  const b = beats && beats.length >= 3 ? beats : [0, 60, 360];
  const seg = (b[2] - b[1]) / 3;
  const stops = d.z1.map((z, i) => ({z, cam: {lng: z.lng, lat: z.lat, zoom: 14.7} as Cam, arrive: Math.round(b[1] + seg * i + Math.min(60, seg * 0.55)), leave: Math.round(b[1] + seg * (i + 0.92))}));
  const wide: Cam = {...d.start, zoom: d.start.zoom - 0.35};
  const keys: CamKey[] = [{f: 0, cam: wide}, {f: Math.max(24, b[1] - 20), cam: d.start}];
  stops.forEach((s) => { keys.push({f: s.arrive, cam: s.cam}); keys.push({f: s.leave, cam: s.cam}); });
  keys.push({f: b[2] + 45, cam: endCam}); keys.push({f: Math.max(b[2] + 46, total), cam: {...endCam, zoom: endCam.zoom + 0.12}});
  const cam = camAt(keys, f);
  const proj = (p: {lng: number; lat: number}) => project(cam, p, size);
  const z2p = interpolate(f, [b[2] + 40, b[2] + 80], [0, 1], CL);
  const chip = f < b[1] ? d.chips[0] : f < b[2] ? d.chips[1] : d.chips[2];
  const chipStart = f < b[1] ? 0 : f < b[2] ? b[1] : b[2];
  const label = (z: Zone, color: string, p: number, tag: string, big: boolean) => {
    const c = proj(z); const [ox, oy] = SIDE[z.id] ?? [30, -30];
    return (
      <div key={z.id + 'l'} style={{position: 'absolute', left: c.x + ox, top: c.y + oy, opacity: p, transform: `translateY(${(1 - p) * 10}px)`,
        background: '#fff', borderRadius: 14, padding: '6px 18px', display: 'flex', alignItems: 'center', gap: 12, whiteSpace: 'nowrap', boxShadow: '0 8px 24px rgba(0,0,0,0.18)'}}>
        <div style={{width: 22, height: 22, borderRadius: 5, background: color}} />
        {/* 12/19 최소 글자 54px(B-61): 이름·꼬리표 모두 54(전 36/28·24/20) */}
        <div style={{...F, fontWeight: 700, fontSize: 54, lineHeight: 1.15, color: T.ink}}>{z.name}</div>
        {tag ? <div style={{...F, fontWeight: 700, fontSize: 54, lineHeight: 1.15, color: color}}>{tag}</div> : null}
      </div>
    );
  };
  return (
    <AbsoluteFill style={{background: T.bg}}>
      <style>{FONT_CSS}</style>
      <FrameMap cam={cam} startCam={d.start} prepare={PREP} />
      <svg width={1920} height={1080} style={{position: 'absolute', left: 0, top: 0}}>
        {d.z2.map((z) => <path key={z.id} d={pathOf(z.polys, proj)} fill={TEAL} fillOpacity={0.34 * z2p} stroke={TEAL} strokeWidth={4} strokeOpacity={z2p} strokeLinejoin="round" />)}
        {stops.map((s) => {
          const p = interpolate(f, [s.arrive - 10, s.arrive + 12], [0, 1], CL);
          return <path key={s.z.id} d={pathOf(s.z.polys, proj)} fill={T.accent} fillOpacity={0.38 * p} stroke={T.accent} strokeWidth={5} strokeOpacity={p} strokeLinejoin="round" />;
        })}
      </svg>
      {d.z2.map((z) => label(z, TEAL, interpolate(f, [b[2] + 55, b[2] + 80], [0, 1], CL), '', false))}
      {/* 마지막 넓은 화면(추가 선정이 열린 뒤)에선 선도지구 꼬리표를 뺀다 — 색 설명 칸이 같은 말을 하고, 54px 라벨 여덟 개가 겹치지 않게 */}
      {stops.map((s) => label(s.z, T.accent, interpolate(f, [s.arrive - 2, s.arrive + 14], [0, 1], CL), z2p > 0 ? '' : d.tag, true))}
      <MapChip text={chip} p={interpolate(f, [chipStart, chipStart + 12], [0, 1], CL)} />
      {/* 12/19 색 설명 28→54, 두 줄로(가로 한 줄이면 약 1,200px) — 오른쪽 위 장 띠 바로 아래(구역 라벨이 모이는 가운데·아래를 피함) */}
      <div style={{position: 'absolute', right: 64, top: 110, opacity: z2p, background: '#fff', borderRadius: 16, padding: '14px 26px', display: 'flex', flexDirection: 'column', gap: 6, ...F, fontWeight: 700, fontSize: 54, lineHeight: 1.2, color: T.ink, boxShadow: '0 8px 24px rgba(0,0,0,0.18)'}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 16}}><div style={{width: 30, height: 30, borderRadius: 6, background: T.accent}} />{d.legend[0]}</div>
        <div style={{display: 'flex', alignItems: 'center', gap: 16}}><div style={{width: 30, height: 30, borderRadius: 6, background: TEAL}} />{d.legend[1]}</div>
      </div>
      <CreditBar note={d.note} />
    </AbsoluteFill>
  );
};
