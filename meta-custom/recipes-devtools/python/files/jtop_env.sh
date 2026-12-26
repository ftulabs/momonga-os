# This file is part of the jetson_stats package (https://github.com/rbonghi/jetson_stats or http://rnext.it).
# Copyright (c) 2019-2026 Raffaello Bonghi.
#
# Cached wrapper: avoids spawning Python twice (~1.15s) on every login shell.

_jtop_cache="${XDG_CACHE_HOME:-$HOME/.cache}/jtop_env.sh"

# Use cache if non-empty and not older than /etc/nv_tegra_release
if [ -s "$_jtop_cache" ] && { [ ! -e /etc/nv_tegra_release ] || [ ! /etc/nv_tegra_release -nt "$_jtop_cache" ]; }; then
    . "$_jtop_cache"
else
    # Load JETSON environment variables
    JETSON_VARIABLE=""
    JETSON_PYTHON_NAME=""

    # Prefer uv jtop venv's Python installation
    for PYTHON in \
        "$HOME/.local/share/jtop/bin/python" \
        "$HOME/.local/share/jtop/bin/python3" \
        python3 \
        python
    do
        case "$PYTHON" in
            /*)
                [ -x "$PYTHON" ] || continue
                ;;
            *)
                command -v "$PYTHON" >/dev/null 2>&1 || continue
                ;;
        esac

        JETSON_VARIABLE=$("$PYTHON" -c \
            "import jtop; print(jtop.__path__[0])" 2>/dev/null)

        if [ -n "$JETSON_VARIABLE" ]; then
            JETSON_PYTHON_NAME="$PYTHON"
            break
        fi
    done

    if [ -n "$JETSON_VARIABLE" ]; then
        _jtop_out=$("$JETSON_PYTHON_NAME" -m jtop.core.jetson_variables)
        if [ -n "$_jtop_out" ]; then
            eval "$_jtop_out"
            _jtop_cache_dir="${_jtop_cache%/*}"
            if [ -d "$_jtop_cache_dir" ] || mkdir -p "$_jtop_cache_dir" 2>/dev/null; then
                printf "%s\n" "$_jtop_out" > "$_jtop_cache" 2>/dev/null || true
            fi
            unset _jtop_cache_dir
        fi
        unset _jtop_out
    fi

    unset JETSON_VARIABLE JETSON_PYTHON_NAME PYTHON
fi

unset _jtop_cache

# EOF
