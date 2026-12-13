#!/bin/sh
# Play the mod: links the working copy's mod into 0 A.D.'s user mod folder
# (tools/install.sh) and starts the game with it, leaving the saved mod
# selection of 0 A.D. untouched.
#
#   tools/play.sh                 # main menu: Single player > Matches
#   tools/play.sh --quick         # straight into Linear Pottery against Petra
#   tools/play.sh --quick --map mainland --seed 7 --size 256
set -eu
repo=$(cd "$(dirname "$0")/.." && pwd)
"$repo/tools/install.sh" >/dev/null

quick=false
map=mainland
seed=1
size=256
while [ $# -gt 0 ]; do
	case "$1" in
		--quick) quick=true ;;
		--map) map=$2; shift ;;
		--seed) seed=$2; shift ;;
		--size) size=$2; shift ;;
		*) echo "play: unknown option $1" >&2; exit 2 ;;
	esac
	shift
done

if $quick; then
	exec pyrogenesis -mod=public -mod=neolithic \
		-autostart=random/"$map" -autostart-seed="$seed" -autostart-size="$size" \
		-autostart-players=2 -autostart-civ=1:lbk -autostart-civ=2:lbk \
		-autostart-ai=2:petra -autostart-player=1
fi
exec pyrogenesis -mod=public -mod=neolithic
