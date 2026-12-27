<#
  One-time setup for a new machine. Run from the repo folder:
      powershell -ExecutionPolicy Bypass -File setup.ps1
  (or double-click setup.cmd)

  What it does, in order:
    1. Installs Git, Python 3.12 and Node.js LTS with winget if they are missing.
    2. Creates .venv and installs requirements-pipeline.txt (+ Playwright Chromium).
    3. Creates .env from .env.example and the media folders under MEDIA_ROOT.
    4. Installs ChatCut Desktop (official installer via @chatcut/cli) and connects it
       to Claude Code and/or Codex, including ChatCut's editing skills.
    5. Runs `chatcut doctor` and prints what to do next.

  Options:
    -MediaRoot D:\MyVideos   where footage/stock/music/models go (default D:\HirthicksVision if D: exists)
    -WithWhisper             also install faster-whisper for local Tamil/English transcription (~1 GB models later)
    -SkipChatCut             skip step 4 (ChatCut already installed and connected)
#>
param(
  [string]$MediaRoot = "",
  [switch]$WithWhisper,
  [switch]$SkipChatCut
)
$ErrorActionPreference = 'Stop'
$Repo = $PSScriptRoot
Set-Location $Repo

function Step($t) { Write-Host "`n==> $t" -ForegroundColor Cyan }
function Have($cmd) { [bool](Get-Command $cmd -ErrorAction SilentlyContinue) }
function Refresh-Path {
  $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User')
}
function Ensure($cmd, $wingetId, $label) {
  if (Have $cmd) { Write-Host "  $label found"; return }
  if (-not (Have 'winget')) { throw "$label is missing and winget is not available. Install $label by hand, then re-run." }
  Write-Host "  Installing $label ..."
  winget install --id $wingetId -e --silent --accept-package-agreements --accept-source-agreements | Out-Host
  Refresh-Path
  if (-not (Have $cmd)) { throw "$label installed but not on PATH yet. Close this window, open a new one and re-run setup." }
}

# 1. Tools ------------------------------------------------------------------
Step "1/5 Checking Git, Python and Node.js"
Ensure 'git'  'Git.Git'           'Git'
$py = $null
foreach ($c in @('py', 'python')) {
  if (Have $c) {
    $v = & $c -c "import sys;print('%d.%d'%sys.version_info[:2])" 2>$null
    if ($LASTEXITCODE -eq 0 -and [version]$v -ge [version]'3.11') { $py = $c; break }
  }
}
if (-not $py) {
  Write-Host "  Installing Python 3.12 ..."
  winget install --id Python.Python.3.12 -e --silent --accept-package-agreements --accept-source-agreements | Out-Host
  Refresh-Path; $py = if (Have 'py') { 'py' } else { 'python' }
}
Write-Host "  Python: $(& $py --version)"
Ensure 'node' 'OpenJS.NodeJS.LTS' 'Node.js'
Write-Host "  Node: $(node --version)"

# 2. Python environment -----------------------------------------------------
Step "2/5 Python environment (.venv)"
if (-not (Test-Path "$Repo\.venv\Scripts\python.exe")) { & $py -m venv "$Repo\.venv" }
$vpy = "$Repo\.venv\Scripts\python.exe"
& $vpy -m pip install --upgrade pip -q
& $vpy -m pip install -r "$Repo\requirements-pipeline.txt" -q
if ($WithWhisper) { & $vpy -m pip install "faster-whisper>=1.0" -q }

# 3. Config and folders -----------------------------------------------------
Step "3/5 Config (.env) and media folders"
if (-not $MediaRoot) {
  $MediaRoot = if (Test-Path 'D:\') { 'D:\HirthicksVision' } else { Join-Path $Repo 'media' }
}
if (-not (Test-Path "$Repo\.env")) {
  (Get-Content "$Repo\.env.example" -Raw) -replace '(?m)^MEDIA_ROOT=.*$', "MEDIA_ROOT=$MediaRoot" |
    Set-Content "$Repo\.env" -Encoding utf8
  Write-Host "  Created .env (MEDIA_ROOT=$MediaRoot). Add GEMINI_API_KEY there if you make website demos."
} else { Write-Host "  .env already exists, left unchanged" }
foreach ($d in 'footage', 'stock', 'music', 'voice', 'references', 'captures', 'hf-cache', 'playwright') {
  New-Item -ItemType Directory -Force (Join-Path $MediaRoot $d) | Out-Null
}
$env:PLAYWRIGHT_BROWSERS_PATH = Join-Path $MediaRoot 'playwright'
[Environment]::SetEnvironmentVariable('PLAYWRIGHT_BROWSERS_PATH', $env:PLAYWRIGHT_BROWSERS_PATH, 'User')
& $vpy -m playwright install chromium | Out-Host

# 4. ChatCut ----------------------------------------------------------------
if ($SkipChatCut) {
  Step "4/5 ChatCut skipped (-SkipChatCut)"
} else {
  Step "4/5 Installing ChatCut Desktop and connecting it to your AI agent"
  $clients = @()
  if (Have 'claude') { $clients += 'claude-code' }
  if (Have 'codex')  { $clients += 'codex' }
  if (-not $clients) {
    Write-Host "  Claude Code not found. Installing it (npm i -g @anthropic-ai/claude-code) ..."
    npm install -g @anthropic-ai/claude-code | Out-Host
    Refresh-Path; $clients += 'claude-code'
  }
  # Downloads the official ChatCut installer on first run; later runs only reconnect.
  npx --yes @chatcut/cli@latest connect --allow-install | Out-Host
  foreach ($c in $clients) {
    Write-Host "  Connecting ChatCut to $c ..."
    npx --yes @chatcut/cli@latest connect --client $c | Out-Host
  }
}

# 5. Check ------------------------------------------------------------------
Step "5/5 Health check"
& $vpy -c "import sys; sys.path.insert(0, 'pipeline'); import config; print('  ffmpeg :', config.FFMPEG); print('  media  :', config.MEDIA_ROOT)"
if (-not $SkipChatCut) { npx --yes @chatcut/cli@latest doctor | Out-Host }

Write-Host @"

Setup done. Next:
  1. Open ChatCut Desktop and sign in (free account).
  2. In this folder run:  claude
     (the repo's .mcp.json connects Claude Code to ChatCut; approve 'chatcut_desktop' when asked)
  3. Tell the agent:  "Read AGENTS.md, then make a Short from <your footage folder>."
     Playbooks: playbooks/shorts.md, playbooks/saas-demo.md, playbooks/promo.md
"@ -ForegroundColor Green
