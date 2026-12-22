#!/usr/bin/env bash
# Hourly VPS -> live-telemetry publisher (canonical longitudinal line = Hetzner VPS since v5.7).
# Publishes a consistent SQLite backup, the public state, and the gzipped SHA-256 event chain
# as a single orphan commit (force-push keeps the branch small, as the old Actions workflow did).
set -euo pipefail

SRC=/opt/the-new-genesis/chronicles
WORK=/opt/telemetry-sync
REPO=git@github.com:sergiobuedo/the-new-genesis.git
export GIT_SSH_COMMAND="ssh -i /root/.ssh/telemetry_deploy_key -o IdentitiesOnly=yes -o StrictHostKeyChecking=accept-new"
export GIT_AUTHOR_NAME="universe-xxv-vps" GIT_AUTHOR_EMAIL="vps@agobac-ia.es"
export GIT_COMMITTER_NAME="universe-xxv-vps" GIT_COMMITTER_EMAIL="vps@agobac-ia.es"

if [ ! -d "$WORK/.git" ]; then
  rm -rf "$WORK"
  git clone --depth 1 --branch live-telemetry "$REPO" "$WORK"
fi
cd "$WORK"
git fetch --depth 1 origin live-telemetry
git reset --hard origin/live-telemetry

# Keep the published code tree in sync with main (same layout the frontend and auditor expect)
git -C /opt/the-new-genesis archive main | tar -x -C "$WORK"

mkdir -p chronicles
python3 - <<'PY'
import sqlite3
src = sqlite3.connect("file:/opt/the-new-genesis/chronicles/universe_xxv.sqlite?mode=ro", uri=True)
dst = sqlite3.connect("/opt/telemetry-sync/chronicles/universe_xxv.sqlite")
src.backup(dst)
dst.close(); src.close()
PY
gzip -9 -f chronicles/universe_xxv.sqlite
rm -f chronicles/universe_xxv.sqlite
cp "$SRC/latest_public_state.json" chronicles/latest_public_state.json
cp "$SRC"/metapopulation_*_100k.npz chronicles/ 2>/dev/null || true
cp "$SRC"/benchmark_*.json "$SRC"/benchmark_*.csv chronicles/ 2>/dev/null || true
gzip -9 -c "$SRC/event_chain.jsonl" > chronicles/event_chain.jsonl.gz
rm -f chronicles/event_chain.jsonl
# Remove the now-disabled Actions burst workflow from the published branch
rm -f .github/workflows/cloud_cosmos_24_7.yml

git add -A
TS=$(date -u +%Y-%m-%dT%H:%MZ)
DAY=$(python3 -c "import json;d=json.load(open('chronicles/latest_public_state.json'));print(f\"Y{d['world']['year']}_D{d['world']['day']}\")")
TREE=$(git write-tree)
COMMIT=$(git commit-tree "$TREE" -m "VPS canonical telemetry $DAY ($TS)")
git push --force origin "$COMMIT:refs/heads/live-telemetry"
echo "published $DAY as $COMMIT"
