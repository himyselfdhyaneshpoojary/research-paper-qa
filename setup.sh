#!/bin/bash
# research-paper-qa — one-click setup script
# Works on macOS (Apple Silicon & Intel) and Linux
# Run: chmod +x setup.sh && ./setup.sh

set -e

# ── colours ─────────────────────────────────────────────────────────────
RED='\033[0;31m'   GREEN='\033[0;32m'   YELLOW='\033[1;33m'
BLUE='\033[0;34m'  BOLD='\033[1m'        NC='\033[0m'
ok()   { echo -e "${GREEN}  ✓  $1${NC}"; }
info() { echo -e "${BLUE}  →  $1${NC}"; }
warn() { echo -e "${YELLOW}  ⚠  $1${NC}"; }
fail() { echo -e "${RED}  ✗  $1${NC}"; exit 1; }

# ── detect OS ───────────────────────────────────────────────────────────
detect_os() {
  if [[ "$OSTYPE" == "darwin"* ]]; then
    OS="mac"; ARCH=$(uname -m)
    [[ "$ARCH" == "arm64" ]] && CHIP="Apple Silicon" || CHIP="Intel"
  elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    OS="linux"; CHIP="Linux"
  else
    fail "Unsupported OS. Supports macOS and Linux only."
  fi
}
detect_os && ok "Detected: $CHIP"

# ── Step 1: Homebrew ────────────────────────────────────────────────────
if [[ "$OS" == "mac" ]]; then
  if command -v brew &>/dev/null; then
    ok "Homebrew already installed"
  else
    info "Installing Homebrew..."
    /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
    [[ "$ARCH" == "arm64" ]] && eval "$(/opt/homebrew/bin/brew shellenv)"
    ok "Homebrew installed"
  fi
fi

# ── Step 2: Python 3.11+ ────────────────────────────────────────────────
PYTHON_OK=false
for cmd in python3.11 python3.12 python3.13 python3; do
  if command -v $cmd &>/dev/null; then
    VER=$($cmd --version 2>&1 | awk '{print $2}')
    MINOR=$(echo $VER | cut -d. -f2)
    if [[ "$(echo $VER | cut -d. -f1)" -eq 3 && "$MINOR" -ge 11 ]]; then
      PYTHON_CMD=$cmd; PYTHON_OK=true
      ok "Python $VER found"; break
    fi
  fi
done
[[ "$PYTHON_OK" == false ]] && brew install python@3.11 && PYTHON_CMD=python3.11

# ── Step 3: Virtual environment ─────────────────────────────────────────
[[ -d ".venv" ]] || $PYTHON_CMD -m venv .venv
source .venv/bin/activate
pip install --upgrade pip -q && pip install -r requirements.txt -q
ok "Python dependencies installed"

# ── Step 4: Ollama ──────────────────────────────────────────────────────
if ! command -v ollama &>/dev/null; then
  [[ "$OS" == "mac" ]] && brew install ollama || curl -fsSL https://ollama.com/install.sh | sh
fi
curl -s http://localhost:11434 &>/dev/null || (ollama serve &>/dev/null & sleep 3)
ok "Ollama running at localhost:11434"

# ── Step 5: Pull Qwen3 models ───────────────────────────────────────────
ollama list | grep -q "qwen3:0.6b" || ollama pull qwen3:0.6b
ok "qwen3:0.6b ready"

if ! ollama list | grep -q "qwen3:32b"; then
  read -p "  Pull qwen3:32b (~20GB)? [Y/n]: " PULL; PULL=${PULL:-Y}
  if [[ "$PULL" =~ ^[Yy]$ ]]; then
    ollama pull qwen3:32b && ok "qwen3:32b ready"
  else
    ollama list | grep -q "qwen3:8b" || ollama pull qwen3:8b
    warn "Using qwen3:8b fallback. Update LLM_MODEL in config.py"
  fi
fi

# ── Step 6: Download papers ─────────────────────────────────────────────
mkdir -p papers
download_paper() {
  [[ -f "papers/$1" ]] && ok "$1 exists" || (info "Downloading $1..." && curl -fsSL "$2" -o "papers/$1" && ok "$1 done")
}
download_paper mapreduce.pdf  https://research.google.com/archive/mapreduce-osdi04.pdf
download_paper bigtable.pdf   https://research.google.com/archive/bigtable-osdi06.pdf
download_paper spanner.pdf    https://research.google.com/archive/spanner-osdi2012.pdf
download_paper dynamo.pdf     https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf
download_paper kafka.pdf      https://docs.huihoo.com/apache/kafka/Kafka-A-Distributed-Messaging-System-for-Log-Processing.pdf
download_paper raft.pdf       https://raft.github.io/raft.pdf

# ── Done ────────────────────────────────────────────────────────────────
echo ""
echo "  ✓ Setup complete! Next steps:"
echo "  1. source .venv/bin/activate"
echo "  2. python main.py ingest papers/*.pdf"
echo '  3. python main.py ask "How does Raft handle leader election?"'
