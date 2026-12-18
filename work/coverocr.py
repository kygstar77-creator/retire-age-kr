# 표지 그림 속 글자 읽기 (12/18 진행 담당) — 금지 말 관문이 표지 PNG 글자를 못 보던 구멍.
# RapidOCR는 한글을 못 읽는다(실측: sn1s_half 표지 '3.07·028'). 윈도우 내장 OCR(Windows.Media.Ocr, ko)을 PowerShell로 부른다.
#   py -3.12 work/coverocr.py <png>          # 읽은 줄 출력
import os, sys, subprocess, tempfile

_PS = r'''
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Runtime.WindowsRuntime
$asTask = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
function Await($op, [Type]$t) { $task = $asTask.MakeGenericMethod($t).Invoke($null, @($op)); $task.Wait(-1) | Out-Null; $task.Result }
[Windows.Storage.StorageFile, Windows.Storage, ContentType = WindowsRuntime] | Out-Null
[Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType = WindowsRuntime] | Out-Null
[Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics, ContentType = WindowsRuntime] | Out-Null
[Windows.Globalization.Language, Windows.Globalization, ContentType = WindowsRuntime] | Out-Null
$f = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($args[0])) ([Windows.Storage.StorageFile])
$s = Await ($f.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
$d = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($s)) ([Windows.Graphics.Imaging.BitmapDecoder])
$b = Await ($d.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
$e = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new('ko'))
$r = Await ($e.RecognizeAsync($b)) ([Windows.Media.Ocr.OcrResult])
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
foreach ($l in $r.Lines) { [Console]::WriteLine($l.Text) }
'''


def read_lines(png):
    """표지 PNG의 글자 줄 목록. 윈도우 OCR이 없거나 실패하면 None(호출 쪽이 막을지 정한다)."""
    png = os.path.abspath(png)
    if not os.path.exists(png): return None
    with tempfile.NamedTemporaryFile('w', suffix='.ps1', delete=False, encoding='utf-8-sig') as t:
        t.write(_PS); ps1 = t.name
    try:
        r = subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'Bypass', '-File', ps1, png],
                           capture_output=True, timeout=120)
        if r.returncode != 0: return None
        return [ln.strip() for ln in r.stdout.decode('utf-8', 'replace').splitlines() if ln.strip()]
    except Exception:
        return None
    finally:
        try: os.remove(ps1)
        except OSError: pass


def read_text(png):
    """줄을 이어 붙인 글. 한글 OCR은 글자 사이에 빈칸을 넣기도 해서, 빈칸 뺀 글도 같이 돌려준다(관문은 둘 다 본다)."""
    L = read_lines(png)
    if L is None: return None, None
    t = ' '.join(L)
    return t, t.replace(' ', '')


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for p in sys.argv[1:]:
        print('==', p); print('\n'.join(read_lines(p) or ['(읽지 못함)']))
