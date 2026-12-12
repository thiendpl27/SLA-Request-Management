"""Build an offline Windows portable tree from a verified runtime and compiled launcher."""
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
for folder in ("config","rms","static","templates","docs"):
    shutil.copytree(root/folder,dest/folder,ignore=shutil.ignore_patterns("__pycache__","*.pyc"))
shutil.copytree(root/"static",dest/"staticfiles")
for file in ["storage.py"]:
    (dest/"scripts").mkdir(exist_ok=True)
    shutil.copy2(root/"scripts"/file,dest/"scripts"/file)
shutil.copy2(root/"packaging_windows/start.py",internal)
shutil.copy2(build/"SLA_RMS.exe",dest)
shutil.copy2(root/"packaging_windows/HUONG_DAN.txt",dest)
with ZipFile(build/"SLA_RMS_Portable_x64.zip","x",ZIP_DEFLATED) as z:
    for path in dest.rglob("*"):
        if path.is_file():
            z.write(path,path.relative_to(build))
