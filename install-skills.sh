#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILL_SRC="$SCRIPT_DIR/skills"
SKILL_DESTS=(
    "$HOME/.claude/skills"
    "$HOME/.gemini/config/skills"
)
# Names installed by the last run, one per line. Shared with install-skills.ps1.
MANIFEST_NAME=".spec-forge-skills"

if [[ ! -d "$SKILL_SRC" ]]; then
    echo "Error: skills directory not found at $SKILL_SRC"
    exit 1
fi

# Deletes the skills listed in the manifest that are no longer in the repo.
remove_old_skills() {
    local skill_dest="$1"
    local manifest="$skill_dest/$MANIFEST_NAME"
    local name

    [[ -f "$manifest" ]] || return 0

    while IFS= read -r name || [[ -n "$name" ]]; do
        name="${name%$'\r'}"
        # The name goes into rm -rf: accept only a plain folder name.
        [[ "$name" =~ ^[A-Za-z0-9_-]+$ ]] || continue
        [[ ! -d "$SKILL_SRC/$name" ]] || continue
        [[ -d "$skill_dest/$name" ]] || continue
        rm -rf "${skill_dest:?}/$name"
        echo "  [removed] $name"
    done < "$manifest"
}

for skill_dest in "${SKILL_DESTS[@]}"; do
    echo "Installing skills to: $skill_dest"
    mkdir -p "$skill_dest"

    remove_old_skills "$skill_dest"
    for skill_dir in "$SKILL_SRC"/*/; do
        basename "$skill_dir"
    done > "$skill_dest/$MANIFEST_NAME"

    for skill_dir in "$SKILL_SRC"/*/; do
        skill_name="$(basename "$skill_dir")"
        dest="$skill_dest/$skill_name"
        rm -rf "$dest"
        cp -r "${skill_dir%/}" "$dest"
        echo "  [ok] $skill_name"
    done
    echo ""
done

echo "Done. $(ls -1d "$SKILL_SRC"/*/ | wc -l | tr -d ' ') skills installed to ${SKILL_DESTS[*]}"
