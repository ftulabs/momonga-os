SUMMARY = "Python bindings for the NVIDIA Management Library"
PR = "r1"
HOMEPAGE = "https://github.com/gpuopenanalytics/pynvml"
LICENSE = "BSD-3-Clause"
LIC_FILES_CHKSUM = "file://pynvml.py;beginline=1;endline=25;md5=0d40c8a4dddaca3ce481c2855e7d5f4d"

PYPI_PACKAGE = "nvidia_ml_py"

SRC_URI[sha256sum] = "47bec673ded939be02a019da44d0fbe241af2f257679e7dbe15b569fb1547ffb"

inherit pypi setuptools3

RDEPENDS:${PN} += "python3-core"
