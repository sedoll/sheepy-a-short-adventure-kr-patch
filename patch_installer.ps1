param(
    [switch]$Uninstall,
    [string]$GameDir = ""
)

$ErrorActionPreference = "Stop"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$PatchDataDir = Join-Path $ScriptDir "patch_data"

function Find-GameDir {
    param([string]$Hint)
    if ($Hint -and (Test-Path (Join-Path $Hint "package.nw"))) { return $Hint }
    $candidates = @(
        $ScriptDir,
        (Get-Location).Path,
        "C:\Program Files (x86)\Steam\steamapps\common\Sheepy A Short Adventure",
        "D:\SteamLibrary\steamapps\common\Sheepy A Short Adventure",
        "E:\SteamLibrary\steamapps\common\Sheepy A Short Adventure",
        "F:\SteamLibrary\steamapps\common\Sheepy A Short Adventure"
    )
    foreach ($c in $candidates) {
        if ($c -and (Test-Path (Join-Path $c "package.nw"))) {
            return $c
        }
    }
    return $null
}

$TargetDir = Find-GameDir -Hint $GameDir
if (-not $TargetDir) {
    Write-Host "[안내] Sheepy: A Short Adventure 설치 폴더를 자동으로 찾지 못했습니다." -ForegroundColor Yellow
    Write-Host "Steam에서 게임 우클릭 -> 관리 -> 로컬 파일 보기 경로를 입력해 주세요."
    $inputDir = Read-Host "게임 설치 폴더 경로"
    $inputDir = $inputDir.Trim('"').Trim()
    if (-not (Test-Path (Join-Path $inputDir "package.nw"))) {
        Write-Host "[오류] 해당 폴더에서 package.nw 파일을 찾을 수 없습니다: $inputDir" -ForegroundColor Red
        exit 1
    }
    $TargetDir = $inputDir
}

$PkgPath = Join-Path $TargetDir "package.nw"
$BakPath = Join-Path $TargetDir "package.nw.bak"

if ($Uninstall) {
    if (-not (Test-Path $BakPath)) {
        Write-Host "[오류] 원본 백업 파일(package.nw.bak)을 찾을 수 없습니다." -ForegroundColor Red
        Write-Host "Steam에서 '설치된 파일 -> 게임 파일 무결성 검사'를 통해 원본으로 복구할 수 있습니다." -ForegroundColor Yellow
        exit 1
    }
    Copy-Item -Path $BakPath -Destination $PkgPath -Force
    Write-Host "[완료] 원본(package.nw.bak)으로 복구되었습니다!" -ForegroundColor Green
    exit 0
}

Write-Host "====================================================" -ForegroundColor Cyan
Write-Host "  Sheepy: A Short Adventure 한글패치 설치기" -ForegroundColor Cyan
Write-Host "  폰트: 둥근모꼴 (DungGeunMo, SIL OFL 1.1)" -ForegroundColor Cyan
Write-Host "====================================================" -ForegroundColor Cyan
Write-Host "대상 폴더: $TargetDir"

if (-not (Test-Path $BakPath)) {
    Write-Host "[1/4] 원본 package.nw 백업 생성 중 (package.nw.bak)..."
    Copy-Item -Path $PkgPath -Destination $BakPath -Force
} else {
    Write-Host "[1/4] 기존 원본 백업(package.nw.bak)을 사용하여 패치를 적용합니다."
}

Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
Add-Type -AssemblyName System.Web.Extensions

$ser = New-Object System.Web.Script.Serialization.JavaScriptSerializer
$ser.MaxJsonLength = [int]::MaxValue
$ser.RecursionLimit = 1000

Write-Host "[2/4] 패치 데이터 및 게임 리소스 읽는 중..."
$transJson = [System.IO.File]::ReadAllText((Join-Path $PatchDataDir "translations_kr.json"), [System.Text.Encoding]::UTF8)
$manifestJson = [System.IO.File]::ReadAllText((Join-Path $PatchDataDir "font_manifest.json"), [System.Text.Encoding]::UTF8)
$translations = $ser.DeserializeObject($transJson)
$manifest = $ser.DeserializeObject($manifestJson)

$srcZip = [System.IO.Compression.ZipFile]::OpenRead($BakPath)
try {
    $dataEntry = $srcZip.GetEntry("data.json")
    $langEntry = $srcZip.GetEntry("languages.json")
    $sr1 = New-Object System.IO.StreamReader($dataEntry.Open(), [System.Text.Encoding]::UTF8)
    $dataText = $sr1.ReadToEnd(); $sr1.Close()
    $sr2 = New-Object System.IO.StreamReader($langEntry.Open(), [System.Text.Encoding]::UTF8)
    $langText = $sr2.ReadToEnd(); $sr2.Close()
} finally {
    $srcZip.Dispose()
}

$dataObj = $ser.DeserializeObject($dataText)
$langObj = $ser.DeserializeObject($langText)

Write-Host "[3/4] 한국어 텍스트 및 둥근모꼴 SpriteFont 적용 중..."
# Update languages.json Col 1
$langData = $langObj["data"]
foreach ($item in $translations) {
    $zIdx = [int]$item["z"]
    $yIdx = [int]$item["y"]
    $langData[1][$yIdx][$zIdx] = [string]$item["text"]
}

# Update data.json object types & instances
$proj = $dataObj["project"]
$objTypes = $proj[3]
$fontsMap = $manifest["fonts"]

$otNameById = @{}
for ($i = 0; $i -lt $objTypes.Count; $i++) {
    $ot = $objTypes[$i]
    $oname = [string]$ot[0]
    $otNameById[$i] = $oname
    if ($fontsMap.ContainsKey($oname)) {
        $ot[6] = $fontsMap[$oname]["tex"]
    }
    elseif ($oname -eq "flags") {
        foreach ($anim in $ot[7]) {
            if ([string]$anim[0] -eq "1") {
                $anim[7][0] = $manifest["flag"]
            }
        }
    }
}

$updatedCount = 0
foreach ($lay in $proj[5]) {
    foreach ($layer in $lay[9]) {
        foreach ($inst in $layer[14]) {
            $oid = [int]$inst[1]
            $oname = $otNameById[$oid]
            if ($fontsMap.ContainsKey($oname)) {
                $fc = $fontsMap[$oname]
                $props = $inst[5]
                $props[2] = $fc["cw"]
                $props[3] = $fc["ch"]
                $props[4] = $fc["cset"]
                $props[5] = $fc["spacing"]
                $props[6] = $fc["scale"]
                $props[7] = $fc["cspace"]
                $props[8] = $fc["lh"]
                if ($oname -eq "font_languages" -and [string]$props[0] -eq "English") {
                    $props[0] = "한국어"
                }
                $updatedCount++
            }
        }
    }
}
Write-Host "      SpriteFont 인스턴스 ${updatedCount}개 및 텍스트 $($translations.Count)개 적용 완료."

$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
$newDataBytes = $utf8NoBom.GetBytes($ser.Serialize($dataObj))
$newLangBytes = $utf8NoBom.GetBytes($ser.Serialize($langObj))

$imgDir = Join-Path $PatchDataDir "images"
$replaceMap = @{
    "data.json" = $newDataBytes
    "languages.json" = $newLangBytes
}
foreach ($imgFile in (Get-ChildItem -Path $imgDir -Filter "*.png")) {
    $rel = "images/$($imgFile.Name)"
    $replaceMap[$rel] = [System.IO.File]::ReadAllBytes($imgFile.FullName)
}

Write-Host "[4/4] 패치된 package.nw 패키징 중 (약 10~20초 소요)..."
$TmpPkg = Join-Path $TargetDir "package.nw.tmp"
if (Test-Path $TmpPkg) { Remove-Item $TmpPkg -Force }

$inZip = [System.IO.Compression.ZipFile]::OpenRead($BakPath)
$outStream = [System.IO.File]::Create($TmpPkg)
$outZip = New-Object System.IO.Compression.ZipArchive($outStream, [System.IO.Compression.ZipArchiveMode]::Create, $false)

try {
    foreach ($entry in $inZip.Entries) {
        if ($replaceMap.ContainsKey($entry.FullName)) { continue }
        $ext = [System.IO.Path]::GetExtension($entry.FullName).ToLowerInvariant()
        $level = if ($ext -in @(".png", ".jpg", ".jpeg", ".ogg", ".webm", ".mp3", ".webp")) {
            [System.IO.Compression.CompressionLevel]::NoCompression
        } else {
            [System.IO.Compression.CompressionLevel]::Fastest
        }
        $newEntry = $outZip.CreateEntry($entry.FullName, $level)
        $es = $entry.Open()
        $ns = $newEntry.Open()
        $es.CopyTo($ns)
        $ns.Close()
        $es.Close()
    }
    foreach ($kv in $replaceMap.GetEnumerator()) {
        $newEntry = $outZip.CreateEntry($kv.Key, [System.IO.Compression.CompressionLevel]::Fastest)
        $ns = $newEntry.Open()
        $ns.Write($kv.Value, 0, $kv.Value.Length)
        $ns.Close()
    }
} finally {
    $outZip.Dispose()
    $outStream.Dispose()
    $inZip.Dispose()
}

Move-Item -Path $TmpPkg -Destination $PkgPath -Force

Write-Host ""
Write-Host "====================================================" -ForegroundColor Green
Write-Host "  한글패치 설치가 완료되었습니다!" -ForegroundColor Green
Write-Host "  게임을 실행한 뒤 첫 화면에서 태극기(한국어)를 선택하세요." -ForegroundColor Green
Write-Host "====================================================" -ForegroundColor Green
