#!/bin/sh

format_size_kb() {
    _kb=${1:-0}
    if [ "$_kb" -ge 1048576 ]; then
        _tenths=$(( (_kb * 10 + 524288) / 1048576 ))
        _whole=$(( _tenths / 10 ))
        _frac=$(( _tenths % 10 ))
        fmt_size="${_whole}.${_frac} GB"
    elif [ "$_kb" -ge 1024 ]; then
        fmt_size="$(( (_kb + 512) / 1024 )) MB"
    else
        fmt_size="${_kb} KB"
    fi
}

trim_leading() {
    _val=$1
    while :; do
        case $_val in
            ' '*) _val=${_val# } ;;
            '	'*) _val=${_val#	} ;;
            *) break ;;
        esac
    done
    trimmed=$_val
}

read_first() {
    first_line=
    [ -r "$1" ] && IFS= read -r first_line < "$1" 2>/dev/null
}

# Hostname, kernel, architecture
hostname=
read_first /proc/sys/kernel/hostname
[ -n "$first_line" ] && hostname=$first_line || hostname="unknown"

ostype=
osrelease=
read_first /proc/sys/kernel/ostype
ostype=$first_line
read_first /proc/sys/kernel/osrelease
osrelease=$first_line
if [ -n "$ostype" ] && [ -n "$osrelease" ]; then
    kernel="$ostype $osrelease"
else
    kernel=$(uname -sr 2>/dev/null)
    [ -n "$kernel" ] || kernel="unknown"
fi

architecture=$(uname -m 2>/dev/null)
[ -n "$architecture" ] || architecture="unknown"

# Distribution
distribution=
if [ -r /etc/os-release ]; then
    while IFS='=' read -r _k _v; do
        if [ "$_k" = "PRETTY_NAME" ]; then
            _v=${_v#\"}
            _v=${_v%\"}
            distribution=$_v
            break
        fi
    done < /etc/os-release
fi
[ -n "$distribution" ] || distribution="Linux $architecture"

build_commit=
read_first /etc/momonga-build-commit
build_commit=$first_line

# Uptime
uptime_raw=0
if [ -r /proc/uptime ]; then
    IFS='. ' read -r uptime_raw _ < /proc/uptime
fi
case $uptime_raw in
    ''|*[!0-9]*) uptime_raw=0 ;;
esac
_days=$((uptime_raw / 86400))
_hours=$(((uptime_raw % 86400) / 3600))
_minutes=$(((uptime_raw % 3600) / 60))
if [ "$_days" -gt 0 ]; then
    uptime="${_days}d ${_hours}h ${_minutes}m"
elif [ "$_hours" -gt 0 ]; then
    uptime="${_hours}h ${_minutes}m"
else
    uptime="${_minutes}m"
fi

# CPU & frequency
cpu=
cpu_freq=
if [ -r /proc/cpuinfo ]; then
    _mhz=
    while IFS=':' read -r _k _v; do
        case $_k in
            'model name'*|'Hardware'*)
                if [ -z "$cpu" ]; then
                    trim_leading "$_v"
                    cpu=$trimmed
                fi
                ;;
            'cpu MHz'*)
                if [ -z "$_mhz" ]; then
                    trim_leading "$_v"
                    _mhz=${trimmed%%.*}
                fi
                ;;
        esac
        [ -n "$cpu" ] && [ -n "$_mhz" ] && break
    done < /proc/cpuinfo
fi
[ -n "$cpu" ] || cpu=$architecture

read_first /sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq
case $first_line in
    ''|*[!0-9]*) ;;
    *)
        _hundredths=$(( (first_line + 5000) / 10000 ))
        _whole=$(( _hundredths / 100 ))
        _frac=$(( _hundredths % 100 ))
        if [ "$_frac" -lt 10 ]; then
            cpu_freq="${_whole}.0${_frac} GHz"
        else
            cpu_freq="${_whole}.${_frac} GHz"
        fi
        ;;
esac
if [ -z "$cpu_freq" ]; then
    case $_mhz in
        ''|*[!0-9]*) ;;
        *)
            _hundredths=$(( (_mhz + 5) / 10 ))
            _whole=$(( _hundredths / 100 ))
            _frac=$(( _hundredths % 100 ))
            if [ "$_frac" -lt 10 ]; then
                cpu_freq="${_whole}.0${_frac} GHz"
            else
                cpu_freq="${_whole}.${_frac} GHz"
            fi
            ;;
    esac
fi

# Load average
load="unavailable"
if [ -r /proc/loadavg ]; then
    read -r _l1 _l2 _l3 _ < /proc/loadavg
    [ -n "$_l1" ] && load="$_l1 $_l2 $_l3"
fi

# Memory
mem_total=0
mem_available=0
if [ -r /proc/meminfo ]; then
    _got=0
    while read -r _k _v _; do
        case $_k in
            MemTotal:) mem_total=$_v; _got=$((_got + 1)) ;;
            MemAvailable:) mem_available=$_v; _got=$((_got + 1)) ;;
        esac
        [ "$_got" -ge 2 ] && break
    done < /proc/meminfo
fi
case $mem_total in ''|*[!0-9]*) mem_total=0 ;; esac
case $mem_available in ''|*[!0-9]*) mem_available=0 ;; esac
mem_used=$((mem_total - mem_available))
format_size_kb "$mem_used"; mem_used_fmt=$fmt_size
format_size_kb "$mem_total"; mem_total_fmt=$fmt_size

# Processes
processes=0
for _p in /proc/[0-9]*; do
    [ -d "$_p" ] && processes=$((processes + 1))
done

# CUDA
cuda=
for _path in /usr/local/cuda-*; do
    if [ -d "$_path" ]; then
        _ver=${_path##*/cuda-}
        if [ -n "$cuda" ]; then
            cuda="$cuda, $_ver"
        else
            cuda=$_ver
        fi
    fi
done
if [ -z "$cuda" ] && [ -r /usr/local/cuda/version.json ]; then
    _in_cuda=0
    while IFS= read -r _line; do
        case $_line in
            *'"cuda"'*:) _in_cuda=1 ;;
        esac
        if [ "$_in_cuda" -eq 1 ]; then
            case $_line in
                *'"version"'*:*'"'*'"'*)
                    _val=${_line#*\"version\"}
                    _val=${_val#*\"}
                    cuda=${_val%%\"*}
                    break
                    ;;
            esac
        fi
    done < /usr/local/cuda/version.json
fi
if [ -z "$cuda" ] && [ -r /usr/local/cuda/version.txt ]; then
    read_first /usr/local/cuda/version.txt
    case $first_line in
        'CUDA Version '*)
            _rest=${first_line#CUDA Version }
            cuda=${_rest%% *}
            ;;
    esac
fi
[ -n "$cuda" ] || cuda="unavailable"

# GPU
gpu_load="unavailable"
for _path in /sys/devices/gpu.0/load /sys/class/devfreq/*gpu*/load; do
    if [ -r "$_path" ]; then
        read_first "$_path"
        case $first_line in
            ''|*[!0-9]*) ;;
            *) gpu_load="$((first_line / 10)).$((first_line % 10))%" ;;
        esac
        break
    fi
done

gpu_freq=
for _path in /sys/class/devfreq/*gv11b/cur_freq \
             /sys/class/devfreq/*gpu*/cur_freq \
             /sys/devices/gpu.0/devfreq/*/cur_freq \
             /sys/devices/gpu.0/cur_freq; do
    if [ -r "$_path" ]; then
        read_first "$_path"
        case $first_line in
            ''|*[!0-9]*) ;;
            *) gpu_freq="$(((first_line + 500000) / 1000000)) MHz" ;;
        esac
        break
    fi
done

gpu_name=
for _path in /sys/devices/gpu.0/devfreq/*/name; do
    if [ -r "$_path" ]; then
        read_first "$_path"
        gpu_name=$first_line
        break
    fi
done
[ -n "$gpu_name" ] || gpu_name="NVIDIA integrated GPU"
case $gpu_name in
    *gv11b*) gpu_name="NVIDIA Volta GPU (GV11B)" ;;
esac

printf '\n==========[ System Information ]===============================================\n'
printf '  %12s : %s\n' 'Hostname' "$hostname"
printf '  %12s : %s\n' 'Kernel' "$kernel"
if [ -n "$build_commit" ]; then
    printf '  %12s : %s-%.8s %s\n' 'Distribution' "$distribution" "$build_commit" "$architecture"
else
    printf '  %12s : %s %s\n' 'Distribution' "$distribution" "$architecture"
fi
printf '  %12s : %s\n' 'Uptime' "$uptime"
printf '  %12s : %s\n' 'CUDA' "$cuda"
printf '  %12s : %s\n' 'CPU' "$cpu"
printf '  %12s   load %s | %s\n' '' "$load" "${cpu_freq:-frequency unavailable}"
printf '  %12s : %s\n' 'GPU' "$gpu_name"
printf '  %12s   load %s | %s\n' '' "$gpu_load" "${gpu_freq:-frequency unavailable}"
printf '  %12s : %s / %s used\n' 'Memory' "$mem_used_fmt" "$mem_total_fmt"
printf '  %12s : %s\n\n' 'Processes' "$processes"
