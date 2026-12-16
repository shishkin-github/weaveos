#!/bin/bash
# Smoke test on the host's Fedora KDE packages. No VM, login or extra user.
set -euo pipefail
cd "$(dirname "$0")/.."
profile=$(mktemp -d "${XDG_CACHE_HOME:-$HOME/.cache}/weave-test.XXXXXX")
trap 'rm -rf -- "$profile"' EXIT
mkdir -p "$profile"/{Desktop,.local/share,.config/kdedefaults,.cache,run}
chmod 700 "$profile/run"
printf '[General]\nLastSeenVersion=6.8.4\n' > "$profile/.config/plasma-welcomerc"
printf 'XDG_DESKTOP_DIR="$HOME/Desktop"\n' > "$profile/.config/user-dirs.dirs"
env -i HOME="$profile" USER="$USER" LANG=C.UTF-8 PATH="$PWD/tests/session:/usr/bin:/bin" \
    XDG_RUNTIME_DIR="$profile/run" XDG_CONFIG_HOME="$profile/.config" \
    XDG_CONFIG_DIRS="$profile/.config/kdedefaults:/etc/xdg" XDG_DATA_HOME="$profile/.local/share" \
    XDG_DATA_DIRS=/usr/local/share:/usr/share XDG_CURRENT_DESKTOP=KDE XDG_SESSION_TYPE=wayland \
    KDE_SESSION_VERSION=6 QT_QPA_PLATFORM=wayland LIBGL_ALWAYS_SOFTWARE=1 \
    timeout 120 dbus-run-session -- kwin_wayland --virtual --width 1366 --height 768 \
    --no-lockscreen --socket weave-session --exit-with-session "$PWD/tests/session/check"
sleep 1  # Allow D-Bus services to finish writing their state.
test -f "$profile/passed"
echo 'Installation, update and rollback passed.'
