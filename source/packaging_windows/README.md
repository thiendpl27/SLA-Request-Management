# Windows portable build

Start in `source/` with CPython 3.12 and Zig 0.13.0. Prepare [Windows wheels](../../docs/OFFLINE_INSTALLATION.md) in `source/wheelhouse/`. Use a new empty BUILD directory **outside** the checkout. Substitute its actual path for BUILD below. Place the official CPython 3.12.10 embeddable amd64 archive at `BUILD/runtime.zip`. The builder checks its SHA-256 and wheel count. Independently verify the wheel contents.

```bash
zig cc -target x86_64-windows-gnu -Wl,--subsystem,windows -Os -s packaging_windows/launcher.c -o BUILD/SLA_RMS.exe
python packaging_windows/build.py BUILD
```

The artifact is `BUILD/SLA_RMS_Portable_x64.zip`. Start and stop launchers use the same compiled executable under different names. Never distribute a used installation. The demo is unsigned. Review runtime updates, signing, legacy network settings and [Windows acceptance](../../docs/TEST_REPORT.md) before deployment.
