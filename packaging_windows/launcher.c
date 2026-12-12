#define UNICODE
#include <windows.h>
#include <stdio.h>
#include <wchar.h>

int main(void) {
    wchar_t base[32768], python[32768];
    DWORD size = GetModuleFileNameW(NULL, base, 32768);
    if (!size || size > 32700) return 1;
    *wcsrchr(base, L'\\') = 0;
    wcscpy(python, base);
    wcscat(python, L"\\_internal\\python.exe");
    wchar_t command[] = L"python.exe -B -u _internal\\start.py";
    STARTUPINFOW startup = {0};
    startup.cb = sizeof(startup);
    PROCESS_INFORMATION child = {0};
    SetConsoleTitleW(L"SLA RMS 1.0 - Local Server");
    if (!CreateProcessW(python, command, NULL, NULL, TRUE, 0, NULL, base, &startup, &child)) {
        printf("Cannot open bundled runtime (Windows error %lu). Extract the entire ZIP.\n",GetLastError());
        getchar();
        return 1;
    }
    CloseHandle(child.hThread);
    WaitForSingleObject(child.hProcess, INFINITE);
    DWORD code = 1;
    GetExitCodeProcess(child.hProcess, &code);
    CloseHandle(child.hProcess);
    if (code) {
        printf("SLA RMS stopped (code %lu). Press Enter to close.\n", code);
        getchar();
    }
    return (int)code;
}
