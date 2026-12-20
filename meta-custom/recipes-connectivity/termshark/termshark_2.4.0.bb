SUMMARY = "Terminal UI for tshark, inspired by Wireshark"
PR = "r0"
HOMEPAGE = "https://termshark.io/"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://${WORKDIR}/termshark-${PV}-LICENSE;md5=078881bfb263eb2e92e6c338186db5d7"

SRC_URI = " \
    https://github.com/gcla/termshark/releases/download/v${PV}/termshark_${PV}_linux_arm64.tar.gz;name=arm64 \
    https://raw.githubusercontent.com/gcla/termshark/v${PV}/LICENSE;name=license;downloadfilename=termshark-${PV}-LICENSE \
"
SRC_URI[arm64.sha256sum] = "6dc3003a48291c463f057d0151727e0d21e295d804f082f3d35d72fd94d0a56e"
SRC_URI[license.sha256sum] = "e96db14e21841660831e2964551da502438c1d1942cb70ab362792e8b977bbf5"

S = "${WORKDIR}/termshark_${PV}_linux_arm64"

COMPATIBLE_HOST = "aarch64.*-linux"

do_configure[noexec] = "1"
do_compile[noexec] = "1"

do_install() {
    install -D -m 0755 ${S}/termshark ${D}${bindir}/termshark
    install -D -m 0644 ${WORKDIR}/termshark-${PV}-LICENSE ${D}${datadir}/licenses/${PN}/LICENSE
}

INHIBIT_PACKAGE_STRIP = "1"
INHIBIT_PACKAGE_DEBUG_SPLIT = "1"
INSANE_SKIP:${PN} += "already-stripped"

FILES:${PN} += "${datadir}/licenses/${PN}/LICENSE"
