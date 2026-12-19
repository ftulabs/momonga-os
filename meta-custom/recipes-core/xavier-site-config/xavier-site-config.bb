SUMMARY = "Site configuration of the xavier host"
DESCRIPTION = "Mount points for the SD card (label xavier-sd) and the NFS model share, \
containerd and Docker enabled by default, Docker ordering on the SD card mount, passwordless \
sudo for wheel, the Momonga extra package feed for dnf, and the CUDA toolkit on PATH. The \
Docker daemon settings live in the nvidia-docker bbappend."
LICENSE = "MIT"
LIC_FILES_CHKSUM = "file://${COMMON_LICENSE_DIR}/MIT;md5=0835ade698e0bcf8506ecda2f7b4f302"
PR = "r2"

SRC_URI = "file://10-sdcard.conf file://90-wheel-nopasswd file://momonga-extra.repo file://cuda.sh"

S = "${WORKDIR}"

do_install() {
    install -D -m 0644 ${S}/10-sdcard.conf ${D}${systemd_system_unitdir}/docker.service.d/10-sdcard.conf
    # Same mode as sudo-lib's /etc/sudoers.d, or the rootfs transaction rejects both.
    install -d -m 0750 ${D}${sysconfdir}/sudoers.d
    install -m 0440 ${S}/90-wheel-nopasswd ${D}${sysconfdir}/sudoers.d/90-wheel-nopasswd
    install -D -m 0644 ${S}/momonga-extra.repo ${D}${sysconfdir}/yum.repos.d/momonga-extra.repo
    install -D -m 0644 ${S}/cuda.sh ${D}${sysconfdir}/profile.d/cuda.sh
    install -d ${D}/mnt/sdcard ${D}/mnt/nfs-models ${D}/mnt/ssd

    install -d ${D}${sysconfdir}/systemd/system/multi-user.target.wants
    ln -sf ${systemd_system_unitdir}/containerd.service ${D}${sysconfdir}/systemd/system/multi-user.target.wants/containerd.service
    ln -sf ${systemd_system_unitdir}/docker.service ${D}${sysconfdir}/systemd/system/multi-user.target.wants/docker.service
}

FILES:${PN} = " \
    ${systemd_system_unitdir}/docker.service.d/10-sdcard.conf \
    ${sysconfdir}/systemd/system/multi-user.target.wants \
    ${sysconfdir}/sudoers.d/90-wheel-nopasswd \
    ${sysconfdir}/yum.repos.d/momonga-extra.repo \
    ${sysconfdir}/profile.d/cuda.sh \
    /mnt/sdcard \
    /mnt/nfs-models \
    /mnt/ssd \
"
RDEPENDS:${PN} = "sudo docker-moby virtual-containerd nvidia-docker nvidia-container-toolkit nfs-utils-client"
