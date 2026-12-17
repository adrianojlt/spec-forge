#Requires -Version 5.1
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$SkillSrc  = Join-Path $ScriptDir 'skills'
$SkillDests = @(
    (Join-Path $env:USERPROFILE '.claude\skills'),
    (Join-Path $env:USERPROFILE '.gemini\config\skills')
)
# Names installed by the last run, one per line. Shared with install-skills.sh.
$ManifestName = '.spec-forge-skills'
$Utf8NoBom    = New-Object System.Text.UTF8Encoding($false)

if (-not (Test-Path -LiteralPath $SkillSrc -PathType Container)) {
    Write-Error "skills directory not found at $SkillSrc"
    exit 1
}

$skills = @(Get-ChildItem -LiteralPath $SkillSrc -Directory)

# Deletes the skills listed in the manifest that are no longer in the repo.
function Remove-OldSkills {
    param(
        [string]$SkillDest
    )

    $manifest = Join-Path $SkillDest $ManifestName
    if (-not (Test-Path -LiteralPath $manifest -PathType Leaf)) { return }

    foreach ($name in [System.IO.File]::ReadAllLines($manifest)) {
        # The name goes into a recursive delete: accept only a plain folder name.
        if ($name -notmatch '^[A-Za-z0-9_-]+$') { continue }
        if (Test-Path -LiteralPath (Join-Path $SkillSrc $name) -PathType Container) { continue }
        $old = Join-Path $SkillDest $name
        if (-not (Test-Path -LiteralPath $old -PathType Container)) { continue }
        Remove-Item -LiteralPath $old -Recurse -Force
        Write-Host "  [removed] $name"
    }
}

foreach ($skillDest in $SkillDests) {
    Write-Host "Installing skills to: $skillDest"
    New-Item -ItemType Directory -Force -Path $skillDest | Out-Null

    Remove-OldSkills -SkillDest $skillDest
    $names = [string[]]@($skills | ForEach-Object { $_.Name })
    [System.IO.File]::WriteAllLines((Join-Path $skillDest $ManifestName), $names, $Utf8NoBom)

    foreach ($skill in $skills) {
        $dest = Join-Path $skillDest $skill.Name
        if (Test-Path -LiteralPath $dest) { Remove-Item -LiteralPath $dest -Recurse -Force }
        Copy-Item -LiteralPath $skill.FullName -Destination $dest -Recurse -Force
        Write-Host "  [ok] $($skill.Name)"
    }
    Write-Host ""
}

Write-Host "Done. $($skills.Count) skills installed to $($SkillDests -join ', ')"
