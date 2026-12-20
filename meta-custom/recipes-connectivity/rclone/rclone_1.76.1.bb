SUMMARY = "Rsync for cloud storage"
PR = "r0"
HOMEPAGE = "https://rclone.org/"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://${WORKDIR}/rclone-${PV}-COPYING;md5=bed161b82a1ecab65ff7ba3c3b960439"

SRC_URI = " \
    https://github.com/rclone/rclone/releases/download/v${PV}/rclone-v${PV}-linux-arm64.zip;name=arm64 \
    https://raw.githubusercontent.com/rclone/rclone/v${PV}/COPYING;name=license;downloadfilename=rclone-${PV}-COPYING \
"
SRC_URI[arm64.sha256sum] = "3eef4b7ed3f71f9d8c37ab63939caafb35f61441819bb91c53b4ce5c1181c698"
SRC_URI[license.sha256sum] = "8cd2e9e750b90a04b7d82dbbca3930c696ae0309d7c10464f90a44f45754cd04"

S = "${WORKDIR}/rclone-v${PV}-linux-arm64"

COMPATIBLE_HOST = "aarch64.*-linux"

do_configure[noexec] = "1"
do_compile[noexec] = "1"

do_install() {
    install -D -m 0755 ${S}/rclone ${D}${bindir}/rclone
    install -D -m 0644 ${S}/rclone.1 ${D}${mandir}/man1/rclone.1
    install -D -m 0644 ${WORKDIR}/rclone-${PV}-COPYING ${D}${datadir}/licenses/${PN}/COPYING
}

INHIBIT_PACKAGE_STRIP = "1"
INHIBIT_PACKAGE_DEBUG_SPLIT = "1"
INSANE_SKIP:${PN} += "already-stripped"

FILES:${PN} += "${datadir}/licenses/${PN}/COPYING"
