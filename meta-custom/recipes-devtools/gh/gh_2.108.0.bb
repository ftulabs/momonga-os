SUMMARY = "GitHub's official command line tool"
PR = "r0"
HOMEPAGE = "https://cli.github.com/"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://${S}/LICENSE;md5=5b6e7472988e8bc9eae127156113e555"

SRC_URI = "https://github.com/cli/cli/releases/download/v${PV}/gh_${PV}_linux_arm64.tar.gz;name=arm64"
SRC_URI[arm64.sha256sum] = "46bb1b078dc84ce817b6a14dc1eeb3e1d7c7e6c16f61a84b73ed8a2f4466df02"

S = "${WORKDIR}/gh_${PV}_linux_arm64"

COMPATIBLE_HOST = "aarch64.*-linux"

do_configure[noexec] = "1"
do_compile[noexec] = "1"

do_install() {
    install -D -m 0755 ${S}/bin/gh ${D}${bindir}/gh
    if [ -d ${S}/share/man ]; then
        install -d ${D}${mandir}
        cp -a ${S}/share/man/. ${D}${mandir}/
        chown -R root:root ${D}${mandir}
    fi
    install -D -m 0644 ${S}/LICENSE ${D}${datadir}/licenses/${PN}/LICENSE
}

INHIBIT_PACKAGE_STRIP = "1"
INHIBIT_PACKAGE_DEBUG_SPLIT = "1"
INSANE_SKIP:${PN} += "already-stripped"

FILES:${PN} += "${datadir}/licenses/${PN}/LICENSE"
