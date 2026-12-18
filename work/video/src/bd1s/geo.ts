// BD-1 견본(12/18) 지도 계산 — parts/map.tsx와 같은 웹 메르카토르(타일 512px, MAP_SCALE 2)
import {MAP_SCALE, Cam} from '../parts/map';
export const mx = (lng: number) => (lng + 180) / 360;
export const my = (lat: number) => { const s = Math.sin((lat * Math.PI) / 180); return 0.5 - Math.log((1 + s) / (1 - s)) / (4 * Math.PI); };
export const ilng = (x: number) => x * 360 - 180;
export const ilat = (y: number) => (360 / Math.PI) * Math.atan(Math.exp((0.5 - y) * 2 * Math.PI)) - 90;
// 화면 (px, py)에 (lng, lat)이 오도록 하는 카메라 중심
export const camFor = (lng: number, lat: number, zoom: number, px: number, py: number, W = 1920, H = 1080): Cam => {
  const ws = 512 * Math.pow(2, zoom) * MAP_SCALE;
  return {lng: ilng(mx(lng) - (px - W / 2) / ws), lat: ilat(my(lat) - (py - H / 2) / ws), zoom};
};
export const pathOf = (polys: number[][][], proj: (p: {lng: number; lat: number}) => {x: number; y: number}) =>
  polys.map((r) => r.map(([lng, lat], i) => { const q = proj({lng, lat}); return `${i ? 'L' : 'M'}${q.x.toFixed(1)},${q.y.toFixed(1)}`; }).join('') + 'Z').join('');
