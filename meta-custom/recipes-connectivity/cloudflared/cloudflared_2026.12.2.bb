SUMMARY = "Cloudflare Tunnel client"
HOMEPAGE = "https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/"
LICENSE = "CLOSED"

SRC_URI = "https://github.com/cloudflare/cloudflared/releases/download/${PV}/cloudflared-linux-arm64;name=cloudflared"
SRC_URI[cloudflared.sha256sum] = "4dcab96c353485a9b7f3919c2762f2875560553469460c821a696b6f16e2d947"

S = "${WORKDIR}"

INHIBIT_PACKAGE_STRIP = "1"
INHIBIT_PACKAGE_DEBUG_SPLIT = "1"
INSANE_SKIP:${PN} += "already-stripped"

do_compile() {
    :
}

do_install() {
    install -D -m 0755 ${WORKDIR}/cloudflared-linux-arm64 ${D}${bindir}/cloudflared
}

FILES:${PN} = "${bindir}/cloudflared"
COMPATIBLE_HOST = "aarch64.*-linux"
