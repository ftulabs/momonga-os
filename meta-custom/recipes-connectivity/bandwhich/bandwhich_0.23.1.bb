SUMMARY = "Terminal bandwidth utilization tool"
PR = "r0"
HOMEPAGE = "https://github.com/imsnif/bandwhich"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://${WORKDIR}/bandwhich-${PV}-LICENSE.md;md5=95aab40b1eeb61996845f2c1132b86d9"

SRC_URI = " \
    https://github.com/imsnif/bandwhich/releases/download/v${PV}/bandwhich-v${PV}-aarch64-unknown-linux-musl.tar.gz;name=arm64 \
    https://raw.githubusercontent.com/imsnif/bandwhich/v${PV}/LICENSE.md;name=license;downloadfilename=bandwhich-${PV}-LICENSE.md \
"
SRC_URI[arm64.sha256sum] = "6bbf084e5280a1a10833b8f466728ff428a7d637282c0487d6fcda0c4781357a"
SRC_URI[license.sha256sum] = "9b26448cb1b5f1c3626d1f32acca734729cb693af722ecc34a7a330d35a95924"

S = "${WORKDIR}"

COMPATIBLE_HOST = "aarch64.*-linux"

do_configure[noexec] = "1"
do_compile[noexec] = "1"

do_install() {
    install -D -m 0755 ${WORKDIR}/bandwhich ${D}${bindir}/bandwhich
    install -D -m 0644 ${WORKDIR}/assets/bandwhich.1 ${D}${mandir}/man1/bandwhich.1
    install -D -m 0644 ${WORKDIR}/assets/bandwhich.bash ${D}${datadir}/bash-completion/completions/bandwhich
    install -D -m 0644 ${WORKDIR}/assets/bandwhich.fish ${D}${datadir}/fish/vendor_completions.d/bandwhich.fish
    install -D -m 0644 ${WORKDIR}/assets/_bandwhich ${D}${datadir}/zsh/site-functions/_bandwhich
    install -D -m 0644 ${WORKDIR}/bandwhich-${PV}-LICENSE.md ${D}${datadir}/licenses/${PN}/LICENSE.md
}

INHIBIT_PACKAGE_STRIP = "1"
INHIBIT_PACKAGE_DEBUG_SPLIT = "1"
INSANE_SKIP:${PN} += "already-stripped"

FILES:${PN} += " \
    ${datadir}/licenses/${PN}/LICENSE.md \
    ${datadir}/bash-completion/completions/bandwhich \
    ${datadir}/fish/vendor_completions.d/bandwhich.fish \
    ${datadir}/zsh/site-functions/_bandwhich \
"
