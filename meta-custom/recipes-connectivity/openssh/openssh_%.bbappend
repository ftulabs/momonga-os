FILESEXTRAPATHS:prepend := "${THISDIR}/files:"
SRC_URI:append = " file://root-login.conf file://authorized-keys.conf file://keys-only.conf file://pqc.conf"

do_install:append() {
	install -d ${D}${sysconfdir}/ssh/sshd_config.d
	install -m 0644 ${WORKDIR}/root-login.conf ${D}${sysconfdir}/ssh/sshd_config.d/root-login.conf
	install -m 0644 ${WORKDIR}/authorized-keys.conf ${D}${sysconfdir}/ssh/sshd_config.d/authorized-keys.conf
	install -m 0644 ${WORKDIR}/keys-only.conf ${D}${sysconfdir}/ssh/sshd_config.d/keys-only.conf
	install -d ${D}${sysconfdir}/ssh/ssh_config.d
	install -m 0644 ${WORKDIR}/pqc.conf ${D}${sysconfdir}/ssh/sshd_config.d/pqc.conf
	install -m 0644 ${WORKDIR}/pqc.conf ${D}${sysconfdir}/ssh/ssh_config.d/pqc.conf
}

FILES:${PN}-sshd += "${sysconfdir}/ssh/sshd_config.d/root-login.conf ${sysconfdir}/ssh/sshd_config.d/authorized-keys.conf ${sysconfdir}/ssh/sshd_config.d/keys-only.conf ${sysconfdir}/ssh/sshd_config.d/pqc.conf"
FILES:${PN}-ssh += "${sysconfdir}/ssh/ssh_config.d/pqc.conf"
CONFFILES:${PN}-sshd += "${sysconfdir}/ssh/sshd_config.d/root-login.conf ${sysconfdir}/ssh/sshd_config.d/authorized-keys.conf ${sysconfdir}/ssh/sshd_config.d/keys-only.conf ${sysconfdir}/ssh/sshd_config.d/pqc.conf"
CONFFILES:${PN}-ssh += "${sysconfdir}/ssh/ssh_config.d/pqc.conf"
