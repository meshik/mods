# Read-only collector for a local Enderal mod development build.
# Does not upload anything, alter game files, change plugins, or access saves.
param([string]$DataPath)
$ErrorActionPreference = 'Stop'
if (-not $DataPath) {
    Add-Type -AssemblyName System.Windows.Forms
    $picker = New-Object System.Windows.Forms.FolderBrowserDialog
    $picker.Description = 'Select the Enderal Special Edition Data folder (or its game folder).'
    if ($picker.ShowDialog() -ne [System.Windows.Forms.DialogResult]::OK) { return }
    $DataPath = $picker.SelectedPath
}
$masterName = 'Enderal - Forgotten Stories.esm'
if (-not (Test-Path -LiteralPath (Join-Path $DataPath $masterName))) {
    $DataPath = Join-Path $DataPath 'Data'
}
if (-not (Test-Path -LiteralPath (Join-Path $DataPath $masterName))) {
    throw 'Enderal master not found. Select the Data folder containing Enderal - Forgotten Stories.esm.'
}
$DataPath = (Resolve-Path -LiteralPath $DataPath).Path
$stage = Join-Path ([System.IO.Path]::GetTempPath()) ('ETR-inputs-' + [guid]::NewGuid().ToString('N'))
$dest = Join-Path $PSScriptRoot ('ETR-local-inputs-' + (Get-Date -Format 'yyyyMMdd-HHmmss') + '.zip')
New-Item -ItemType Directory -Path $stage | Out-Null
try {
    foreach ($name in @($masterName, 'ScriptsEnderal.zip', 'SkyUI_SE.esp', 'Scripts.zip')) {
        $p = Join-Path $DataPath $name
        if (Test-Path -LiteralPath $p -PathType Leaf) {
            Copy-Item -LiteralPath $p -Destination $stage
        }
    }
    foreach ($relative in @('Source\Scripts','Scripts\Source')) {
        $source = Join-Path $DataPath $relative
        if (Test-Path -LiteralPath $source -PathType Container) {
            $target = Join-Path $stage $relative
            New-Item -ItemType Directory -Path $target -Force | Out-Null
            Get-ChildItem -LiteralPath $source -File -Recurse | Where-Object { $_.Extension -in @('.psc','.flg') } | ForEach-Object {
                $rel = $_.FullName.Substring($source.Length).TrimStart('\')
                $out = Join-Path $target $rel
                New-Item -ItemType Directory -Path (Split-Path $out -Parent) -Force | Out-Null
                Copy-Item -LiteralPath $_.FullName -Destination $out
            }
        }
    }
    # Localized names, if loose. No BSA archives, game media, or personal saves.
    $strings = Join-Path $DataPath 'Strings'
    if (Test-Path -LiteralPath $strings -PathType Container) {
        $strOut = Join-Path $stage 'Strings'
        New-Item -ItemType Directory -Path $strOut | Out-Null
        Get-ChildItem -LiteralPath $strings -File | Where-Object { $_.Name -like 'Enderal - Forgotten Stories*' -and $_.Extension -in @('.strings','.dlstrings','.ilstrings') } | ForEach-Object { Copy-Item -LiteralPath $_.FullName -Destination $strOut }
    }
    $runtime = Join-Path (Split-Path $DataPath -Parent) 'SkyrimSE.exe'
    $version = 'Unknown'
    if (Test-Path -LiteralPath $runtime) { $version = (Get-Item -LiteralPath $runtime).VersionInfo.FileVersion }
    @('Enderal ETR input collector', ('Runtime file version: ' + $version), 'No saved games, personal settings, or executable files collected.', 'Loose sources reflect files visible to this process. MO2 virtual files may require launching through MO2.') | Set-Content -LiteralPath (Join-Path $stage 'manifest.txt') -Encoding UTF8
    Compress-Archive -Path (Join-Path $stage '*') -DestinationPath $dest -CompressionLevel Optimal
    Write-Host "Created: $dest" -ForegroundColor Green
    if (-not (Test-Path -LiteralPath (Join-Path $stage 'ScriptsEnderal.zip'))) {
        Write-Warning 'ScriptsEnderal.zip was not found. Please include the matching Enderal script source archive separately if the relevant loose sources are missing.'
    }
} finally {
    Remove-Item -LiteralPath $stage -Recurse -Force
}
