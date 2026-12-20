#!/usr/bin/env bash
# One-time setup of the research VPS (Ubuntu 24.04). Run as a sudo-capable user:
#
#     bash deploy/bootstrap_vps.sh git@github.com:YOU/rongorongo-lab.git
#
# It creates a non-root `research` user, installs Python/Node/the two agent CLIs, clones the
# repository, builds the virtualenv, runs the tests, and installs (but does not start) the
# systemd service. Logging in to Claude and Codex is interactive and left to you (see README).
set -euo pipefail

REPO_URL="${1:?usage: bootstrap_vps.sh <git-url>}"
USER_NAME=research
HOME_DIR=/home/$USER_NAME
LAB=$HOME_DIR/rongorongo-lab

sudo apt-get update
sudo apt-get install -y git python3 python3-venv python3-pip build-essential tmux curl jq

if ! command -v node >/dev/null || [ "$(node -p 'process.versions.node.split(".")[0]')" -lt 20 ]; then
  curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
  sudo apt-get install -y nodejs
fi
sudo npm install -g @openai/codex @anthropic-ai/claude-code

id -u $USER_NAME >/dev/null 2>&1 || sudo adduser --disabled-password --gecos "" $USER_NAME

sudo -iu $USER_NAME bash <<EOF
set -euo pipefail
curl -LsSf https://astral.sh/uv/install.sh | sh
export PATH=\$HOME/.local/bin:\$PATH
[ -d "$LAB" ] || git clone "$REPO_URL" "$LAB"
cd "$LAB"
uv venv --python 3.12 .venv
uv pip install --python .venv -e ".[dev]"
.venv/bin/python -m pytest -q
bin/rongolab verify-data
bin/rongo-orchestrator init
bin/rongo-orchestrator worktrees
EOF

sudo cp "$LAB/deploy/rongorongo.service" /etc/systemd/system/rongorongo.service
sudo systemctl daemon-reload
echo
echo "Done. Next, as the research user, sign in to both agents (see README → Deploying):"
echo "  sudo -iu $USER_NAME"
echo "  codex login --device-auth"
echo "  claude            # then /login, then exit"
echo "Then: sudo systemctl enable --now rongorongo && sudo journalctl -u rongorongo -f"
