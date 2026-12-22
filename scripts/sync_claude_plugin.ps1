param(
  [string]$Root = (Split-Path -Parent $PSScriptRoot),
  [switch]$Check
)

# Copies the SoulRun agent folder soulagent/ (SKILL.md, README.md, aisp/, aiap/, LICENSE, NOTICE) into the plugin as its
# one skill, skills/run/ (Claude Code names it after the folder: /soulagent:run), and the repository's LICENSE and NOTICE to the plugin root. With -Check it only compares:
# every file and folder by relative path (case-sensitive) and SHA-256, nothing else under skills/, no run data or links,
# and the plugin root's LICENSE and NOTICE against the repository root's.
# soulagent/LICENSE and NOTICE must equal the repository root's: -Check reports a difference and a sync refuses,
# because a person decides which side is right.

$ErrorActionPreference = "Stop"

$pluginName = "claude_code_plugin"
$label = "Claude"
$rootPath = (Resolve-Path -LiteralPath $Root).Path
$source = Join-Path $rootPath "soulagent"
$pluginRoot = Join-Path $rootPath $pluginName
$skillsRoot = Join-Path $pluginRoot "skills"
$target = Join-Path $skillsRoot "run"

if (-not (Test-Path -LiteralPath (Join-Path $source "SKILL.md") -PathType Leaf)) {
  throw "Source agent folder not found: $source"
}

# Caches, and the run data the bundled programs and SoulRun write into the agent folder while they run. None of it
# belongs in a release or a plugin.
$runDataNames = @(
  "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".soulrun_cache", ".execution_cache",
  ".evolution_snapshot", ".version_history", ".registry.lock", "conversation_context.json",
  "yijing_history", "yijing_memory", "._save_record",
  "stock_history", "claim_ledger", "calibration_history", "calibration_evidence", "feature_history",
  "removed_history", "stock_alerts", "stock_reports", "watchlist", "watchlist.json"
)

function Test-RunData([string]$Name) {
  if ($runDataNames -contains $Name) { return $true }
  foreach ($prefix in @("_tmp_", ".tmp_")) { if ($Name.StartsWith($prefix)) { return $true } }
  foreach ($suffix in @(".tmp", ".pyc", ".log", ".bak")) { if ($Name.EndsWith($suffix)) { return $true } }
  return $false
}

function Get-RunData([string]$BasePath) {
  if (-not (Test-Path -LiteralPath $BasePath -PathType Container)) {
    return @()
  }
  @(Get-ChildItem -LiteralPath $BasePath -Recurse -Force |
    Where-Object { Test-RunData $_.Name } |
    Sort-Object FullName)
}

function Test-Link([string]$PathValue) {
  $item = Get-Item -LiteralPath $PathValue -Force
  return [bool]($item.Attributes -band [IO.FileAttributes]::ReparsePoint)
}

function Get-Links([string]$BasePath) {
  if (-not (Test-Path -LiteralPath $BasePath -PathType Container)) {
    return @()
  }
  $found = @()
  if (Test-Link $BasePath) { $found += $BasePath }
  $found += @(Get-ChildItem -LiteralPath $BasePath -Recurse -Force |
    Where-Object { $_.Attributes -band [IO.FileAttributes]::ReparsePoint } |
    ForEach-Object { $_.FullName })
  return $found
}

function Get-Tree([string]$BasePath) {
  # relative path -> SHA-256 for files, "<dir>" for folders; keys compared case-sensitively
  $map = New-Object 'System.Collections.Generic.Dictionary[string,string]' ([StringComparer]::Ordinal)
  $base = (Resolve-Path -LiteralPath $BasePath).Path
  Get-ChildItem -LiteralPath $base -Recurse -Force | ForEach-Object {
    $rel = $_.FullName.Substring($base.Length + 1)
    if ($_.PSIsContainer) {
      $map[$rel] = "<dir>"
    } else {
      $map[$rel] = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash
    }
  }
  return $map
}

function Get-Others {
  # anything under skills/ other than the one skill folder
  if (-not (Test-Path -LiteralPath $skillsRoot -PathType Container)) {
    return @()
  }
  @(Get-ChildItem -LiteralPath $skillsRoot -Force | Where-Object { $_.Name -cne "run" } | ForEach-Object { $_.Name })
}

function Get-AgentLicenseDrift {
  # soulagent/ carries the repository's LICENSE and NOTICE unchanged
  $drift = @()
  foreach ($name in @("LICENSE", "NOTICE")) {
    $a = Join-Path $rootPath $name
    $b = Join-Path $source $name
    if (-not (Test-Path -LiteralPath $b -PathType Leaf)) {
      $drift += "agent-folder-missing soulagent/$name"
    } elseif ((Get-FileHash -LiteralPath $a -Algorithm SHA256).Hash -ne (Get-FileHash -LiteralPath $b -Algorithm SHA256).Hash) {
      $drift += "agent-folder-hash-diff soulagent/$name"
    }
  }
  return $drift
}

function Compare-AgentFolder {
  $diffs = @()
  foreach ($item in Get-RunData $source) { $diffs += "run-data-in-source $($item.FullName)" }
  foreach ($link in Get-Links $source) { $diffs += "link-in-source $link" }
  foreach ($name in Get-Others) { $diffs += "not-the-skill skills/$name" }
  foreach ($item in @(Get-AgentLicenseDrift)) { $diffs += $item }
  foreach ($name in @("LICENSE", "NOTICE")) {
    $a = Join-Path $rootPath $name
    $b = Join-Path $pluginRoot $name
    if (-not (Test-Path -LiteralPath $b -PathType Leaf)) {
      $diffs += "plugin-root-missing $name"
    } elseif ((Get-FileHash -LiteralPath $a -Algorithm SHA256).Hash -ne (Get-FileHash -LiteralPath $b -Algorithm SHA256).Hash) {
      $diffs += "plugin-root-hash-diff $name"
    }
  }
  if (-not (Test-Path -LiteralPath $target -PathType Container)) {
    $diffs += "target-missing $target"
    return $diffs
  }
  foreach ($item in Get-RunData $target) { $diffs += "run-data-in-target $($item.FullName)" }
  foreach ($link in Get-Links $target) { $diffs += "link-in-target $link" }
  $srcMap = Get-Tree $source
  $tgtMap = Get-Tree $target
  foreach ($rel in $srcMap.Keys) {
    if (-not $tgtMap.ContainsKey($rel)) {
      $diffs += "source-only $rel"
    } elseif ($srcMap[$rel] -cne $tgtMap[$rel]) {
      $diffs += "differs $rel"
    }
  }
  foreach ($rel in $tgtMap.Keys) {
    if (-not $srcMap.ContainsKey($rel)) { $diffs += "target-only $rel" }
  }
  return $diffs
}

if ($Check) {
  $diffs = @(Compare-AgentFolder)
  if ($diffs.Count) {
    Write-Error ("SoulAgent $label plugin drift detected:`n" + (($diffs | Sort-Object) -join "`n"))
    exit 1
  }
  Write-Host "SoulAgent $label plugin skill matches soulagent/."
  exit 0
}

# Refuse instead of deleting anything that is not a plain derived copy: run data on either side, links, other
# entries under skills/, or a LICENSE or NOTICE in soulagent/ that differs from the root's. A person decides what
# happens to them.
$problems = @()
foreach ($item in Get-RunData $source) { $problems += "run data in soulagent/: $($item.FullName)" }
foreach ($item in Get-RunData $target) { $problems += "run data in the plugin copy: $($item.FullName)" }
foreach ($link in @(Get-Links $source) + @(Get-Links $skillsRoot)) { $problems += "link: $link" }
foreach ($name in Get-Others) { $problems += "not the skill folder: skills/$name" }
foreach ($item in @(Get-AgentLicenseDrift)) { $problems += "soulagent/ and the repository root disagree: $item" }
if ($problems.Count) {
  throw ("Nothing was synced. Move these away or resolve them first:`n" + ($problems -join "`n"))
}

New-Item -ItemType Directory -Force -Path $skillsRoot | Out-Null
if (Test-Path -LiteralPath $target) {
  Remove-Item -LiteralPath $target -Recurse -Force
}
# the target folder is named run, not soulagent: copy the folder's contents into a new folder of that name
Copy-Item -LiteralPath $source -Destination $target -Recurse -Force

foreach ($name in @("LICENSE", "NOTICE")) {
  Copy-Item -LiteralPath (Join-Path $rootPath $name) -Destination (Join-Path $pluginRoot $name) -Force
}

Write-Host "Synced soulagent/ -> $pluginName/skills/run"
