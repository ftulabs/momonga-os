SUMMARY = "Cloudflare Tunnel client"
HOMEPAGE = "https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/"
LICENSE = "CLOSED"

SRC_URI = "https://github.com/cloudflare/cloudflared/releases/download/${PV}/cloudflared-linux-arm64;name=cloudflared"
SRC_URI[cloudflared.sha256sum] = "113022beb797eb4bb1fa4a32f451aac7ea013dbfad1a55ee22b59c424bf2d373"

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
