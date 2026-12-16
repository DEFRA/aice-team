#!/usr/bin/env bash
# CI entry point: fail if any plugin style guide copy has drifted from style-guides/.
exec python3 "$(dirname "${BASH_SOURCE[0]}")/sync_style_guides.py" --check
