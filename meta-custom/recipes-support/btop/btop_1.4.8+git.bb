SUMMARY = "Resource monitor with NVIDIA Jetson/Tegra GPU support"
DESCRIPTION = "A monitor of resources with Momonga fork support for NVIDIA Tegra GPUs."
HOMEPAGE = "https://github.com/ftulabs/momonga-btop"
LICENSE = "Apache-2.0"
LIC_FILES_CHKSUM = "file://LICENSE;md5=3b83ef96387f14655fc854ddc3c6bd57"
SECTION = "console/utils"

SRC_URI = " \
    git://github.com/ftulabs/momonga-btop.git;protocol=https;branch=main \
    file://0001-cmake-allow-missing-ranges-to.patch \
"
SRCREV = "3f0f143b3a4d0812f75dc59fef48a43545c7d74b"

S = "${WORKDIR}/git"

inherit cmake

EXTRA_OECMAKE += "-DBUILD_TESTING=OFF"

FILES:${PN} += " \
    ${datadir}/icons \
    ${datadir}/icons/hicolor \
    ${datadir}/icons/hicolor/48x48 \
    ${datadir}/icons/hicolor/scalable \
    ${datadir}/icons/hicolor/48x48/apps \
    ${datadir}/icons/hicolor/48x48/apps/btop.png \
    ${datadir}/icons/hicolor/scalable/apps \
    ${datadir}/icons/hicolor/scalable/apps/btop.svg \
"
