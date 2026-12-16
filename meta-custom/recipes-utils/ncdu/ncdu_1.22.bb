SUMMARY = "NCurses Disk Usage"
DESCRIPTION = "A curses-based disk usage analyzer for interactively exploring directories."
HOMEPAGE = "https://dev.yorhel.nl/ncdu"
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://COPYING;md5=fd36a36514d73885d04105f000da9813"

DEPENDS += "ncurses"

SRC_URI = "https://dev.yorhel.nl/download/ncdu-${PV}.tar.gz"
SRC_URI[sha256sum] = "0ad6c096dc04d5120581104760c01b8f4e97d4191d6c9ef79654fa3c691a176b"

inherit autotools pkgconfig

PACKAGECONFIG ?= "largefile ncursesw year2038"

PACKAGECONFIG[largefile] = "--enable-largefile,--disable-largefile"
PACKAGECONFIG[ncurses] = "--with-ncurses,--without-ncurses"
PACKAGECONFIG[ncursesw] = "--with-ncursesw,--without-ncursesw"
PACKAGECONFIG[year2038] = "--enable-year2038,--disable-year2038"
