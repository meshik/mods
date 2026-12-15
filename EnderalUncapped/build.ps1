param(
    [Parameter(Mandatory = $true)]
    [string]$Gcc,
    [string]$Python = "$PSScriptRoot/../EnderalTalentRotation/local/python/python.exe",
    [string]$Papyrus = "$PSScriptRoot/../EnderalTalentRotation/local/pex.exe",
    [string]$PapyrusSource = "$PSScriptRoot/../EnderalTalentRotation/local/enderal/source/scripts",
    [string]$Game = 'C:\Program Files (x86)\Steam\steamapps\common\Enderal Special Edition'
)

$ErrorActionPreference = 'Stop'
$project = $PSScriptRoot
$build = Join-Path $project 'local'
$version = '0.2.1'
$stage = Join-Path $build "package-$version"
$output = Join-Path $project 'Data\SKSE\Plugins'
$dist = Join-Path $project 'dist'
New-Item -ItemType Directory -Force $output, $build, $dist, $stage | Out-Null

$dll = Join-Path $output 'EnderalUncapped.dll'
$validator = Join-Path $build 'check_purchase.exe'
& $Gcc -std=c17 -O2 -Wall -Wextra -Werror -shared -static-libgcc -o $dll (Join-Path $project 'source\skill_mastery.c') -lbcrypt
if ($LASTEXITCODE -ne 0) { throw 'Plugin compilation failed.' }
& $Gcc -std=c17 -O2 -Wall -Wextra -Werror -municode -static-libgcc -o $validator (Join-Path $project 'tests\check_purchase.c') -lbcrypt
if ($LASTEXITCODE -ne 0) { throw 'Validator compilation failed.' }

$baka = Join-Path $Game 'Data\SKSE\Plugins\BakaHeroMenu.dll'
$exe = Join-Path $Game 'SkyrimSE.exe'
$originalLocalAppData = $env:LOCALAPPDATA
try {
    $env:LOCALAPPDATA = $build
    $modes = @('standalone')
    if (Test-Path -LiteralPath $baka -PathType Leaf) {
        $modes += 'normal', 'conflict'
    }
    foreach ($mode in $modes) {
        & $validator $baka $dll $mode $exe
        if ($LASTEXITCODE -ne 0) { throw "Offline validation failed in $mode mode." }
    }
} finally {
    $env:LOCALAPPDATA = $originalLocalAppData
}

$manualSource = Join-Path $project 'source'
$scripts = Join-Path $project 'Data\Scripts'
New-Item -ItemType Directory -Force $scripts | Out-Null
foreach ($script in 'EU_ManualTraining', 'EU_MasterworkManual') {
    & $Papyrus compile (Join-Path $manualSource "$script.psc") --import "$manualSource;$PapyrusSource" --flags (Join-Path $PapyrusSource 'TESV_Papyrus_Flags.flg') --out $scripts --user 'Enderal Uncapped' --computer Build
    if ($LASTEXITCODE -ne 0) { throw "Compilation failed for $script." }
}
& $Papyrus check --rewrite (Join-Path $scripts 'EU_ManualTraining.pex') (Join-Path $scripts 'EU_MasterworkManual.pex')
if ($LASTEXITCODE -ne 0) { throw 'Compiled Papyrus validation failed.' }
& $Python (Join-Path $project 'build_manuals.py') (Join-Path $Game 'Data') (Join-Path $project 'Data')
if ($LASTEXITCODE -ne 0) { throw 'Manuals plugin build failed.' }
& $Python (Join-Path $project 'tests\check_manual_fees.py')
if ($LASTEXITCODE -ne 0) { throw 'Manual fee validation failed.' }

$packageDll = Join-Path $stage 'SKSE\Plugins\EnderalUncapped.dll'
New-Item -ItemType Directory -Force (Split-Path -Parent $packageDll) | Out-Null
Copy-Item -LiteralPath $dll -Destination $packageDll
$instructions = Join-Path $stage 'README.txt'
Copy-Item -LiteralPath (Join-Path $project 'INSTALL.txt') -Destination $instructions
$plugin = 'Enderal Uncapped - Masterwork Manuals'
$copyDirectories = @('SEQ', 'Scripts')
foreach ($dir in $copyDirectories) {
    New-Item -ItemType Directory -Force (Join-Path $stage $dir) | Out-Null
}
Copy-Item -LiteralPath (Join-Path $project "Data\$plugin.esp") -Destination $stage
Copy-Item -LiteralPath (Join-Path $project "Data\SEQ\$plugin.seq") -Destination (Join-Path $stage 'SEQ')
foreach ($script in 'EU_ManualTraining', 'EU_MasterworkManual') {
    Copy-Item -LiteralPath (Join-Path $scripts "$script.pex") -Destination (Join-Path $stage 'Scripts')
}
$core = @((Join-Path $stage 'SKSE'), $instructions)
$complete = $core + @((Join-Path $stage 'Scripts'), (Join-Path $stage 'SEQ'), (Join-Path $stage "$plugin.esp"))
$coreArchive = Join-Path $dist "Enderal-Uncapped-$version-Core.zip"
$fullArchive = Join-Path $dist "Enderal-Uncapped-$version-With-Manuals.zip"
Compress-Archive -LiteralPath $core -DestinationPath $coreArchive -Force
Compress-Archive -LiteralPath $complete -DestinationPath $fullArchive -Force
$coreArchive
$fullArchive
