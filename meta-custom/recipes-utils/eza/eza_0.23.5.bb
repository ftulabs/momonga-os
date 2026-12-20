SUMMARY = "A modern, maintained replacement for ls"
PR = "r0"
HOMEPAGE = "https://eza.rocks/"
LICENSE = "EUPL-1.2"
LIC_FILES_CHKSUM = "file://${WORKDIR}/eza-${PV}-LICENSE.txt;md5=41fa1e32337666d37d19786aebbf3923"

SRC_URI = " \
    https://github.com/eza-community/eza/releases/download/v${PV}/eza_aarch64-unknown-linux-gnu.tar.gz;name=arm64 \
    https://raw.githubusercontent.com/eza-community/eza/v${PV}/LICENSE.txt;name=license;downloadfilename=eza-${PV}-LICENSE.txt \
"
SRC_URI[arm64.sha256sum] = "40b87ae8628aa2ff0f0d2dc24ab52f689631366385c3da630bae745671fd71ec"
SRC_URI[license.sha256sum] = "57fb42fbcd0b037ce528ed8f72f1ec095d67bc6825ecf1448ff39be1fe68a4b4"

S = "${WORKDIR}"

COMPATIBLE_HOST = "aarch64.*-linux"

do_configure[noexec] = "1"
do_compile[noexec] = "1"

do_install() {
    install -D -m 0755 ${WORKDIR}/eza ${D}${bindir}/eza
    install -D -m 0644 ${WORKDIR}/eza-${PV}-LICENSE.txt ${D}${datadir}/licenses/${PN}/LICENSE.txt
}

INHIBIT_PACKAGE_STRIP = "1"
INHIBIT_PACKAGE_DEBUG_SPLIT = "1"
INSANE_SKIP:${PN} += "already-stripped"

FILES:${PN} += "${datadir}/licenses/${PN}/LICENSE.txt"
