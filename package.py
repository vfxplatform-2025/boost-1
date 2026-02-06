# -*- coding: utf-8 -*-
name = "boost"

version = "1.85.0"

authors = ["M83"]

description = "Boost C++ Libraries"

variants = [
    ["python-3.9"],
    ["python-3.10"],
    ["python-3.11"],
    ["python-3.12"],
    ["python-3.13"],
]

build_requires = [
    "gcc-11.5",
    "cmake-3.26.5",
    "ninja-1.11.1",
]

build_command = "python {root}/rezbuild.py {install}"

def commands():
    import os
    env.BOOST_ROOT = "{root}"
    env.BOOST_VERSION = "{version}"
    env.LD_LIBRARY_PATH.prepend("{root}/lib")
    env.LIBRARY_PATH.prepend("{root}/lib")
    env.CPLUS_INCLUDE_PATH.prepend("{root}/include")
    env.CPATH.prepend("{root}/include")
    # Boost.Python 경로
    py_ver = os.environ.get("REZ_PYTHON_MAJOR_VERSION", "3")
    py_minor = os.environ.get("REZ_PYTHON_MINOR_VERSION", "13")
    env.PYTHONPATH.prepend(f"{{root}}/lib/python{py_ver}.{py_minor}/site-packages")
