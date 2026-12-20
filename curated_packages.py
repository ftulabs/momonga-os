"""Curated Momonga RPM recipe targets and upstream version checks."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Callable
from urllib.request import Request, urlopen


RECIPE_TARGETS = (
    "7zip",
    "bandwhich",
    "bash",
    "bat",
    "bind",
    "cloudflared",
    "cuda-cupti",
    "diffutils",
    "distrobox",
    "expect",
    "eza",
    "fd",
    "fio",
    "fzf",
    "gdbm",
    "gh",
    "glibc-locale",
    "gnupg",
    "groff",
    "inetutils",
    "iperf3",
    "jq",
    "libaio",
    "libpipeline",
    "man-db",
    "man-pages",
    "mtr",
    "nano",
    "ncdu",
    "ncurses",
    "neovim",
    "nmap",
    "nodejs24",
    "neofetch",
    "fastfetch",
    "momonga-locale",
    "momonga-recovery",
    "nsight-compute-cli",
    "nsight-systems-cli",
    "openssl",
    "parallel",
    "ptest-runner",
    "python3",
    "python3-distro",
    "python3-jetson-stats",
    "python3-numpy",
    "python3-nvidia-ml-py",
    "python3-onnx",
    "python3-onnx-graphsurgeon",
    "python3-polygraphy",
    "python3-smbus2",
    "python3-tensorrt",
    "rclone",
    "sqlite3",
    "sysstat",
    "tcpdump",
    "tegra-tools",
    "tegra-nvpmodel-base",
    "tegra-nvpmodel",
    "tegra-nvpower",
    "tensorrt-trtexec-prebuilt",
    "termshark",
    "ufw",
    "yq",
    "zsh",
)


@dataclass(frozen=True)
class VersionCheck:
    recipe: str
    current_version: str
    source: str
    fetch_latest: Callable[[], str]
    hold_reason: str | None = None


VERSION_CHECKS: dict[str, VersionCheck] = {}


def version_check(
    *,
    recipe: str,
    current_version: str,
    source: str,
    hold_reason: str | None = None,
) -> Callable[[Callable[[], str]], Callable[[], str]]:
    """Register a decorated function that returns the upstream version."""

    def decorate(fetch_latest: Callable[[], str]) -> Callable[[], str]:
        if recipe not in RECIPE_TARGETS:
            raise ValueError(f"{recipe} is not a curated recipe target")
        if recipe in VERSION_CHECKS:
            raise ValueError(f"a version check is already registered for {recipe}")
        VERSION_CHECKS[recipe] = VersionCheck(
            recipe=recipe,
            current_version=current_version,
            source=source,
            fetch_latest=fetch_latest,
            hold_reason=hold_reason,
        )
        return fetch_latest

    return decorate


def _read_json(url: str) -> object:
    request = Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "momonga-rpm-feed-version-check",
        },
    )
    with urlopen(request, timeout=20) as response:
        return json.load(response)


def _github_release(repo: str) -> str:
    payload = _read_json(f"https://api.github.com/repos/{repo}/releases/latest")
    if not isinstance(payload, dict) or not isinstance(payload.get("tag_name"), str):
        raise ValueError(f"GitHub returned no release tag for {repo}")
    return re.sub(r"^v(?=\d)", "", payload["tag_name"])


def _pypi_release(project: str) -> str:
    payload = _read_json(f"https://pypi.org/pypi/{project}/json")
    if not isinstance(payload, dict):
        raise ValueError(f"PyPI returned invalid release data for {project}")
    info = payload.get("info")
    if not isinstance(info, dict) or not isinstance(info.get("version"), str):
        raise ValueError(f"PyPI returned no current version for {project}")
    return info["version"]


def _ncdu_lts_release() -> str:
    request = Request(
        "https://dev.yorhel.nl/ncdu",
        headers={"User-Agent": "momonga-rpm-feed-version-check"},
    )
    with urlopen(request, timeout=20) as response:
        page = response.read().decode("utf-8")
    match = re.search(
        r"<dt>\s*C version \(LTS\)\s*</dt>\s*<dd>\s*([0-9]+(?:\.[0-9]+)+)\s*\(",
        page,
        re.IGNORECASE,
    )
    if not match:
        raise ValueError("The ncdu project page did not expose its C LTS version")
    return match.group(1)


@version_check(recipe="7zip", current_version="26.06", source="GitHub release")
def check_7zip() -> str:
    return _github_release("ip7z/7zip")


@version_check(
    recipe="bandwhich", current_version="0.23.1", source="GitHub release"
)
def check_bandwhich() -> str:
    return _github_release("imsnif/bandwhich")


@version_check(recipe="bat", current_version="0.27.0", source="GitHub release")
def check_bat() -> str:
    return _github_release("sharkdp/bat")


@version_check(recipe="eza", current_version="0.23.5", source="GitHub release")
def check_eza() -> str:
    return _github_release("eza-community/eza")


@version_check(recipe="fd", current_version="10.5.2", source="GitHub release")
def check_fd() -> str:
    return _github_release("sharkdp/fd")


@version_check(recipe="gh", current_version="2.108.0", source="GitHub release")
def check_gh() -> str:
    return _github_release("cli/cli")


@version_check(
    recipe="rclone", current_version="1.76.1", source="GitHub release"
)
def check_rclone() -> str:
    return _github_release("rclone/rclone")


@version_check(
    recipe="termshark", current_version="2.4.0", source="GitHub release"
)
def check_termshark() -> str:
    return _github_release("gcla/termshark")


@version_check(
    recipe="cloudflared", current_version="2026.12.2", source="GitHub release"
)
def check_cloudflared() -> str:
    return _github_release("cloudflare/cloudflared")


@version_check(
    recipe="distrobox", current_version="1.8.2.6", source="GitHub release"
)
def check_distrobox() -> str:
    return _github_release("89luca89/distrobox")


@version_check(
    recipe="fastfetch", current_version="2.72.0", source="GitHub release"
)
def check_fastfetch() -> str:
    return _github_release("fastfetch-cli/fastfetch")


@version_check(recipe="fzf", current_version="0.76.0", source="GitHub release")
def check_fzf() -> str:
    return _github_release("junegunn/fzf")


@version_check(recipe="ncdu", current_version="1.22", source="ncdu C LTS")
def check_ncdu() -> str:
    return _ncdu_lts_release()


@version_check(recipe="neofetch", current_version="7.1.0", source="GitHub release")
def check_neofetch() -> str:
    return _github_release("dylanaraps/neofetch")


@version_check(recipe="neovim", current_version="0.13.0", source="GitHub release")
def check_neovim() -> str:
    return _github_release("neovim/neovim")


@version_check(
    recipe="nodejs24", current_version="24.24.0", source="Node.js 24.x releases"
)
def check_nodejs24() -> str:
    payload = _read_json("https://nodejs.org/dist/index.json")
    if not isinstance(payload, list):
        raise ValueError("Node.js returned invalid release data")
    versions = [
        item["version"][1:]
        for item in payload
        if isinstance(item, dict)
        and isinstance(item.get("version"), str)
        and re.fullmatch(r"v24\.\d+\.\d+", item["version"])
    ]
    if not versions:
        raise ValueError("Node.js returned no stable 24.x releases")
    return max(versions, key=lambda version: tuple(map(int, version.split("."))))


@version_check(
    recipe="python3-jetson-stats", current_version="7.3.0", source="PyPI"
)
def check_jetson_stats() -> str:
    return _pypi_release("jetson-stats")


@version_check(
    recipe="python3-nvidia-ml-py",
    current_version="13.620.70",
    source="PyPI",
)
def check_nvidia_ml_py() -> str:
    return _pypi_release("nvidia-ml-py")


@version_check(recipe="python3-distro", current_version="1.9.0", source="PyPI")
def check_distro() -> str:
    return _pypi_release("distro")


@version_check(
    recipe="python3-smbus2",
    current_version="0.4.3",
    source="PyPI",
    hold_reason="upstream meta-python recipe",
)
def check_smbus2() -> str:
    return _pypi_release("smbus2")


@version_check(
    recipe="python3-numpy",
    current_version="1.26.4",
    source="PyPI",
    hold_reason="Scarthgap core; NumPy 2.x breaks TensorRT 8.5 ABI",
)
def check_numpy() -> str:
    return _pypi_release("numpy")


@version_check(
    recipe="python3-onnx",
    current_version="1.16.2",
    source="PyPI",
    hold_reason="pinned for Scarthgap protobuf 4.x (1.23+ needs protobuf>=6.31.1 & ml-dtypes)",
)
def check_onnx() -> str:
    return _pypi_release("onnx")


@version_check(
    recipe="python3-onnx-graphsurgeon",
    current_version="0.5.8",
    source="PyPI",
    hold_reason="pinned; 0.6.1+ requires ml-dtypes",
)
def check_onnx_graphsurgeon() -> str:
    return _pypi_release("onnx-graphsurgeon")


@version_check(
    recipe="python3-polygraphy",
    current_version="0.43.1",
    source="PyPI",
    hold_reason="pinned to TensorRT 8.5 release branch",
)
def check_polygraphy() -> str:
    return _pypi_release("polygraphy")

