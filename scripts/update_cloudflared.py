#!/usr/bin/env python3
"""Update, build, sign, and optionally publish the cloudflared RPM."""

from __future__ import annotations

import argparse
import base64
import gzip
import hashlib
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
RECIPE_DIR = REPO_ROOT / "meta-custom" / "recipes-connectivity" / "cloudflared"
CURATED_PATH = REPO_ROOT / "curated_packages.py"
INVENTORY_PATH = REPO_ROOT / "MOMONGA-RPM-FEED-PACKAGES.md"

API_URL = "https://api.github.com/repos/cloudflare/cloudflared/releases/latest"
ASSET_NAME = "cloudflared-linux-arm64"
KEY_FINGERPRINT = "5289A8009B94F003BB2CFBF479A63C782087BA5A"
ASSET_RELEASE_TAG = "momonga-rpm-packages"
FEED_TAG_PREFIX = "momonga-rpm-feed-"


def _run(
    cmd: list[str],
    *,
    env: dict[str, str] | None = None,
    capture: bool = False,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        check=True,
        text=True,
        env=env,
        stdout=subprocess.PIPE if capture else None,
    )


def _fetch_latest_release() -> tuple[str, str, str | None]:
    req = urllib.request.Request(
        API_URL,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "momonga-cloudflared-updater",
        },
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        payload = json.load(resp)

    tag = payload.get("tag_name")
    if not isinstance(tag, str) or not re.fullmatch(r"\d+\.\d+\.\d+", tag):
        raise ValueError(f"unexpected cloudflared release tag: {tag!r}")

    asset_url = None
    for asset in payload.get("assets") or []:
        if isinstance(asset, dict) and asset.get("name") == ASSET_NAME:
            asset_url = asset.get("browser_download_url")
            break
    if not isinstance(asset_url, str) or not asset_url.startswith("https://"):
        raise ValueError(f"missing {ASSET_NAME} asset in cloudflared {tag} release")

    body = payload.get("body") or ""
    match = re.search(rf"^{re.escape(ASSET_NAME)}:\s*([0-9a-f]{{64}})\s*$", body, re.M)
    expected_sha = match.group(1) if match else None
    return tag, asset_url, expected_sha


def _download_and_verify(url: str, dest: Path, expected_sha: str | None) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "momonga-cloudflared-updater"})
    hasher = hashlib.sha256()
    header = bytearray()
    with urllib.request.urlopen(req, timeout=120) as resp, dest.open("wb") as out:
        while True:
            chunk = resp.read(1024 * 1024)
            if not chunk:
                break
            if len(header) < 20:
                header.extend(chunk[: 20 - len(header)])
            hasher.update(chunk)
            out.write(chunk)

    if len(header) < 20 or header[:4] != b"\x7fELF":
        raise ValueError("downloaded asset is not an ELF binary")
    (e_machine,) = struct.unpack("<H", header[18:20])
    if e_machine != 183:  # EM_AARCH64
        raise ValueError(f"downloaded ELF e_machine={e_machine}, expected 183 (aarch64)")

    actual_sha = hasher.hexdigest()
    if expected_sha and actual_sha != expected_sha:
        raise ValueError(
            f"sha256 mismatch: release notes say {expected_sha}, downloaded {actual_sha}"
        )
    return actual_sha


def _setup_gpg(gnupghome: Path) -> dict[str, str]:
    raw_b64 = os.environ.get("MOMONGA_GPG_PRIVATE_KEY_B64", "").strip()
    if not raw_b64:
        raise SystemExit("MOMONGA_GPG_PRIVATE_KEY_B64 is not set")
    key_bytes = base64.b64decode(raw_b64)
    gnupghome.mkdir(parents=True, exist_ok=True)
    gnupghome.chmod(0o700)
    env = os.environ.copy()
    env["GNUPGHOME"] = str(gnupghome)

    subprocess.run(
        ["gpg", "--batch", "--import"],
        input=key_bytes,
        check=True,
        env=env,
    )
    _run(["gpg", "--batch", "--list-secret-keys", KEY_FINGERPRINT], env=env, capture=True)
    return env


def _build_rpm(version: str, binary_path: Path, workdir: Path) -> Path:
    topdir = workdir / "rpmbuild"
    for sub in ("BUILD", "RPMS", "SOURCES", "SPECS", "SRPMS"):
        (topdir / sub).mkdir(parents=True, exist_ok=True)
    shutil.copy2(binary_path, topdir / "SOURCES" / ASSET_NAME)

    spec_path = topdir / "SPECS" / "cloudflared.spec"
    spec_path.write_text(
        f"""%global debug_package %{{nil}}
%define __strip /bin/true
%define _build_id_links none

Name: cloudflared
Version: {version}
Release: r0.0
Summary: Cloudflare Tunnel client
License: CLOSED
Group: base
URL: https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/
Source0: {ASSET_NAME}
Requires: momonga-locale
AutoReqProv: no

%description
Cloudflare Tunnel client.

%install
install -D -m 0755 %{{SOURCE0}} %{{buildroot}}/usr/bin/cloudflared

%files
/usr/bin/cloudflared
""",
        encoding="utf-8",
    )

    rpmrc_path = workdir / "rpmrc"
    rpmrc_path.write_text(
        "arch_canon: armv8a_tegra: armv8a_tegra 9\n"
        "buildarchtranslate: armv8a_tegra: armv8a_tegra\n",
        encoding="utf-8",
    )

    _run(
        [
            "rpmbuild",
            "--rcfile",
            f"/usr/lib/rpm/rpmrc:{rpmrc_path}",
            "--target",
            "armv8a_tegra-unknown-linux",
            "--define",
            f"_topdir {topdir}",
            "--define",
            "_arch armv8a_tegra",
            "-bb",
            str(spec_path),
        ]
    )
    rpms = list((topdir / "RPMS").rglob("*.rpm"))
    if len(rpms) != 1:
        raise RuntimeError(f"expected 1 built RPM, found {rpms}")
    return rpms[0]


def _sign_rpm(rpm_path: Path, pubkey_path: Path, gpg_env: dict[str, str], workdir: Path) -> None:
    passphrase = os.environ.get("MOMONGA_GPG_PASSPHRASE", "")
    pass_file = workdir / "gpg-pass"
    pass_file.write_text(passphrase, encoding="utf-8")
    pass_file.chmod(0o600)

    sign_cmd = (
        f"gpg --batch --no-tty --pinentry-mode loopback "
        f"--passphrase-file {pass_file} "
        f"--no-armor --no-secmem-warning -u %{{_gpg_name}} -sbo %{{__signature_filename}} %{{__plaintext_filename}}"
    )
    _run(
        [
            "rpmsign",
            "--addsign",
            "--define",
            f"_gpg_name {KEY_FINGERPRINT}",
            "--define",
            f"__gpg_sign_cmd {sign_cmd}",
            str(rpm_path),
        ],
        env=gpg_env,
    )

    rpmdb = workdir / "rpmdb"
    rpmdb.mkdir(parents=True, exist_ok=True)
    _run(["rpm", "--dbpath", str(rpmdb), "--import", str(pubkey_path)])
    _run(["rpm", "--dbpath", str(rpmdb), "-K", str(rpm_path)])


def _latest_feed_tag(repo: str) -> str:
    out = _run(
        [
            "gh",
            "release",
            "list",
            "--repo",
            repo,
            "--limit",
            "50",
            "--json",
            "tagName",
        ],
        capture=True,
    ).stdout
    tags = [
        item["tagName"]
        for item in json.loads(out)
        if isinstance(item, dict)
        and isinstance(item.get("tagName"), str)
        and item["tagName"].startswith(FEED_TAG_PREFIX)
    ]
    if not tags:
        raise RuntimeError(f"no {FEED_TAG_PREFIX}* releases found in {repo}")
    return tags[0]


def _next_feed_tag(repo: str) -> str:
    today = datetime.now(timezone.utc).strftime("%Y.%m.%d")
    prefix = f"{FEED_TAG_PREFIX}{today}-"
    out = _run(
        ["gh", "release", "list", "--repo", repo, "--limit", "50", "--json", "tagName"],
        capture=True,
    ).stdout
    max_n = 0
    for item in json.loads(out):
        tag = item.get("tagName", "") if isinstance(item, dict) else ""
        if tag.startswith(prefix):
            suffix = tag.removeprefix(prefix)
            if suffix.isdigit():
                max_n = max(max_n, int(suffix))
    return f"{prefix}{max_n + 1}"


def _feed_rpm_filenames(repodata_tar: Path, workdir: Path) -> list[str]:
    extract_dir = workdir / "prev_repodata"
    extract_dir.mkdir(parents=True, exist_ok=True)
    with tarfile.open(repodata_tar, "r:gz") as tf:
        tf.extractall(extract_dir)
    repodata_dir = extract_dir / "repodata"
    primaries = list(repodata_dir.glob("*-primary.xml*"))
    if not primaries:
        raise RuntimeError(f"no primary.xml found in {repodata_tar}")
    primary = primaries[0]
    if primary.suffix == ".gz":
        xml_bytes = gzip.decompress(primary.read_bytes())
    elif primary.suffix == ".zst":
        xml_bytes = subprocess.run(
            ["zstd", "-dc", str(primary)], check=True, stdout=subprocess.PIPE
        ).stdout
    else:
        xml_bytes = primary.read_bytes()

    root = ET.fromstring(xml_bytes)
    ns = {"common": "http://linux.duke.edu/metadata/common"}
    names = []
    for pkg in root.findall("common:package", ns):
        loc = pkg.find("common:location", ns)
        if loc is not None and loc.get("href"):
            names.append(loc.get("href"))  # type: ignore[arg-type]
    return names


def _download_feed_rpms(repo: str, filenames: list[str], stage_dir: Path) -> None:
    base_url = f"https://github.com/{repo}/releases/download/{ASSET_RELEASE_TAG}/"

    def fetch_one(name: str) -> None:
        url = base_url + name
        dest = stage_dir / name
        with urllib.request.urlopen(url, timeout=60) as resp, dest.open("wb") as out:
            shutil.copyfileobj(resp, out)

    with ThreadPoolExecutor(max_workers=16) as pool:
        list(pool.map(fetch_one, filenames))


def _update_files(version: str, sha256: str, current_recipe: Path) -> None:
    recipe_text = current_recipe.read_text(encoding="utf-8")
    new_recipe_text, count = re.subn(
        r'^(SRC_URI\[cloudflared\.sha256sum\]\s*=\s*")([0-9a-f]{64})(")',
        rf"\g<1>{sha256}\g<3>",
        recipe_text,
        flags=re.M,
    )
    if count != 1:
        raise SystemExit(f"could not update SRC_URI[cloudflared.sha256sum] in {current_recipe}")

    curated_text = CURATED_PATH.read_text(encoding="utf-8")
    new_curated_text, curated_count = re.subn(
        r'(recipe="cloudflared",\s*current_version=")([^"]+)(")',
        rf"\g<1>{version}\g<3>",
        curated_text,
    )
    if curated_count != 1:
        raise SystemExit(f"could not update cloudflared current_version in {CURATED_PATH}")

    new_recipe = RECIPE_DIR / f"cloudflared_{version}.bb"
    if new_recipe != current_recipe:
        new_recipe.write_text(new_recipe_text, encoding="utf-8")
        current_recipe.unlink()
    else:
        current_recipe.write_text(new_recipe_text, encoding="utf-8")
    CURATED_PATH.write_text(new_curated_text, encoding="utf-8")


def _update_inventory(version: str, feed_tag: str, rpm_count: int) -> None:
    if not INVENTORY_PATH.exists():
        return
    lines = INVENTORY_PATH.read_text(encoding="utf-8").splitlines()
    out: list[str] = []
    for line in lines:
        if line.startswith("This file records all "):
            out.append(
                f"This file records all {rpm_count} RPM package outputs in release `{feed_tag}`, "
                "including debug, development, locale, and source RPMs. It is not a list of packages "
                "installed in the Xavier image."
            )
        elif re.match(r"^\| cloudflared \| ", line):
            out.append(f"| cloudflared | {version}-r0.0 |")
        elif re.match(r"^\| cloudflared-(dbg|dev) \| ", line):
            continue
        else:
            out.append(line)
    INVENTORY_PATH.write_text("\n".join(out) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="Check without modifying files")
    parser.add_argument(
        "--publish",
        action="store_true",
        help="Build, sign, upload RPM, and create a new momonga-rpm-feed-* release",
    )
    parser.add_argument(
        "--repo",
        default=os.environ.get("GITHUB_REPOSITORY", "ftulabs/momonga-os"),
        help="GitHub repository (owner/name)",
    )
    args = parser.parse_args()

    recipes = sorted(RECIPE_DIR.glob("cloudflared_*.bb"))
    if len(recipes) != 1:
        raise SystemExit(
            f"expected exactly 1 cloudflared_*.bb recipe in {RECIPE_DIR}, found {len(recipes)}"
        )
    current_recipe = recipes[0]
    current_ver = current_recipe.stem.removeprefix("cloudflared_")

    latest_ver, asset_url, expected_sha = _fetch_latest_release()
    if latest_ver == current_ver and not args.publish:
        print(f"cloudflared is already at {current_ver}")
        return 0

    with tempfile.TemporaryDirectory() as tmp:
        workdir = Path(tmp)
        bin_path = workdir / ASSET_NAME
        actual_sha = _download_and_verify(asset_url, bin_path, expected_sha)
        print(f"Verified {ASSET_NAME} {latest_ver} (aarch64 ELF, sha256={actual_sha})")

        if args.dry_run:
            print(f"Dry-run: {current_ver} -> {latest_ver}")
            return 0

        if not args.publish:
            _update_files(latest_ver, actual_sha, current_recipe)
            print(f"Updated recipe and {CURATED_PATH.relative_to(REPO_ROOT)} to {latest_ver}")
            return 0

        # Publish mode: check if this RPM is already in the latest feed release.
        prev_feed_tag = _latest_feed_tag(args.repo)
        prev_tar = workdir / "prev-feed-repodata.tar.gz"
        _run(
            [
                "gh",
                "release",
                "download",
                prev_feed_tag,
                "--repo",
                args.repo,
                "--pattern",
                "feed-repodata.tar.gz",
                "--output",
                str(prev_tar),
            ]
        )
        prev_rpms = _feed_rpm_filenames(prev_tar, workdir)
        target_rpm_name = f"cloudflared-{latest_ver}-r0.0.armv8a_tegra.rpm"
        if target_rpm_name in prev_rpms:
            print(f"{target_rpm_name} is already published in {prev_feed_tag}")
            return 0

        gpg_env = _setup_gpg(workdir / "gnupg")
        pubkey_path = workdir / "RPM-GPG-KEY-momonga"
        pubkey_bytes = subprocess.run(
            ["gpg", "--batch", "--armor", "--export", KEY_FINGERPRINT],
            check=True,
            env=gpg_env,
            stdout=subprocess.PIPE,
        ).stdout
        pubkey_path.write_bytes(pubkey_bytes)

        rpm_path = _build_rpm(latest_ver, bin_path, workdir)
        _sign_rpm(rpm_path, pubkey_path, gpg_env, workdir)
        print(f"Built and signed {rpm_path.name}")

        # Upload RPM to append-only asset pool if missing.
        assets_json = _run(
            ["gh", "release", "view", ASSET_RELEASE_TAG, "--repo", args.repo, "--json", "assets"],
            capture=True,
        ).stdout
        existing_assets = {
            a["name"]
            for a in json.loads(assets_json).get("assets", [])
            if isinstance(a, dict) and isinstance(a.get("name"), str)
        }
        if rpm_path.name not in existing_assets:
            _run(
                [
                    "gh",
                    "release",
                    "upload",
                    ASSET_RELEASE_TAG,
                    str(rpm_path),
                    "--repo",
                    args.repo,
                ]
            )
            print(f"Uploaded {rpm_path.name} to {ASSET_RELEASE_TAG}")

        # Stage complete curated feed, replacing prior cloudflared* RPMs.
        stage_dir = workdir / "rpm_stage"
        stage_dir.mkdir(parents=True, exist_ok=True)
        keep_rpms = [
            name
            for name in prev_rpms
            if not re.match(r"^cloudflared(?:-(?:dbg|dev))?-[^-]+-[^-]+\.armv8a_tegra\.rpm$", name)
        ]
        print(f"Staging {len(keep_rpms)} existing feed RPMs + {rpm_path.name}")
        _download_feed_rpms(args.repo, keep_rpms, stage_dir)
        shutil.copy2(rpm_path, stage_dir / rpm_path.name)

        _run(
            [
                "createrepo_c",
                "--database",
                f"--baseurl=https://github.com/{args.repo}/releases/download/{ASSET_RELEASE_TAG}/",
                str(stage_dir),
            ]
        )

        passphrase = os.environ.get("MOMONGA_GPG_PASSPHRASE", "")
        pass_file = workdir / "gpg-pass"
        pass_file.write_text(passphrase, encoding="utf-8")
        pass_file.chmod(0o600)
        repomd = stage_dir / "repodata" / "repomd.xml"
        repomd_asc = stage_dir / "repodata" / "repomd.xml.asc"
        _run(
            [
                "gpg",
                "--batch",
                "--yes",
                "--pinentry-mode",
                "loopback",
                "--passphrase-file",
                str(pass_file),
                "--armor",
                "--detach-sign",
                "--local-user",
                KEY_FINGERPRINT,
                "--output",
                str(repomd_asc),
                str(repomd),
            ],
            env=gpg_env,
        )
        _run(["gpg", "--batch", "--verify", str(repomd_asc), str(repomd)], env=gpg_env)

        feed_tar = workdir / "feed-repodata.tar.gz"
        _run(["tar", "-C", str(stage_dir), "-czf", str(feed_tar), "repodata"])

        new_feed_tag = _next_feed_tag(args.repo)
        _update_files(latest_ver, actual_sha, current_recipe)
        _update_inventory(latest_ver, new_feed_tag, len(keep_rpms) + 1)

        # Commit and push recipe + inventory before tagging.
        if _run(["git", "status", "--porcelain"], capture=True).stdout.strip():
            _run(["git", "add", "-A", str(RECIPE_DIR), str(CURATED_PATH), str(INVENTORY_PATH)])
            _run(["git", "commit", "-m", f"cloudflared: update and publish {latest_ver}"])
            _run(["git", "push", "origin", "HEAD"])

        _run(["git", "tag", "-a", new_feed_tag, "-m", new_feed_tag])
        _run(["git", "push", "origin", f"refs/tags/{new_feed_tag}"])
        _run(
            [
                "gh",
                "release",
                "create",
                new_feed_tag,
                str(pubkey_path),
                str(feed_tar),
                "--repo",
                args.repo,
                "--title",
                f"Momonga RPM feed update (cloudflared {latest_ver})",
                "--notes",
                f"Automated cloudflared {latest_ver} RPM build and signed repository metadata.",
            ]
        )
        print(f"PUBLISHED_TAG={new_feed_tag}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
