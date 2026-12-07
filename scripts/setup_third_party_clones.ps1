# Bootstrap & Localize All 6 Upstream Open-Source Repositories into third_party/
$ErrorActionPreference = "Stop"
$RootDir = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$ThirdParty = Join-Path $RootDir "third_party"
New-Item -ItemType Directory -Force -Path $ThirdParty | Out-Null

$Repos = @(
    @{ Name = "youtube-shorts-pipeline"; Url = "https://github.com/rushindrasinha/youtube-shorts-pipeline.git" },
    @{ Name = "MoneyPrinterTurbo";       Url = "https://github.com/harry0703/MoneyPrinterTurbo.git" },
    @{ Name = "postiz-app";              Url = "https://github.com/gitroomhq/postiz-app.git" },
    @{ Name = "ShortGPT";                Url = "https://github.com/RayVentura/ShortGPT.git" },
    @{ Name = "insightface";             Url = "https://github.com/deepinsight/insightface.git" },
    @{ Name = "InstantID";               Url = "https://github.com/instantX-research/InstantID.git" }
)

foreach ($r in $Repos) {
    $Target = Join-Path $ThirdParty $r.Name
    if (Test-Path (Join-Path $Target ".git")) {
        Write-Host "[OK] Already cloned: $($r.Name)" -ForegroundColor Green
    } else {
        Write-Host "[CLONE] $($r.Url) -> third_party\$($r.Name)..." -ForegroundColor Cyan
        git clone --depth 1 $r.Url $Target
    }
}

Write-Host "[SETUP] Isolating verticals 3.1.0 editable install inside workspace..." -ForegroundColor Cyan
python -m pip install --no-build-isolation --no-deps --force-reinstall -e (Join-Path $RootDir "engines\youtube_shorts_pipeline")

Write-Host "[LOCALIZE] Applying English/Hindi/Hinglish MoneyPrinterTurbo localization & config..." -ForegroundColor Cyan
$MptDir = Join-Path $ThirdParty "MoneyPrinterTurbo"
Copy-Item -Path (Join-Path $RootDir "config\moneyprinter_sadique_config.toml") -Destination (Join-Path $MptDir "config.toml") -Force

python -c @"
import json, pathlib
root = pathlib.Path(r'$RootDir')
mpt_i18n = root / 'third_party' / 'MoneyPrinterTurbo' / 'webui' / 'i18n'
bundle = json.loads((root / 'config' / 'moneyprinter_i18n_en_hi.json').read_text(encoding='utf-8'))
for loc_code in ('hi', 'hinglish'):
    if loc_code in bundle['locales']:
        (mpt_i18n / f'{loc_code}.json').write_text(json.dumps(bundle['locales'][loc_code], ensure_ascii=False, indent=2), encoding='utf-8')
main_py = root / 'third_party' / 'MoneyPrinterTurbo' / 'webui' / 'Main.py'
txt = main_py.read_text(encoding='utf-8')
if 'Language / 语言' in txt:
    main_py.write_text(txt.replace('Language / 语言', 'Language / भाषा / Bhasha'), encoding='utf-8')
print('MoneyPrinterTurbo localization synchronized cleanly.')
"@

Write-Host "[VERIFY] Running Enterprise Hub diagnostics..." -ForegroundColor Green
python (Join-Path $RootDir "sadique_cli.py") enterprise
