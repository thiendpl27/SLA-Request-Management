"""Build an offline Windows portable tree from a verified runtime and compiled launcher."""
import py_compile
import hashlib
import shutil
import sys
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parents[1]
build = Path(sys.argv[1]).resolve()
dest = build / "SLA_RMS"
runtime = build / "runtime.zip"
if hashlib.sha256(runtime.read_bytes()).hexdigest() != "4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3":
    raise ValueError("Expected official CPython 3.12.10 embeddable amd64")
internal = dest / "_internal"
internal.mkdir(parents=True)
with ZipFile(runtime) as z:
    z.extractall(internal)
(internal / "python312._pth").write_text("python312.zip\n.\npackages\n..\n",encoding="ascii")
wheels = list((root/"wheelhouse").glob("*.whl"))
if len(wheels)!=len((root/"requirements.txt").read_text().splitlines()):
    raise ValueError("Verify wheelhouse")
for wheel in wheels:
    with ZipFile(wheel) as z:
        z.extractall(internal / "packages")
if sys.version_info[:2] != (3, 12):
    raise RuntimeError("Build with Python 3.12")
for folder in ("config","rms"):
    for source in (root/folder).rglob("*.py"):
        if source.name in {"admin.py","asgi.py","tests.py","demo.py"}:
            continue
        relative = source.relative_to(root)
        target = (internal/relative).with_suffix(".pyc")
        target.parent.mkdir(parents=True,exist_ok=True)
        py_compile.compile(str(source),str(target),str(relative),doraise=True)
shutil.copytree(root/"templates",internal/"templates")
shutil.copytree(root/"static",internal/"staticfiles",ignore=shutil.ignore_patterns("bootstrap-*min.css","bootstrap.rtl.min.css"))
shutil.copy2(root/"static/vendor/font/bootstrap-icons.min.css",internal/"staticfiles/vendor/font")
py_compile.compile(str(root/"scripts/storage.py"),str(internal/"storage.pyc"),"storage.py",doraise=True)
shutil.copy2(root/"packaging_windows/start.py",internal)
shutil.copy2(build/"SLA_RMS.exe",dest)
shutil.copy2(build/"SLA_RMS.exe",dest/"Stop_SLA_RMS.exe")
shutil.copy2(root/"packaging_windows/HUONG_DAN.txt",dest)
# Identify the packaged payload independently of the public product version.
digest = hashlib.sha256()
for path in sorted(internal.rglob("*")):
    if path.is_file():
        digest.update(path.relative_to(internal).as_posix().encode())
        digest.update(hashlib.sha256(path.read_bytes()).digest())
(internal / "build.sha256").write_text(digest.hexdigest(), encoding="ascii")
with ZipFile(build/"SLA_RMS_Portable_x64.zip","x",ZIP_DEFLATED) as z:
    for path in dest.rglob("*"):
        if path.is_file():
            z.write(path,path.relative_to(build))
