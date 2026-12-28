#!/bin/sh
set -eu

usage() {
    printf 'Usage: %s [--dry-run] [--uninstall]\n' "$0"
}

dry_run=false
uninstall=false
for option do
    case "$option" in
        --dry-run) dry_run=true ;;
        --uninstall) uninstall=true ;;
        -h|--help) usage; exit 0 ;;
        *) usage >&2; exit 2 ;;
    esac
done

: "${HOME:?Set HOME to your home directory}"
root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
set -- "$HOME/.claude/skills" "$HOME/.agents/skills"

owns_link() {
    [ -L "$2" ] && [ "$(readlink "$2")" = "$1" ]
}

conflict() {
    printf 'Authentic installer: conflicting path %s\n' "$1" >&2
    exit 1
}

# Preflight both destinations before making any changes.
for destination do
    for directory in "${destination%/*}" "$destination"; do
        if [ -e "$directory" ] || [ -L "$directory" ]; then
            [ -d "$directory" ] || conflict "$directory"
        fi
    done
    "$uninstall" && continue
    for source in "$root"/skills/*; do
        [ -d "$source" ] || continue
        target="$destination/${source##*/}"
        if [ -e "$target" ] || [ -L "$target" ]; then
            owns_link "$source" "$target" || conflict "$target"
        fi
    done
done

for destination do
    if ! "$uninstall" && ! "$dry_run"; then
        mkdir -p "$destination"
    fi
    for source in "$root"/skills/*; do
        [ -d "$source" ] || continue
        target="$destination/${source##*/}"
        if "$uninstall"; then
            owns_link "$source" "$target" || continue
            printf 'Remove %s\n' "$target"
            "$dry_run" || rm "$target"
        else
            owns_link "$source" "$target" && continue
            printf 'Link %s -> %s\n' "$target" "$source"
            "$dry_run" || ln -s "$source" "$target"
        fi
    done
done

if ! "$dry_run" && ! "$uninstall"; then
    printf '%s\n' 'Claude Code may need access to linked guides outside your project.' >&2
    printf 'Guides directory: %s/skills\n' "$root" >&2
    printf '%s\n' 'For a trusted checkout, set guides to that path and start in your project with claude --add-dir "$guides".' >&2
fi
