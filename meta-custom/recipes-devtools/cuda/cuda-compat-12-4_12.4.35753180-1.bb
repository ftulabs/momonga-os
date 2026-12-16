SUMMARY = "CUDA 12.4 forward-compatibility libraries for Jetson"
DESCRIPTION = "CUDA 12.4 forward-compatibility driver libraries for Jetson"
HOMEPAGE = "https://developer.nvidia.com/cuda-toolkit"
LICENSE = "CLOSED"

DEPENDS:tegra = "tegra-libraries-core"
RDEPENDS:${PN} = "nv-tegra-release"

# NVIDIA's Ubuntu 22.04 ARM64 package provides the forward-compatibility driver.
CUDA_VERSION = "12.4"
S = "${WORKDIR}/${BP}"
B = "${S}"

SRC_URI = "https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2204/arm64/cuda-compat-12-4_${PV}_arm64.deb;name=main;subdir=${BP}"
SRC_URI[main.sha256sum] = "e5bd5bf02a781a5117fed2ff803d9c1286d037bbf34cd9c77e7afb007f523868"

do_compile() {
    :
}

do_install() {
    install -d ${D}${prefix}/local/cuda-${CUDA_VERSION} ${D}${sysconfdir}/ld.so.conf.d
    cp -R --preserve=mode,links,timestamps \
        ${S}/usr/local/cuda-${CUDA_VERSION}/compat \
        ${D}${prefix}/local/cuda-${CUDA_VERSION}/
    printf '%s\n' "${prefix}/local/cuda-${CUDA_VERSION}/compat" \
        > ${D}${sysconfdir}/ld.so.conf.d/00-cuda-compat.conf
}

sysroot_stage_dirs:append() {
    sysroot_stage_dir $from${prefix}/local/cuda-${CUDA_VERSION} $to${prefix}/local/cuda-${CUDA_VERSION}
}

pkg_postinst:${PN}() {
    if [ -n "$D" ]; then
        exit 1
    fi
    ldconfig
}

FILES:${PN} = "${prefix}/local/cuda-${CUDA_VERSION}/compat ${sysconfdir}/ld.so.conf.d/00-cuda-compat.conf"

EXCLUDE_FROM_SHLIBS = "1"
INSANE_SKIP:${PN} += "already-stripped ldflags dev-so file-rdeps"
COMPATIBLE_MACHINE:class-target = "(tegra)"
PACKAGE_ARCH:class-target = "${TEGRA_PKGARCH}"
