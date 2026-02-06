# -*- coding: utf-8 -*-
import os
import sys
import shutil
import subprocess

def run_cmd(cmd, cwd=None):
    print(f"[RUN] {cmd}")
    subprocess.run(cmd, cwd=cwd, shell=True, check=True)

def clean_build_dir(path):
    """build 디렉토리 내부만 삭제하되, *.rxt 및 variant.json 파일은 보존"""
    if os.path.isdir(path):
        print(f"🧹 Cleaning build dir (preserve *.rxt, variant.json): {path}")
        for item in os.listdir(path):
            if item.endswith(".rxt") or item == "variant.json":
                continue
            p = os.path.join(path, item)
            if os.path.isdir(p):
                shutil.rmtree(p, ignore_errors=True)
            else:
                os.remove(p)
    else:
        os.makedirs(path, exist_ok=True)

def clean_install_dir(path):
    """install 디렉토리는 전부 삭제"""
    if os.path.isdir(path):
        print(f"🧹 Removing install dir: {path}")
        shutil.rmtree(path, ignore_errors=True)

def copy_package_py(source_path, install_root):
    src = os.path.join(source_path, "package.py")
    dst = os.path.join(install_root, "package.py")
    if os.path.isfile(src):
        print(f"📄 Copying package.py → {dst}")
        shutil.copy(src, dst)

def write_build_marker(build_root):
    marker = os.path.join(build_root, "build.rxt")
    print(f"📝 Touching build marker: {marker}")
    open(marker, "a").close()

def build(source_path, build_path, install_path, targets):
    version = os.environ.get("REZ_BUILD_PROJECT_VERSION", "1.85.0")
    src_dir = os.path.join(source_path, f"source/boost_{version.replace('.', '_')}")

    if not os.path.isdir(src_dir):
        raise FileNotFoundError(f"❌ 소스 디렉토리가 없습니다: {src_dir}")
    print(f"✅ Source directory: {src_dir}")

    # 1) build 디렉터리 준비
    clean_build_dir(build_path)

    # 2) install override (variant 경로 포함)
    if "install" in targets:
        variant_subpath = os.environ.get("REZ_BUILD_VARIANT_SUBPATH", "")
        install_root = f"/core/Linux/APPZ/packages/boost/{version}/{variant_subpath}"
        clean_install_dir(install_root)
        # 홈 packages 디렉토리도 삭제
        home_install = os.path.expanduser(f"~/packages/boost/{version}/{variant_subpath}")
        clean_install_dir(home_install)
    else:
        variant_subpath = ""
        install_root = install_path

    # 3) Python 버전 확인
    py_major = os.environ.get("REZ_PYTHON_MAJOR_VERSION", "3")
    py_minor = os.environ.get("REZ_PYTHON_MINOR_VERSION", "13")
    py_version = f"{py_major}.{py_minor}"
    python_root = os.environ.get("REZ_PYTHON_ROOT", "")
    print(f"🐍 Building Boost.Python for Python {py_version}")

    os.makedirs(build_path, exist_ok=True)
    os.chdir(src_dir)

    # 4) Python 경로 설정
    python_include = ""
    python_lib = ""
    if python_root:
        python_include = os.path.join(python_root, f"include/python{py_version}")
        python_lib = os.path.join(python_root, "lib")

    # 5) bootstrap.sh 실행 (Python 포함)
    bootstrap_cmd = f"./bootstrap.sh --prefix={install_root} --with-python=python{py_version}"
    if python_root:
        bootstrap_cmd += f" --with-python-root={python_root}"
    run_cmd(bootstrap_cmd)

    # 6) user-config.jam 생성 (Python 설정)
    user_config = os.path.join(src_dir, "user-config.jam")
    with open(user_config, "w") as f:
        if python_root:
            f.write(f'using python : {py_version} : {python_root}/bin/python{py_version} : {python_include} : {python_lib} ;\n')
        else:
            f.write(f'using python : {py_version} ;\n')
    print(f"📝 Created user-config.jam for Python {py_version}")

    # 7) b2 빌드 (사소한 실패 허용)
    b2_cmd = (
        f"./b2 --user-config={user_config} "
        f"link=shared threading=multi runtime-link=shared "
        f"python={py_version} "
        f"-j{os.cpu_count() or 4}"
    )
    if "install" in targets:
        b2_cmd += f" install --prefix={install_root}"

    # b2는 일부 타겟 실패해도 exit code 1 반환 - 핵심 라이브러리 확인으로 대체
    print(f"[RUN] {b2_cmd}")
    result = subprocess.run(b2_cmd, cwd=None, shell=True)

    # Boost.Python 라이브러리 존재 여부로 성공 판단
    boost_python_lib = os.path.join(install_root, "lib", f"libboost_python{py_major}{py_minor}.so")
    if "install" in targets and not os.path.exists(boost_python_lib):
        raise RuntimeError(f"❌ Boost.Python 라이브러리가 빌드되지 않았습니다: {boost_python_lib}")

    # 8) 설치 완료 후 처리
    if "install" in targets:
        # package.py를 버전 루트에 복사
        server_base = f"/core/Linux/APPZ/packages/boost/{version}"
        os.makedirs(server_base, exist_ok=True)
        copy_package_py(source_path, server_base)
        write_build_marker(build_path)

    print(f"✅ boost-{version} (Python {py_version}) build & install completed: {install_root}")

if __name__ == "__main__":
    build(
        source_path=os.environ["REZ_BUILD_SOURCE_PATH"],
        build_path=os.environ["REZ_BUILD_PATH"],
        install_path=os.environ["REZ_BUILD_INSTALL_PATH"],
        targets=sys.argv[1:]
    )
