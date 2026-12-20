SUMMARY = "GNU Parallel shell tool for executing jobs in parallel"
PR = "r0"
HOMEPAGE = "https://www.gnu.org/software/parallel/"
LICENSE = "GPL-3.0-or-later"
LIC_FILES_CHKSUM = "file://LICENSES/GPL-3.0-or-later.txt;md5=8da5784ab1c72e63ac74971f88658166"

SRC_URI = "https://ftpmirror.gnu.org/gnu/parallel/parallel-${PV}.tar.bz2"
SRC_URI[sha256sum] = "95d3f68a482561c68fbc1a136b7e10098b7068493451b53380b322388403aa6f"

RDEPENDS:${PN} = "perl"

do_configure[noexec] = "1"
do_compile[noexec] = "1"

do_install() {
    for bin in parallel sem sql niceload parcat parsort parset; do
        install -D -m 0755 ${S}/src/${bin} ${D}${bindir}/${bin}
    done
    for man in ${S}/src/*.1; do
        install -D -m 0644 "${man}" "${D}${mandir}/man1/$(basename "${man}")"
    done
    for man in ${S}/src/*.7; do
        install -D -m 0644 "${man}" "${D}${mandir}/man7/$(basename "${man}")"
    done
    install -D -m 0644 ${S}/LICENSES/GPL-3.0-or-later.txt ${D}${datadir}/licenses/${PN}/GPL-3.0-or-later.txt
}

FILES:${PN} += "${datadir}/licenses/${PN}/GPL-3.0-or-later.txt"
