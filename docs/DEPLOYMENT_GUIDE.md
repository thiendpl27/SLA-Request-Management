# Windows installation and recovery

[Home](../README.md) · [Download v2.0](../download/) · [Source setup](ARCHITECTURE.md)

## First installation

1. Download `SLA_RMS_v2.0_Windows_x64.zip` and `SHA256SUMS.txt` from the [download folder](../download/). Compare the hash in PowerShell with the checksum in `SHA256SUMS.txt`.

   ```powershell
   Get-FileHash .\SLA_RMS_v2.0_Windows_x64.zip -Algorithm SHA256
   ```

2. Extract the complete ZIP to a private writable directory. The package includes its runtime and local assets. It targets Windows 10/11 x64. The executables are unsigned. Follow company approval procedures if execution is blocked.
3. Run `SLA_RMS.exe`. If the browser does not open, check `logs/launcher.log` for the current address. The default local port is 2707. A busy port can cause a different port to be assigned.
4. Create the first Admin account under supervision. To disable subsequent local registration, set `RMS_DISABLE_SIGNUP=1` in `.env` beside the executable and restart. Admins can still create users.
5. Close the server terminal before maintenance.

## Upgrade from v1.0 or v1.1

Follow the same steps when replacing an earlier v2.0 build.

1. Stop the old installation. Make a protected copy of the entire old folder. Keep it unchanged.
2. Extract v2.0 into a separate folder. **Before first launch**, copy `data/`, `media/`, `excel_templates/`, `exported_files/` and any `.env` together from the same stopped installation. Keep the new executables and `_internal/`.
3. Launch the new copy. When the build changes, startup creates and checks a backup under `backups/` before migration. A failed backup stops startup. Inspect `logs/launcher.log` before retrying.
4. Check sign-in, existing requests, photos, templates and a historical download before entering new data. If validation fails, stop the new version and return to the untouched copy. Changes entered after the switch are not automatically synchronized.

## Manual backup and restore

Stop the app first. From Command Prompt in the extracted application folder run

```bat
_internal\python.exe _internal\storage.pyc backup
```

Keep the complete timestamped directory and its manifest in protected storage. Restore into a fresh extraction **before** running the application.

```bat
_internal\python.exe _internal\storage.pyc restore
```

Enter the trusted backup directory at the prompt. The tool checks file hashes and SQLite integrity and rejects populated targets. Never mix databases from different snapshots.

## Network boundary

The Windows application starts sharing after an active local administrator exists. Auto prefers a single detected private Wi-Fi address, then a single private IPv4 address. If several addresses remain, open **System Settings** on the Host using its local URL. Select the approved address, enter a port from 1024 to 65535 (default 2707), save and restart. If the saved address disappears, automatic selection resumes. Reopen the application after changing networks.

Share only the ONLINE URL. Verify access from a second device. If OFFLINE, check the adapter, port and server terminal. Ask IT to restrict incoming TCP to approved devices. Stop the server to stop sharing. The old INI file has no effect.

LAN registration creates employee accounts. Set RMS_DISABLE_SIGNUP=1 in .env and restart to disable registration. HTTP is unencrypted. Use fictional data on a trusted test network. Native Windows, company security controls and official templates still require local acceptance testing.
