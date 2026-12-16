#!/usr/bin/env bash
set -euo pipefail

install_weaveos() {
    if [[ $EUID == 0 || ${XDG_CURRENT_DESKTOP:-} != *KDE* ]]; then
        echo 'Run as your regular user in a KDE Plasma session.' >&2
        return 1
    fi
    dir=$(mktemp -d)
    trap 'rm -rf -- "$dir"' EXIT
    curl -fsSL --retry 2 -o "$dir/source.tar.gz" \
        https://codeload.github.com/shishkin-github/weaveos/tar.gz/refs/heads/main
    tar -xzf "$dir/source.tar.gz" --strip-components=1 -C "$dir"
    if ! command -v qdbus-qt6 >/dev/null || ! /usr/bin/python3 -c \
        'import cairo,gi; gi.require_version("Gtk","3.0"); from gi.repository import Gtk' 2>/dev/null; then
        sudo dnf install qt6-qttools python3-gobject python3-cairo gtk3 </dev/tty
    fi
    /usr/bin/python3 "$dir/install.py"
}

install_weaveos
