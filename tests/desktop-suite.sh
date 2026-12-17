#!/bin/bash
# Run from a disposable cloud checkout with GTK 3, GtkSourceView, VTE,
# python3-gi-cairo, Xvfb, xauth, xfwm4 and dbus-run-session.
set -eu
cd "$(dirname "$0")/.."
root=$(mktemp -d)
trap 'rm -rf -- "$root"' EXIT
export ASTRA_DISPOSABLE_DESKTOP=1 PYTHONDONTWRITEBYTECODE=1
export PATH="$PWD/overlay/usr/local/bin:$PATH"
check_display() {
    local size="$1" test="$2" theme="$3" lang="$4"
    local base="$root/$test-$size"
    export HOME="$base" XDG_CONFIG_HOME="$base/.config" XDG_CACHE_HOME="$base/.cache"
    export XDG_DATA_HOME="$base/.local/share" XDG_RUNTIME_DIR="$base/runtime"
    mkdir -p "$XDG_CONFIG_HOME/astra" "$XDG_CACHE_HOME" "$XDG_DATA_HOME" "$XDG_RUNTIME_DIR"
    chmod 700 "$XDG_RUNTIME_DIR"
    printf '{"theme":"%s","language":"%s"}\n' "$theme" "$lang" > "$XDG_CONFIG_HOME/astra/desktop.json"
    echo "$test ($size, $theme, $lang)"
    xvfb-run -a -s "-screen 0 ${size}x24" dbus-run-session -- sh -ec '
        xfwm4 --compositor=off >"$HOME/wm.log" 2>&1 &
        sleep 1
        /usr/bin/python3 -B "$1"
    ' -- "tests/$test.py"
}
for size in 800x600 1024x768 1366x768; do
    check_display "$size" shelf-smoke light en
    if [ "$size" = 800x600 ]; then
        check_display "$size" ask-layout dark tr
    else
        check_display "$size" ask-layout light en
    fi
done
check_display 1024x768 data-smoke light tr
check_display 1024x768 files-smoke dark tr
export ASTRA_TEST_VTE=1
check_display 1024x768 test-ask light en
check_display 1024x768 ask-session light tr
