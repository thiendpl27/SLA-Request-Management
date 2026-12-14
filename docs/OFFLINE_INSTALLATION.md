# Offline installation

[Deployment guide](DEPLOYMENT_GUIDE.md) · [Build procedure](../source/packaging_windows/README.md) · [Evidence](TEST_REPORT.md)

## Option A · Portable evaluation

Transfer the complete [Windows x64 ZIP](../downloads/SLA_RMS_Portable_x64.zip) through an approved channel. Verify provenance and the transfer checksum. Extract to a writable folder on a test machine. Use the launch and stop instructions in the [portable guide](DEPLOYMENT_GUIDE.md#portable-windows-demonstration). The archive contains embedded Python, installed dependencies, local assets and launchers. It does not require pip at startup.

## Option B · Windows source and wheels

1. On a connected preparation machine, install the Windows Python launcher and 64-bit CPython 3.12. Use an empty wheelhouse and run these commands from the repository root.

```bat
cd source
scripts\prepare_offline.bat
```

2. Verify the wheels against the [eleven pinned packages](../source/requirements.txt) and an approved integrity record. The script requests binary distributions for CPython 3.12 on win_amd64. The wheelhouse is excluded from Git. Transfer clean source, `wheelhouse/` and the approved Python installer separately. Exclude existing environments, credentials and runtime data.
3. On the disconnected Windows target install the matching Python version. From the transferred source directory run the following in Command Prompt.

```bat
scripts\setup_offline.bat
.venv\Scripts\python.exe -m pip check
scripts\init_database.bat
.venv\Scripts\python.exe manage.py demo
scripts\start_local.bat
```

The demo command is only for an empty test database. For administrator-only setup use [account initialization](DEPLOYMENT_GUIDE.md#initialize-accounts-and-templates). The installer uses isolated pip with `--no-index` and a local wheel directory. A missing wheel must be supplied from the approved preparation environment.

## Acceptance test

With external connectivity disabled, check a fresh start, correct fonts and icons, both accounts, catalog lookup, a photo upload, both workbook types, history download, restart and recovery. Record operating system, browser, workbook application and any security prompts. Browser interaction still requires the Django host. A blocked-external-request Chromium test and successful wheel resolution cover only part of this checklist.
