#!/usr/bin/env bash
# Back up episode + channel assets (output/ is gitignored and the cloud container can be replaced at any time).
#   bash backup_assets.sh <episode-folder-name> [channel]       (run from anywhere)
# Pushes to the private branch `hbr-assets` of general-skills: <episode>/ (inputs and key outputs) and channel/ when asked.
# Skips big rebuildable files: renders, plates, video folders, *_25d.mp4, final_hd, qa. The Thmanyah font files are never uploaded (licence).
set -e
OUT="$(cd "$(dirname "$0")/../../.." && pwd)/output"; EP=${1:?episode folder}
W="${TMPDIR:-/tmp}/hbr-assets"; REPO=https://github.com/mtahagfan-glitch/general-skills
[ -d "$W/.git" ] || git clone -q --depth 1 -b hbr-assets "$REPO" "$W"
git -C "$W" pull -q --depth 1 origin hbr-assets || true
copy() { mkdir -p "$W/$1"; (cd "$OUT/$1" && tar cf - --exclude plates --exclude parallax_real --exclude video --exclude video_comp \
  --exclude final_hd --exclude qa --exclude qa_flow --exclude tmp --exclude '*_25d*.mp4' --exclude '*_1440p.mp4' --exclude voice16k.wav --exclude clean.wav --exclude 'work-*' --exclude '.hf-*' --exclude '*_raw.wav' \
  --exclude '*_1440p_hevc.mp4' --exclude 'shorts_hd' --exclude 'flow_pack.zip' --exclude 'thmanyah' .) | (cd "$W/$1" && tar xf -); }
copy "$EP"; [ "${2:-}" = channel ] && copy channel
cd "$W" && git add -A && { git diff --cached --quiet || git -c user.name=Claude -c user.email=noreply@anthropic.com commit -qm "backup: $EP${2:+ + channel}"; }
git -c push.negotiate=true push -q origin hbr-assets || true
git fetch -q --depth 1 origin hbr-assets
[ "$(git rev-parse HEAD)" = "$(git rev-parse FETCH_HEAD)" ] || { echo "BACKUP FAILED: not on GitHub (a file over 100 MB?)"; exit 1; }
echo "backed up $EP${2:+ + channel} -> general-skills@hbr-assets"
