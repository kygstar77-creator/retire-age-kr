// 지도 부품(src/parts/map.tsx)용 OpenFreeMap 로컬 타일 캐시 서버 (2026-12-17, 견본 mapdemo_cache.mjs를 정식으로 옮김)
//
// 왜 로컬 캐시인가: OpenFreeMap 약관(https://openfreemap.org/tos/, 2026-11-24판)은 자동 수집을 금지하고
// 오프라인 다운로드만 예외로 둔다 — 한 번에 3,000타일·50MB 이하, 동시 요청 4개 이하, 고유 User-Agent.
// 그래서 이 서버는 ① 한 번 실행에 타일 2,500개·45MB에서 멈추고 ② 동시 요청을 4개로 묶고 ③ 고유 User-Agent를 보내고
// ④ 받은 파일은 디스크(기본 work/video/.maptiles, git 제외)에 두어 다시 받지 않는다.
// 스타일·타일 버전(planet.json)도 처음 받은 것을 고정해 둔다 — 매주 바뀌는 타일 버전을 따라가면 같은 장면도 다시 받게 되기 때문.
// 새 버전이 꼭 필요할 때만 --refresh 로 고정을 푼다.
//
// 쓰는 법 (work/video 에서)
//   렌더(서버를 켜고 렌더 뒤 끈다, 이미 켜져 있으면 그대로 쓴다):
//     node scripts/maptiles.mjs render <진입점> <컴포지션> <출력.mp4> [remotion 인자...]
//     예) node scripts/maptiles.mjs render src/map_index.ts MapMove out/map.mp4 --props=map.json
//   서버만 켜기(스튜디오·다른 렌더 스크립트와 같이 쓸 때):
//     node scripts/maptiles.mjs serve
//   공통 옵션: --cache <폴더>  --port <번호(기본 8790)>  --refresh(스타일·타일 버전 다시 받기)
// 스타일 주소: http://127.0.0.1:8790/style.json  (Positron, 라벨 한글 name:ko 우선, 골목·도로번호 라벨 숨김)
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import {spawn} from 'node:child_process';
import {fileURLToPath} from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
export const DEFAULT_CACHE = path.resolve(HERE, '..', '.maptiles');
export const DEFAULT_PORT = 8790;
const UP = 'https://tiles.openfreemap.org';
const UA = 'firemap-video-maptiles/1.0 (Remotion map scenes; tiles cached on local disk)';
// 약관 한도(3,000타일·50MB)보다 낮게 잡는다
export const LIMITS = {tiles: 2500, bytes: 45 * 1024 * 1024, concurrency: 4};

export function startTileServer({cache = DEFAULT_CACHE, port = DEFAULT_PORT, refresh = false, quiet = false} = {}) {
  const OFM = path.join(cache, 'ofm');
  const STYLE_DIR = path.join(cache, '_style');
  fs.mkdirSync(OFM, {recursive: true});
  fs.mkdirSync(STYLE_DIR, {recursive: true});
  if (refresh) for (const f of ['positron.json', 'planet.json']) fs.rmSync(path.join(STYLE_DIR, f), {force: true});
  const LOCAL = `http://127.0.0.1:${port}`;
  const st = {requests: 0, tiles: 0, bytes: 0, served: 0, fromDisk: 0};
  let active = 0; const queue = [];
  const slot = () => new Promise((res) => { if (active < LIMITS.concurrency) { active++; res(); } else queue.push(res); });
  const release = () => { const n = queue.shift(); if (n) n(); else active--; };
  const log = (...a) => { if (!quiet) console.log('[maptiles]', ...a); };

  async function fetchUp(p) {
    const isTile = p.startsWith('/planet/') && p.endsWith('.pbf');
    if (isTile && st.tiles >= LIMITS.tiles) throw Object.assign(new Error(`타일 상한 ${LIMITS.tiles}개 도달 — 장면 범위를 줄이거나 다음 실행에서 이어 받는다`), {cap: true});
    if (st.bytes >= LIMITS.bytes) throw Object.assign(new Error(`용량 상한 ${LIMITS.bytes / 1048576}MB 도달`), {cap: true});
    await slot();
    try {
      const r = await fetch(UP + p, {headers: {'User-Agent': UA}});
      const buf = Buffer.from(await r.arrayBuffer());
      st.requests++; if (isTile) st.tiles++; st.bytes += buf.length;
      if (st.requests % 25 === 0) log(`받음 ${st.requests}건 (타일 ${st.tiles}) ${(st.bytes / 1048576).toFixed(1)}MB`);
      return {status: r.status, buf, type: r.headers.get('content-type') || ''};
    } finally { release(); }
  }

  // 원본 스타일·타일 목록은 한 번 받아 고정
  async function pinned(name, upPath) {
    const file = path.join(STYLE_DIR, name);
    if (!fs.existsSync(file)) {
      const r = await fetchUp(upPath);
      if (r.status !== 200) throw new Error(`${upPath} 받기 실패 ${r.status}`);
      fs.writeFileSync(file, r.buf);
      log(`${name} 고정`);
    }
    return JSON.parse(fs.readFileSync(file, 'utf-8'));
  }

  async function styleJson() {
    const s = await pinned('positron.json', '/styles/positron');
    const tj = await pinned('planet.json', '/planet');
    delete s.sources.ne2_shaded; // 저줌 음영 래스터 — 도시 장면에 필요 없음
    s.sources.openmaptiles = {type: 'vector', tiles: tj.tiles.map((t) => t.replace(UP, LOCAL + '/ofm')), minzoom: 0, maxzoom: 14};
    s.glyphs = s.glyphs.replace(UP, LOCAL + '/ofm');
    s.sprite = s.sprite.replace(UP, LOCAL + '/ofm');
    const ko = ['coalesce', ['get', 'name:ko'], ['get', 'name']];
    const hide = new Set(['highway-name-path', 'highway-name-minor', 'highway-shield-non-us', 'highway-shield-us-interstate', 'road_shield_us', 'waterway_line_label']);
    s.layers = s.layers.filter((l) => l.source !== 'ne2_shaded');
    for (const l of s.layers) {
      if (l.type !== 'symbol') continue;
      if (hide.has(l.id)) { l.layout = {...(l.layout || {}), visibility: 'none'}; continue; }
      if (l.layout && l.layout['text-field']) l.layout['text-field'] = ko;
    }
    return JSON.stringify(s);
  }

  const server = http.createServer(async (req, res) => {
    const h = {'Access-Control-Allow-Origin': '*'};
    try {
      const u = decodeURIComponent(req.url.split('?')[0]);
      if (u === '/style.json') { res.writeHead(200, {...h, 'Content-Type': 'application/json'}); return res.end(await styleJson()); }
      if (u === '/stats') { res.writeHead(200, {...h, 'Content-Type': 'application/json'}); return res.end(JSON.stringify({app: 'maptiles', ...st})); }
      if (!u.startsWith('/ofm/')) { res.writeHead(404, h); return res.end(); }
      const p = u.slice(4);
      if (p.includes('..')) { res.writeHead(400, h); return res.end(); }
      const file = path.join(OFM, p.replace(/[:*?"<>|]/g, '_'));
      st.served++;
      if (fs.existsSync(file)) {
        st.fromDisk++;
        const meta = fs.existsSync(file + '.type') ? fs.readFileSync(file + '.type', 'utf-8') : '';
        res.writeHead(200, {...h, 'Content-Type': meta || 'application/octet-stream'}); return res.end(fs.readFileSync(file));
      }
      const r = await fetchUp(p);
      if (r.status === 200) { fs.mkdirSync(path.dirname(file), {recursive: true}); fs.writeFileSync(file, r.buf); fs.writeFileSync(file + '.type', r.type); }
      res.writeHead(r.status, {...h, 'Content-Type': r.type || 'application/octet-stream'}); res.end(r.buf);
    } catch (e) {
      console.error('[maptiles]', String(e?.message || e));
      res.writeHead(503, h); res.end(e?.cap ? 'cap' : '');
    }
  });

  return new Promise((resolve, reject) => {
    server.once('error', reject);
    server.listen(port, '127.0.0.1', () => {
      log(`켜짐 ${LOCAL}/style.json  캐시 ${cache}`);
      resolve({
        url: LOCAL, stats: () => ({...st}),
        close: () => new Promise((r) => {
          // 받은 양을 캐시 폴더에 남긴다(약관 한도 점검용)
          if (st.requests) fs.appendFileSync(path.join(cache, '_downloads.log'), `${new Date().toISOString()}\trequests=${st.requests}\ttiles=${st.tiles}\tbytes=${st.bytes}\n`);
          server.close(() => r());
        }),
      });
    });
  });
}

async function alreadyRunning(port) {
  try { const r = await fetch(`http://127.0.0.1:${port}/stats`); const j = await r.json(); return j.app === 'maptiles'; } catch { return false; }
}

function parseArgs(argv) {
  const o = {cache: DEFAULT_CACHE, port: DEFAULT_PORT, refresh: false, rest: []};
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--cache') o.cache = path.resolve(argv[++i]);
    else if (a === '--port') o.port = Number(argv[++i]);
    else if (a === '--refresh') o.refresh = true;
    else o.rest.push(a);
  }
  return o;
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (isMain) {
  const [cmd, ...argv] = process.argv.slice(2);
  const o = parseArgs(argv);
  if (cmd === 'serve') {
    if (await alreadyRunning(o.port)) { console.log(`[maptiles] 이미 켜져 있음 :${o.port}`); process.exit(0); }
    const s = await startTileServer(o);
    const stop = async () => { await s.close(); console.log('[maptiles] 꺼짐', JSON.stringify(s.stats())); process.exit(0); };
    process.on('SIGINT', stop); process.on('SIGTERM', stop);
  } else if (cmd === 'render') {
    const [entry, comp, out, ...extra] = o.rest;
    if (!entry || !comp || !out) { console.error('쓰는 법: node scripts/maptiles.mjs render <진입점> <컴포지션> <출력.mp4> [remotion 인자...]'); process.exit(2); }
    const reuse = await alreadyRunning(o.port);
    const s = reuse ? null : await startTileServer(o);
    // MapLibre는 WebGL이 필요하다: --gl=angle. 탭마다 지도를 따로 띄우므로 동시 탭은 2개로 둔다(바꾸려면 인자로 덮어쓴다).
    const has = (k) => extra.some((a) => a === k || a.startsWith(k + '='));
    const args = ['remotion', 'render', entry, comp, out, ...(has('--gl') ? [] : ['--gl=angle']), ...(has('--concurrency') ? [] : ['--concurrency=2']), ...extra];
    const code = await new Promise((res) => {
      const p = spawn('npx', args, {stdio: 'inherit', shell: process.platform === 'win32', cwd: path.resolve(HERE, '..')});
      p.on('exit', (c) => res(c ?? 1));
    });
    if (s) { await s.close(); console.log('[maptiles] 받은 양', JSON.stringify(s.stats())); }
    process.exit(code);
  } else {
    console.error('쓰는 법: node scripts/maptiles.mjs serve | render <진입점> <컴포지션> <출력.mp4> [remotion 인자...]');
    process.exit(2);
  }
}
