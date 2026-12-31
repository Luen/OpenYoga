#!/usr/bin/env bash
# Download the MakeHuman files the build needs and check that they have not
# changed. Usage: ./fetch_assets.sh [ASSETS]   (default: assets)
# Downloads about 400 MB and keeps about 20 MB.
set -euo pipefail

here="$(cd "$(dirname "$0")" && pwd)"
assets="${1:-$here/assets}"
site=https://files.makehumancommunity.org/asset_packs
mkdir -p "$assets"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT

fetch() {
  local pack="$1"
  shift
  curl -fsSL "$site/$pack/${pack}_cc0.zip" -o "$work/$pack.zip"
  unzip -qo "$work/$pack.zip" "$@" -d "$assets/$pack"
}
pids=()
fetch skins01 'skins/onlytheghosts_middle_aged_eurasian_female/*' & pids+=($!)
fetch shirts01 'clothes/toigo_camisole_top/*' & pids+=($!)
fetch makehuman_system_assets 'eyes/high-poly/*' 'eyes/materials/brown*' \
  'eyebrows/eyebrow001/*' 'eyelashes/eyelashes01/*' & pids+=($!)
for pid in "${pids[@]}"; do wait "$pid"; done

cd "$assets"
shasum -a 256 -c "$here/assets.sha256"
