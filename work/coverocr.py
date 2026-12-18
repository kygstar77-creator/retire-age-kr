# 표지 그림 속 글자 읽기 (12/18 진행 담당) — 금지 말 관문이 표지 PNG 글자를 못 보던 구멍.
# RapidOCR는 한글을 못 읽는다(실측: sn1s_half 표지 '3.07·028'). 윈도우 내장 OCR(Windows.Media.Ocr, ko)을 PowerShell로 부른다.
#   py -3.12 work/coverocr.py <png>          # 읽은 줄 출력
import os, re, sys, subprocess, tempfile

_PS = r'''
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Await($op, [Type]$t) { $task = $asTask.MakeGenericMethod($t).Invoke($null, @($op)); $task.Wait(-1) | Out-Null; $task.Result }
[Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime] | Out-Null
[Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime] | Out-Null
[Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics, ContentType = WindowsRuntime] | Out-Null
[Windows.Globalization.Language, Windows.Globalization, ContentType = WindowsRuntime] | Out-Null
$e = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new('ko'))
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
foreach ($p in $args) {
  [Console]::WriteLine("##FILE " + $p)
  try {
    $f = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($p)) ([Windows.Storage.StorageFile])
    $s = Await ($f.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
    $d = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($s)) ([Windows.Graphics.Imaging.BitmapDecoder])
    $b = Await ($d.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
    $r = Await ($e.RecognizeAsync($b)) ([Windows.Media.Ocr.OcrResult])
    foreach ($l in $r.Lines) { [Console]::WriteLine($l.Text) }
  } catch { [Console]::WriteLine("##FAIL") }
}
'''


def read_many(pngs):
    """{png: [줄] 또는 None}. PowerShell 한 번으로 여러 장(표지 고르기에서 수십 장 읽을 때)."""
    pngs = [os.path.abspath(p) for p in pngs]
    out = {p: None for p in pngs}
    ok = [p for p in pngs if os.path.exists(p)]
    if not ok: return out
    with tempfile.NamedTemporaryFile('w', suffix='.ps1', delete=False, encoding='utf-8-sig') as t:
        t.write(_PS); ps1 = t.name
    try:
        r = subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'Bypass', '-File', ps1] + ok,
                           capture_output=True, timeout=60 + 10 * len(ok))
        cur = None
        for ln in r.stdout.decode('utf-8', 'replace').splitlines():
            if ln.startswith('##FILE '): cur = ln[7:].strip(); out[cur] = []; continue
            if cur is None: continue
            if ln.strip() == '##FAIL': out[cur] = None; cur = None; continue
            if ln.strip(): out[cur].append(ln.strip())
    except Exception:
        pass
    finally:
        try: os.remove(ps1)
        except OSError: pass
    return out


def read_lines(png):
    """표지 PNG의 글자 줄 목록. 윈도우 OCR이 없거나 실패하면 None(호출 쪽이 막을지 정한다)."""
    return read_many([png])[os.path.abspath(png)]


def read_text(png):
    """줄을 이어 붙인 글. 한글 OCR은 글자 사이에 빈칸을 넣기도 해서, 빈칸 뺀 글도 같이 돌려준다(관문은 둘 다 본다)."""
    L = read_lines(png)
    if L is None: return None, None
    t = ' '.join(L)
    return t, t.replace(' ', '')


def norm(s):
    """한글·숫자만 남김 — OCR이 섞는 한자·기호·빈칸(예 '42곳0`었어요', '罸건으로')을 버린다."""
    return re.sub(r'[^가-힣0-9]', '', s or '')


def _best(n, s):
    """s 안에서 n과 가장 닮은 같은 길이 창 → (닮음 0~1, 시작 자리)."""
    import difflib
    L = len(n); best = (0.0, -1)
    for i in range(0, max(1, len(s) - L + 1)):
        r = difflib.SequenceMatcher(None, n, s[i:i + L]).ratio()
        if r > best[0]: best = (r, i)
    return best


SIM = 0.75


def _classify(lines, spoken, fixed):
    S = [norm(x) for x in spoken if x]; F = [norm(x) for x in fixed if x]
    out = []
    for l in lines or []:
        n = norm(l)
        if len(re.findall(r'[가-힣]', n)) < 4: continue
        if any(_best(n, f)[0] >= 0.9 for f in F if len(f) >= len(n)): continue   # 칸·머리 글
        # 12/18 sn1s_peak still: OCR이 칸 글 앞에 헛글자 둘('十쪅테500이 이긴 건' ← 칸 'S&P500이 이긴 건')을 붙여 줄이 칸 글보다 길었다 → 칸 글이 줄 안에 거의 그대로(0.9) 있고 남는 글자가 2자 이하면 칸 글
        if any(_best(f, n)[0] >= 0.9 for f in F if len(f) < len(n) <= len(f) + 2 and len(re.findall(r'[가-힣]', f)) >= 4): continue
        cand = [(r, i) for r, i in (_best(n, x) for x in S if len(x) >= len(n) - 1) if r >= SIM]
        if not cand: continue
        r, i = max(cand)
        out.append((l, 'partial' if i > 0 else 'subtitle'))
    return out


def partial_lines(lines, spoken, fixed=()):
    """OCR 줄 가운데 '말 줄의 중간부터 시작하는 자막 조각' — 표지로 쓰면 안 되는 반쯤 잘린 자막(12/18 ndg1s_oct '달은 42곳이었어요').
    칸·머리 글(fixed: 말이 아닌 props 글)과 닮은 줄은 넘긴다. 한글 4자 미만 줄은 칸 숫자와 헷갈려 넘긴다."""
    return [l for l, k in _classify(lines, spoken, fixed) if k == 'partial']


def subtitle_lines(lines, spoken, fixed=()):
    """말 줄 첫머리부터 맞는(=자막이 떠 있는) OCR 줄 — 표지는 자막 없는 프레임이 낫다(고르기 순위용)."""
    return [l for l, k in _classify(lines, spoken, fixed) if k == 'subtitle']


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for p in sys.argv[1:]:
        print('==', p); print('\n'.join(read_lines(p) or ['(읽지 못함)']))
