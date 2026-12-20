# Momonga RPM feed package inventory

This file records all 616 RPM package outputs in release `momonga-rpm-feed-2026.12.20-1`, including debug, development, locale, and source RPMs. It is not a list of packages installed in the Xavier image.

## Rebuild the feed packages

The authoritative recipe target list and decorated upstream version checks are
in [`curated_packages.py`](./curated_packages.py). Check upstream versions with
the script; it reports differences without changing recipes or checksums:

```sh
python3 scripts/momonga_rpm_feed.py check
```

To build on the configured SSH builder and prepare a local dry-run:

```sh
python3 scripts/momonga_rpm_feed.py publish \
  --builder triph@minh \
  --remote-root /mnt/sghuge/momonga-os/momonga-os \
  --build-dir build
```

Repeat with `--publish` only after reviewing the plan. The publisher stages the
complete curated feed, signs changed RPMs locally, creates signed repository
metadata, uploads only new RPM filenames, and updates this inventory after
release. A dry run records any unpublished EVRs separately from the published
package table; rerun with `--publish` to complete that same update. Recipe
changes and the release source must already be committed and pushed. See
[`AGENTS.md`](./AGENTS.md) for signing, build-host, and manual fallback details.
Do not run `bitbake package-index` on the full deploy directory as the public
feed contains only curated outputs.

## Packages added or updated in release 2026.10.09-5

Release `momonga-rpm-feed-2026.10.11-1` added Fastfetch, Neofetch, `momonga-locale`, ONNX, ONNX GraphSurgeon, TensorRT Python bindings, `tegrastats`, and the `glibc-locale` outputs `locale-base-c` and `glibc-binary-localedata-c`. Release `momonga-rpm-feed-2026.10.11-2` adds the `jetson_clocks` and `nvpmodel` tools and the runtime packages they require. `jtop` is provided by `python3-jetson-stats`.

Release `momonga-rpm-feed-2026.10.11-3` adds GCC 10.3.0 for CUDA 11.4 host compilation (`gcc-for-nvcc`, `g++-for-nvcc`, `cpp-for-nvcc`, and their symlink packages). It also replaces the invalidly signed `tegra-nvpmodel-base` RPM with EVR `35.6.4+20260126234748-r1`.

Release `momonga-rpm-feed-2026.10.27-1` adds `cloudflared` 2026.10.4 to address a critical security vulnerability, upgrades `fastfetch` to 2.70.0, `fzf` to 0.74.5, `neovim` to 0.12.6, `nodejs24` to 24.22.1, `python3-jetson-stats` to 7.2.2, and updates Python 3 to 3.12.15.

Release `momonga-rpm-feed-2026.10.27-2` adds OpenSSL 3.5.9 packages (`libcrypto3`, `libssl3`, `openssl`, `openssl-bin`, `openssl-conf`, and related packages) to satisfy runtime dependencies for `python3-crypt` and `python3-io` on Xavier.

Release `momonga-rpm-feed-2026.11.03-1` adds CUDA 11.4 CUPTI development headers and runtime packages (`cuda-cupti`, `cuda-cupti-dev`, `cuda-cupti-dbg`, `cuda-cupti-stubs`), Nsight Systems CLI profiler (`nsight-systems-cli`), Nsight Compute CLI profiler (`nsight-compute-cli`), `fio` storage benchmark, and `sysstat` performance monitoring tools (`iostat`, `sar`, `mpstat`, `pidstat`). It also upgrades `cloudflared` to 2026.10.7 and `nodejs24` to 24.22.2.

Release `momonga-rpm-feed-2026.11.03-2` adds `libaio` packages (`libaio1`, `libaio-dev`, `libaio-staticdev`, `libaio-dbg`) to satisfy the `libaio.so.1` runtime requirement for `fio`. It updates `nsight-systems-cli` to `2022.5.2.171+32559007v0-r1`, bundling `QdstrmImporter` and its headless library dependencies into the package (with a `/usr/bin/QdstrmImporter` symlink) so `nsys profile` can auto-import `.qdstrm` into `.nsys-rep` and `nsys stats` can decode traces directly on Xavier.

Release `momonga-rpm-feed-2026.12.17-1` adds `distrobox` 1.8.2.6 and `ncdu` 1.22; updates `bat` to 0.27.0, `cloudflared` to 2026.12.0, `fastfetch` to 2.72.0, `fzf` to 0.76.0, `neovim` to 0.13.0, `nodejs24` to 24.24.0, `python3-jetson-stats` to 7.3.0, and `python3-nvidia-ml-py` to 13.620.70. It also bumps Bash and sysstat package releases to r1.0, replacing the prior package-family outputs so invalidly signed `bash-locale-es` and `sysstat-locale-be` RPMs are no longer in repository metadata.

## Packages added, updated, or removed in release momonga-rpm-feed-2026.12.18-1

Recipe targets: `bash`, `bat`, `cloudflared`, `cuda-cupti`, `diffutils`, `distrobox`, `fio`, `fzf`, `gdbm`, `glibc-locale`, `libaio`, `nano`, `ncdu`, `ncurses`, `neovim`, `nodejs24`, `neofetch`, `fastfetch`, `momonga-locale`, `momonga-recovery`, `nsight-compute-cli`, `nsight-systems-cli`, `openssl`, `ptest-runner`, `python3`, `python3-distro`, `python3-jetson-stats`, `python3-numpy`, `python3-nvidia-ml-py`, `python3-onnx`, `python3-onnx-graphsurgeon`, `python3-polygraphy`, `python3-smbus2`, `python3-tensorrt`, `sysstat`, `tegra-tools`, `tegra-nvpmodel-base`, `tegra-nvpmodel`, `tegra-nvpower`, `tensorrt-trtexec-prebuilt`, `zsh`.

Added: `libaio-src` 0.3.113-r0.0, `momonga-recovery` 1.0-r2.1, `momonga-recovery-dbg` 1.0-r2.1, `momonga-recovery-dev` 1.0-r2.1, `momonga-recovery-doc` 1.0-r2.1, `openssl-ptest` 3.5.9-r0.0, `tegra-nvpmodel-base-dbg` 35.6.4+20260126234748-r1.0, `tegra-nvpmodel-base-dev` 35.6.4+20260126234748-r1.0, `tegra-nvpmodel-dbg` 35.6.4-r0.0, `tegra-nvpmodel-dev` 35.6.4-r0.0, `tegra-nvpower-dbg` 35.6.4+20260126234748-r0.0, `tegra-nvpower-dev` 35.6.4+20260126234748-r0.0.
Updated: `cloudflared` 2026.12.0-r0.0 -> 2026.12.2-r0.0, `cloudflared-dbg` 2026.12.0-r0.0 -> 2026.12.2-r0.0, `cloudflared-dev` 2026.12.0-r0.0 -> 2026.12.2-r0.0, `cuda-cupti` 11.4.298+1-r0 -> 11.4.298+1-r0.0, `cuda-cupti-dbg` 11.4.298+1-r0 -> 11.4.298+1-r0.0, `cuda-cupti-dev` 11.4.298+1-r0 -> 11.4.298+1-r0.0, `cuda-cupti-stubs` 11.4.298+1-r0 -> 11.4.298+1-r0.0, `diffutils` 3.10-r0 -> 3.10-r0.0, `diffutils-dbg` 3.10-r0 -> 3.10-r0.0, `diffutils-dev` 3.10-r0 -> 3.10-r0.0, `diffutils-doc` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-bg` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-ca` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-cs` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-da` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-de` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-el` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-eo` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-es` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-fi` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-fr` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-ga` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-gl` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-he` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-hr` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-hu` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-id` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-it` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-ja` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-ka` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-ko` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-lv` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-ms` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-nb` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-nl` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-pl` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-pt` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-pt-br` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-ro` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-ru` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-sr` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-sv` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-tr` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-uk` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-vi` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-zh-cn` 3.10-r0 -> 3.10-r0.0, `diffutils-locale-zh-tw` 3.10-r0 -> 3.10-r0.0, `diffutils-ptest` 3.10-r0 -> 3.10-r0.0, `diffutils-src` 3.10-r0 -> 3.10-r0.0, `fio` 3.36+git0+b2403d413e-r0 -> 3.36+git0+b2403d413e-r0.0, `fio-dbg` 3.36+git0+b2403d413e-r0 -> 3.36+git0+b2403d413e-r0.0, `fio-dev` 3.36+git0+b2403d413e-r0 -> 3.36+git0+b2403d413e-r0.0, `fio-doc` 3.36+git0+b2403d413e-r0 -> 3.36+git0+b2403d413e-r0.0, `fio-src` 3.36+git0+b2403d413e-r0 -> 3.36+git0+b2403d413e-r0.0, `glibc-binary-localedata-c` 2.39+git-r0 -> 2.39+git-r0.0, `libaio-dbg` 0.3.113-r0 -> 0.3.113-r0.0, `libaio-dev` 0.3.113-r0 -> 0.3.113-r0.0, `libaio-staticdev` 0.3.113-r0 -> 0.3.113-r0.0, `libaio1` 0.3.113-r0 -> 0.3.113-r0.0, `libcrypto3` 3.5.9-r0 -> 3.5.9-r0.0, `libform5` 6.4-r0 -> 6.4-r0.0, `libformw5` 6.4-r0 -> 6.4-r0.0, `libgdbm-bin` 1.23-r0 -> 1.23-r0.0, `libgdbm-compat4` 1.23-r0 -> 1.23-r0.0, `libgdbm-dbg` 1.23-r0 -> 1.23-r0.0, `libgdbm-dev` 1.23-r0 -> 1.23-r0.0, `libgdbm-doc` 1.23-r0 -> 1.23-r0.0, `libgdbm-locale-da` 1.23-r0 -> 1.23-r0.0, `libgdbm-locale-de` 1.23-r0 -> 1.23-r0.0, `libgdbm-locale-eo` 1.23-r0 -> 1.23-r0.0, `libgdbm-locale-es` 1.23-r0 -> 1.23-r0.0, `libgdbm-locale-fi` 1.23-r0 -> 1.23-r0.0, `libgdbm-locale-fr` 1.23-r0 -> 1.23-r0.0, `libgdbm-locale-ja` 1.23-r0 -> 1.23-r0.0, `libgdbm-locale-pl` 1.23-r0 -> 1.23-r0.0, `libgdbm-locale-pt-br` 1.23-r0 -> 1.23-r0.0, `libgdbm-locale-ru` 1.23-r0 -> 1.23-r0.0, `libgdbm-locale-sr` 1.23-r0 -> 1.23-r0.0, `libgdbm-locale-sv` 1.23-r0 -> 1.23-r0.0, `libgdbm-locale-uk` 1.23-r0 -> 1.23-r0.0, `libgdbm-locale-vi` 1.23-r0 -> 1.23-r0.0, `libgdbm-ptest` 1.23-r0 -> 1.23-r0.0, `libgdbm-src` 1.23-r0 -> 1.23-r0.0, `libgdbm6` 1.23-r0 -> 1.23-r0.0, `libmenu5` 6.4-r0 -> 6.4-r0.0, `libmenuw5` 6.4-r0 -> 6.4-r0.0, `libncurses5` 6.4-r0 -> 6.4-r0.0, `libncursesw5` 6.4-r0 -> 6.4-r0.0, `libpanel5` 6.4-r0 -> 6.4-r0.0, `libpanelw5` 6.4-r0 -> 6.4-r0.0, `libpython3.12-1.0` 3.12.15-r0 -> 3.12.16-r0.0, `libpython3.12-staticdev` 3.12.15-r0 -> 3.12.16-r0.0, `libssl3` 3.5.9-r0 -> 3.5.9-r0.0, `libtic5` 6.4-r0 -> 6.4-r0.0, `libticw5` 6.4-r0 -> 6.4-r0.0, `libtinfo5` 6.4-r0 -> 6.4-r0.0, `momonga-locale` 1.0-r0 -> 1.0-r0.0, `momonga-locale-dbg` 1.0-r0 -> 1.0-r0.0, `momonga-locale-dev` 1.0-r0 -> 1.0-r0.0, `nano` 7.2-r0 -> 7.2-r0.0, `nano-dbg` 7.2-r0 -> 7.2-r0.0, `nano-dev` 7.2-r0 -> 7.2-r0.0, `nano-doc` 7.2-r0 -> 7.2-r0.0, `nano-locale-bg` 7.2-r0 -> 7.2-r0.0, `nano-locale-ca` 7.2-r0 -> 7.2-r0.0, `nano-locale-cs` 7.2-r0 -> 7.2-r0.0, `nano-locale-da` 7.2-r0 -> 7.2-r0.0, `nano-locale-de` 7.2-r0 -> 7.2-r0.0, `nano-locale-eo` 7.2-r0 -> 7.2-r0.0, `nano-locale-es` 7.2-r0 -> 7.2-r0.0, `nano-locale-eu` 7.2-r0 -> 7.2-r0.0, `nano-locale-fi` 7.2-r0 -> 7.2-r0.0, `nano-locale-fr` 7.2-r0 -> 7.2-r0.0, `nano-locale-ga` 7.2-r0 -> 7.2-r0.0, `nano-locale-gl` 7.2-r0 -> 7.2-r0.0, `nano-locale-hr` 7.2-r0 -> 7.2-r0.0, `nano-locale-hu` 7.2-r0 -> 7.2-r0.0, `nano-locale-id` 7.2-r0 -> 7.2-r0.0, `nano-locale-is` 7.2-r0 -> 7.2-r0.0, `nano-locale-it` 7.2-r0 -> 7.2-r0.0, `nano-locale-ja` 7.2-r0 -> 7.2-r0.0, `nano-locale-ka` 7.2-r0 -> 7.2-r0.0, `nano-locale-ko` 7.2-r0 -> 7.2-r0.0, `nano-locale-ms` 7.2-r0 -> 7.2-r0.0, `nano-locale-nb` 7.2-r0 -> 7.2-r0.0, `nano-locale-nl` 7.2-r0 -> 7.2-r0.0, `nano-locale-pl` 7.2-r0 -> 7.2-r0.0, `nano-locale-pt` 7.2-r0 -> 7.2-r0.0, `nano-locale-pt-br` 7.2-r0 -> 7.2-r0.0, `nano-locale-ro` 7.2-r0 -> 7.2-r0.0, `nano-locale-ru` 7.2-r0 -> 7.2-r0.0, `nano-locale-sk` 7.2-r0 -> 7.2-r0.0, `nano-locale-sl` 7.2-r0 -> 7.2-r0.0, `nano-locale-sq` 7.2-r0 -> 7.2-r0.0, `nano-locale-sr` 7.2-r0 -> 7.2-r0.0, `nano-locale-sv` 7.2-r0 -> 7.2-r0.0, `nano-locale-tr` 7.2-r0 -> 7.2-r0.0, `nano-locale-uk` 7.2-r0 -> 7.2-r0.0, `nano-locale-vi` 7.2-r0 -> 7.2-r0.0, `nano-locale-zh-cn` 7.2-r0 -> 7.2-r0.0, `nano-locale-zh-tw` 7.2-r0 -> 7.2-r0.0, `nano-src` 7.2-r0 -> 7.2-r0.0, `ncurses` 6.4-r0 -> 6.4-r0.0, `ncurses-dbg` 6.4-r0 -> 6.4-r0.0, `ncurses-dev` 6.4-r0 -> 6.4-r0.0, `ncurses-doc` 6.4-r0 -> 6.4-r0.0, `ncurses-src` 6.4-r0 -> 6.4-r0.0, `ncurses-staticdev` 6.4-r0 -> 6.4-r0.0, `ncurses-terminfo` 6.4-r0 -> 6.4-r0.0, `ncurses-terminfo-base` 6.4-r0 -> 6.4-r0.0, `ncurses-tools` 6.4-r0 -> 6.4-r0.0, `neofetch` 7.1.0-r3 -> 7.1.0-r3.0, `neofetch-dbg` 7.1.0-r3 -> 7.1.0-r3.0, `neofetch-dev` 7.1.0-r3 -> 7.1.0-r3.0, `nsight-compute-cli` 2022.3.0.22+1-r0 -> 2022.3.0.22+1-r0.0, `nsight-compute-cli-dbg` 2022.3.0.22+1-r0 -> 2022.3.0.22+1-r0.0, `nsight-compute-cli-dev` 2022.3.0.22+1-r0 -> 2022.3.0.22+1-r0.0, `nsight-systems-cli` 2022.5.2.171+32559007v0-r1 -> 2022.5.2.171+32559007v0-r1.0, `nsight-systems-cli-dbg` 2022.5.2.171+32559007v0-r1 -> 2022.5.2.171+32559007v0-r1.0, `nsight-systems-cli-dev` 2022.5.2.171+32559007v0-r1 -> 2022.5.2.171+32559007v0-r1.0, `nsight-systems-cli-qdstrmimporter` 2022.5.2.171+32559007v0-r1 -> 2022.5.2.171+32559007v0-r1.0, `openssl` 3.5.9-r0 -> 3.5.9-r0.0, `openssl-bin` 3.5.9-r0 -> 3.5.9-r0.0, `openssl-conf` 3.5.9-r0 -> 3.5.9-r0.0, `openssl-dbg` 3.5.9-r0 -> 3.5.9-r0.0, `openssl-dev` 3.5.9-r0 -> 3.5.9-r0.0, `openssl-engines` 3.5.9-r0 -> 3.5.9-r0.0, `openssl-misc` 3.5.9-r0 -> 3.5.9-r0.0, `openssl-ossl-module-legacy` 3.5.9-r0 -> 3.5.9-r0.0, `openssl-src` 3.5.9-r0 -> 3.5.9-r0.0, `openssl-staticdev` 3.5.9-r0 -> 3.5.9-r0.0, `ptest-runner` 2.5.1-r0 -> 2.5.1-r0.0, `ptest-runner-dbg` 2.5.1-r0 -> 2.5.1-r0.0, `ptest-runner-dev` 2.5.1-r0 -> 2.5.1-r0.0, `ptest-runner-src` 2.5.1-r0 -> 2.5.1-r0.0, `python3-2to3` 3.12.15-r0 -> 3.12.16-r0.0, `python3-asyncio` 3.12.15-r0 -> 3.12.16-r0.0, `python3-audio` 3.12.15-r0 -> 3.12.16-r0.0, `python3-cgitb` 3.12.15-r0 -> 3.12.16-r0.0, `python3-codecs` 3.12.15-r0 -> 3.12.16-r0.0, `python3-compile` 3.12.15-r0 -> 3.12.16-r0.0, `python3-compression` 3.12.15-r0 -> 3.12.16-r0.0, `python3-core` 3.12.15-r0 -> 3.12.16-r0.0, `python3-crypt` 3.12.15-r0 -> 3.12.16-r0.0, `python3-ctypes` 3.12.15-r0 -> 3.12.16-r0.0, `python3-curses` 3.12.15-r0 -> 3.12.16-r0.0, `python3-datetime` 3.12.15-r0 -> 3.12.16-r0.0, `python3-db` 3.12.15-r0 -> 3.12.16-r0.0, `python3-dbg` 3.12.15-r0 -> 3.12.16-r0.0, `python3-debugger` 3.12.15-r0 -> 3.12.16-r0.0, `python3-dev` 3.12.15-r0 -> 3.12.16-r0.0, `python3-difflib` 3.12.15-r0 -> 3.12.16-r0.0, `python3-distro` 1.9.0-r0 -> 1.9.0-r0.0, `python3-distro-dbg` 1.9.0-r0 -> 1.9.0-r0.0, `python3-distro-dev` 1.9.0-r0 -> 1.9.0-r0.0, `python3-doc` 3.12.15-r0 -> 3.12.16-r0.0, `python3-doctest` 3.12.15-r0 -> 3.12.16-r0.0, `python3-email` 3.12.15-r0 -> 3.12.16-r0.0, `python3-ensurepip` 3.12.15-r0 -> 3.12.16-r0.0, `python3-fcntl` 3.12.15-r0 -> 3.12.16-r0.0, `python3-gdbm` 3.12.15-r0 -> 3.12.16-r0.0, `python3-html` 3.12.15-r0 -> 3.12.16-r0.0, `python3-idle` 3.12.15-r0 -> 3.12.16-r0.0, `python3-image` 3.12.15-r0 -> 3.12.16-r0.0, `python3-io` 3.12.15-r0 -> 3.12.16-r0.0, `python3-json` 3.12.15-r0 -> 3.12.16-r0.0, `python3-logging` 3.12.15-r0 -> 3.12.16-r0.0, `python3-mailbox` 3.12.15-r0 -> 3.12.16-r0.0, `python3-math` 3.12.15-r0 -> 3.12.16-r0.0, `python3-mime` 3.12.15-r0 -> 3.12.16-r0.0, `python3-misc` 3.12.15-r0 -> 3.12.16-r0.0, `python3-mmap` 3.12.15-r0 -> 3.12.16-r0.0, `python3-modules` 3.12.15-r0 -> 3.12.16-r0.0, `python3-multiprocessing` 3.12.15-r0 -> 3.12.16-r0.0, `python3-netclient` 3.12.15-r0 -> 3.12.16-r0.0, `python3-netserver` 3.12.15-r0 -> 3.12.16-r0.0, `python3-numbers` 3.12.15-r0 -> 3.12.16-r0.0, `python3-numpy` 1.26.4-r0 -> 1.26.4-r0.0, `python3-numpy-dbg` 1.26.4-r0 -> 1.26.4-r0.0, `python3-numpy-dev` 1.26.4-r0 -> 1.26.4-r0.0, `python3-numpy-ptest` 1.26.4-r0 -> 1.26.4-r0.0, `python3-numpy-src` 1.26.4-r0 -> 1.26.4-r0.0, `python3-numpy-staticdev` 1.26.4-r0 -> 1.26.4-r0.0, `python3-onnx` 1.16.2-r0 -> 1.16.2-r0.0, `python3-onnx-dbg` 1.16.2-r0 -> 1.16.2-r0.0, `python3-onnx-dev` 1.16.2-r0 -> 1.16.2-r0.0, `python3-onnx-graphsurgeon` 0.5.8-r0 -> 0.5.8-r0.0, `python3-onnx-graphsurgeon-dbg` 0.5.8-r0 -> 0.5.8-r0.0, `python3-onnx-graphsurgeon-dev` 0.5.8-r0 -> 0.5.8-r0.0, `python3-onnx-src` 1.16.2-r0 -> 1.16.2-r0.0, `python3-pickle` 3.12.15-r0 -> 3.12.16-r0.0, `python3-pkgutil` 3.12.15-r0 -> 3.12.16-r0.0, `python3-plistlib` 3.12.15-r0 -> 3.12.16-r0.0, `python3-polygraphy` 0.43.1-r1 -> 0.43.1-r1.0, `python3-polygraphy-dbg` 0.43.1-r1 -> 0.43.1-r1.0, `python3-polygraphy-dev` 0.43.1-r1 -> 0.43.1-r1.0, `python3-pprint` 3.12.15-r0 -> 3.12.16-r0.0, `python3-profile` 3.12.15-r0 -> 3.12.16-r0.0, `python3-ptest` 3.12.15-r0 -> 3.12.16-r0.0, `python3-pydoc` 3.12.15-r0 -> 3.12.16-r0.0, `python3-resource` 3.12.15-r0 -> 3.12.16-r0.0, `python3-shell` 3.12.15-r0 -> 3.12.16-r0.0, `python3-smbus2` 0.4.3-r0 -> 0.4.3-r0.0, `python3-smbus2-dbg` 0.4.3-r0 -> 0.4.3-r0.0, `python3-smbus2-dev` 0.4.3-r0 -> 0.4.3-r0.0, `python3-sqlite3` 3.12.15-r0 -> 3.12.16-r0.0, `python3-src` 3.12.15-r0 -> 3.12.16-r0.0, `python3-statistics` 3.12.15-r0 -> 3.12.16-r0.0, `python3-stringold` 3.12.15-r0 -> 3.12.16-r0.0, `python3-syslog` 3.12.15-r0 -> 3.12.16-r0.0, `python3-tensorrt` 8.5.2-r0 -> 8.5.2-r0.0, `python3-tensorrt-dbg` 8.5.2-r0 -> 8.5.2-r0.0, `python3-tensorrt-dev` 8.5.2-r0 -> 8.5.2-r0.0, `python3-tensorrt-src` 8.5.2-r0 -> 8.5.2-r0.0, `python3-terminal` 3.12.15-r0 -> 3.12.16-r0.0, `python3-tests` 3.12.15-r0 -> 3.12.16-r0.0, `python3-threading` 3.12.15-r0 -> 3.12.16-r0.0, `python3-tkinter` 3.12.15-r0 -> 3.12.16-r0.0, `python3-tomllib` 3.12.15-r0 -> 3.12.16-r0.0, `python3-turtle` 3.12.15-r0 -> 3.12.16-r0.0, `python3-unittest` 3.12.15-r0 -> 3.12.16-r0.0, `python3-unixadmin` 3.12.15-r0 -> 3.12.16-r0.0, `python3-venv` 3.12.15-r0 -> 3.12.16-r0.0, `python3-xml` 3.12.15-r0 -> 3.12.16-r0.0, `python3-xmlrpc` 3.12.15-r0 -> 3.12.16-r0.0, `python3-zipapp` 3.12.15-r0 -> 3.12.16-r0.0, `python3-zoneinfo` 3.12.15-r0 -> 3.12.16-r0.0, `tegra-nvpmodel` 35.6.4-r0 -> 35.6.4-r0.0, `tegra-nvpmodel-base` 35.6.4+20260126234748-r1 -> 35.6.4+20260126234748-r1.0, `tegra-nvpower` 35.6.4+20260126234748-r0 -> 35.6.4+20260126234748-r0.0, `tegra-tools` 35.6.4+20260126234748-r0 -> 35.6.4+20260126234748-r0.0, `tegra-tools-jetson-clocks` 35.6.4+20260126234748-r0 -> 35.6.4+20260126234748-r0.0, `tegra-tools-tegrastats` 35.6.4+20260126234748-r0 -> 35.6.4+20260126234748-r0.0, `tensorrt-trtexec-prebuilt` 8.5.2+1-r0 -> 8.5.2+1-r0.0, `tensorrt-trtexec-prebuilt-dbg` 8.5.2+1-r0 -> 8.5.2+1-r0.0, `tensorrt-trtexec-prebuilt-dev` 8.5.2+1-r0 -> 8.5.2+1-r0.0, `zsh` 5.8-r0.2 -> 5.8-r0.2.0, `zsh-dbg` 5.8-r0.2 -> 5.8-r0.2.0, `zsh-dev` 5.8-r0.2 -> 5.8-r0.2.0, `zsh-doc` 5.8-r0.2 -> 5.8-r0.2.0, `zsh-src` 5.8-r0.2 -> 5.8-r0.2.0.
Removed: `cpp-for-nvcc` 10.3.0-r0, `cpp-for-nvcc-symlinks` 10.3.0-r0, `g++-for-nvcc` 10.3.0-r0, `g++-for-nvcc-symlinks` 10.3.0-r0, `gcc-for-nvcc` 10.3.0-r0, `gcc-for-nvcc-symlinks` 10.3.0-r0, `locale-base-c` 2.39+git-r0.

## Packages added, updated, or removed in release momonga-rpm-feed-2026.12.18-2

Recipe targets: `bash`, `bat`, `cloudflared`, `cuda-cupti`, `diffutils`, `distrobox`, `fio`, `fzf`, `gdbm`, `glibc-locale`, `groff`, `libaio`, `libpipeline`, `man-db`, `man-pages`, `nano`, `ncdu`, `ncurses`, `neovim`, `nodejs24`, `neofetch`, `fastfetch`, `momonga-locale`, `momonga-recovery`, `nsight-compute-cli`, `nsight-systems-cli`, `openssl`, `ptest-runner`, `python3`, `python3-distro`, `python3-jetson-stats`, `python3-numpy`, `python3-nvidia-ml-py`, `python3-onnx`, `python3-onnx-graphsurgeon`, `python3-polygraphy`, `python3-smbus2`, `python3-tensorrt`, `sysstat`, `tegra-tools`, `tegra-nvpmodel-base`, `tegra-nvpmodel`, `tegra-nvpower`, `tensorrt-trtexec-prebuilt`, `zsh`.

Added: `groff` 1.23.0-r0.0, `groff-dbg` 1.23.0-r0.0, `groff-dev` 1.23.0-r0.0, `groff-doc` 1.23.0-r0.0, `groff-src` 1.23.0-r0.0, `libpipeline-dbg` 1.5.7-r0.0, `libpipeline-dev` 1.5.7-r0.0, `libpipeline-doc` 1.5.7-r0.0, `libpipeline-src` 1.5.7-r0.0, `libpipeline1` 1.5.7-r0.0, `man-db` 2.12.0-r0.0, `man-db-dbg` 2.12.0-r0.0, `man-db-dev` 2.12.0-r0.0, `man-db-doc` 2.12.0-r0.0, `man-db-locale-af` 2.12.0-r0.0, `man-db-locale-ast` 2.12.0-r0.0, `man-db-locale-be` 2.12.0-r0.0, `man-db-locale-bg` 2.12.0-r0.0, `man-db-locale-ca` 2.12.0-r0.0, `man-db-locale-cs` 2.12.0-r0.0, `man-db-locale-da` 2.12.0-r0.0, `man-db-locale-de` 2.12.0-r0.0, `man-db-locale-el` 2.12.0-r0.0, `man-db-locale-eo` 2.12.0-r0.0, `man-db-locale-es` 2.12.0-r0.0, `man-db-locale-et` 2.12.0-r0.0, `man-db-locale-eu` 2.12.0-r0.0, `man-db-locale-fi` 2.12.0-r0.0, `man-db-locale-fr` 2.12.0-r0.0, `man-db-locale-ga` 2.12.0-r0.0, `man-db-locale-gl` 2.12.0-r0.0, `man-db-locale-hu` 2.12.0-r0.0, `man-db-locale-id` 2.12.0-r0.0, `man-db-locale-it` 2.12.0-r0.0, `man-db-locale-ja` 2.12.0-r0.0, `man-db-locale-ka` 2.12.0-r0.0, `man-db-locale-ko` 2.12.0-r0.0, `man-db-locale-ms` 2.12.0-r0.0, `man-db-locale-nb` 2.12.0-r0.0, `man-db-locale-nl` 2.12.0-r0.0, `man-db-locale-pl` 2.12.0-r0.0, `man-db-locale-pt` 2.12.0-r0.0, `man-db-locale-pt-br` 2.12.0-r0.0, `man-db-locale-ro` 2.12.0-r0.0, `man-db-locale-ru` 2.12.0-r0.0, `man-db-locale-rw` 2.12.0-r0.0, `man-db-locale-sk` 2.12.0-r0.0, `man-db-locale-sl` 2.12.0-r0.0, `man-db-locale-sr` 2.12.0-r0.0, `man-db-locale-sv` 2.12.0-r0.0, `man-db-locale-tr` 2.12.0-r0.0, `man-db-locale-uk` 2.12.0-r0.0, `man-db-locale-vi` 2.12.0-r0.0, `man-db-locale-zh-cn` 2.12.0-r0.0, `man-db-locale-zh-tw` 2.12.0-r0.0, `man-db-src` 2.12.0-r0.0, `man-pages` 6.06-r0.0, `man-pages-dbg` 6.06-r0.0, `man-pages-dev` 6.06-r0.0.

## Packages added, updated, or removed in release momonga-rpm-feed-2026.12.20-1

Recipe targets: `7zip`, `bandwhich`, `bash`, `bat`, `bind`, `cloudflared`, `cuda-cupti`, `diffutils`, `distrobox`, `expect`, `eza`, `fd`, `fio`, `fzf`, `gdbm`, `gh`, `glibc-locale`, `gnupg`, `groff`, `inetutils`, `iperf3`, `jq`, `libaio`, `libpipeline`, `man-db`, `man-pages`, `mtr`, `nano`, `ncdu`, `ncurses`, `neovim`, `nmap`, `nodejs24`, `neofetch`, `fastfetch`, `momonga-locale`, `momonga-recovery`, `nsight-compute-cli`, `nsight-systems-cli`, `openssl`, `parallel`, `ptest-runner`, `python3`, `python3-distro`, `python3-jetson-stats`, `python3-numpy`, `python3-nvidia-ml-py`, `python3-onnx`, `python3-onnx-graphsurgeon`, `python3-polygraphy`, `python3-smbus2`, `python3-tensorrt`, `rclone`, `sqlite3`, `sysstat`, `tcpdump`, `tegra-tools`, `tegra-nvpmodel-base`, `tegra-nvpmodel`, `tegra-nvpower`, `tensorrt-trtexec-prebuilt`, `termshark`, `ufw`, `yq`, `zsh`.

Added: `7zip` 26.06-r0.0, `7zip-dbg` 26.06-r0.0, `7zip-dev` 26.06-r0.0, `bandwhich` 0.23.1-r0.0, `bandwhich-dbg` 0.23.1-r0.0, `bandwhich-dev` 0.23.1-r0.0, `bandwhich-doc` 0.23.1-r0.0, `bind` 9.18.49-r0.0, `bind-dbg` 9.18.49-r0.0, `bind-dev` 9.18.49-r0.0, `bind-libs` 9.18.49-r0.0, `bind-src` 9.18.49-r0.0, `bind-utils` 9.18.49-r0.0, `expect` 5.45.4-r0.0, `expect-dbg` 5.45.4-r0.0, `expect-dev` 5.45.4-r0.0, `expect-doc` 5.45.4-r0.0, `expect-ptest` 5.45.4-r0.0, `expect-src` 5.45.4-r0.0, `eza` 0.23.5-r0.0, `eza-dbg` 0.23.5-r0.0, `eza-dev` 0.23.5-r0.0, `fd` 10.5.2-r0.0, `fd-dbg` 10.5.2-r0.0, `fd-dev` 10.5.2-r0.0, `fd-doc` 10.5.2-r0.0, `gh` 2.108.0-r0.0, `gh-dbg` 2.108.0-r0.0, `gh-dev` 2.108.0-r0.0, `gh-doc` 2.108.0-r0.0, `gnupg` 2.4.9-r0.0, `gnupg-dbg` 2.4.9-r0.0, `gnupg-dev` 2.4.9-r0.0, `gnupg-doc` 2.4.9-r0.0, `gnupg-gpg` 2.4.9-r0.0, `gnupg-locale-ca` 2.4.9-r0.0, `gnupg-locale-cs` 2.4.9-r0.0, `gnupg-locale-da` 2.4.9-r0.0, `gnupg-locale-de` 2.4.9-r0.0, `gnupg-locale-el` 2.4.9-r0.0, `gnupg-locale-en+boldquot` 2.4.9-r0.0, `gnupg-locale-en+quot` 2.4.9-r0.0, `gnupg-locale-eo` 2.4.9-r0.0, `gnupg-locale-es` 2.4.9-r0.0, `gnupg-locale-et` 2.4.9-r0.0, `gnupg-locale-fi` 2.4.9-r0.0, `gnupg-locale-fr` 2.4.9-r0.0, `gnupg-locale-gl` 2.4.9-r0.0, `gnupg-locale-hu` 2.4.9-r0.0, `gnupg-locale-id` 2.4.9-r0.0, `gnupg-locale-it` 2.4.9-r0.0, `gnupg-locale-ja` 2.4.9-r0.0, `gnupg-locale-nb` 2.4.9-r0.0, `gnupg-locale-nl` 2.4.9-r0.0, `gnupg-locale-pl` 2.4.9-r0.0, `gnupg-locale-pt` 2.4.9-r0.0, `gnupg-locale-ro` 2.4.9-r0.0, `gnupg-locale-ru` 2.4.9-r0.0, `gnupg-locale-sk` 2.4.9-r0.0, `gnupg-locale-sv` 2.4.9-r0.0, `gnupg-locale-tr` 2.4.9-r0.0, `gnupg-locale-uk` 2.4.9-r0.0, `gnupg-locale-zh-cn` 2.4.9-r0.0, `gnupg-locale-zh-tw` 2.4.9-r0.0, `gnupg-src` 2.4.9-r0.0, `inetutils` 2.5-r0.0, `inetutils-dbg` 2.5-r0.0, `inetutils-dev` 2.5-r0.0, `inetutils-doc` 2.5-r0.0, `inetutils-ftp` 2.5-r0.0, `inetutils-ftpd` 2.5-r0.0, `inetutils-hostname` 2.5-r0.0, `inetutils-ifconfig` 2.5-r0.0, `inetutils-inetd` 2.5-r0.0, `inetutils-logger` 2.5-r0.0, `inetutils-ping` 2.5-r0.0, `inetutils-ping6` 2.5-r0.0, `inetutils-src` 2.5-r0.0, `inetutils-syslogd` 2.5-r0.0, `inetutils-telnet` 2.5-r0.0, `inetutils-telnetd` 2.5-r0.0, `inetutils-telnetd-dbg` 2.5-r0.0, `inetutils-tftp` 2.5-r0.0, `inetutils-tftpd` 2.5-r0.0, `inetutils-tftpd-dbg` 2.5-r0.0, `inetutils-traceroute` 2.5-r0.0, `iperf3` 3.18-r0.0, `iperf3-dbg` 3.18-r0.0, `iperf3-dev` 3.18-r0.0, `iperf3-doc` 3.18-r0.0, `iperf3-src` 3.18-r0.0, `jq` 1.7.1-r0.0, `jq-dbg` 1.7.1-r0.0, `jq-dev` 1.7.1-r0.0, `jq-doc` 1.7.1-r0.0, `jq-ptest` 1.7.1-r0.0, `jq-src` 1.7.1-r0.0, `libsqlite3-0` 3.45.3-r0.0, `libsqlite3-dev` 3.45.3-r0.0, `libsqlite3-doc` 3.45.3-r0.0, `mtr` 0.95-r0.0, `mtr-bash-completions` 0.95-r0.0, `mtr-dbg` 0.95-r0.0, `mtr-dev` 0.95-r0.0, `mtr-doc` 0.95-r0.0, `mtr-src` 0.95-r0.0, `nmap` 7.80-r0.0, `nmap-dbg` 7.80-r0.0, `nmap-dev` 7.80-r0.0, `nmap-doc` 7.80-r0.0, `parallel` 20261122-r0.0, `parallel-dbg` 20261122-r0.0, `parallel-dev` 20261122-r0.0, `parallel-doc` 20261122-r0.0, `rclone` 1.76.1-r0.0, `rclone-dbg` 1.76.1-r0.0, `rclone-dev` 1.76.1-r0.0, `rclone-doc` 1.76.1-r0.0, `sqlite3` 3.45.3-r0.0, `sqlite3-dbg` 3.45.3-r0.0, `sqlite3-src` 3.45.3-r0.0, `tcpdump` 4.99.4-r0.0, `tcpdump-dbg` 4.99.4-r0.0, `tcpdump-dev` 4.99.4-r0.0, `tcpdump-doc` 4.99.4-r0.0, `tcpdump-ptest` 4.99.4-r0.0, `tcpdump-src` 4.99.4-r0.0, `termshark` 2.4.0-r0.0, `termshark-dbg` 2.4.0-r0.0, `termshark-dev` 2.4.0-r0.0, `ufw` 0.36.1-r0.0, `ufw-dbg` 0.36.1-r0.0, `ufw-dev` 0.36.1-r0.0, `ufw-doc` 0.36.1-r0.0, `yq` 4.30.8+gitdd6cf3df146f3e2c0f8c765a6ef9e35780ad8cc10+dd6cf3df14_daf2830f27-r0.0, `yq-dbg` 4.30.8+gitdd6cf3df146f3e2c0f8c765a6ef9e35780ad8cc10+dd6cf3df14_daf2830f27-r0.0, `yq-dev` 4.30.8+gitdd6cf3df146f3e2c0f8c765a6ef9e35780ad8cc10+dd6cf3df14_daf2830f27-r0.0, `yq-ptest` 4.30.8+gitdd6cf3df146f3e2c0f8c765a6ef9e35780ad8cc10+dd6cf3df14_daf2830f27-r0.0, `yq-staticdev` 4.30.8+gitdd6cf3df146f3e2c0f8c765a6ef9e35780ad8cc10+dd6cf3df14_daf2830f27-r0.0.

## RPM package outputs

Package names and exact RPM version-release values, read from each RPM header:

| Package                           | Version-release                                                                |
| --------------------------------- | ------------------------------------------------------------------------------ |
| 7zip                              | 26.06-r0.0                                                                     |
| 7zip-dbg                          | 26.06-r0.0                                                                     |
| 7zip-dev                          | 26.06-r0.0                                                                     |
| bandwhich                         | 0.23.1-r0.0                                                                    |
| bandwhich-dbg                     | 0.23.1-r0.0                                                                    |
| bandwhich-dev                     | 0.23.1-r0.0                                                                    |
| bandwhich-doc                     | 0.23.1-r0.0                                                                    |
| bash                              | 5.2.21-r1.0                                                                    |
| bash-bashbug                      | 5.2.21-r1.0                                                                    |
| bash-dbg                          | 5.2.21-r1.0                                                                    |
| bash-dev                          | 5.2.21-r1.0                                                                    |
| bash-doc                          | 5.2.21-r1.0                                                                    |
| bash-loadable                     | 5.2.21-r1.0                                                                    |
| bash-locale-af                    | 5.2.21-r1.0                                                                    |
| bash-locale-bg                    | 5.2.21-r1.0                                                                    |
| bash-locale-ca                    | 5.2.21-r1.0                                                                    |
| bash-locale-cs                    | 5.2.21-r1.0                                                                    |
| bash-locale-da                    | 5.2.21-r1.0                                                                    |
| bash-locale-de                    | 5.2.21-r1.0                                                                    |
| bash-locale-el                    | 5.2.21-r1.0                                                                    |
| bash-locale-en+boldquot           | 5.2.21-r1.0                                                                    |
| bash-locale-en+quot               | 5.2.21-r1.0                                                                    |
| bash-locale-eo                    | 5.2.21-r1.0                                                                    |
| bash-locale-es                    | 5.2.21-r1.0                                                                    |
| bash-locale-et                    | 5.2.21-r1.0                                                                    |
| bash-locale-fi                    | 5.2.21-r1.0                                                                    |
| bash-locale-fr                    | 5.2.21-r1.0                                                                    |
| bash-locale-ga                    | 5.2.21-r1.0                                                                    |
| bash-locale-gl                    | 5.2.21-r1.0                                                                    |
| bash-locale-hr                    | 5.2.21-r1.0                                                                    |
| bash-locale-hu                    | 5.2.21-r1.0                                                                    |
| bash-locale-id                    | 5.2.21-r1.0                                                                    |
| bash-locale-it                    | 5.2.21-r1.0                                                                    |
| bash-locale-ja                    | 5.2.21-r1.0                                                                    |
| bash-locale-ko                    | 5.2.21-r1.0                                                                    |
| bash-locale-lt                    | 5.2.21-r1.0                                                                    |
| bash-locale-nb                    | 5.2.21-r1.0                                                                    |
| bash-locale-nl                    | 5.2.21-r1.0                                                                    |
| bash-locale-pl                    | 5.2.21-r1.0                                                                    |
| bash-locale-pt                    | 5.2.21-r1.0                                                                    |
| bash-locale-pt-br                 | 5.2.21-r1.0                                                                    |
| bash-locale-ro                    | 5.2.21-r1.0                                                                    |
| bash-locale-ru                    | 5.2.21-r1.0                                                                    |
| bash-locale-sk                    | 5.2.21-r1.0                                                                    |
| bash-locale-sl                    | 5.2.21-r1.0                                                                    |
| bash-locale-sr                    | 5.2.21-r1.0                                                                    |
| bash-locale-sv                    | 5.2.21-r1.0                                                                    |
| bash-locale-tr                    | 5.2.21-r1.0                                                                    |
| bash-locale-uk                    | 5.2.21-r1.0                                                                    |
| bash-locale-vi                    | 5.2.21-r1.0                                                                    |
| bash-locale-zh-cn                 | 5.2.21-r1.0                                                                    |
| bash-locale-zh-tw                 | 5.2.21-r1.0                                                                    |
| bash-ptest                        | 5.2.21-r1.0                                                                    |
| bash-src                          | 5.2.21-r1.0                                                                    |
| bat                               | 0.27.0-r1.0                                                                    |
| bat-dbg                           | 0.27.0-r1.0                                                                    |
| bat-dev                           | 0.27.0-r1.0                                                                    |
| bat-doc                           | 0.27.0-r1.0                                                                    |
| bind                              | 9.18.49-r0.0                                                                   |
| bind-dbg                          | 9.18.49-r0.0                                                                   |
| bind-dev                          | 9.18.49-r0.0                                                                   |
| bind-libs                         | 9.18.49-r0.0                                                                   |
| bind-src                          | 9.18.49-r0.0                                                                   |
| bind-utils                        | 9.18.49-r0.0                                                                   |
| cloudflared                       | 2026.12.2-r0.0                                                                 |
| cloudflared-dbg                   | 2026.12.2-r0.0                                                                 |
| cloudflared-dev                   | 2026.12.2-r0.0                                                                 |
| cuda-cupti                        | 11.4.298+1-r0.0                                                                |
| cuda-cupti-dbg                    | 11.4.298+1-r0.0                                                                |
| cuda-cupti-dev                    | 11.4.298+1-r0.0                                                                |
| cuda-cupti-stubs                  | 11.4.298+1-r0.0                                                                |
| diffutils                         | 3.10-r0.0                                                                      |
| diffutils-dbg                     | 3.10-r0.0                                                                      |
| diffutils-dev                     | 3.10-r0.0                                                                      |
| diffutils-doc                     | 3.10-r0.0                                                                      |
| diffutils-locale-bg               | 3.10-r0.0                                                                      |
| diffutils-locale-ca               | 3.10-r0.0                                                                      |
| diffutils-locale-cs               | 3.10-r0.0                                                                      |
| diffutils-locale-da               | 3.10-r0.0                                                                      |
| diffutils-locale-de               | 3.10-r0.0                                                                      |
| diffutils-locale-el               | 3.10-r0.0                                                                      |
| diffutils-locale-eo               | 3.10-r0.0                                                                      |
| diffutils-locale-es               | 3.10-r0.0                                                                      |
| diffutils-locale-fi               | 3.10-r0.0                                                                      |
| diffutils-locale-fr               | 3.10-r0.0                                                                      |
| diffutils-locale-ga               | 3.10-r0.0                                                                      |
| diffutils-locale-gl               | 3.10-r0.0                                                                      |
| diffutils-locale-he               | 3.10-r0.0                                                                      |
| diffutils-locale-hr               | 3.10-r0.0                                                                      |
| diffutils-locale-hu               | 3.10-r0.0                                                                      |
| diffutils-locale-id               | 3.10-r0.0                                                                      |
| diffutils-locale-it               | 3.10-r0.0                                                                      |
| diffutils-locale-ja               | 3.10-r0.0                                                                      |
| diffutils-locale-ka               | 3.10-r0.0                                                                      |
| diffutils-locale-ko               | 3.10-r0.0                                                                      |
| diffutils-locale-lv               | 3.10-r0.0                                                                      |
| diffutils-locale-ms               | 3.10-r0.0                                                                      |
| diffutils-locale-nb               | 3.10-r0.0                                                                      |
| diffutils-locale-nl               | 3.10-r0.0                                                                      |
| diffutils-locale-pl               | 3.10-r0.0                                                                      |
| diffutils-locale-pt               | 3.10-r0.0                                                                      |
| diffutils-locale-pt-br            | 3.10-r0.0                                                                      |
| diffutils-locale-ro               | 3.10-r0.0                                                                      |
| diffutils-locale-ru               | 3.10-r0.0                                                                      |
| diffutils-locale-sr               | 3.10-r0.0                                                                      |
| diffutils-locale-sv               | 3.10-r0.0                                                                      |
| diffutils-locale-tr               | 3.10-r0.0                                                                      |
| diffutils-locale-uk               | 3.10-r0.0                                                                      |
| diffutils-locale-vi               | 3.10-r0.0                                                                      |
| diffutils-locale-zh-cn            | 3.10-r0.0                                                                      |
| diffutils-locale-zh-tw            | 3.10-r0.0                                                                      |
| diffutils-ptest                   | 3.10-r0.0                                                                      |
| diffutils-src                     | 3.10-r0.0                                                                      |
| distrobox                         | 1.8.2.6-r0.0                                                                   |
| distrobox-dbg                     | 1.8.2.6-r0.0                                                                   |
| distrobox-dev                     | 1.8.2.6-r0.0                                                                   |
| distrobox-doc                     | 1.8.2.6-r0.0                                                                   |
| expect                            | 5.45.4-r0.0                                                                    |
| expect-dbg                        | 5.45.4-r0.0                                                                    |
| expect-dev                        | 5.45.4-r0.0                                                                    |
| expect-doc                        | 5.45.4-r0.0                                                                    |
| expect-ptest                      | 5.45.4-r0.0                                                                    |
| expect-src                        | 5.45.4-r0.0                                                                    |
| eza                               | 0.23.5-r0.0                                                                    |
| eza-dbg                           | 0.23.5-r0.0                                                                    |
| eza-dev                           | 0.23.5-r0.0                                                                    |
| fastfetch                         | 2.72.0-r0.0                                                                    |
| fastfetch-dbg                     | 2.72.0-r0.0                                                                    |
| fastfetch-dev                     | 2.72.0-r0.0                                                                    |
| fastfetch-doc                     | 2.72.0-r0.0                                                                    |
| fastfetch-src                     | 2.72.0-r0.0                                                                    |
| fd                                | 10.5.2-r0.0                                                                    |
| fd-dbg                            | 10.5.2-r0.0                                                                    |
| fd-dev                            | 10.5.2-r0.0                                                                    |
| fd-doc                            | 10.5.2-r0.0                                                                    |
| fio                               | 3.36+git0+b2403d413e-r0.0                                                      |
| fio-dbg                           | 3.36+git0+b2403d413e-r0.0                                                      |
| fio-dev                           | 3.36+git0+b2403d413e-r0.0                                                      |
| fio-doc                           | 3.36+git0+b2403d413e-r0.0                                                      |
| fio-src                           | 3.36+git0+b2403d413e-r0.0                                                      |
| fzf                               | 0.76.0-r0.0                                                                    |
| fzf-dbg                           | 0.76.0-r0.0                                                                    |
| fzf-dev                           | 0.76.0-r0.0                                                                    |
| gh                                | 2.108.0-r0.0                                                                   |
| gh-dbg                            | 2.108.0-r0.0                                                                   |
| gh-dev                            | 2.108.0-r0.0                                                                   |
| gh-doc                            | 2.108.0-r0.0                                                                   |
| glibc-binary-localedata-c         | 2.39+git-r0.0                                                                  |
| gnupg                             | 2.4.9-r0.0                                                                     |
| gnupg-dbg                         | 2.4.9-r0.0                                                                     |
| gnupg-dev                         | 2.4.9-r0.0                                                                     |
| gnupg-doc                         | 2.4.9-r0.0                                                                     |
| gnupg-gpg                         | 2.4.9-r0.0                                                                     |
| gnupg-locale-ca                   | 2.4.9-r0.0                                                                     |
| gnupg-locale-cs                   | 2.4.9-r0.0                                                                     |
| gnupg-locale-da                   | 2.4.9-r0.0                                                                     |
| gnupg-locale-de                   | 2.4.9-r0.0                                                                     |
| gnupg-locale-el                   | 2.4.9-r0.0                                                                     |
| gnupg-locale-en+boldquot          | 2.4.9-r0.0                                                                     |
| gnupg-locale-en+quot              | 2.4.9-r0.0                                                                     |
| gnupg-locale-eo                   | 2.4.9-r0.0                                                                     |
| gnupg-locale-es                   | 2.4.9-r0.0                                                                     |
| gnupg-locale-et                   | 2.4.9-r0.0                                                                     |
| gnupg-locale-fi                   | 2.4.9-r0.0                                                                     |
| gnupg-locale-fr                   | 2.4.9-r0.0                                                                     |
| gnupg-locale-gl                   | 2.4.9-r0.0                                                                     |
| gnupg-locale-hu                   | 2.4.9-r0.0                                                                     |
| gnupg-locale-id                   | 2.4.9-r0.0                                                                     |
| gnupg-locale-it                   | 2.4.9-r0.0                                                                     |
| gnupg-locale-ja                   | 2.4.9-r0.0                                                                     |
| gnupg-locale-nb                   | 2.4.9-r0.0                                                                     |
| gnupg-locale-nl                   | 2.4.9-r0.0                                                                     |
| gnupg-locale-pl                   | 2.4.9-r0.0                                                                     |
| gnupg-locale-pt                   | 2.4.9-r0.0                                                                     |
| gnupg-locale-ro                   | 2.4.9-r0.0                                                                     |
| gnupg-locale-ru                   | 2.4.9-r0.0                                                                     |
| gnupg-locale-sk                   | 2.4.9-r0.0                                                                     |
| gnupg-locale-sv                   | 2.4.9-r0.0                                                                     |
| gnupg-locale-tr                   | 2.4.9-r0.0                                                                     |
| gnupg-locale-uk                   | 2.4.9-r0.0                                                                     |
| gnupg-locale-zh-cn                | 2.4.9-r0.0                                                                     |
| gnupg-locale-zh-tw                | 2.4.9-r0.0                                                                     |
| gnupg-src                         | 2.4.9-r0.0                                                                     |
| groff                             | 1.23.0-r0.0                                                                    |
| groff-dbg                         | 1.23.0-r0.0                                                                    |
| groff-dev                         | 1.23.0-r0.0                                                                    |
| groff-doc                         | 1.23.0-r0.0                                                                    |
| groff-src                         | 1.23.0-r0.0                                                                    |
| inetutils                         | 2.5-r0.0                                                                       |
| inetutils-dbg                     | 2.5-r0.0                                                                       |
| inetutils-dev                     | 2.5-r0.0                                                                       |
| inetutils-doc                     | 2.5-r0.0                                                                       |
| inetutils-ftp                     | 2.5-r0.0                                                                       |
| inetutils-ftpd                    | 2.5-r0.0                                                                       |
| inetutils-hostname                | 2.5-r0.0                                                                       |
| inetutils-ifconfig                | 2.5-r0.0                                                                       |
| inetutils-inetd                   | 2.5-r0.0                                                                       |
| inetutils-logger                  | 2.5-r0.0                                                                       |
| inetutils-ping                    | 2.5-r0.0                                                                       |
| inetutils-ping6                   | 2.5-r0.0                                                                       |
| inetutils-src                     | 2.5-r0.0                                                                       |
| inetutils-syslogd                 | 2.5-r0.0                                                                       |
| inetutils-telnet                  | 2.5-r0.0                                                                       |
| inetutils-telnetd                 | 2.5-r0.0                                                                       |
| inetutils-telnetd-dbg             | 2.5-r0.0                                                                       |
| inetutils-tftp                    | 2.5-r0.0                                                                       |
| inetutils-tftpd                   | 2.5-r0.0                                                                       |
| inetutils-tftpd-dbg               | 2.5-r0.0                                                                       |
| inetutils-traceroute              | 2.5-r0.0                                                                       |
| iperf3                            | 3.18-r0.0                                                                      |
| iperf3-dbg                        | 3.18-r0.0                                                                      |
| iperf3-dev                        | 3.18-r0.0                                                                      |
| iperf3-doc                        | 3.18-r0.0                                                                      |
| iperf3-src                        | 3.18-r0.0                                                                      |
| jq                                | 1.7.1-r0.0                                                                     |
| jq-dbg                            | 1.7.1-r0.0                                                                     |
| jq-dev                            | 1.7.1-r0.0                                                                     |
| jq-doc                            | 1.7.1-r0.0                                                                     |
| jq-ptest                          | 1.7.1-r0.0                                                                     |
| jq-src                            | 1.7.1-r0.0                                                                     |
| libaio-dbg                        | 0.3.113-r0.0                                                                   |
| libaio-dev                        | 0.3.113-r0.0                                                                   |
| libaio-src                        | 0.3.113-r0.0                                                                   |
| libaio-staticdev                  | 0.3.113-r0.0                                                                   |
| libaio1                           | 0.3.113-r0.0                                                                   |
| libcrypto3                        | 3.5.9-r0.0                                                                     |
| libform5                          | 6.4-r0.0                                                                       |
| libformw5                         | 6.4-r0.0                                                                       |
| libgdbm-bin                       | 1.23-r0.0                                                                      |
| libgdbm-compat4                   | 1.23-r0.0                                                                      |
| libgdbm-dbg                       | 1.23-r0.0                                                                      |
| libgdbm-dev                       | 1.23-r0.0                                                                      |
| libgdbm-doc                       | 1.23-r0.0                                                                      |
| libgdbm-locale-da                 | 1.23-r0.0                                                                      |
| libgdbm-locale-de                 | 1.23-r0.0                                                                      |
| libgdbm-locale-eo                 | 1.23-r0.0                                                                      |
| libgdbm-locale-es                 | 1.23-r0.0                                                                      |
| libgdbm-locale-fi                 | 1.23-r0.0                                                                      |
| libgdbm-locale-fr                 | 1.23-r0.0                                                                      |
| libgdbm-locale-ja                 | 1.23-r0.0                                                                      |
| libgdbm-locale-pl                 | 1.23-r0.0                                                                      |
| libgdbm-locale-pt-br              | 1.23-r0.0                                                                      |
| libgdbm-locale-ru                 | 1.23-r0.0                                                                      |
| libgdbm-locale-sr                 | 1.23-r0.0                                                                      |
| libgdbm-locale-sv                 | 1.23-r0.0                                                                      |
| libgdbm-locale-uk                 | 1.23-r0.0                                                                      |
| libgdbm-locale-vi                 | 1.23-r0.0                                                                      |
| libgdbm-ptest                     | 1.23-r0.0                                                                      |
| libgdbm-src                       | 1.23-r0.0                                                                      |
| libgdbm6                          | 1.23-r0.0                                                                      |
| libmenu5                          | 6.4-r0.0                                                                       |
| libmenuw5                         | 6.4-r0.0                                                                       |
| libncurses5                       | 6.4-r0.0                                                                       |
| libncursesw5                      | 6.4-r0.0                                                                       |
| libpanel5                         | 6.4-r0.0                                                                       |
| libpanelw5                        | 6.4-r0.0                                                                       |
| libpipeline-dbg                   | 1.5.7-r0.0                                                                     |
| libpipeline-dev                   | 1.5.7-r0.0                                                                     |
| libpipeline-doc                   | 1.5.7-r0.0                                                                     |
| libpipeline-src                   | 1.5.7-r0.0                                                                     |
| libpipeline1                      | 1.5.7-r0.0                                                                     |
| libpython3.12-1.0                 | 3.12.16-r0.0                                                                   |
| libpython3.12-staticdev           | 3.12.16-r0.0                                                                   |
| libsqlite3-0                      | 3.45.3-r0.0                                                                    |
| libsqlite3-dev                    | 3.45.3-r0.0                                                                    |
| libsqlite3-doc                    | 3.45.3-r0.0                                                                    |
| libssl3                           | 3.5.9-r0.0                                                                     |
| libtic5                           | 6.4-r0.0                                                                       |
| libticw5                          | 6.4-r0.0                                                                       |
| libtinfo5                         | 6.4-r0.0                                                                       |
| man-db                            | 2.12.0-r0.0                                                                    |
| man-db-dbg                        | 2.12.0-r0.0                                                                    |
| man-db-dev                        | 2.12.0-r0.0                                                                    |
| man-db-doc                        | 2.12.0-r0.0                                                                    |
| man-db-locale-af                  | 2.12.0-r0.0                                                                    |
| man-db-locale-ast                 | 2.12.0-r0.0                                                                    |
| man-db-locale-be                  | 2.12.0-r0.0                                                                    |
| man-db-locale-bg                  | 2.12.0-r0.0                                                                    |
| man-db-locale-ca                  | 2.12.0-r0.0                                                                    |
| man-db-locale-cs                  | 2.12.0-r0.0                                                                    |
| man-db-locale-da                  | 2.12.0-r0.0                                                                    |
| man-db-locale-de                  | 2.12.0-r0.0                                                                    |
| man-db-locale-el                  | 2.12.0-r0.0                                                                    |
| man-db-locale-eo                  | 2.12.0-r0.0                                                                    |
| man-db-locale-es                  | 2.12.0-r0.0                                                                    |
| man-db-locale-et                  | 2.12.0-r0.0                                                                    |
| man-db-locale-eu                  | 2.12.0-r0.0                                                                    |
| man-db-locale-fi                  | 2.12.0-r0.0                                                                    |
| man-db-locale-fr                  | 2.12.0-r0.0                                                                    |
| man-db-locale-ga                  | 2.12.0-r0.0                                                                    |
| man-db-locale-gl                  | 2.12.0-r0.0                                                                    |
| man-db-locale-hu                  | 2.12.0-r0.0                                                                    |
| man-db-locale-id                  | 2.12.0-r0.0                                                                    |
| man-db-locale-it                  | 2.12.0-r0.0                                                                    |
| man-db-locale-ja                  | 2.12.0-r0.0                                                                    |
| man-db-locale-ka                  | 2.12.0-r0.0                                                                    |
| man-db-locale-ko                  | 2.12.0-r0.0                                                                    |
| man-db-locale-ms                  | 2.12.0-r0.0                                                                    |
| man-db-locale-nb                  | 2.12.0-r0.0                                                                    |
| man-db-locale-nl                  | 2.12.0-r0.0                                                                    |
| man-db-locale-pl                  | 2.12.0-r0.0                                                                    |
| man-db-locale-pt                  | 2.12.0-r0.0                                                                    |
| man-db-locale-pt-br               | 2.12.0-r0.0                                                                    |
| man-db-locale-ro                  | 2.12.0-r0.0                                                                    |
| man-db-locale-ru                  | 2.12.0-r0.0                                                                    |
| man-db-locale-rw                  | 2.12.0-r0.0                                                                    |
| man-db-locale-sk                  | 2.12.0-r0.0                                                                    |
| man-db-locale-sl                  | 2.12.0-r0.0                                                                    |
| man-db-locale-sr                  | 2.12.0-r0.0                                                                    |
| man-db-locale-sv                  | 2.12.0-r0.0                                                                    |
| man-db-locale-tr                  | 2.12.0-r0.0                                                                    |
| man-db-locale-uk                  | 2.12.0-r0.0                                                                    |
| man-db-locale-vi                  | 2.12.0-r0.0                                                                    |
| man-db-locale-zh-cn               | 2.12.0-r0.0                                                                    |
| man-db-locale-zh-tw               | 2.12.0-r0.0                                                                    |
| man-db-src                        | 2.12.0-r0.0                                                                    |
| man-pages                         | 6.06-r0.0                                                                      |
| man-pages-dbg                     | 6.06-r0.0                                                                      |
| man-pages-dev                     | 6.06-r0.0                                                                      |
| momonga-locale                    | 1.0-r0.0                                                                       |
| momonga-locale-dbg                | 1.0-r0.0                                                                       |
| momonga-locale-dev                | 1.0-r0.0                                                                       |
| momonga-recovery                  | 1.0-r2.1                                                                       |
| momonga-recovery-dbg              | 1.0-r2.1                                                                       |
| momonga-recovery-dev              | 1.0-r2.1                                                                       |
| momonga-recovery-doc              | 1.0-r2.1                                                                       |
| mtr                               | 0.95-r0.0                                                                      |
| mtr-bash-completions              | 0.95-r0.0                                                                      |
| mtr-dbg                           | 0.95-r0.0                                                                      |
| mtr-dev                           | 0.95-r0.0                                                                      |
| mtr-doc                           | 0.95-r0.0                                                                      |
| mtr-src                           | 0.95-r0.0                                                                      |
| nano                              | 7.2-r0.0                                                                       |
| nano-dbg                          | 7.2-r0.0                                                                       |
| nano-dev                          | 7.2-r0.0                                                                       |
| nano-doc                          | 7.2-r0.0                                                                       |
| nano-locale-bg                    | 7.2-r0.0                                                                       |
| nano-locale-ca                    | 7.2-r0.0                                                                       |
| nano-locale-cs                    | 7.2-r0.0                                                                       |
| nano-locale-da                    | 7.2-r0.0                                                                       |
| nano-locale-de                    | 7.2-r0.0                                                                       |
| nano-locale-eo                    | 7.2-r0.0                                                                       |
| nano-locale-es                    | 7.2-r0.0                                                                       |
| nano-locale-eu                    | 7.2-r0.0                                                                       |
| nano-locale-fi                    | 7.2-r0.0                                                                       |
| nano-locale-fr                    | 7.2-r0.0                                                                       |
| nano-locale-ga                    | 7.2-r0.0                                                                       |
| nano-locale-gl                    | 7.2-r0.0                                                                       |
| nano-locale-hr                    | 7.2-r0.0                                                                       |
| nano-locale-hu                    | 7.2-r0.0                                                                       |
| nano-locale-id                    | 7.2-r0.0                                                                       |
| nano-locale-is                    | 7.2-r0.0                                                                       |
| nano-locale-it                    | 7.2-r0.0                                                                       |
| nano-locale-ja                    | 7.2-r0.0                                                                       |
| nano-locale-ka                    | 7.2-r0.0                                                                       |
| nano-locale-ko                    | 7.2-r0.0                                                                       |
| nano-locale-ms                    | 7.2-r0.0                                                                       |
| nano-locale-nb                    | 7.2-r0.0                                                                       |
| nano-locale-nl                    | 7.2-r0.0                                                                       |
| nano-locale-pl                    | 7.2-r0.0                                                                       |
| nano-locale-pt                    | 7.2-r0.0                                                                       |
| nano-locale-pt-br                 | 7.2-r0.0                                                                       |
| nano-locale-ro                    | 7.2-r0.0                                                                       |
| nano-locale-ru                    | 7.2-r0.0                                                                       |
| nano-locale-sk                    | 7.2-r0.0                                                                       |
| nano-locale-sl                    | 7.2-r0.0                                                                       |
| nano-locale-sq                    | 7.2-r0.0                                                                       |
| nano-locale-sr                    | 7.2-r0.0                                                                       |
| nano-locale-sv                    | 7.2-r0.0                                                                       |
| nano-locale-tr                    | 7.2-r0.0                                                                       |
| nano-locale-uk                    | 7.2-r0.0                                                                       |
| nano-locale-vi                    | 7.2-r0.0                                                                       |
| nano-locale-zh-cn                 | 7.2-r0.0                                                                       |
| nano-locale-zh-tw                 | 7.2-r0.0                                                                       |
| nano-src                          | 7.2-r0.0                                                                       |
| ncdu                              | 1.22-r0.0                                                                      |
| ncdu-dbg                          | 1.22-r0.0                                                                      |
| ncdu-dev                          | 1.22-r0.0                                                                      |
| ncdu-doc                          | 1.22-r0.0                                                                      |
| ncdu-src                          | 1.22-r0.0                                                                      |
| ncurses                           | 6.4-r0.0                                                                       |
| ncurses-dbg                       | 6.4-r0.0                                                                       |
| ncurses-dev                       | 6.4-r0.0                                                                       |
| ncurses-doc                       | 6.4-r0.0                                                                       |
| ncurses-src                       | 6.4-r0.0                                                                       |
| ncurses-staticdev                 | 6.4-r0.0                                                                       |
| ncurses-terminfo                  | 6.4-r0.0                                                                       |
| ncurses-terminfo-base             | 6.4-r0.0                                                                       |
| ncurses-tools                     | 6.4-r0.0                                                                       |
| neofetch                          | 7.1.0-r3.0                                                                     |
| neofetch-dbg                      | 7.1.0-r3.0                                                                     |
| neofetch-dev                      | 7.1.0-r3.0                                                                     |
| neovim                            | 0.13.0-r0.0                                                                    |
| neovim-dbg                        | 0.13.0-r0.0                                                                    |
| neovim-dev                        | 0.13.0-r0.0                                                                    |
| neovim-doc                        | 0.13.0-r0.0                                                                    |
| nmap                              | 7.80-r0.0                                                                      |
| nmap-dbg                          | 7.80-r0.0                                                                      |
| nmap-dev                          | 7.80-r0.0                                                                      |
| nmap-doc                          | 7.80-r0.0                                                                      |
| nodejs24                          | 24.24.0-r0.0                                                                   |
| nodejs24-dbg                      | 24.24.0-r0.0                                                                   |
| nodejs24-dev                      | 24.24.0-r0.0                                                                   |
| nodejs24-doc                      | 24.24.0-r0.0                                                                   |
| nsight-compute-cli                | 2022.3.0.22+1-r0.0                                                             |
| nsight-compute-cli-dbg            | 2022.3.0.22+1-r0.0                                                             |
| nsight-compute-cli-dev            | 2022.3.0.22+1-r0.0                                                             |
| nsight-systems-cli                | 2022.5.2.171+32559007v0-r1.0                                                   |
| nsight-systems-cli-dbg            | 2022.5.2.171+32559007v0-r1.0                                                   |
| nsight-systems-cli-dev            | 2022.5.2.171+32559007v0-r1.0                                                   |
| nsight-systems-cli-qdstrmimporter | 2022.5.2.171+32559007v0-r1.0                                                   |
| openssl                           | 3.5.9-r0.0                                                                     |
| openssl-bin                       | 3.5.9-r0.0                                                                     |
| openssl-conf                      | 3.5.9-r0.0                                                                     |
| openssl-dbg                       | 3.5.9-r0.0                                                                     |
| openssl-dev                       | 3.5.9-r0.0                                                                     |
| openssl-engines                   | 3.5.9-r0.0                                                                     |
| openssl-misc                      | 3.5.9-r0.0                                                                     |
| openssl-ossl-module-legacy        | 3.5.9-r0.0                                                                     |
| openssl-ptest                     | 3.5.9-r0.0                                                                     |
| openssl-src                       | 3.5.9-r0.0                                                                     |
| openssl-staticdev                 | 3.5.9-r0.0                                                                     |
| parallel                          | 20261122-r0.0                                                                  |
| parallel-dbg                      | 20261122-r0.0                                                                  |
| parallel-dev                      | 20261122-r0.0                                                                  |
| parallel-doc                      | 20261122-r0.0                                                                  |
| ptest-runner                      | 2.5.1-r0.0                                                                     |
| ptest-runner-dbg                  | 2.5.1-r0.0                                                                     |
| ptest-runner-dev                  | 2.5.1-r0.0                                                                     |
| ptest-runner-src                  | 2.5.1-r0.0                                                                     |
| python3-2to3                      | 3.12.16-r0.0                                                                   |
| python3-asyncio                   | 3.12.16-r0.0                                                                   |
| python3-audio                     | 3.12.16-r0.0                                                                   |
| python3-cgitb                     | 3.12.16-r0.0                                                                   |
| python3-codecs                    | 3.12.16-r0.0                                                                   |
| python3-compile                   | 3.12.16-r0.0                                                                   |
| python3-compression               | 3.12.16-r0.0                                                                   |
| python3-core                      | 3.12.16-r0.0                                                                   |
| python3-crypt                     | 3.12.16-r0.0                                                                   |
| python3-ctypes                    | 3.12.16-r0.0                                                                   |
| python3-curses                    | 3.12.16-r0.0                                                                   |
| python3-datetime                  | 3.12.16-r0.0                                                                   |
| python3-db                        | 3.12.16-r0.0                                                                   |
| python3-dbg                       | 3.12.16-r0.0                                                                   |
| python3-debugger                  | 3.12.16-r0.0                                                                   |
| python3-dev                       | 3.12.16-r0.0                                                                   |
| python3-difflib                   | 3.12.16-r0.0                                                                   |
| python3-distro                    | 1.9.0-r0.0                                                                     |
| python3-distro-dbg                | 1.9.0-r0.0                                                                     |
| python3-distro-dev                | 1.9.0-r0.0                                                                     |
| python3-doc                       | 3.12.16-r0.0                                                                   |
| python3-doctest                   | 3.12.16-r0.0                                                                   |
| python3-email                     | 3.12.16-r0.0                                                                   |
| python3-ensurepip                 | 3.12.16-r0.0                                                                   |
| python3-fcntl                     | 3.12.16-r0.0                                                                   |
| python3-gdbm                      | 3.12.16-r0.0                                                                   |
| python3-html                      | 3.12.16-r0.0                                                                   |
| python3-idle                      | 3.12.16-r0.0                                                                   |
| python3-image                     | 3.12.16-r0.0                                                                   |
| python3-io                        | 3.12.16-r0.0                                                                   |
| python3-jetson-stats              | 7.3.0-r0.0                                                                     |
| python3-jetson-stats-dbg          | 7.3.0-r0.0                                                                     |
| python3-jetson-stats-dev          | 7.3.0-r0.0                                                                     |
| python3-json                      | 3.12.16-r0.0                                                                   |
| python3-logging                   | 3.12.16-r0.0                                                                   |
| python3-mailbox                   | 3.12.16-r0.0                                                                   |
| python3-math                      | 3.12.16-r0.0                                                                   |
| python3-mime                      | 3.12.16-r0.0                                                                   |
| python3-misc                      | 3.12.16-r0.0                                                                   |
| python3-mmap                      | 3.12.16-r0.0                                                                   |
| python3-modules                   | 3.12.16-r0.0                                                                   |
| python3-multiprocessing           | 3.12.16-r0.0                                                                   |
| python3-netclient                 | 3.12.16-r0.0                                                                   |
| python3-netserver                 | 3.12.16-r0.0                                                                   |
| python3-numbers                   | 3.12.16-r0.0                                                                   |
| python3-numpy                     | 1.26.4-r0.0                                                                    |
| python3-numpy-dbg                 | 1.26.4-r0.0                                                                    |
| python3-numpy-dev                 | 1.26.4-r0.0                                                                    |
| python3-numpy-ptest               | 1.26.4-r0.0                                                                    |
| python3-numpy-src                 | 1.26.4-r0.0                                                                    |
| python3-numpy-staticdev           | 1.26.4-r0.0                                                                    |
| python3-nvidia-ml-py              | 13.620.70-r1.0                                                                 |
| python3-nvidia-ml-py-dbg          | 13.620.70-r1.0                                                                 |
| python3-nvidia-ml-py-dev          | 13.620.70-r1.0                                                                 |
| python3-onnx                      | 1.16.2-r0.0                                                                    |
| python3-onnx-dbg                  | 1.16.2-r0.0                                                                    |
| python3-onnx-dev                  | 1.16.2-r0.0                                                                    |
| python3-onnx-graphsurgeon         | 0.5.8-r0.0                                                                     |
| python3-onnx-graphsurgeon-dbg     | 0.5.8-r0.0                                                                     |
| python3-onnx-graphsurgeon-dev     | 0.5.8-r0.0                                                                     |
| python3-onnx-src                  | 1.16.2-r0.0                                                                    |
| python3-pickle                    | 3.12.16-r0.0                                                                   |
| python3-pkgutil                   | 3.12.16-r0.0                                                                   |
| python3-plistlib                  | 3.12.16-r0.0                                                                   |
| python3-polygraphy                | 0.43.1-r1.0                                                                    |
| python3-polygraphy-dbg            | 0.43.1-r1.0                                                                    |
| python3-polygraphy-dev            | 0.43.1-r1.0                                                                    |
| python3-pprint                    | 3.12.16-r0.0                                                                   |
| python3-profile                   | 3.12.16-r0.0                                                                   |
| python3-ptest                     | 3.12.16-r0.0                                                                   |
| python3-pydoc                     | 3.12.16-r0.0                                                                   |
| python3-resource                  | 3.12.16-r0.0                                                                   |
| python3-shell                     | 3.12.16-r0.0                                                                   |
| python3-smbus2                    | 0.4.3-r0.0                                                                     |
| python3-smbus2-dbg                | 0.4.3-r0.0                                                                     |
| python3-smbus2-dev                | 0.4.3-r0.0                                                                     |
| python3-sqlite3                   | 3.12.16-r0.0                                                                   |
| python3-src                       | 3.12.16-r0.0                                                                   |
| python3-statistics                | 3.12.16-r0.0                                                                   |
| python3-stringold                 | 3.12.16-r0.0                                                                   |
| python3-syslog                    | 3.12.16-r0.0                                                                   |
| python3-tensorrt                  | 8.5.2-r0.0                                                                     |
| python3-tensorrt-dbg              | 8.5.2-r0.0                                                                     |
| python3-tensorrt-dev              | 8.5.2-r0.0                                                                     |
| python3-tensorrt-src              | 8.5.2-r0.0                                                                     |
| python3-terminal                  | 3.12.16-r0.0                                                                   |
| python3-tests                     | 3.12.16-r0.0                                                                   |
| python3-threading                 | 3.12.16-r0.0                                                                   |
| python3-tkinter                   | 3.12.16-r0.0                                                                   |
| python3-tomllib                   | 3.12.16-r0.0                                                                   |
| python3-turtle                    | 3.12.16-r0.0                                                                   |
| python3-unittest                  | 3.12.16-r0.0                                                                   |
| python3-unixadmin                 | 3.12.16-r0.0                                                                   |
| python3-venv                      | 3.12.16-r0.0                                                                   |
| python3-xml                       | 3.12.16-r0.0                                                                   |
| python3-xmlrpc                    | 3.12.16-r0.0                                                                   |
| python3-zipapp                    | 3.12.16-r0.0                                                                   |
| python3-zoneinfo                  | 3.12.16-r0.0                                                                   |
| rclone                            | 1.76.1-r0.0                                                                    |
| rclone-dbg                        | 1.76.1-r0.0                                                                    |
| rclone-dev                        | 1.76.1-r0.0                                                                    |
| rclone-doc                        | 1.76.1-r0.0                                                                    |
| sqlite3                           | 3.45.3-r0.0                                                                    |
| sqlite3-dbg                       | 3.45.3-r0.0                                                                    |
| sqlite3-src                       | 3.45.3-r0.0                                                                    |
| sysstat                           | 12.7.5-r1.0                                                                    |
| sysstat-dbg                       | 12.7.5-r1.0                                                                    |
| sysstat-dev                       | 12.7.5-r1.0                                                                    |
| sysstat-doc                       | 12.7.5-r1.0                                                                    |
| sysstat-locale-af                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-be                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-cs                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-da                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-de                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-eo                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-es                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-eu                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-fi                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-fr                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-fur                | 12.7.5-r1.0                                                                    |
| sysstat-locale-gl                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-hr                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-hu                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-id                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-it                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-ja                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-ka                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-ko                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-ky                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-lv                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-mt                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-nb                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-nl                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-nn                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-pl                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-pt                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-pt-br              | 12.7.5-r1.0                                                                    |
| sysstat-locale-ro                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-ru                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-sk                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-sr                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-sv                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-tr                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-uk                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-vi                 | 12.7.5-r1.0                                                                    |
| sysstat-locale-zh-cn              | 12.7.5-r1.0                                                                    |
| sysstat-locale-zh-tw              | 12.7.5-r1.0                                                                    |
| sysstat-src                       | 12.7.5-r1.0                                                                    |
| tcpdump                           | 4.99.4-r0.0                                                                    |
| tcpdump-dbg                       | 4.99.4-r0.0                                                                    |
| tcpdump-dev                       | 4.99.4-r0.0                                                                    |
| tcpdump-doc                       | 4.99.4-r0.0                                                                    |
| tcpdump-ptest                     | 4.99.4-r0.0                                                                    |
| tcpdump-src                       | 4.99.4-r0.0                                                                    |
| tegra-nvpmodel                    | 35.6.4-r0.0                                                                    |
| tegra-nvpmodel-base               | 35.6.4+20260126234748-r1.0                                                     |
| tegra-nvpmodel-base-dbg           | 35.6.4+20260126234748-r1.0                                                     |
| tegra-nvpmodel-base-dev           | 35.6.4+20260126234748-r1.0                                                     |
| tegra-nvpmodel-dbg                | 35.6.4-r0.0                                                                    |
| tegra-nvpmodel-dev                | 35.6.4-r0.0                                                                    |
| tegra-nvpower                     | 35.6.4+20260126234748-r0.0                                                     |
| tegra-nvpower-dbg                 | 35.6.4+20260126234748-r0.0                                                     |
| tegra-nvpower-dev                 | 35.6.4+20260126234748-r0.0                                                     |
| tegra-tools                       | 35.6.4+20260126234748-r0.0                                                     |
| tegra-tools-jetson-clocks         | 35.6.4+20260126234748-r0.0                                                     |
| tegra-tools-tegrastats            | 35.6.4+20260126234748-r0.0                                                     |
| tensorrt-trtexec-prebuilt         | 8.5.2+1-r0.0                                                                   |
| tensorrt-trtexec-prebuilt-dbg     | 8.5.2+1-r0.0                                                                   |
| tensorrt-trtexec-prebuilt-dev     | 8.5.2+1-r0.0                                                                   |
| termshark                         | 2.4.0-r0.0                                                                     |
| termshark-dbg                     | 2.4.0-r0.0                                                                     |
| termshark-dev                     | 2.4.0-r0.0                                                                     |
| ufw                               | 0.36.1-r0.0                                                                    |
| ufw-dbg                           | 0.36.1-r0.0                                                                    |
| ufw-dev                           | 0.36.1-r0.0                                                                    |
| ufw-doc                           | 0.36.1-r0.0                                                                    |
| yq                                | 4.30.8+gitdd6cf3df146f3e2c0f8c765a6ef9e35780ad8cc10+dd6cf3df14_daf2830f27-r0.0 |
| yq-dbg                            | 4.30.8+gitdd6cf3df146f3e2c0f8c765a6ef9e35780ad8cc10+dd6cf3df14_daf2830f27-r0.0 |
| yq-dev                            | 4.30.8+gitdd6cf3df146f3e2c0f8c765a6ef9e35780ad8cc10+dd6cf3df14_daf2830f27-r0.0 |
| yq-ptest                          | 4.30.8+gitdd6cf3df146f3e2c0f8c765a6ef9e35780ad8cc10+dd6cf3df14_daf2830f27-r0.0 |
| yq-staticdev                      | 4.30.8+gitdd6cf3df146f3e2c0f8c765a6ef9e35780ad8cc10+dd6cf3df14_daf2830f27-r0.0 |
| zsh                               | 5.8-r0.2.0                                                                     |
| zsh-dbg                           | 5.8-r0.2.0                                                                     |
| zsh-dev                           | 5.8-r0.2.0                                                                     |
| zsh-doc                           | 5.8-r0.2.0                                                                     |
| zsh-src                           | 5.8-r0.2.0                                                                     |
