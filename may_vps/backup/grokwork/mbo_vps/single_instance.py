# -*- coding: utf-8 -*-
"""Single-instance guard for mbo_rec / mbo_upload. Mutex + pidfile + process scan. Exit 0 if a copy is already running.
Windows: os.kill(pid, 0) is not a liveness check (WinError 87); use OpenProcess + GetExitCodeProcess."""
import ctypes, os, sys, subprocess
ERROR_ALREADY_EXISTS = 183
CREATE_NO_WINDOW = 0x08000000
STILL_ACTIVE = 259
PROCESS_QUERY_LIMITED = 0x1000
_MUTEX = None

def _alive(pid):
    k = ctypes.windll.kernel32
    h = k.OpenProcess(PROCESS_QUERY_LIMITED, False, int(pid))
    if not h:
        return False
    code = ctypes.c_ulong()
    ok = k.GetExitCodeProcess(h, ctypes.byref(code))
    k.CloseHandle(h)
    return bool(ok) and code.value == STILL_ACTIVE

def _pid_cmd(pid):
    try:
        r = subprocess.run(
            ["C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe",
             "-NoProfile", "-NonInteractive", "-Command",
             "(Get-CimInstance Win32_Process -Filter 'ProcessId=%d').CommandLine" % int(pid)],
            capture_output=True, text=True, timeout=15, creationflags=CREATE_NO_WINDOW)
        return (r.stdout or "").strip()
    except Exception:
        return ""

def _others(marker, mypid):
    try:
        r = subprocess.run(
            ["C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe",
             "-NoProfile", "-NonInteractive", "-Command",
             "Get-CimInstance Win32_Process -Filter \"Name='pythonw.exe' or Name='python.exe'\" | ForEach-Object { '{0}\t{1}' -f $_.ProcessId, $_.CommandLine }"],
            capture_output=True, text=True, timeout=20, creationflags=CREATE_NO_WINDOW)
        out = []
        for line in (r.stdout or "").splitlines():
            if "\t" not in line: continue
            pid_s, cmd = line.split("\t", 1)
            try: pid = int(pid_s)
            except ValueError: continue
            if pid != mypid and marker.lower() in (cmd or "").lower():
                out.append(pid)
        return out
    except Exception:
        return []

def claim(pidf, marker, mutex_name, log=None):
    def _log(m):
        if log:
            try: log(m)
            except Exception: pass
    my = os.getpid()
    try:
        old = int(open(pidf, encoding="utf-8").read().strip())
    except Exception:
        old = None
    if old and old != my and _alive(old):
        cmd = _pid_cmd(old)
        if (not cmd) or (marker.lower() in cmd.lower()):
            _log("already running pid=%d, exit" % old)
            sys.exit(0)
    found = _others(marker, my)
    if found:
        _log("already running pid=%s, exit" % found[0])
        sys.exit(0)
    k = ctypes.windll.kernel32
    k.CreateMutexW.restype = ctypes.c_void_p
    k.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_wchar_p]
    h = k.CreateMutexW(None, False, mutex_name)
    if h and k.GetLastError() == ERROR_ALREADY_EXISTS:
        _log("already running (mutex), exit")
        sys.exit(0)
    global _MUTEX
    _MUTEX = h
    return "ok"
