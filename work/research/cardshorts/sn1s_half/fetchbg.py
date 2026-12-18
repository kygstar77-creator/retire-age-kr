# sn1s_half 배경 다시 받기 (PD 12/18) — sn1s_27·hold·won이 쓴 Pexels 영상(지워짐)을 id로 다시 받음 → video/public/bg/sn1/stock/<id>.mp4 + credits.json
import sys, os, json, urllib.request
sys.stdout.reconfigure(encoding='utf-8')
W = r'C:\Users\강영준\Documents\GitHub\retire-age-kr\work'
key = open(r'C:\Users\강영준\Documents\pexels_key.txt', encoding='utf-8-sig').read().strip().split('=')[-1].strip()
H = {'Authorization': key, 'User-Agent': 'Mozilla/5.0'}
out = os.path.join(W, 'video', 'public', 'bg', 'sn1', 'stock'); os.makedirs(out, exist_ok=True)
cp = os.path.join(out, 'credits.json'); cr = json.load(open(cp, encoding='utf-8')) if os.path.exists(cp) else []
have = {c['id'] for c in cr}
for vid in [15671645, 36657225, 6326847, 34263260, 8431825, 8890683, 6975456, 5197762]:
    fn = os.path.join(out, f'{vid}.mp4')
    v = json.load(urllib.request.urlopen(urllib.request.Request(f'https://api.pexels.com/videos/videos/{vid}', headers=H), timeout=30))
    files = [f for f in v['video_files'] if f.get('file_type') == 'video/mp4' and f.get('width') and f['width'] <= 1920]
    f = max(files, key=lambda f: f['width'])
    if not os.path.exists(fn):
        open(fn, 'wb').write(urllib.request.urlopen(urllib.request.Request(f['link'], headers={'User-Agent': 'Mozilla/5.0'}), timeout=120).read())
    if vid not in have:
        cr.append({'id': vid, 'file': f'{vid}.mp4', 'sec': v['duration'], 'author': v['user']['name'], 'url': v['url'], 'w': f['width'], 'h': f['height'], 'used': True, 'license': 'https://www.pexels.com/license/', 'desc_line': f"영상 일부: {v['user']['name']} / Pexels ({v['url']})"})
    print(vid, v['duration'], f['width'], f['height'], v['user']['name'], v['url'])
json.dump(cr, open(cp, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
