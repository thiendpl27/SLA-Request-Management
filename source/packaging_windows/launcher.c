#define UNICODE
#include <windows.h>
#include <wchar.h>

int WINAPI WinMain(HINSTANCE instance, HINSTANCE previous, LPSTR args, int show) {
    wchar_t base[32768], python[32768];
    DWORD size = GetModuleFileNameW(NULL, base, 32768);
    if (!size || size > 32700) return 1;
    wchar_t *name = wcsrchr(base, L'\\');
    if (!name) return 1;
    BOOL stop = !_wcsicmp(name + 1, L"Stop_SLA_RMS.exe");
    *name = 0;
    wcscpy(python, base);
    wcscat(python, L"\\_internal\\python.exe");
    wchar_t command[128] = L"python.exe -B -u _internal\\start.py";
    if (stop) wcscat(command, L" --stop");
    STARTUPINFOW startup = {0};
    startup.cb = sizeof(startup);
    PROCESS_INFORMATION child = {0};
    if (!CreateProcessW(python, command, NULL, NULL, FALSE, stop ? CREATE_NO_WINDOW : CREATE_NEW_CONSOLE,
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
