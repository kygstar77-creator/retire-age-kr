// 지도 이동 부품 (2026-12-17, 견본 MapDemo.tsx를 정식 부품으로 옮김) — 쓰는 법·출처·금지는 work/research/longform/loop/parts.md '지도 부품'
//
// 바탕지도: OpenFreeMap 벡터 타일(OpenMapTiles 스키마, OSM 데이터)만 쓴다. 타일은 로컬 캐시 서버(scripts/maptiles.mjs)가 준다.
//   렌더: node scripts/maptiles.mjs render <진입점> <컴포지션> <출력.mp4> [--props=...]
// 화면 출처는 CreditBar가 늘 띄운다: MAP_CREDIT. 설명란에는 MAP_DESC_CREDIT를 넣는다.
// 금지: 구글·카카오·네이버·브이월드 지도, 네이버 부동산 화면, 현재 매물(공인중개사법 제18조의2③).
//
// 입력은 데이터(MapMoveData)다: 지점 좌표·라벨, 이동 순서(route), 출처 문구. 길이는 mapMoveFrames(data, fps).
// 핀 라벨 자리: 지점에 멈춘 카메라에서 지도 위에 실제로 그려진 글자(지명·도로명)를 MapLibre에서 읽어
//   여덟 자리 중 지명이 가장 적게 깔리는 쪽에 라벨을 놓는다(화면 밖·자막 칩·출처 띠·다른 핀·마지막 점선도 피함).
//   핀 점이 지명 한가운데를 덮으면 그 지명만 지도에서 뺀다(hideUnderPin, 기본 켬).
import React, {useEffect, useRef, useState} from 'react';
import {AbsoluteFill, cancelRender, continueRender, delayRender, interpolate, useCurrentFrame, useVideoConfig, Easing} from 'remotion';
import {Map as MLMap} from 'maplibre-gl';
import {T, F, FONT_CSS, CL} from './fm';

export const MAP_STYLE_URL = 'http://127.0.0.1:8790/style.json';
export const MAP_CREDIT = 'OpenFreeMap © OpenMapTiles Data from OpenStreetMap';
export const MAP_DESC_CREDIT = 'OpenFreeMap © OpenMapTiles Data from OpenStreetMap — https://www.openstreetmap.org/copyright';
// 지도는 영상 크기의 절반(CSS px)으로 그리고 pixelRatio 2 + 2배 확대 → 영상 해상도 선명도, 지도 글자는 영상용으로 2배 크기
export const MAP_SCALE = 2;

export type LngLat = {lng: number; lat: number};
export type Cam = LngLat & {zoom: number};
// fly>0 이면 그 구간 가운데서 그만큼 더 멀리 빠졌다가 들어간다(먼 두 곳 사이 이동)
export type CamKey = {f: number; cam: Cam; fly?: number};
export type Size = {w: number; h: number};

// ── 웹 메르카토르(타일 512px, MapLibre와 같은 식) ──
const mx = (lng: number) => (lng + 180) / 360;
const my = (lat: number) => { const s = Math.sin((lat * Math.PI) / 180); return 0.5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI); };
const ilng = (x: number) => x * 360 - 180;
const ilat = (y: number) => (360 / Math.PI) * Math.atan(Math.exp((0.5 - y) * 2 * Math.PI)) - 90;
const ease = Easing.inOut(Easing.cubic);

// 카메라 키 사이 보간: 줌은 선형, 중심은 2^-zoom 가중(확대·축소 때 목표점이 자연스럽게 다가오게). fly 구간은 줌을 아치로.
export const camAt = (keys: CamKey[], f: number): Cam => {
  if (f <= keys[0].f) return keys[0].cam;
  for (let i = 0; i < keys.length - 1; i++) {
    const a = keys[i], b = keys[i + 1];
    if (f > b.f) continue;
    const t = ease((f - a.f) / Math.max(1, b.f - a.f));
    let zoom = a.cam.zoom + (b.cam.zoom - a.cam.zoom) * t;
    let w = t;
    if (b.fly && b.fly > 0) zoom -= b.fly * 4 * t * (1 - t);
    else if (Math.abs(b.cam.zoom - a.cam.zoom) > 0.05) { const s0 = Math.pow(2, -a.cam.zoom), s1 = Math.pow(2, -b.cam.zoom), s = Math.pow(2, -zoom); w = (s - s0) / (s1 - s0); }
    return {lng: ilng(mx(a.cam.lng) + (mx(b.cam.lng) - mx(a.cam.lng)) * w), lat: ilat(my(a.cam.lat) + (my(b.cam.lat) - my(a.cam.lat)) * w), zoom};
  }
  return keys[keys.length - 1].cam;
};

// 위경도 → 영상 좌표(px)
export const project = (cam: Cam, p: LngLat, size: Size) => {
  const ws = 512 * Math.pow(2, cam.zoom);
  return {x: ((mx(p.lng) - mx(cam.lng)) * ws + size.w / MAP_SCALE / 2) * MAP_SCALE, y: ((my(p.lat) - my(cam.lat)) * ws + size.h / MAP_SCALE / 2) * MAP_SCALE};
};

// 여러 지점이 화면에 다 들어오는 카메라(padX·padY = 가장자리 여백 비율)
export const fitCam = (pts: LngLat[], size: Size, padX = 0.16, padY = 0.22, maxZoom = 14): Cam => {
  const xs = pts.map((p) => mx(p.lng)), ys = pts.map((p) => my(p.lat));
  const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  const W = size.w / MAP_SCALE, H = size.h / MAP_SCALE;
  const zx = x1 > x0 ? Math.log2((W * (1 - 2 * padX)) / ((x1 - x0) * 512)) : maxZoom;
  const zy = y1 > y0 ? Math.log2((H * (1 - 2 * padY)) / ((y1 - y0) * 512)) : maxZoom;
  return {lng: ilng((x0 + x1) / 2), lat: ilat((y0 + y1) / 2), zoom: Math.min(maxZoom, zx, zy)};
};

// ── 바탕지도: 프레임마다 카메라를 맞추고 타일·글자가 다 그려질 때까지 기다린다 ──
// prepare: 첫 화면 전에 한 번 도는 함수(라벨 자리 계산 등). 모든 탭이 같은 카메라 순서로 돌도록 지도는 startCam에서 시작한다.
export const FrameMap: React.FC<{cam: Cam; startCam?: Cam; styleUrl?: string; prepare?: (m: MLMap) => Promise<void>}> = ({cam, startCam, styleUrl = MAP_STYLE_URL, prepare}) => {
  const {width, height} = useVideoConfig();
  const W = width / MAP_SCALE, H = height / MAP_SCALE;
  const ref = useRef<HTMLDivElement>(null);
  const [map, setMap] = useState<MLMap | null>(null);
  const [h0] = useState(() => delayRender('지도 불러오기', {timeoutInMilliseconds: 180000}));
  useEffect(() => {
    let m: MLMap | null = null;
    let ready = false;
    (async () => {
      await Promise.all([document.fonts.load("500 20px 'PD'"), document.fonts.load("700 20px 'PD'")]).catch(() => null);
      const c0 = startCam ?? cam;
      m = new MLMap({container: ref.current!, style: styleUrl, center: [c0.lng, c0.lat], zoom: c0.zoom, interactive: false,
        attributionControl: false, fadeDuration: 0, pixelRatio: MAP_SCALE, localIdeographFontFamily: "'PD', 'Malgun Gothic', sans-serif",
        canvasContextAttributes: {preserveDrawingBuffer: true, antialias: true}});
      m.on('error', (e: any) => {
        const st = e?.error?.status;
        // 스타일을 못 받으면 = 캐시 서버가 꺼져 있음, 503 = 서버가 약관 한도에서 멈춤 → 빈 지도로 찍지 않고 렌더를 멈춘다
        if (!ready || st === 503) cancelRender(new Error(`지도 실패(${st ?? e?.error?.message ?? e}): node scripts/maptiles.mjs serve 로 타일 서버를 켰는지, 한도에 걸렸는지 본다`));
        else console.warn('지도 경고', e?.error?.message ?? e);
      });
      await new Promise<void>((r) => m!.once('idle', () => r()));
      ready = true;
      if (prepare) await prepare(m);
      setMap(m);
      continueRender(h0);
    })().catch((e) => cancelRender(e));
    return () => { m?.remove(); };
  }, []);
  useEffect(() => {
    if (!map) return;
    const h = delayRender('지도 이동', {timeoutInMilliseconds: 180000});
    map.jumpTo({center: [cam.lng, cam.lat], zoom: cam.zoom});
    map.once('idle', () => continueRender(h));
    map.triggerRepaint();
  }, [map, cam.lng, cam.lat, cam.zoom]);
  return <div style={{position: 'absolute', left: 0, top: 0, width: W, height: H, transform: `scale(${MAP_SCALE})`, transformOrigin: '0 0'}}><div ref={ref} style={{width: W, height: H}} /></div>;
};

// 카메라를 옮기고 다 그려질 때까지 기다림(prepare 안에서)
export const jumpIdle = (m: MLMap, c: Cam) => new Promise<void>((r) => { m.jumpTo({center: [c.lng, c.lat], zoom: c.zoom}); m.once('idle', () => r()); m.triggerRepaint(); });

// ── 핀 라벨: 크기는 글꼴로 재서 고정(자리 계산과 화면이 같은 상자) ──
export type Side = 'right' | 'left' | 'up' | 'down' | 'right-up' | 'left-up' | 'right-down' | 'left-down';
export const SIDES: Side[] = ['right-up', 'left-up', 'right', 'left', 'right-down', 'left-down', 'up', 'down'];
export type Box = {x: number; y: number; w: number; h: number};
let _ctx: CanvasRenderingContext2D | null = null;
export const textW = (s: string, weight: number, px: number) => {
  if (!_ctx) _ctx = document.createElement('canvas').getContext('2d');
  _ctx!.font = `${weight} ${px}px PD, 'Malgun Gothic', sans-serif`;
  return Math.ceil(_ctx!.measureText(s).width);
};
export type PinText = {name: string; value?: string; tag?: string};
// value가 있으면 큰 카드(이름 + 큰 숫자 + 꼬리표), 없으면 이름 한 줄 작은 카드
export const pinCardSize = (p: PinText) => p.value
  ? {w: 52 + Math.max(textW(p.name, 700, 34), textW(p.value, 700, 72) + (p.tag ? 14 + 24 + textW(p.tag, 700, 26) : 0)), h: 152}
  : {w: 36 + textW(p.name, 700, 34), h: 60};
const GAP = 36;
// 핀 점(0,0) 기준 라벨 상자 왼쪽 위
export const sideOffset = (side: Side, w: number, h: number) => {
  const r = side.includes('right'), l = side.includes('left'), u = side.includes('up'), d = side.includes('down');
  const x = r ? GAP : l ? -GAP - w : -w / 2;
  const y = (r || l) && !u && !d ? -h / 2 : u ? -GAP * (r || l ? 0.6 : 1) - h : GAP * (r || l ? 0.6 : 1);
  return {x, y};
};

export const Pin: React.FC<PinText & {x: number; y: number; p: number; ox: number; oy: number; color?: string}> = ({x, y, p, ox, oy, name, value, tag, color = T.accent}) => {
  const s = interpolate(p, [0, 1], [0.6, 1], CL);
  const size = pinCardSize({name, value, tag});
  return (
    <div style={{position: 'absolute', left: x, top: y, opacity: p}}>
      <div style={{position: 'absolute', left: -22, top: -22, width: 44, height: 44, borderRadius: 22, background: color, border: '7px solid #fff', boxShadow: '0 6px 18px rgba(0,0,0,0.35)', boxSizing: 'border-box'}} />
      <div style={{position: 'absolute', left: ox, top: oy, width: size.w, height: size.h, boxSizing: 'border-box', transform: `scale(${s})`, transformOrigin: `${-ox}px ${-oy}px`,
        background: '#fff', borderRadius: value ? 22 : 14, padding: value ? '16px 26px 18px' : '8px 18px', boxShadow: '0 14px 40px rgba(0,0,0,0.28)', whiteSpace: 'nowrap'}}>
        {value ? (
          <>
            <div style={{...F, fontWeight: 700, fontSize: 34, lineHeight: '42px', color: T.ink2}}>{name}</div>
            <div style={{display: 'flex', alignItems: 'center', gap: 14, height: 76}}>
              <div style={{...F, fontWeight: 700, fontSize: 72, lineHeight: '76px', color, letterSpacing: 0}}>{value}</div>
              {tag ? <div style={{...F, fontWeight: 700, fontSize: 26, lineHeight: '34px', color: '#fff', background: T.ink3, borderRadius: 10, padding: '0 12px'}}>{tag}</div> : null}
            </div>
          </>
        ) : <div style={{...F, fontWeight: 700, fontSize: 34, lineHeight: '44px', color: T.ink}}>{name}</div>}
      </div>
    </div>
  );
};

// ── 출처 띠(늘 띄운다) · 위 왼쪽 칩 ──
export const CREDIT_H = 64;
export const CreditBar: React.FC<{credit?: string; note?: string}> = ({credit = MAP_CREDIT, note}) => {
  const {width, height} = useVideoConfig();
  const tall = height > width; // 세로(쇼츠)면 두 줄
  return (
    <div style={{position: 'absolute', left: 0, right: 0, bottom: 0, minHeight: CREDIT_H, background: 'rgba(16,17,20,0.72)', display: 'flex', flexDirection: tall ? 'column-reverse' : 'row',
      alignItems: tall ? 'flex-start' : 'center', justifyContent: 'space-between', padding: tall ? '12px 40px' : '0 40px', boxSizing: 'border-box', gap: tall ? 4 : 24}}>
      <div style={{...F, fontWeight: 500, fontSize: 26, color: '#f2f3f5'}}>지도: {credit}</div>
      {note ? <div style={{...F, fontWeight: 500, fontSize: 26, color: '#f2f3f5'}}>{note}</div> : null}
    </div>
  );
};
// 12/19 최소 글자 54px(B-61): 칩 52→54
export const CHIP_PX = 54;
export const CHIP_BOX = (text: string): Box => ({x: 64, y: 56, w: 60 + textW(text, 700, CHIP_PX), h: 94});
export const MapChip: React.FC<{text: string; p: number}> = ({text, p}) => (
  <div style={{position: 'absolute', left: 64, top: 56, opacity: p, transform: `translateY(${(1 - p) * -16}px)`, background: T.ink, color: '#fff', borderRadius: 18, padding: '14px 30px', ...F, fontWeight: 700, fontSize: CHIP_PX, lineHeight: '66px'}}>{text}</div>
);

// ── 라벨 자리 고르기: 지도에 실제 그려진 글자 수를 센다 ──
const PLACE_LAYER = /^(label_|water_name|airport)/; // 지명·물 이름·공항 = 가중 3, 도로명 = 1
const overlap = (a: Box, b: Box) => Math.max(0, Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x)) * Math.max(0, Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y));
export function pickSide(m: MLMap, cam: Cam, pt: LngLat, card: {w: number; h: number}, size: Size, avoid: Box[], prefer?: Side, soft: Box[] = []): {side: Side; score: number} {
  const layers = (m.getStyle().layers || []).filter((l: any) => l.type === 'symbol' && l.layout?.visibility !== 'none').map((l: any) => l.id);
  const c = project(cam, pt, size);
  const safe: Box = {x: 24, y: 24, w: size.w - 48, h: size.h - CREDIT_H - 48};
  let best: {side: Side; score: number} | null = null;
  const order = prefer ? [prefer, ...SIDES.filter((s) => s !== prefer)] : SIDES;
  order.forEach((side, i) => {
    const o = sideOffset(side, card.w, card.h);
    const b: Box = {x: c.x + o.x, y: c.y + o.y, w: card.w, h: card.h};
    // 지도 좌표(CSS px)로 바꿔 그 상자에 걸린 글자를 센다
    const feats = m.queryRenderedFeatures([[b.x / MAP_SCALE, b.y / MAP_SCALE], [(b.x + b.w) / MAP_SCALE, (b.y + b.h) / MAP_SCALE]], {layers});
    let score = 0;
    const seen = new Set<string>();
    for (const f of feats) {
      const key = `${f.layer.id}:${f.properties?.['name:ko'] ?? f.properties?.name ?? f.id}`;
      if (seen.has(key)) continue; seen.add(key);
      score += PLACE_LAYER.test(f.layer.id) ? 3 : 1;
    }
    const out = b.w * b.h - overlap(b, safe);
    if (out > 0) score += 100 + out / 1000;
    for (const a of avoid) if (overlap(a, b) > 0) score += 50 + overlap(a, b) / 1000;
    for (const a of soft) if (overlap(a, b) > 0) score += 2; // 점선 조각 하나당
    score += i * 0.01; // 같으면 앞 순서
    if (!best || score < best.score) best = {side, score};
  });
  return best!;
}

// ── 지도 이동 장면(데이터로 받는다) ──
export type MapPoint = LngLat & PinText & {id: string; color?: string; side?: Side};
export type MapStop = {
  id: string;        // points의 id
  zoom?: number;     // 멈출 때 줌(기본 14)
  chip?: string;     // 이 지점으로 가는 동안·머무는 동안 위 왼쪽 칩
  via?: string;      // 가는 길 앞 절반 칩(예: '한강 건너')
  move?: number;     // 이동 초(기본 3.2)
  hold?: number;     // 머무는 초(기본 1.8)
};
export type MapMoveData = {
  points: MapPoint[];
  route: MapStop[];                       // 이동 순서
  start?: Partial<Cam> & {chip?: string; hold?: number}; // 시작 화면(기본: 모든 지점보다 1.3단계 멀리, 1초)
  end?: {chip?: string; sec?: number; line?: boolean};   // 마지막: 모든 지점이 보이게 빠지고 순서대로 점선(기본 4초)
  credit?: string;                        // 화면 출처(기본 MAP_CREDIT)
  note?: string;                          // 출처 띠 오른쪽(예: '가격은 설명용 예시 값')
  hideUnderPin?: boolean;                 // 핀 점 밑 지명 빼기(기본 켬)
  styleUrl?: string;
};

type Plan = {keys: CamKey[]; total: number; chips: [number, number, string][]; arrive: number[]; endFrom: number; endTo: number; lineFrom: number; lineTo: number; startCam: Cam; endCam: Cam; stopCams: Cam[]};
const S = (sec: number, fps: number) => Math.round(sec * fps);
export function planMapMove(d: MapMoveData, fps: number, size: Size): Plan {
  const byId = new Map(d.points.map((p) => [p.id, p]));
  const stops = d.route.map((s) => { const p = byId.get(s.id); if (!p) throw new Error(`지도 route의 id '${s.id}'가 points에 없다`); return {s, p}; });
  const all = stops.map((x) => x.p);
  const endCam = fitCam(all, size);
  const startCam: Cam = {lng: d.start?.lng ?? endCam.lng, lat: d.start?.lat ?? endCam.lat, zoom: d.start?.zoom ?? endCam.zoom - 1.3};
  const keys: CamKey[] = [{f: 0, cam: startCam}];
  const chips: [number, number, string][] = [];
  const arrive: number[] = [], stopCams: Cam[] = [];
  let f = S(d.start?.hold ?? 1.0, fps);
  keys.push({f, cam: startCam});
  if (d.start?.chip) chips.push([0, f, d.start.chip]);
  let prev: Cam = startCam;
  stops.forEach(({s, p}, i) => {
    const cam: Cam = {lng: p.lng, lat: p.lat, zoom: s.zoom ?? 14};
    const mv = S(s.move ?? 3.2, fps), hd = S(s.hold ?? 1.8, fps);
    let fly = 0;
    if (i > 0) { // 먼 두 곳이면 가운데서 둘 다 보일 만큼 빠졌다 들어간다
      const both = fitCam([stops[i - 1].p, p], size, 0.2, 0.25);
      fly = Math.max(0, (prev.zoom + cam.zoom) / 2 - (both.zoom + 0.4));
      if (fly < 0.3) fly = 0;
    }
    if (s.via) { chips.push([f, f + Math.round(mv / 2), s.via]); if (s.chip) chips.push([f + Math.round(mv / 2), f + mv + hd, s.chip]); }
    else if (s.chip) chips.push([f, f + mv + hd, s.chip]);
    f += mv; keys.push({f, cam, fly}); arrive.push(f); stopCams.push(cam);
    f += hd; keys.push({f, cam});
    prev = cam;
  });
  const endSec = d.end?.sec ?? 4.0;
  const endFrom = f, endTo = f + S(Math.min(2.4, endSec * 0.6), fps);
  keys.push({f: endTo, cam: endCam});
  const total = f + S(endSec, fps);
  keys.push({f: total, cam: endCam});
  if (d.end?.chip) chips.push([endFrom, total + 1, d.end.chip]);
  return {keys, total, chips, arrive, endFrom, endTo, lineFrom: endFrom + Math.round((endTo - endFrom) * 0.5), lineTo: endTo + S(0.8, fps), startCam, endCam, stopCams};
}
export const mapMoveFrames = (d: MapMoveData, fps: number, size: Size = {w: 1920, h: 1080}) => planMapMove(d, fps, size).total;

type Layout = {hold: Side[]; end: Side[]};
export const MapMove: React.FC<{data: MapMoveData}> = ({data}) => {
  const f = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const size = {w: width, h: height};
  const [plan] = useState(() => planMapMove(data, fps, size));
  const pts = data.route.map((s) => data.points.find((p) => p.id === s.id)!);
  const cards = pts.map((p) => pinCardSize(p));
  const [layout, setLayout] = useState<Layout | null>(null);
  const [hL] = useState(() => delayRender('핀 라벨 자리', {timeoutInMilliseconds: 180000}));
  useEffect(() => { if (layout) continueRender(hL); }, [layout]);

  // 지점마다 멈춘 카메라에서, 그리고 마지막 전체 카메라에서 라벨 자리를 고른다
  const prepare = async (m: MLMap) => {
    const cardsNow = pts.map((p) => pinCardSize(p)); // 글꼴이 실린 뒤 다시 잰다
    const dot = (i: number, cam: Cam): Box => { const q = project(cam, pts[i], size); return {x: q.x - 26, y: q.y - 26, w: 52, h: 52}; };
    const chipAt = (fr: number) => plan.chips.find(([s0, e0]) => fr >= s0 && fr < e0)?.[2];
    // 핀 점이 지명 한가운데를 덮으면('압 ● 동') 그 지명만 지도에서 뺀다 — 이름은 핀 라벨·칩이 대신 말한다
    if (data.hideUnderPin !== false) {
      const placeLayers = (m.getStyle().layers || []).filter((l: any) => l.type === 'symbol' && /^label_/.test(l.id)).map((l: any) => l.id);
      const names = new Set<string>();
      for (const c of plan.stopCams) { // 멈춘 화면에서만 본다(마지막 넓은 화면의 시·구 이름은 위치 맥락이라 둔다)
        await jumpIdle(m, c);
        for (let i = 0; i < pts.length; i++) {
          const b = dot(i, c);
          const q = project(c, pts[i], size);
          for (const ft of m.queryRenderedFeatures([[b.x / MAP_SCALE, b.y / MAP_SCALE], [(b.x + b.w) / MAP_SCALE, (b.y + b.h) / MAP_SCALE]], {layers: placeLayers})) {
            const g: any = ft.geometry;
            if (!ft.properties?.name || g?.type !== 'Point') continue;
            const a = project(c, {lng: g.coordinates[0], lat: g.coordinates[1]}, size);
            if (Math.hypot(a.x - q.x, a.y - q.y) < 32) names.add(String(ft.properties.name)); // 글자 중심이 점 밑일 때만(옆에 붙은 지명은 둔다)
          }
        }
      }
      if (names.size) for (const id of placeLayers) m.setFilter(id, ['all', (m.getFilter(id) as any) ?? true, ['!', ['in', ['get', 'name'], ['literal', [...names].sort()]]]] as any);
    }
    const hold: Side[] = [];
    for (let i = 0; i < pts.length; i++) {
      const cam = plan.stopCams[i];
      await jumpIdle(m, cam);
      const avoid: Box[] = [];
      const ch = chipAt(plan.arrive[i] + 1); if (ch) avoid.push(CHIP_BOX(ch));
      for (let j = 0; j < pts.length; j++) if (j !== i) avoid.push(dot(j, cam));
      for (let j = 0; j < i; j++) { const q = project(cam, pts[j], size), o = sideOffset(hold[j], cardsNow[j].w, cardsNow[j].h); avoid.push({x: q.x + o.x, y: q.y + o.y, w: cardsNow[j].w, h: cardsNow[j].h}); }
      hold.push(pts[i].side ?? pickSide(m, cam, pts[i], cardsNow[i], size, avoid).side);
    }
    await jumpIdle(m, plan.endCam);
    const end: Side[] = [];
    const endAvoid: Box[] = pts.map((_, j) => dot(j, plan.endCam));
    // 마지막 점선도 되도록 덮지 않게: 선을 30px 조각으로 나눠 약한 장애물로
    const lineBits: Box[] = [];
    if (data.end?.line !== false) for (let j = 1; j < pts.length; j++) {
      const a = project(plan.endCam, pts[j - 1], size), b = project(plan.endCam, pts[j], size);
      const n = Math.max(1, Math.round(Math.hypot(b.x - a.x, b.y - a.y) / 30));
      for (let k = 0; k <= n; k++) lineBits.push({x: a.x + (b.x - a.x) * (k / n) - 6, y: a.y + (b.y - a.y) * (k / n) - 6, w: 12, h: 12});
    }
    const ch = chipAt(plan.total - 1); if (ch) endAvoid.push(CHIP_BOX(ch));
    for (let i = 0; i < pts.length; i++) {
      const s = pts[i].side ?? pickSide(m, plan.endCam, pts[i], cardsNow[i], size, endAvoid.filter((_, j) => j !== i), hold[i], lineBits).side;
      end.push(s);
      const q = project(plan.endCam, pts[i], size), o = sideOffset(s, cardsNow[i].w, cardsNow[i].h);
      endAvoid.push({x: q.x + o.x, y: q.y + o.y, w: cardsNow[i].w, h: cardsNow[i].h});
    }
    setLayout({hold, end});
  };

  const cam = camAt(plan.keys, f);
  const xy = pts.map((p) => project(cam, p, size));
  const line = data.end?.line === false ? 0 : interpolate(f, [plan.lineFrom, plan.lineTo], [0, 1], {...CL, easing: Easing.inOut(Easing.cubic)});
  const chip = plan.chips.find(([s, e]) => f >= s && f < e);
  const chipP = chip ? interpolate(f, [chip[0], chip[0] + 12], [0, 1], CL) : 0;
  const toEnd = interpolate(f, [plan.endFrom, plan.endTo], [0, 1], {...CL, easing: ease});
  // 점선: 이동 순서대로 지점을 잇는다(길이 비율로 그려 나감)
  const segs = xy.slice(1).map((b, i) => ({a: xy[i], b, len: Math.hypot(b.x - xy[i].x, b.y - xy[i].y)}));
  const totalLen = segs.reduce((s, g) => s + g.len, 0) || 1;
  let left = line * totalLen;
  return (
    <AbsoluteFill style={{background: T.bg}}>
      <style>{FONT_CSS}</style>
      <FrameMap cam={cam} startCam={plan.startCam} styleUrl={data.styleUrl} prepare={prepare} />
      <svg width={width} height={height} style={{position: 'absolute', left: 0, top: 0}}>
        {segs.map((g, i) => { const k = Math.max(0, Math.min(1, left / (g.len || 1))); left -= g.len; return k > 0 ? (
          <line key={i} x1={g.a.x} y1={g.a.y} x2={g.a.x + (g.b.x - g.a.x) * k} y2={g.a.y + (g.b.y - g.a.y) * k} stroke={T.ink} strokeWidth={6} strokeDasharray="18 14" strokeLinecap="round" opacity={0.85} />) : null; })}
      </svg>
      {layout ? pts.map((p, i) => {
        const a = sideOffset(layout.hold[i], cards[i].w, cards[i].h), b = sideOffset(layout.end[i], cards[i].w, cards[i].h);
        const pp = interpolate(f, [plan.arrive[i] - 4, plan.arrive[i] + 12], [0, 1], CL);
        return <Pin key={p.id} x={xy[i].x} y={xy[i].y} p={pp} ox={a.x + (b.x - a.x) * toEnd} oy={a.y + (b.y - a.y) * toEnd} name={p.name} value={p.value} tag={p.tag} color={p.color} />;
      }) : null}
      {chip ? <MapChip text={chip[2]} p={chipP} /> : null}
      <CreditBar credit={data.credit} note={data.note} />
    </AbsoluteFill>
  );
};

// 견본 데이터(압구정 → 광명, 15초). 좌표: OSM Nominatim. 가격은 설명용 예시 값.
export const MAP_SAMPLE: MapMoveData = {
  points: [
    {id: 'apg', name: '압구정 예시 단지', value: '30억', tag: '예시 값', lng: 127.0313346, lat: 37.5300432}, // 압구정동(행정동)
    {id: 'gmg', name: '광명 예시 단지', value: '12억', tag: '예시 값', lng: 126.8665, lat: 37.4760},          // 철산역(37.4762, 126.8678) 옆
  ],
  route: [{id: 'apg', chip: '압구정', zoom: 14.2}, {id: 'gmg', via: '한강 건너', chip: '광명', zoom: 14.0}],
  start: {chip: '서울 전체', lng: 126.985, lat: 37.555, zoom: 10.0},
  end: {chip: '압구정 ↔ 광명'},
  note: '가격은 설명용 예시 값',
};
