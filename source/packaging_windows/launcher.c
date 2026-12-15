#define UNICODE
#include <wchar.h>
#include <winsock2.h>
#include <windows.h>
#include <iphlpapi.h>

// Report only active IEEE 802.11 adapters. Never treat a VPN as Wi-Fi.
static void wifi_addresses(void) {
    ULONG size = 0;
    WCHAR ips[1024] = {0};
    SetEnvironmentVariableW(L"RMS_WIFI_IPV4", NULL);
    if (GetAdaptersAddresses(AF_INET, 0, NULL, NULL, &size) != ERROR_BUFFER_OVERFLOW) return;
    IP_ADAPTER_ADDRESSES *list = malloc(size);
    if (!list) return;
    if (GetAdaptersAddresses(AF_INET, 0, NULL, list, &size) == NO_ERROR) {
        for (IP_ADAPTER_ADDRESSES *a = list; a; a = a->Next) {
            if (a->IfType != IF_TYPE_IEEE80211 || a->OperStatus != IfOperStatusUp) continue;
            for (IP_ADAPTER_UNICAST_ADDRESS *u = a->FirstUnicastAddress; u; u = u->Next) {
                SOCKADDR_IN *addr = (SOCKADDR_IN *)u->Address.lpSockaddr;
                if (!addr || addr->sin_family != AF_INET || wcslen(ips) > 1000) continue;
                BYTE *b = (BYTE *)&addr->sin_addr;
                if (*ips) wcscat(ips, L", ");
                swprintf(ips + wcslen(ips), 20, L"%u.%u.%u.%u", b[0], b[1], b[2], b[3]);
            }
        }
    }
    free(list);
    if (*ips) SetEnvironmentVariableW(L"RMS_WIFI_IPV4", ips);
}

int WINAPI WinMain(HINSTANCE instance, HINSTANCE previous, LPSTR args, int show) {
    wchar_t base[32768], python[32768];
    DWORD size = GetModuleFileNameW(NULL, base, 32768);
    if (!size || size > 32700) return 1;
    wchar_t *name = wcsrchr(base, L'\\');
    if (!name) return 1;
    *name = 0;
    wcscpy(python, base);
    wcscat(python, L"\\_internal\\python.exe");
    wchar_t command[128] = L"python.exe -B -u _internal\\start.py";
    wifi_addresses();
    STARTUPINFOW startup = {0};
    startup.cb = sizeof(startup);
    PROCESS_INFORMATION child = {0};
    if (!CreateProcessW(python, command, NULL, NULL, FALSE, CREATE_NEW_CONSOLE,
                        NULL, base, &startup, &child)) {
        MessageBoxW(NULL, L"Cannot open runtime. Extract the entire ZIP.", L"SLA RMS", MB_ICONERROR);
        return 1;
    }
    CloseHandle(child.hThread);
    WaitForSingleObject(child.hProcess, INFINITE);
    DWORD code = 1;
    GetExitCodeProcess(child.hProcess, &code);
    CloseHandle(child.hProcess);
    if (code) MessageBoxW(NULL, L"Check folder permissions and logs/launcher.log.", L"SLA RMS", MB_ICONERROR);
    return (int)code;
}
