#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export UV_HTTP_TIMEOUT=300 HF_HUB_DOWNLOAD_TIMEOUT=300
if command -v uv >/dev/null; then
  runner=uv
else
  runner=.tools/uv
  if [[ ! -x "$runner" ]]; then
    mkdir -p .tools
    curl -fL --retry 3 -o .tools/uv.tar.gz https://github.com/astral-sh/uv/releases/download/0.13.15/uv-x86_64-unknown-linux-gnu.tar.gz
    echo '0bfe1e1319fcf977189b2cae1e39de6525f9412714a580b5c6d209d03e7dceab  .tools/uv.tar.gz' | sha256sum -c -
    tar -xzf .tools/uv.tar.gz --strip-components=1 -C .tools uv-x86_64-unknown-linux-gnu/uv
    rm .tools/uv.tar.gz
  fi
fi
exec "$runner" run --frozen --python 3.12 python -u yunyi.py "$@"
