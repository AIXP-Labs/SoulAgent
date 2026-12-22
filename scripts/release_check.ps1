param(
  [string]$Root = (Split-Path -Parent $PSScriptRoot),
  [switch]$SkipClaude,
  [switch]$SkipCodex
)

# Local release gate. soulagent/ is a SoulRun agent folder: SKILL.md, README.md, aisp/, aiap/, LICENSE, NOTICE.
# The reference tools used here are copies in tools/ (see tools/README.md). The Python running it needs PyYAML, which
# the AIAP template tools import; nothing else is installed. The site is built only when MkDocs and Material are there.

$ErrorActionPreference = "Stop"

$rootPath = (Resolve-Path -LiteralPath $Root).Path
$agentPath = Join-Path $rootPath "soulagent"
$aispTools = Join-Path $rootPath "tools\aisp"
# The repository's own Markdown documents: their links are checked, and a "Version: SoulAgent V..." footer in any of
# them must name the release version.
$ownDocs = @("README.md", "README_CN.md", "ARCHITECTURE.md", "GUIDE_EN.md", "GUIDE_CN.md", "PRIVACY.md", "SECURITY.md",
  "CHANGELOG.md", "CONTRIBUTING.md", "CONTRIBUTING_CN.md", "GOVERNANCE.md", "CODE_OF_CONDUCT.md", "tools/README.md",
  "soulagent/README.md", "soulagent/aisp/README.md", "soulagent/aiap/README.md",
  "claude_code_plugin/README.md", "codex_plugin/README.md")

function Invoke-Checked([string]$Label, [scriptblock]$Command) {
  Write-Host "==> $Label"
  & $Command
  if ($LASTEXITCODE -ne 0) {
    throw "$Label failed with exit code $LASTEXITCODE"
  }
}

function Assert-AgentFolderLayout {
  Write-Host "==> agent folder layout"
  $expected = @("LICENSE", "NOTICE", "README.md", "SKILL.md", "aiap", "aisp" | Sort-Object)
  $found = @(Get-ChildItem -LiteralPath $agentPath -Force | ForEach-Object { $_.Name } | Sort-Object)
  if (($found -join "|") -cne ($expected -join "|")) {
    throw "soulagent/ must hold exactly $($expected -join ', '); found $($found -join ', ')"
  }
}

function Assert-NoResidue {
  # The run-data rule of the sync scripts, plus build output and this script's own temporary folder.
  Write-Host "==> cache, build and run-data residue"
  $names = @("__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".soulrun_cache", ".execution_cache",
    ".evolution_snapshot", ".version_history", ".registry.lock", "conversation_context.json",
    "yijing_history", "yijing_memory", "._save_record",
    "stock_history", "claim_ledger", "calibration_history", "calibration_evidence", "feature_history",
    "removed_history", "stock_alerts", "stock_reports", "watchlist", "watchlist.json",
    ".release_tmp", "build", "dist", "site")
  $found = @(Get-ChildItem -LiteralPath $rootPath -Recurse -Force |
    Where-Object { $_.FullName -notmatch '[\\/]\.git([\\/]|$)' } |
    Where-Object {
      $n = $_.Name
      ($names -contains $n) -or $n.StartsWith("_tmp_") -or $n.StartsWith(".tmp_") -or $n.EndsWith(".tmp") -or
      $n.EndsWith(".pyc") -or $n.EndsWith(".log") -or $n.EndsWith(".bak") -or $n.EndsWith(".egg-info")
    })
  if ($found.Count) {
    throw "Residue found:`n$($found.FullName -join "`n")"
  }
}

function Read-Json([string]$RelPath) {
  $path = Join-Path $rootPath $RelPath
  try {
    return Get-Content -LiteralPath $path -Raw -Encoding UTF8 | ConvertFrom-Json
  } catch {
    throw "${RelPath}: not valid JSON: $($_.Exception.Message)"
  }
}

function Assert-ManifestsAndVersion {
  # Without the claude or codex CLI (as on GitHub Actions): every manifest parses, names the plugin soulagent, and
  # carries the version of the newest CHANGELOG entry; so do its link definition, the README badges and project lines,
  # and every "Version: SoulAgent V" footer. Other mentions of the version in the prose are not checked.
  Write-Host "==> manifests and version"
  $changelog = Get-Content -LiteralPath (Join-Path $rootPath "CHANGELOG.md") -Raw -Encoding UTF8
  if ($changelog -notmatch '(?m)^## \[(\d+\.\d+\.\d+)\]') { throw "CHANGELOG.md has no '## [x.y.z]' entry" }
  $version = $Matches[1]
  $claudeMarket = Read-Json ".claude-plugin/marketplace.json"
  $codexMarket = Read-Json ".agents/plugins/marketplace.json"
  $claudePlugin = Read-Json "claude_code_plugin/.claude-plugin/plugin.json"
  $claudeMeta = Read-Json "claude_code_plugin/_meta.json"
  $codexPlugin = Read-Json "codex_plugin/.codex-plugin/plugin.json"
  $names = [ordered]@{
    ".claude-plugin/marketplace.json name" = $claudeMarket.name
    ".claude-plugin/marketplace.json plugins[0].name" = $claudeMarket.plugins[0].name
    ".agents/plugins/marketplace.json name" = $codexMarket.name
    ".agents/plugins/marketplace.json plugins[0].name" = $codexMarket.plugins[0].name
    "claude_code_plugin/.claude-plugin/plugin.json name" = $claudePlugin.name
    "claude_code_plugin/_meta.json slug" = $claudeMeta.slug
    "codex_plugin/.codex-plugin/plugin.json name" = $codexPlugin.name
  }
  $versions = [ordered]@{
    ".claude-plugin/marketplace.json plugins[0].version" = $claudeMarket.plugins[0].version
    "claude_code_plugin/.claude-plugin/plugin.json version" = $claudePlugin.version
    "claude_code_plugin/_meta.json latest.version" = $claudeMeta.latest.version
    "codex_plugin/.codex-plugin/plugin.json version" = $codexPlugin.version
  }
  $problems = @()
  foreach ($k in $names.Keys) { if ($names[$k] -cne "soulagent") { $problems += "$k is '$($names[$k])', not 'soulagent'" } }
  foreach ($k in $versions.Keys) { if ($versions[$k] -cne $version) { $problems += "$k is '$($versions[$k])', not $version" } }
  if ($claudeMeta.history | Where-Object { $_.version -eq $version }) { $problems += "_meta.json history repeats $version" }
  # README_CN.md says "| <ban ben> x.y.z |"; the two characters are built from their code points so that this file
  # stays ASCII (Windows PowerShell 5.1 reads a script without a BOM in the system code page).
  $banBen = [string][char]0x7248 + [char]0x672C
  $projectLine = @{ "README.md" = "| version $version |"; "README_CN.md" = "| $banBen $version |" }
  foreach ($rel in @("README.md", "README_CN.md")) {
    $text = Get-Content -LiteralPath (Join-Path $rootPath $rel) -Raw -Encoding UTF8
    if ($text -notmatch [regex]::Escape("badge/version-$version-")) { $problems += "$rel version badge is not $version" }
    if (-not $text.Contains($projectLine[$rel])) { $problems += "$rel project line does not say '$($projectLine[$rel])'" }
  }
  $link = "[$version]: https://github.com/AIXP-Labs/SoulAgent/releases/tag/v$version"
  if (-not $changelog.Contains($link)) { $problems += "CHANGELOG.md has no link definition '$link'" }
  foreach ($rel in $ownDocs + @("soulagent/SKILL.md")) {
    $text = Get-Content -LiteralPath (Join-Path $rootPath $rel) -Raw -Encoding UTF8
    foreach ($m in [regex]::Matches($text, 'Version: SoulAgent V([0-9][^\s]*?)\.\s')) {
      if ($m.Groups[1].Value -cne $version) { $problems += "$rel footer says V$($m.Groups[1].Value), not V$version" }
    }
  }
  if ($problems.Count) { throw "Manifest or version mismatch (release $version from CHANGELOG.md):`n$($problems -join "`n")" }
  Write-Host "manifests ok; version $version in the manifests, CHANGELOG, README badges and project lines, and footers"
}

function Invoke-CodexMarketplaceSmoke {
  $codex = Get-Command codex -ErrorAction SilentlyContinue
  if (-not $codex) {
    Write-Host "codex not found; skipping Codex marketplace smoke"
    return
  }
  $codexHomeBase = Join-Path $rootPath ".release_tmp"
  $codexHome = Join-Path $codexHomeBase ("codex-marketplace-" + [guid]::NewGuid().ToString("N"))
  New-Item -ItemType Directory -Force -Path $codexHome | Out-Null
  $oldCodexHome = $env:CODEX_HOME
  try {
    $env:CODEX_HOME = $codexHome
    Invoke-Checked "Codex marketplace add smoke (isolated CODEX_HOME)" { codex plugin marketplace add $rootPath }
    $configText = Get-Content -LiteralPath (Join-Path $codexHome "config.toml") -Raw
    if ($configText -notmatch '\[marketplaces\.soulagent\]') {
      throw "Codex marketplace smoke did not register marketplace 'soulagent'"
    }
  }
  finally {
    if ($null -eq $oldCodexHome) { Remove-Item Env:CODEX_HOME -ErrorAction SilentlyContinue } else { $env:CODEX_HOME = $oldCodexHome }
    if (Test-Path -LiteralPath $codexHomeBase) { Remove-Item -LiteralPath $codexHomeBase -Recurse -Force }
  }
}

function Invoke-SiteBuild {
  # The pages of the site are the repository's documents; the strict build stops at a broken link or anchor and at a
  # page that is missing from the navigation.
  python -B -c "import importlib.util, sys; sys.exit(not all(map(importlib.util.find_spec, ('mkdocs', 'material'))))"
  if ($LASTEXITCODE -ne 0) {
    Write-Host "MkDocs or Material for MkDocs not installed; skipping the documentation site"
    return
  }
  $site = Join-Path ([System.IO.Path]::GetTempPath()) ("soulagent-site-" + [guid]::NewGuid().ToString("N"))
  try {
    Invoke-Checked "documentation site (strict build)" { python -B -m mkdocs build --strict -f mkdocs.yml -d $site }
  }
  finally {
    if (Test-Path -LiteralPath $site) { Remove-Item -LiteralPath $site -Recurse -Force }
  }
}

Push-Location $rootPath
try {
  $env:PYTHONDONTWRITEBYTECODE = "1"
  Assert-AgentFolderLayout
  Invoke-Checked "soulagent/SKILL.md is the current AIAP-template text" { python -B scripts\soulagent_skill_md.py --check }
  Invoke-Checked "AISP registry index" { python -B soulagent\aisp\aisp_list.py --check }
  # -X utf8 as SoulRun runs it: aiap_list.py prints Chinese text and sets no output encoding itself
  Invoke-Checked "AIAP registry index" { python -X utf8 -B soulagent\aiap\aiap_list.py --check }
  Invoke-Checked "AISP validation" { python -B (Join-Path $aispTools "aisp_validate.py") soulagent\aisp }
  Invoke-Checked "AISP README projection" { python -B (Join-Path $aispTools "aisp_readme.py") soulagent\aisp --check-all }
  Invoke-Checked "AISP SKILL.md projection" { python -B (Join-Path $aispTools "aisp_skill_md.py") soulagent\aisp --check-all }
  Invoke-Checked "Markdown links" { python -B (Join-Path $aispTools "check_markdown_links.py") --root $rootPath @ownDocs }
  Assert-ManifestsAndVersion
  Invoke-SiteBuild
  Invoke-Checked "Claude plugin drift" { powershell -NoProfile -ExecutionPolicy Bypass -File scripts\sync_claude_plugin.ps1 -Root $rootPath -Check }
  Invoke-Checked "Codex plugin drift" { powershell -NoProfile -ExecutionPolicy Bypass -File scripts\sync_codex_plugin.ps1 -Root $rootPath -Check }

  if (-not $SkipCodex) {
    Invoke-CodexMarketplaceSmoke
  }

  if (-not $SkipClaude) {
    if (Get-Command claude -ErrorAction SilentlyContinue) {
      Invoke-Checked "Claude marketplace validation" { claude plugin validate $rootPath }
      Invoke-Checked "Claude plugin validation" { claude plugin validate (Join-Path $rootPath "claude_code_plugin") }
    } else {
      Write-Host "claude not found; skipping Claude plugin validation"
    }
  }

  Assert-NoResidue
  Write-Host "SoulAgent release check passed."
}
finally {
  Pop-Location
}
