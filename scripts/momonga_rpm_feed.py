#!/usr/bin/env python3
"""Check, build, sign, and publish the curated Momonga RPM feed."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import uuid
from datetime import date
from pathlib import Path
from typing import Any

REPOSITORY = "ftulabs/momonga-os"
PACKAGE_ASSET_RELEASE = "momonga-rpm-packages"
R2_REMOTE = "momonga-r2"
R2_BUCKET = "momonga-rpm-packages"
RPM_ARCH = "armv8a_tegra"
RPM_BASE_URL = "https://pub-19880cf859a847359c62fb61e2335c1a.r2.dev/"
RPM_ASSETS_MANIFEST_NAME = "rpm-assets.json"
PAGES_BASE_URL = "https://kani.ftds.online/rpm/momonga/aarch64/"
DEFAULT_BUILDER = "triph@minh"
DEFAULT_REMOTE_ROOT = "/mnt/sghuge/momonga-os/momonga-os"
DEFAULT_BUILD_DIR = "build"
SIGNING_KEY = "5289A8009B94F003BB2CFBF479A63C782087BA5A"
INVENTORY_NAME = "MOMONGA-RPM-FEED-PACKAGES.md"
RPM_KEY_NAME = "RPM-GPG-KEY-momonga"
REPDATA_ARCHIVE_NAME = "feed-repodata.tar.gz"
RESULT_MARKER = "MOMONGA_RPM_FEED_RESULT="
UNPUBLISHED_HEADING = (
    "## Unpublished build outputs (not in the latest published release)"
)

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from curated_packages import RECIPE_TARGETS, VERSION_CHECKS  # noqa: E402


class FeedError(RuntimeError):
    """An expected feed automation failure with an actionable message."""


def run(
    command: list[str],
    *,
    cwd: Path | None = None,
    env: dict[str, str] | None = None,
    capture_output: bool = False,
) -> subprocess.CompletedProcess[str]:
    try:
        result = subprocess.run(
            command,
            cwd=cwd,
            env=env,
            check=False,
            text=True,
            capture_output=capture_output,
        )
    except FileNotFoundError as error:
        raise FeedError(f"Required command not found: {command[0]}") from error
    if result.returncode:
        details = ""
        if capture_output:
            details = (result.stderr or result.stdout).strip()
        raise FeedError(
            f"Command failed ({result.returncode}): {shlex.join(command)}"
            + (f"\n{details}" if details else "")
        )
    return result


def meaningful_lines(text: str) -> list[str]:
    return [
        line.strip()
        for line in text.splitlines()
        if line.strip() and not line.strip().startswith("NOTE:")
    ]


def parse_inventory(path: Path) -> tuple[str, dict[str, str]]:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as error:
        raise FeedError(f"Cannot read package inventory {path}: {error}") from error

    release_match = re.search(
        r"This file records all \d+ RPM package outputs in release `([^`]+)`", text
    )
    if not release_match:
        raise FeedError(f"Cannot find the current feed release in {path}")

    packages: dict[str, str] = {}
    in_table = False
    for line in text.splitlines():
        if line.strip() == "| Package | Version-release |":
            in_table = True
            continue
        if not in_table:
            continue
        match = re.fullmatch(r"\|\s*([^|]+?)\s*\|\s*([^|]+?)\s*\|", line.strip())
        if not match:
            if packages and not line.startswith("|"):
                break
            continue
        package, version_release = match.groups()
        if package == "---":
            continue
        if package in packages:
            raise FeedError(f"Duplicate package in {path}: {package}")
        packages[package] = version_release

    if not packages:
        raise FeedError(f"Cannot find RPM package rows in {path}")
    return release_match.group(1), packages


def inventory_fingerprint(release: str, packages: dict[str, str]) -> str:
    canonical = json.dumps(
        [release, sorted(packages.items())], separators=(",", ":"), ensure_ascii=True
    )
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _remove_unpublished_section(text: str) -> str:
    pattern = (
        r"(?ms)^"
        + re.escape(UNPUBLISHED_HEADING)
        + r"\n.*?(?=^## RPM package outputs\n)"
    )
    return re.sub(pattern, "", text, count=1)


def record_unpublished_build(
    path: Path,
    current_release: str,
    current_packages: dict[str, str],
    result: dict[str, Any],
) -> None:
    try:
        text = _remove_unpublished_section(path.read_text(encoding="utf-8"))
    except OSError as error:
        raise FeedError(f"Cannot read package inventory {path}: {error}") from error
    outputs = result["outputs"]
    output_packages = {record["package"] for record in outputs}
    changed = sorted(
        (record["package"], record["evr"])
        for record in outputs
        if current_packages.get(record["package"]) != record["evr"]
    )
    removed = sorted(
        (package, current_packages[package])
        for package in set(result["retired_packages"]) - output_packages
        if package in current_packages
    )
    section = [
        UNPUBLISHED_HEADING,
        "",
        f"Built on the SSH builder; this is not a published feed. The latest published release remains `{current_release}`.",
        "Recipe targets: " + ", ".join(f"`{recipe}`" for recipe in RECIPE_TARGETS) + ".",
        "",
    ]
    if changed:
        section.extend(
            [
                "| Package | Unpublished version-release |",
                "| --- | --- |",
                *[f"| {package} | {evr} |" for package, evr in changed],
                "",
            ]
        )
    else:
        section.extend(["No output EVRs differ from the latest published feed.", ""])
    if removed:
        section.extend(
            [
                "No longer emitted by this build: "
                + ", ".join(f"`{package}` {evr}" for package, evr in removed)
                + ".",
                "",
            ]
        )

    heading_index = text.find("## RPM package outputs")
    if heading_index < 0:
        raise FeedError("Cannot find the RPM package outputs section in the inventory")
    text = text[:heading_index] + "\n".join(section) + "\n" + text[heading_index:]
    try:
        path.write_text(text, encoding="utf-8")
    except OSError as error:
        raise FeedError(f"Cannot update package inventory {path}: {error}") from error


def _inventory_text(
    old_text: str,
    release_tag: str,
    old_packages: dict[str, str],
    new_packages: dict[str, str],
) -> str:
    old_text = _remove_unpublished_section(old_text)
    count = len(new_packages)
    text = re.sub(
        r"This file records all \d+ RPM package outputs in release `[^`]+`",
        f"This file records all {count} RPM package outputs in release `{release_tag}`",
        old_text,
        count=1,
    )
    heading = "## RPM package outputs"
    heading_index = text.find(heading)
    if heading_index < 0:
        raise FeedError("Cannot find the RPM package outputs section in the inventory")

    summary_heading = f"## Packages added, updated, or removed in release {release_tag}"
    if summary_heading not in text:
        added = sorted(new_packages.keys() - old_packages.keys())
        removed = sorted(old_packages.keys() - new_packages.keys())
        updated = sorted(
            package
            for package in old_packages.keys() & new_packages.keys()
            if old_packages[package] != new_packages[package]
        )
        summary = [
            summary_heading,
            "",
            "Recipe targets: " + ", ".join(f"`{recipe}`" for recipe in RECIPE_TARGETS) + ".",
            "",
        ]
        if added:
            summary.append("Added: " + ", ".join(f"`{name}` {new_packages[name]}" for name in added) + ".")
        if updated:
            summary.append(
                "Updated: "
                + ", ".join(
                    f"`{name}` {old_packages[name]} -> {new_packages[name]}" for name in updated
                )
                + "."
            )
        if removed:
            summary.append(
                "Removed: " + ", ".join(f"`{name}` {old_packages[name]}" for name in removed) + "."
            )
        if not added and not updated and not removed:
            summary.append("No RPM outputs changed.")
        summary.extend(("", ""))
        text = text[:heading_index] + "\n".join(summary) + text[heading_index:]

    heading_index = text.find(heading)
    table_lines = [
        heading,
        "",
        "Package names and exact RPM version-release values, read from each RPM header:",
        "",
        "| Package | Version-release |",
        "| --- | --- |",
    ]
    table_lines.extend(
        f"| {package} | {version_release} |"
        for package, version_release in sorted(new_packages.items())
    )
    return text[:heading_index] + "\n".join(table_lines) + "\n"


def update_inventory(
    path: Path,
    release_tag: str,
    old_packages: dict[str, str],
    new_packages: dict[str, str],
) -> None:
    try:
        old_text = path.read_text(encoding="utf-8")
        new_text = _inventory_text(old_text, release_tag, old_packages, new_packages)
        path.write_text(new_text, encoding="utf-8")
    except OSError as error:
        raise FeedError(f"Cannot update package inventory {path}: {error}") from error


def run_version_checks() -> tuple[list[tuple[str, str, str, str, str, str | None]], list[str]]:
    results = []
    errors = []
    for recipe, check in sorted(VERSION_CHECKS.items()):
        try:
            latest = check.fetch_latest()
        except (OSError, ValueError, TimeoutError) as error:
            errors.append(f"{recipe}: {error}")
            continue
        if latest == check.current_version:
            status = "current"
        elif check.hold_reason:
            status = "held"
        else:
            status = "update available"
        results.append(
            (recipe, check.current_version, latest, status, check.source, check.hold_reason)
        )
    return results, errors


def command_check(_: argparse.Namespace) -> int:
    print(
        f"Checking upstream versions for {len(VERSION_CHECKS)} of "
        f"{len(RECIPE_TARGETS)} curated recipes."
    )
    results, errors = run_version_checks()
    for recipe, current, latest, status, source, hold_reason in results:
        note = f" ({hold_reason})" if status == "held" and hold_reason else ""
        print(f"{recipe:28} {current:18} {latest:18} {status:16} {source}{note}")
    for error in errors:
        print(f"ERROR: {error}", file=sys.stderr)
    return 1 if errors else 0


def _run_pkgdata(arguments: list[str]) -> list[str]:
    try:
        result = subprocess.run(
            ["oe-pkgdata-util", *arguments],
            check=False,
            text=True,
            capture_output=True,
        )
    except FileNotFoundError as error:
        raise FeedError("oe-pkgdata-util is unavailable; initialize the BitBake environment") from error
    if result.returncode:
        raise FeedError(
            f"oe-pkgdata-util {' '.join(arguments)} failed:\n"
            f"{(result.stderr or result.stdout).strip()}"
        )
    return meaningful_lines(result.stdout + "\n" + result.stderr)


def _package_info(package_file: Path) -> dict[str, dict[str, str]]:
    lines = _run_pkgdata(["package-info", "-e", "PKGV", "-e", "PKGR", "-f", str(package_file)])
    records: dict[str, dict[str, str]] = {}
    for line in lines:
        if " is in the RPROVIDES of " in line and line.endswith(":"):
            continue
        fields = shlex.split(line)
        if len(fields) < 7:
            raise FeedError(f"Unexpected oe-pkgdata-util package-info row: {line}")
        package, _, recipe = fields[:3]
        package_version, package_release = fields[5:7]
        package_version = package_version.replace("-", "+")
        evr = f"{package_version}-{package_release}" if package_release else package_version
        entry = {"recipe": recipe, "evr": evr}
        if package in records:
            if records[package] != entry:
                raise FeedError(f"Duplicate pkgdata output for {package}")
            continue
        records[package] = entry
    return records


def _all_package_info(work_dir: Path) -> dict[str, dict[str, str]]:
    packages = _run_pkgdata(["list-pkgs", "--runtime"])
    if not packages:
        raise FeedError("oe-pkgdata-util found no runtime package data")
    package_file = work_dir / "runtime-packages.txt"
    package_file.write_text("\n".join(packages) + "\n", encoding="utf-8")
    records = _package_info(package_file)
    if set(records) != set(packages):
        raise FeedError("The runtime package list does not match package-info output")
    return records


def remote_build(
    repo_root: Path,
    build_dir: str,
    work_dir: Path,
    *,
    all_outputs: bool = False,
) -> dict[str, Any]:
    repo_root = repo_root.resolve()
    work_dir.mkdir(parents=True, exist_ok=True)
    inventory_path = repo_root / INVENTORY_NAME
    current_release, current_packages = parse_inventory(inventory_path)
    target_recipes = set(RECIPE_TARGETS)

    old_info = _all_package_info(work_dir)
    retired = sorted(
        package
        for package, record in old_info.items()
        if record["recipe"] in target_recipes
    )

    run(["bitbake", *RECIPE_TARGETS])

    current_info = _all_package_info(work_dir)
    package_recipes = {
        package: record["recipe"]
        for package, record in current_info.items()
        if record["recipe"] in target_recipes
        and (record["recipe"] != "glibc-locale" or package == "glibc-binary-localedata-c")
    }
    if not package_recipes:
        raise FeedError("BitBake produced no curated runtime package metadata")

    deploy_root = repo_root / build_dir / "tmp" / "deploy" / "rpm"
    deploy_dirs = [
        deploy_root / arch
        for arch in (RPM_ARCH, "noarch", "jetson_agx_xavier_devkit")
        if (deploy_root / arch).is_dir()
    ]
    if not deploy_dirs:
        raise FeedError(f"RPM deploy directory does not exist: {deploy_root / RPM_ARCH}")

    records = []
    changed_paths = []
    for package in sorted(package_recipes):
        evr = current_info[package]["evr"]
        candidates = sorted(
            path
            for arch_dir in deploy_dirs
            for path in arch_dir.glob(f"{package}-{evr}.*.rpm")
        )
        if len(candidates) != 1:
            raise FeedError(
                f"Expected one built RPM for {package} {evr}, found {len(candidates)}"
            )
        filename = candidates[0].name
        records.append(
            {
                "package": package,
                "recipe": package_recipes[package],
                "evr": evr,
                "filename": filename,
            }
        )
        if all_outputs or current_packages.get(package) != evr:
            changed_paths.append(candidates[0])

    archive_path: str | None = None
    if changed_paths:
        archive = work_dir / "candidate-rpms.tar.gz"
        with tarfile.open(archive, "w:gz") as tar:
            for rpm_path in changed_paths:
                tar.add(rpm_path, arcname=rpm_path.name)
        archive_path = str(archive)

    return {
        "inventory_fingerprint": inventory_fingerprint(
            current_release, current_packages
        ),
        "retired_packages": retired,
        "outputs": records,
        "candidate_archive": archive_path,
    }


def _local_bitbake_build(
    repo_root: Path,
    build_dir: str,
    work_dir: Path,
    *,
    all_outputs: bool = False,
) -> dict[str, Any]:
    script_path = Path(__file__).resolve()
    command = (
        f"cd -- {shlex.quote(str(repo_root))} && "
        f"source ./oe-init-build-env {shlex.quote(build_dir)} >/dev/null && "
        f"python3 {shlex.quote(str(script_path))} remote-build "
        f"--repo-root {shlex.quote(str(repo_root))} "
        f"--build-dir {shlex.quote(build_dir)} "
        f"--work-dir {shlex.quote(str(work_dir))}"
        + (" --all-outputs" if all_outputs else "")
    )
    process = subprocess.Popen(
        ["bash", "-lc", command],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )
    result_payload = None
    assert process.stdout is not None
    for line in process.stdout:
        if line.startswith(RESULT_MARKER):
            result_payload = json.loads(line[len(RESULT_MARKER) :])
        else:
            print(line, end="")
    return_code = process.wait()
    if return_code:
        raise FeedError(f"Local build failed with exit status {return_code}")
    if not isinstance(result_payload, dict):
        raise FeedError("Local builder did not return package metadata")
    return result_payload


def _remote_publish_command(
    builder: str,
    repo_root: str,
    build_dir: str,
    tools_build_dir: str,
    work_dir: str,
    publish: bool,
    tag: str | None,
    *,
    resign_all: bool = False,
) -> dict[str, Any]:
    remote_work = f"/tmp/momonga-rpm-feed-{uuid.uuid4().hex}"
    ssh_base = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10", builder]
    scp_base = ["scp", "-o", "BatchMode=yes"]
    remote_created = False
    try:
        run([*ssh_base, f"mkdir -m 700 -- {shlex.quote(remote_work)}"])
        remote_created = True
        run(
            [
                *scp_base,
                str(Path(__file__).resolve()),
                str(REPO_ROOT / "curated_packages.py"),
                f"{builder}:{remote_work}/",
            ]
        )

        script_path = f"{remote_work}/momonga_rpm_feed.py"
        command_parts = [
            f"cd -- {shlex.quote(repo_root)} &&",
            f"source ./oe-init-build-env {shlex.quote(build_dir)} >/dev/null &&",
            f"python3 {shlex.quote(script_path)} remote-publish",
            f"--repo-root {shlex.quote(repo_root)}",
            f"--build-dir {shlex.quote(build_dir)}",
            f"--tools-build-dir {shlex.quote(tools_build_dir)}",
            f"--work-dir {shlex.quote(remote_work)}",
        ]
        if publish:
            command_parts.append("--publish")
        if resign_all:
            command_parts.append("--resign-all")
        if tag:
            command_parts.append(f"--tag {shlex.quote(tag)}")
        remote_command = f"bash -lc {shlex.quote(' '.join(command_parts))}"
        process = subprocess.Popen(
            [*ssh_base, remote_command],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        result_payload = None
        assert process.stdout is not None
        for line in process.stdout:
            if line.startswith(RESULT_MARKER):
                result_payload = json.loads(line[len(RESULT_MARKER) :])
            else:
                print(line, end="")
        return_code = process.wait()
        if return_code:
            raise FeedError(f"Remote {'publish' if publish else 'build'} failed with exit status {return_code}")
        if not isinstance(result_payload, dict):
            raise FeedError("Remote builder did not return package metadata")
        return result_payload
    finally:
        if remote_created:
            run([*ssh_base, f"rm -rf -- {shlex.quote(remote_work)}"])


def _remote_probe(builder: str, repo_root: str) -> tuple[str, str]:
    command = (
        f"cd -- {shlex.quote(repo_root)} && "
        "git rev-parse HEAD && git status --porcelain --untracked-files=all"
    )
    result = run(
        [
            "ssh",
            "-o",
            "BatchMode=yes",
            "-o",
            "ConnectTimeout=10",
            builder,
            f"bash -lc {shlex.quote(command)}",
        ],
        capture_output=True,
    )
    lines = result.stdout.splitlines()
    if not lines:
        raise FeedError("Could not read the remote builder's Git state")
    return lines[0].strip(), "\n".join(lines[1:]).strip()


def _remote_pull(builder: str, repo_root: str, branch: str) -> str:
    command = (
        f"cd -- {shlex.quote(repo_root)} && "
        f"git fetch origin && "
        f"git checkout {shlex.quote(branch)} && "
        f"git pull --ff-only origin {shlex.quote(branch)} && "
        "git rev-parse HEAD"
    )
    result = run(
        [
            "ssh",
            "-o",
            "BatchMode=yes",
            "-o",
            "ConnectTimeout=10",
            builder,
            f"bash -lc {shlex.quote(command)}",
        ],
        capture_output=True,
    )
    lines = result.stdout.splitlines()
    if not lines:
        raise FeedError("Could not read the remote builder's Git HEAD after pull")
    return lines[-1].strip()


def _local_git_preflight(repo_root: Path, publish: bool) -> tuple[str, str]:
    local_head = run(
        ["git", "rev-parse", "HEAD"], cwd=repo_root, capture_output=True
    ).stdout.strip()
    branch = run(
        ["git", "branch", "--show-current"], cwd=repo_root, capture_output=True
    ).stdout.strip()
    if publish:
        local_status = run(
            ["git", "status", "--porcelain", "--untracked-files=all"],
            cwd=repo_root,
            capture_output=True,
        ).stdout.strip()
        if local_status and not _only_unpublished_inventory_change(repo_root):
            raise FeedError(
                "Publishing requires a clean local worktree so the release uses "
                "committed source:\n" + local_status
            )
        if not branch:
            raise FeedError("Publishing requires a checked-out Git branch")
        remote_branch = run(
            ["git", "ls-remote", "origin", f"refs/heads/{branch}"],
            cwd=repo_root,
            capture_output=True,
        ).stdout.split()
        if not remote_branch or remote_branch[0] != local_head:
            raise FeedError(
                f"Push {local_head[:12]} to origin/{branch} before publishing"
            )
    return local_head, branch


def _local_preflight(repo_root: Path, builder: str, remote_root: str, publish: bool) -> str:
    local_head, branch = _local_git_preflight(repo_root, publish)
    remote_head, remote_status = _remote_probe(builder, remote_root)
    if remote_status:
        raise FeedError(
            "The remote builder worktree is not clean. Preserve or commit its changes "
            "before building:\n" + remote_status
        )
    if local_head != remote_head:
        if branch:
            print(f"Updating {builder} checkout to {branch} ({local_head[:12]})...")
            remote_head = _remote_pull(builder, remote_root, branch)
        if local_head != remote_head:
            raise FeedError(
                f"Local and remote source revisions differ ({local_head[:12]} vs "
                f"{remote_head[:12]}). Push your local branch and retry."
            )
    return local_head


def _only_unpublished_inventory_change(repo_root: Path) -> bool:
    status = run(
        ["git", "status", "--porcelain", "--untracked-files=all"],
        cwd=repo_root,
        capture_output=True,
    ).stdout.splitlines()
    if len(status) != 1 or status[0][:2] != " M" or status[0][3:] != INVENTORY_NAME:
        return False
    committed = run(
        ["git", "show", f"HEAD:{INVENTORY_NAME}"],
        cwd=repo_root,
        capture_output=True,
    ).stdout
    current = (repo_root / INVENTORY_NAME).read_text(encoding="utf-8")
    return _remove_unpublished_section(current) == committed


def _release_assets(tag: str) -> set[str]:
    result = run(
        ["gh", "release", "view", tag, "--repo", REPOSITORY, "--json", "assets"],
        capture_output=True,
    )
    try:
        payload = json.loads(result.stdout)
        return {
            asset["name"]
            for asset in payload["assets"]
            if isinstance(asset.get("name"), str)
        }
    except (KeyError, json.JSONDecodeError, TypeError) as error:
        raise FeedError(f"Cannot read assets for GitHub release {tag}: {error}") from error


def _asset_filename(package: str, evr: str, assets: set[str]) -> str | None:
    prefix = f"{package}-{evr}."
    matches = sorted(name for name in assets if name.startswith(prefix) and name.endswith(".rpm"))
    if len(matches) > 1:
        raise FeedError(f"Multiple RPM assets match {package} {evr}: {matches}")
    return matches[0] if matches else None


def _extract_candidates(archive_path: str | None, destination: Path) -> dict[str, Path]:
    if not archive_path:
        return {}
    candidates: dict[str, Path] = {}
    try:
        with tarfile.open(archive_path, "r:gz") as archive:
            for member in archive.getmembers():
                if (
                    not member.isfile()
                    or Path(member.name).name != member.name
                    or not member.name.endswith(".rpm")
                ):
                    raise FeedError(f"Unexpected entry in candidate RPM archive: {member.name}")
                source = archive.extractfile(member)
                if source is None:
                    raise FeedError(f"Cannot read candidate RPM archive entry: {member.name}")
                target = destination / member.name
                with target.open("wb") as output:
                    shutil.copyfileobj(source, output)
                candidates[member.name] = target
    except (OSError, tarfile.TarError) as error:
        raise FeedError(f"Cannot read candidate RPM archive: {error}") from error
    return candidates


def _final_package_set(
    previous: dict[str, str], result: dict[str, Any]
) -> dict[str, str]:
    retired = set(result["retired_packages"])
    outputs = result["outputs"]
    output_names = [record["package"] for record in outputs]
    if len(output_names) != len(set(output_names)):
        raise FeedError("Remote package output list contains duplicate package names")

    final = {name: evr for name, evr in previous.items() if name not in retired}
    for record in outputs:
        final[record["package"]] = record["evr"]
    return final


def _rclone_bin() -> str:
    return shutil.which("rclone") or str(Path.home() / ".local" / "bin" / "rclone")


def _r2_spec() -> str:
    return f"{R2_REMOTE}:{R2_BUCKET}"


def _r2_assets() -> set[str]:
    result = run(
        [_rclone_bin(), "lsjson", "--files-only", _r2_spec()],
        capture_output=True,
    )
    try:
        entries = json.loads(result.stdout or "[]")
        return {
            entry["Name"]
            for entry in entries
            if isinstance(entry, dict) and isinstance(entry.get("Name"), str)
        }
    except (json.JSONDecodeError, TypeError) as error:
        raise FeedError(f"Cannot read objects in R2 bucket {R2_BUCKET}: {error}") from error


def _write_rpm_assets_manifest(stage: Path, destination: Path) -> Path:
    assets = []
    for path in sorted(stage.glob("*.rpm")):
        stat = path.stat()
        assets.append(
            {
                "name": path.name,
                "size": stat.st_size,
                "updatedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(stat.st_mtime)),
            }
        )
    manifest = destination / RPM_ASSETS_MANIFEST_NAME
    manifest.write_text(json.dumps({"assets": assets}, indent=2) + "\n", encoding="utf-8")
    return manifest


def _download_assets(stage: Path, filenames: list[str]) -> None:
    if not filenames:
        return
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as handle:
        for filename in filenames:
            handle.write(f"{filename}\n")
        files_from = Path(handle.name)
    try:
        run(
            [
                _rclone_bin(),
                "copy",
                _r2_spec(),
                str(stage),
                "--files-from",
                str(files_from),
                "--transfers",
                "8",
                "--checkers",
                "8",
            ]
        )
    finally:
        files_from.unlink(missing_ok=True)


def _download_key(tag: str, destination: Path) -> Path:
    destination.mkdir(parents=True, exist_ok=True)
    run(
        [
            "gh",
            "release",
            "download",
            tag,
            "--repo",
            REPOSITORY,
            "--dir",
            str(destination),
            "--pattern",
            RPM_KEY_NAME,
        ]
    )
    key_path = destination / RPM_KEY_NAME
    if not key_path.is_file():
        raise FeedError(f"Feed release {tag} does not contain {RPM_KEY_NAME}")
    return key_path


def _key_fingerprint(key_path: Path) -> str:
    result = run(
        ["gpg", "--show-keys", "--with-colons", str(key_path)],
        capture_output=True,
    )
    fingerprints = [
        fields[9]
        for line in result.stdout.splitlines()
        if line.startswith("fpr:")
        and len(fields := line.split(":")) > 9
    ]
    if not fingerprints:
        raise FeedError(f"No OpenPGP fingerprint found in {key_path}")
    return fingerprints[0].upper()


def _native_or_system_tool(name: str, tools_build_dir: Path, component: str) -> tuple[str, dict[str, str] | None]:
    patterns = [
        f"tmp/work/x86_64-linux/{component}/*/recipe-sysroot-native/usr/bin/{name}",
        f"tmp/work/x86_64-linux/*/recipe-sysroot-native/usr/bin/{name}",
        f"tmp/work/x86_64-linux/{component}/*/sysroot-destdir/**/usr/bin/{name}",
        f"tmp/work/x86_64-linux/{component}/*/image/**/usr/bin/{name}",
    ]
    for pattern in patterns:
        native_tools = sorted(tools_build_dir.glob(pattern))
        if native_tools:
            tool = native_tools[-1]
            usr_dir = tool.parent.parent
            env = os.environ.copy()
            library_paths = [str(usr_dir / "lib"), str(usr_dir / "lib" / "rpm")]
            for extra_sysroot in sorted(
                tools_build_dir.glob(f"tmp/work/x86_64-linux/{component}/*/recipe-sysroot-native/usr")
            ):
                library_paths.extend([str(extra_sysroot / "lib"), str(extra_sysroot / "lib" / "rpm")])
            if env.get("LD_LIBRARY_PATH"):
                library_paths.append(env["LD_LIBRARY_PATH"])
            env["LD_LIBRARY_PATH"] = ":".join(library_paths)
            return str(tool), env
    system_tool = shutil.which(name)
    if system_tool:
        return system_tool, None
    raise FeedError(
        f"Cannot find {name}; build its BitBake native tool or install it on this host"
    )


def _verify_public_key(key_path: Path) -> None:
    fingerprint = _key_fingerprint(key_path)
    if fingerprint != SIGNING_KEY:
        raise FeedError(
            f"{RPM_KEY_NAME} fingerprint is {fingerprint}, expected {SIGNING_KEY}"
        )


def _export_public_key(destination: Path) -> Path:
    destination.mkdir(parents=True, exist_ok=True)
    key_path = destination / RPM_KEY_NAME
    result = run(["gpg", "--armor", "--export", SIGNING_KEY], capture_output=True)
    if not result.stdout.strip():
        raise FeedError(f"Cannot export public GPG key for {SIGNING_KEY}")
    key_path.write_text(result.stdout, encoding="utf-8")
    _verify_public_key(key_path)
    return key_path


def _check_signing_key() -> None:
    result = run(
        ["gpg", "--list-secret-keys", "--with-colons", SIGNING_KEY],
        capture_output=True,
    )
    if not any(
        line.startswith("fpr:") and SIGNING_KEY in line.upper()
        for line in result.stdout.splitlines()
    ):
        raise FeedError(f"The local GPG secret key {SIGNING_KEY} is not available")


def _sign_and_verify(
    stage: Path,
    new_rpms: list[str],
    key_path: Path,
    tools_build_dir: Path,
    *,
    previous_key_path: Path | None = None,
) -> None:
    _check_signing_key()
    rpmsign, sign_env = _native_or_system_tool("rpmsign", tools_build_dir, "rpm-native")
    rpmdb, rpmdb_env = _native_or_system_tool("rpmdb", tools_build_dir, "rpm-native")
    rpmkeys, rpmkeys_env = _native_or_system_tool("rpmkeys", tools_build_dir, "rpm-native")

    for filename in new_rpms:
        run(
            [
                rpmsign,
                "--addsign",
                "--define",
                f"_gpg_name {SIGNING_KEY}",
                str(stage / filename),
            ],
            env=sign_env,
        )

    database = stage.parent / "rpmdb"
    database.mkdir()
    run([rpmdb, "--dbpath", str(database), "--initdb"], env=rpmdb_env)
    run([rpmkeys, "--dbpath", str(database), "--import", str(key_path)], env=rpmkeys_env)
    if previous_key_path and previous_key_path.is_file():
        run([rpmkeys, "--dbpath", str(database), "--import", str(previous_key_path)], env=rpmkeys_env)
    for rpm_path in sorted(stage.glob("*.rpm")):
        result = run(
            [
                rpmkeys,
                "--dbpath",
                str(database),
                "--checksig",
                "--verbose",
                str(rpm_path),
            ],
            env=rpmkeys_env,
            capture_output=True,
        )
        output = result.stdout + result.stderr
        if "Signature" not in output or "NOKEY" in output or "NOT OK" in output:
            raise FeedError(f"RPM signature verification failed for {rpm_path.name}:\n{output}")


def _create_metadata(stage: Path, tools_build_dir: Path) -> Path:
    createrepo, createrepo_env = _native_or_system_tool(
        "createrepo_c", tools_build_dir, "createrepo-c-native"
    )
    run(
        [
            createrepo,
            "--database",
            f"--baseurl={RPM_BASE_URL}",
            str(stage),
        ],
        env=createrepo_env,
    )
    repomd = stage / "repodata" / "repomd.xml"
    signature = stage / "repodata" / "repomd.xml.asc"
    run(
        [
            "gpg",
            "--batch",
            "--yes",
            "--armor",
            "--detach-sign",
            "--local-user",
            SIGNING_KEY,
            "--output",
            str(signature),
            str(repomd),
        ]
    )
    run(["gpg", "--verify", str(signature), str(repomd)])

    archive = stage.parent / REPDATA_ARCHIVE_NAME
    with tarfile.open(archive, "w:gz") as output:
        output.add(stage / "repodata", arcname="repodata")
    return archive


def _next_release_tag(repo_root: Path) -> str:
    prefix = f"momonga-rpm-feed-{date.today():%Y.%m.%d}-"
    remote_tags = run(
        ["git", "ls-remote", "--tags", "origin", f"refs/tags/{prefix}*"],
        cwd=repo_root,
        capture_output=True,
    ).stdout
    local_tags = run(
        ["git", "tag", "--list", f"{prefix}*"],
        cwd=repo_root,
        capture_output=True,
    ).stdout
    names = {
        line.split("refs/tags/", 1)[1]
        for line in remote_tags.splitlines()
        if "refs/tags/" in line
    } | set(local_tags.splitlines())
    numbers = [
        int(match.group(1))
        for name in names
        if (match := re.fullmatch(re.escape(prefix) + r"(\d+)", name))
    ]
    return prefix + str(max(numbers, default=0) + 1)


def _ensure_tag_available(tag: str, repo_root: Path) -> None:
    if run(
        ["git", "tag", "--list", tag], cwd=repo_root, capture_output=True
    ).stdout.strip():
        raise FeedError(f"Git tag already exists locally: {tag}")
    remote = run(
        ["git", "ls-remote", "--tags", "origin", f"refs/tags/{tag}"],
        cwd=repo_root,
        capture_output=True,
    ).stdout.strip()
    if remote:
        raise FeedError(f"Git tag already exists on origin: {tag}")


def _publish_release(
    repo_root: Path,
    tag: str,
    stage: Path,
    new_rpms: list[str],
    key_path: Path,
    metadata_archive: Path,
    *,
    clobber: bool = False,
) -> None:
    if new_rpms:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", delete=False) as handle:
            for name in new_rpms:
                handle.write(f"{name}\n")
            files_from = Path(handle.name)
        try:
            upload_command = [
                _rclone_bin(),
                "copy",
                str(stage),
                _r2_spec(),
                "--files-from",
                str(files_from),
                "--transfers",
                "8",
                "--checkers",
                "8",
            ]
            if not clobber:
                upload_command.append("--ignore-existing")
            run(upload_command)
        finally:
            files_from.unlink(missing_ok=True)
    manifest_path = _write_rpm_assets_manifest(stage, metadata_archive.parent)
    run(["git", "tag", "-a", tag, "-m", tag], cwd=repo_root)
    run(["git", "push", "origin", f"refs/tags/{tag}"], cwd=repo_root)
    run(
        [
            "gh",
            "release",
            "create",
            tag,
            str(key_path),
            str(metadata_archive),
            str(manifest_path),
            "--repo",
            REPOSITORY,
            "--verify-tag",
            "--title",
            "Momonga RPM feed update",
            "--notes",
            "Signed Momonga ARM64 RPM repository metadata.",
        ],
        cwd=repo_root,
    )


def _wait_for_pages(tag: str, new_rpms: list[str], work_dir: Path) -> None:
    deadline = time.monotonic() + 600
    run_id = None
    while time.monotonic() < deadline:
        result = run(
            [
                "gh",
                "run",
                "list",
                "--repo",
                REPOSITORY,
                "--workflow",
                "publish-momonga-rpm-feed.yml",
                "--json",
                "databaseId,headBranch,status,conclusion",
                "--limit",
                "20",
            ],
            capture_output=True,
        )
        runs = json.loads(result.stdout)
        matching = [item for item in runs if item.get("headBranch") == tag]
        if matching:
            run_id = matching[0]["databaseId"]
            if matching[0].get("status") == "completed":
                if matching[0].get("conclusion") != "success":
                    raise FeedError(
                        f"Pages workflow for {tag} completed with "
                        f"{matching[0].get('conclusion')}"
                    )
                break
        time.sleep(10)
    else:
        raise FeedError(f"Timed out waiting for the Pages workflow for {tag}")

    if run_id is None:
        raise FeedError(f"Could not find the Pages workflow run for {tag}")

    for filename in ("repodata/repomd.xml", "repodata/repomd.xml.asc", RPM_KEY_NAME):
        run(
            [
                "curl",
                "--fail",
                "--silent",
                "--show-error",
                "--retry",
                "8",
                "--retry-delay",
                "10",
                "--retry-connrefused",
                "--output",
                str(work_dir / Path(filename).name),
                PAGES_BASE_URL + filename,
            ]
        )
    verify_home = work_dir / "gpg-verify"
    verify_home.mkdir(exist_ok=True)
    verify_home.chmod(0o700)
    run(
        [
            "gpg",
            "--homedir",
            str(verify_home),
            "--batch",
            "--import",
            str(work_dir / RPM_KEY_NAME),
        ]
    )
    run(
        [
            "gpg",
            "--homedir",
            str(verify_home),
            "--verify",
            str(work_dir / "repomd.xml.asc"),
            str(work_dir / "repomd.xml"),
        ]
    )
    for filename in new_rpms:
        run(
            [
                "curl",
                "--fail",
                "--silent",
                "--show-error",
                "--head",
                "--retry",
                "8",
                "--retry-delay",
                "10",
                "--retry-connrefused",
                f"{RPM_BASE_URL}{filename}",
            ]
        )


def _execute_publish_pipeline(
    repo_root: Path,
    build_dir: str,
    tools_build_dir: Path,
    work_dir: Path,
    *,
    publish: bool,
    requested_tag: str | None,
    build_fn: Any,
    resign_all: bool = False,
) -> dict[str, Any]:
    inventory_path = repo_root / INVENTORY_NAME
    current_release, previous = parse_inventory(inventory_path)
    run(["gh", "auth", "status"])
    _r2_assets()
    tag: str | None = None
    if publish:
        _check_signing_key()
        tag = requested_tag or _next_release_tag(repo_root)
        if not re.fullmatch(r"momonga-rpm-feed-\d{4}\.\d{2}\.\d{2}-\d+", tag):
            raise FeedError(f"Invalid feed release tag: {tag}")
        _ensure_tag_available(tag, repo_root)

    result = build_fn(repo_root, build_dir, work_dir, all_outputs=resign_all)
    actual_inventory_fingerprint = inventory_fingerprint(current_release, previous)
    if result.get("inventory_fingerprint") != actual_inventory_fingerprint:
        raise FeedError(
            "The local and remote package inventories differ; update the builder checkout."
        )

    final_packages = (
        {record["package"]: record["evr"] for record in result["outputs"]}
        if resign_all
        else _final_package_set(previous, result)
    )
    if not resign_all and final_packages == previous:
        return {
            "inventory_fingerprint": actual_inventory_fingerprint,
            "retired_packages": result["retired_packages"],
            "outputs": result["outputs"],
            "changed": False,
            "final_packages": final_packages,
            "new_rpms": [],
            "published": False,
            "tag": None,
        }

    candidate_files = _extract_candidates(result.get("candidate_archive"), work_dir)
    pool_assets = _r2_assets()
    selected_assets: dict[str, str] = {}
    new_rpms: list[str] = []
    for package, evr in sorted(final_packages.items()):
        filename = None if resign_all else _asset_filename(package, evr, pool_assets)
        if filename:
            selected_assets[package] = filename
            continue
        record = next(
            (
                item
                for item in result["outputs"]
                if item["package"] == package and item["evr"] == evr
            ),
            None,
        )
        if record is None or record["filename"] not in candidate_files:
            raise FeedError(
                f"No existing asset or transferred RPM for {package} {evr}"
            )
        selected_assets[package] = record["filename"]
        new_rpms.append(record["filename"])

    if len(selected_assets.values()) != len(set(selected_assets.values())):
        raise FeedError("Multiple package outputs resolve to the same RPM filename")

    stage = work_dir / "stage"
    stage.mkdir()
    download_names = (
        []
        if resign_all
        else sorted(
            filename
            for package, filename in selected_assets.items()
            if filename in pool_assets
        )
    )
    _download_assets(stage, download_names)
    for filename in new_rpms:
        shutil.copyfile(candidate_files[filename], stage / filename)
    expected_names = set(selected_assets.values())
    staged_names = {path.name for path in stage.glob("*.rpm")}
    if staged_names != expected_names:
        missing = sorted(expected_names - staged_names)
        extra = sorted(staged_names - expected_names)
        raise FeedError(f"Staged RPM set mismatch; missing={missing}, extra={extra}")

    previous_key_path = (
        None if resign_all else _download_key(current_release, work_dir / "previous-key")
    )
    print(f"Current feed release: {current_release}")
    print(f"Curated RPM outputs: {len(final_packages)}")
    print(f"New RPM assets to upload: {len(new_rpms)}")
    for name in new_rpms:
        print(f"  {name}")

    if not publish:
        print("Dry run only. No RPMs were signed or uploaded, and no release was created.")
        return {
            "inventory_fingerprint": actual_inventory_fingerprint,
            "retired_packages": result["retired_packages"],
            "outputs": result["outputs"],
            "changed": True,
            "final_packages": final_packages,
            "new_rpms": new_rpms,
            "published": False,
            "tag": None,
        }

    assert tag is not None
    key_path = _export_public_key(work_dir / "signing-key")
    _sign_and_verify(
        stage,
        new_rpms,
        key_path,
        tools_build_dir,
        previous_key_path=previous_key_path,
    )
    metadata_archive = _create_metadata(stage, tools_build_dir)
    _publish_release(
        repo_root,
        tag,
        stage,
        new_rpms,
        key_path,
        metadata_archive,
        clobber=resign_all,
    )
    return {
        "inventory_fingerprint": actual_inventory_fingerprint,
        "retired_packages": result["retired_packages"],
        "outputs": result["outputs"],
        "changed": True,
        "final_packages": final_packages,
        "new_rpms": new_rpms,
        "published": True,
        "tag": tag,
    }


def _run_publish(args: argparse.Namespace, *, publish: bool) -> int:
    repo_root = REPO_ROOT
    inventory_path = repo_root / INVENTORY_NAME
    current_release, previous = parse_inventory(inventory_path)
    tools_build_dir_arg = args.tools_build_dir or args.build_dir
    use_remote = not args.local

    if use_remote:
        if not re.fullmatch(r"[A-Za-z0-9._-]+@[A-Za-z0-9.-]+", args.builder):
            raise FeedError(f"Invalid SSH builder destination: {args.builder}")
        _local_preflight(repo_root, args.builder, args.remote_root, publish)
    else:
        _local_git_preflight(repo_root, publish)

    with tempfile.TemporaryDirectory(prefix="momonga-rpm-feed-") as temporary:
        work_dir = Path(temporary)
        if use_remote:
            result = _remote_publish_command(
                args.builder,
                args.remote_root,
                args.build_dir,
                tools_build_dir_arg,
                str(work_dir),
                publish,
                args.tag,
                resign_all=args.resign_all,
            )
            actual_inventory_fingerprint = inventory_fingerprint(
                current_release, previous
            )
            if result.get("inventory_fingerprint") != actual_inventory_fingerprint:
                raise FeedError(
                    "The local and remote package inventories differ; update the builder checkout."
                )
        else:
            tools_build_dir = (repo_root / tools_build_dir_arg).resolve()
            result = _execute_publish_pipeline(
                repo_root,
                args.build_dir,
                tools_build_dir,
                work_dir,
                publish=publish,
                requested_tag=args.tag,
                build_fn=_local_bitbake_build,
                resign_all=args.resign_all,
            )

        if not result.get("changed"):
            record_unpublished_build(inventory_path, current_release, previous, result)
            print("No curated RPM output changed; no feed release is needed.")
            return 0

        if not publish:
            record_unpublished_build(inventory_path, current_release, previous, result)
            return 0

        tag = result["tag"]
        final_packages = result["final_packages"]
        new_rpms = result["new_rpms"]
        update_inventory(inventory_path, tag, previous, final_packages)
        print(f"Published {tag}; updated {INVENTORY_NAME}.")
        _wait_for_pages(tag, new_rpms, work_dir)
        print(f"Pages feed metadata verified at {PAGES_BASE_URL}.")
    return 0


def command_publish(args: argparse.Namespace) -> int:
    return _run_publish(args, publish=args.publish)


def command_ship(args: argparse.Namespace) -> int:
    return _run_publish(args, publish=True)


def command_remote_build(args: argparse.Namespace) -> int:
    result = remote_build(
        Path(args.repo_root),
        args.build_dir,
        Path(args.work_dir),
        all_outputs=args.all_outputs,
    )
    print(RESULT_MARKER + json.dumps(result, separators=(",", ":")))
    return 0


def command_remote_publish(args: argparse.Namespace) -> int:
    repo_root = Path(args.repo_root).resolve()
    tools_build_dir = (repo_root / args.tools_build_dir).resolve()
    result = _execute_publish_pipeline(
        repo_root,
        args.build_dir,
        tools_build_dir,
        Path(args.work_dir),
        publish=args.publish,
        requested_tag=args.tag,
        build_fn=remote_build,
        resign_all=args.resign_all,
    )
    print(RESULT_MARKER + json.dumps(result, separators=(",", ":")))
    return 0


def _add_builder_arguments(subparser: argparse.ArgumentParser) -> None:
    subparser.add_argument(
        "--local",
        action="store_true",
        help="run directly on this host instead of SSHing to the builder",
    )
    subparser.add_argument(
        "--builder",
        default=DEFAULT_BUILDER,
        help=f"SSH destination of the builder/signing host (default: {DEFAULT_BUILDER})",
    )
    subparser.add_argument(
        "--remote-root",
        default=DEFAULT_REMOTE_ROOT,
        help=f"repository root on the SSH builder (default: {DEFAULT_REMOTE_ROOT})",
    )
    subparser.add_argument(
        "--build-dir",
        default=DEFAULT_BUILD_DIR,
        help=f"BitBake build directory on the builder (default: {DEFAULT_BUILD_DIR})",
    )
    subparser.add_argument(
        "--tools-build-dir",
        help="BitBake build directory containing native signing/repository tools (defaults to --build-dir)",
    )
    subparser.add_argument(
        "--tag", help="optional unique momonga-rpm-feed-YYYY.MM.DD-N release tag"
    )
    subparser.add_argument(
        "--resign-all",
        action="store_true",
        help="re-sign and overwrite all curated RPMs in the asset pool (for key rotation)",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    check_parser = subparsers.add_parser(
        "check", help="compare registered upstream versions with recipe versions"
    )
    check_parser.set_defaults(handler=command_check)

    ship_parser = subparsers.add_parser(
        "ship",
        help=f"SSH to {DEFAULT_BUILDER}, pull git, build packages, and publish",
    )
    _add_builder_arguments(ship_parser)
    ship_parser.set_defaults(handler=command_ship)

    publish_parser = subparsers.add_parser(
        "publish", help="build, sign, and publish on the builder (dry-run unless --publish)"
    )
    _add_builder_arguments(publish_parser)
    publish_parser.add_argument(
        "--publish",
        action="store_true",
        help="sign and publish; without this flag, build and report only",
    )
    publish_parser.set_defaults(handler=command_publish)

    remote_parser = subparsers.add_parser(
        "remote-build", help="internal helper run on the SSH builder"
    )
    remote_parser.add_argument("--repo-root", required=True)
    remote_parser.add_argument("--build-dir", required=True)
    remote_parser.add_argument("--work-dir", required=True)
    remote_parser.add_argument("--all-outputs", action="store_true")
    remote_parser.set_defaults(handler=command_remote_build)

    remote_publish_parser = subparsers.add_parser(
        "remote-publish", help="internal helper run on the SSH builder"
    )
    remote_publish_parser.add_argument("--repo-root", required=True)
    remote_publish_parser.add_argument("--build-dir", required=True)
    remote_publish_parser.add_argument("--tools-build-dir", required=True)
    remote_publish_parser.add_argument("--work-dir", required=True)
    remote_publish_parser.add_argument("--publish", action="store_true")
    remote_publish_parser.add_argument("--resign-all", action="store_true")
    remote_publish_parser.add_argument("--tag")
    remote_publish_parser.set_defaults(handler=command_remote_publish)

    args = parser.parse_args()
    try:
        return args.handler(args)
    except FeedError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
