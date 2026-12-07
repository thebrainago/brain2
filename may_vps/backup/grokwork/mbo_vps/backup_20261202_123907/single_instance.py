# -*- coding: utf-8 -*-
"""Single-instance guard for mbo_rec / mbo_upload. Mutex + pidfile. Exit 0 if a copy is already running."""
import ctypes, os, sys, subprocess
ERROR_ALREADY_EXISTS = 183
CREATE_NO_WINDOW = 0x08000000
_MUTEX = None

def _alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False

def _pid_cmd(pid):
    try:
        r = subprocess.run(
            ["C:\\Windows\\System32\\wbem\\WMIC.exe", "process", "where",
             "ProcessId=%d" % pid, "get", "CommandLine", "/VALUE"],
            capture_output=True, text=True, timeout=8, creationflags=CREATE_NO_WINDOW)
        for line in (r.stdout or "").splitlines():
            if line.startswith("CommandLine="):
                return line.split("=", 1)[1].strip()
    except Exception:
        pass
    try:
        r = subprocess.run(
            ["C:\\Windows\\System32\\WindowsPowerShell\\v1.0\\powershell.exe",
             "-NoProfile", "-NonInteractive", "-Command",
             "(Get-CimInstance Win32_Process -Filter 'ProcessId=%d').CommandLine" % pid],
            capture_output=True, text=True, timeout=15, creationflags=CREATE_NO_WINDOW)
        return (r.stdout or "").strip()
    except Exception:
        return ""

def claim(pidf, marker, mutex_name, log=None):
    def _log(m):
        if log:
            try: log(m)
            except Exception: pass
    try:
        old = int(open(pidf, encoding="utf-8").read().strip())
    except Exception:
        old = None
    if old and old != os.getpid() and _alive(old):
        cmd = _pid_cmd(old)
        if cmd and marker.lower() in cmd.lower():
            _log("already running pid=%d, exit" % old)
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
