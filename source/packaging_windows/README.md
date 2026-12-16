# Portable build
Use an empty temporary BUILD directory outside the repository. Place the official CPython 3.12.10 Windows embeddable amd64 ZIP from python.org in BUILD/runtime.zip. The script checks its SHA-256. Use the pinned Windows wheelhouse. Build from the `source/` directory with Zig 0.13.0 and Python 3.12.

    zig cc -target x86_64-windows-gnu -Wl,--subsystem,windows -Os -s packaging_windows/launcher.c -liphlpapi -o BUILD/SLA_RMS.exe
    python packaging_windows/build.py BUILD

Distribute BUILD/SLA_RMS_v2.0_Windows_x64.zip only. Never package a directory used for tests. Verify signature policy and review Python runtime security updates with IT before any production deployment. This demo is localhost by default and unsigned.
