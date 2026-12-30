#!/usr/bin/env bash
set -euo pipefail

# Cross-platform installer for macOS and Linux (Fedora, Ubuntu/Debian, Arch)
# Installs Node/Python dependencies, checks LibreOffice + pdftoppm + CJK fonts,
# and symlinks this repo into Antigravity's global plugins directory.

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PLUGIN_NAME="corporate-ppt-generation"
TARGET_PLUGINS_DIR="${HOME}/.gemini/config/plugins"
TARGET_LINK="${TARGET_PLUGINS_DIR}/${PLUGIN_NAME}"

OS_TYPE="$(uname -s)"
echo "==> Setting up ${PLUGIN_NAME} from ${REPO_DIR} (${OS_TYPE})"

# 1. Check Node.js & install pptxgenjs
if ! command -v node >/dev/null 2>&1 || ! command -v npm >/dev/null 2>&1; then
  echo "[ERROR] Node.js and npm are required for PptxGenJS."
  if [[ "${OS_TYPE}" == "Darwin" ]]; then
    echo "        Install with: brew install node"
  elif command -v dnf >/dev/null 2>&1; then
    echo "        Install with: sudo dnf install nodejs npm"
  elif command -v apt-get >/dev/null 2>&1; then
    echo "        Install with: sudo apt-get update && sudo apt-get install -y nodejs npm"
  fi
  exit 1
fi

echo "==> Installing Node dependencies (pptxgenjs)..."
(cd "${REPO_DIR}" && npm install --no-audit --no-fund)

# 2. Check Python 3 & install python-pptx + Pillow
PYTHON_BIN=""
if command -v python3 >/dev/null 2>&1; then
  PYTHON_BIN="python3"
elif command -v python >/dev/null 2>&1; then
  PYTHON_BIN="python"
else
  echo "[ERROR] Python 3 is required for brand extraction, rendering, and validation."
  exit 1
fi

echo "==> Creating/updating local Python virtual environment (.venv)..."
if [[ ! -d "${REPO_DIR}/.venv" ]]; then
  "${PYTHON_BIN}" -m venv "${REPO_DIR}/.venv"
fi
"${REPO_DIR}/.venv/bin/python" -m pip install --upgrade pip --quiet
"${REPO_DIR}/.venv/bin/python" -m pip install -r "${REPO_DIR}/requirements.txt" --quiet

# 3. Check local PPTX -> PNG renderer dependencies (LibreOffice + pdftoppm)
echo "==> Checking local slide rendering tools..."
MISSING_RENDER_DEPS=()
if ! command -v soffice >/dev/null 2>&1 && ! command -v libreoffice >/dev/null 2>&1; then
  MISSING_RENDER_DEPS+=("LibreOffice (soffice)")
fi
if ! command -v pdftoppm >/dev/null 2>&1; then
  MISSING_RENDER_DEPS+=("poppler (pdftoppm)")
fi

if [[ ${#MISSING_RENDER_DEPS[@]} -gt 0 ]]; then
  echo "[WARN] Missing local rendering tools: ${MISSING_RENDER_DEPS[*]}"
  echo "       You can still build PPTX files, but visual QA rendering requires them:"
  if [[ "${OS_TYPE}" == "Darwin" ]]; then
    echo "       macOS:  brew install --cask libreoffice && brew install poppler"
  elif command -v dnf >/dev/null 2>&1; then
    echo "       Fedora: sudo dnf install -y libreoffice-impress poppler-utils google-noto-sans-cjk-sc-fonts google-noto-serif-cjk-sc-fonts"
  elif command -v apt-get >/dev/null 2>&1; then
    echo "       Ubuntu: sudo apt-get install -y libreoffice-impress poppler-utils fonts-noto-cjk"
  elif command -v pacman >/dev/null 2>&1; then
    echo "       Arch:   sudo pacman -S libreoffice-fresh poppler noto-fonts-cjk"
  fi
else
  echo "    Found LibreOffice and pdftoppm."
fi

# 4. Check CJK Chinese fonts on Linux
if [[ "${OS_TYPE}" == "Linux" ]] && command -v fc-list >/dev/null 2>&1; then
  if ! fc-list :lang=zh | grep -q .; then
    echo "[WARN] No Chinese (CJK) fonts detected via fontconfig."
    echo "       Chinese text may render as blank boxes in LibreOffice PNG previews."
    if command -v dnf >/dev/null 2>&1; then
      echo "       Fedora fix: sudo dnf install -y google-noto-sans-cjk-sc-fonts google-noto-serif-cjk-sc-fonts && fc-cache -fv"
    elif command -v apt-get >/dev/null 2>&1; then
      echo "       Ubuntu fix: sudo apt-get install -y fonts-noto-cjk && fc-cache -fv"
    fi
  else
    echo "    Chinese (CJK) fonts detected."
  fi
fi

# 5. Prepare local company-profile workspace (gitignored)
mkdir -p "${REPO_DIR}/company-profile/samples" "${REPO_DIR}/company-profile/assets" "${REPO_DIR}/company-profile/icons-cache"

# 6. Link into Antigravity global plugins directory
mkdir -p "${TARGET_PLUGINS_DIR}"
if [[ -L "${TARGET_LINK}" || -e "${TARGET_LINK}" ]]; then
  if [[ "$(readlink -f "${TARGET_LINK}" 2>/dev/null || true)" == "$(readlink -f "${REPO_DIR}" 2>/dev/null || true)" ]]; then
    echo "==> Antigravity plugin symlink already points to ${REPO_DIR}"
  else
    echo "[WARN] ${TARGET_LINK} already exists and points elsewhere."
    echo "       Remove or rename it, then run:"
    echo "       ln -s \"${REPO_DIR}\" \"${TARGET_LINK}\""
  fi
else
  ln -s "${REPO_DIR}" "${TARGET_LINK}"
  echo "==> Linked plugin to ${TARGET_LINK}"
fi

echo ""
echo "Setup complete!"
echo "Next steps:"
echo "  1. Drop 1-5 finished company .pptx samples into: ${REPO_DIR}/company-profile/samples/"
echo "  2. In Antigravity, ask: \"Set up my company PPT style from my sample .pptx files using corporate-ppt-generation\""
echo "  3. Confirm the extracted brand profile once, then generate Chinese corporate PPTX decks anytime."
