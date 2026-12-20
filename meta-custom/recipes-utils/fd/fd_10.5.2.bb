SUMMARY = "Simple, fast and user-friendly alternative to find"
PR = "r0"
HOMEPAGE = "https://github.com/sharkdp/fd"
LICENSE = "Apache-2.0 & MIT"
LIC_FILES_CHKSUM = " \
    file://${S}/LICENSE-APACHE;md5=35be2e0efac68ea4480eac769e7618a2 \
    file://${S}/LICENSE-MIT;md5=96713c739748a44f86272791c89ce344 \
"

SRC_URI = "https://github.com/sharkdp/fd/releases/download/v${PV}/fd-v${PV}-aarch64-unknown-linux-gnu.tar.gz;name=arm64"
SRC_URI[arm64.sha256sum] = "4b144f38bd7352cd4c95020b58e8e575476e60edcdf1dc5e0733e3d01efba6dd"

S = "${WORKDIR}/fd-v${PV}-aarch64-unknown-linux-gnu"

COMPATIBLE_HOST = "aarch64.*-linux"

do_configure[noexec] = "1"
do_compile[noexec] = "1"

do_install() {
    install -D -m 0755 ${S}/fd ${D}${bindir}/fd
    install -D -m 0644 ${S}/fd.1 ${D}${mandir}/man1/fd.1
    install -D -m 0644 ${S}/LICENSE-APACHE ${D}${datadir}/licenses/${PN}/LICENSE-APACHE
    install -D -m 0644 ${S}/LICENSE-MIT ${D}${datadir}/licenses/${PN}/LICENSE-MIT
    install -D -m 0644 ${S}/autocomplete/fd.bash ${D}${datadir}/bash-completion/completions/fd
    install -D -m 0644 ${S}/autocomplete/fd.fish ${D}${datadir}/fish/vendor_completions.d/fd.fish
    install -D -m 0644 ${S}/autocomplete/_fd ${D}${datadir}/zsh/site-functions/_fd
}

INHIBIT_PACKAGE_STRIP = "1"
INHIBIT_PACKAGE_DEBUG_SPLIT = "1"
INSANE_SKIP:${PN} += "already-stripped"

FILES:${PN} += " \
    ${datadir}/licenses/${PN}/LICENSE-APACHE \
    ${datadir}/licenses/${PN}/LICENSE-MIT \
    ${datadir}/bash-completion/completions/fd \
    ${datadir}/fish/vendor_completions.d/fd.fish \
    ${datadir}/zsh/site-functions/_fd \
"
