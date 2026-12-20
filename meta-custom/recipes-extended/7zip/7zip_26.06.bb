SUMMARY = "7-Zip file archiver with a high compression ratio"
PR = "r0"
HOMEPAGE = "https://www.7-zip.org/"
LICENSE = "LGPL-2.1-or-later & BSD-3-Clause & unRAR"
LIC_FILES_CHKSUM = "file://${S}/License.txt;md5=866965fdc7fa3c9042434cac49b4fa25"

SRC_URI = "https://github.com/ip7z/7zip/releases/download/${PV}/7z${@d.getVar('PV').replace('.', '')}-linux-arm64.tar.xz;name=arm64"
SRC_URI[arm64.sha256sum] = "edcc408aacce77da5223728f2eceb5e9f6dc713b8a9df934ad21e2a7f7560627"

S = "${WORKDIR}"

COMPATIBLE_HOST = "aarch64.*-linux"

do_configure[noexec] = "1"
do_compile[noexec] = "1"

do_install() {
    install -D -m 0755 ${S}/7zz ${D}${bindir}/7zz
    install -D -m 0755 ${S}/7zzs ${D}${bindir}/7zzs
    ln -sf 7zz ${D}${bindir}/7z
    install -D -m 0644 ${S}/License.txt ${D}${datadir}/licenses/${PN}/License.txt
}

INHIBIT_PACKAGE_STRIP = "1"
INHIBIT_PACKAGE_DEBUG_SPLIT = "1"
INSANE_SKIP:${PN} += "already-stripped"

FILES:${PN} += "${datadir}/licenses/${PN}/License.txt"
