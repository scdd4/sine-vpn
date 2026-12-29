"""通过 Windows 命名管道访问 Clash Verge Rev (mihomo) 的外部控制 API。

用法：
    export MIHOMO_PIPE='\\\\.\\pipe\\verge-mihomo-production-<你的实例ID>'
    export MIHOMO_API_SECRET='<你的 external-controller secret>'
    python tools/pipe_get.py /version /proxies
"""
import ctypes
import ctypes.wintypes as wt
import os
import sys
from pathlib import Path


def _load_dotenv():
    env_path = Path(__file__).resolve().parent.parent / ".env"
    if not env_path.is_file():
        return
    for raw in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        v = v.strip().strip('"').strip("'")
        if k and k not in os.environ:
            os.environ[k] = v


_load_dotenv()

PIPE = os.environ.get("MIHOMO_PIPE", "")
TOKEN = os.environ.get("MIHOMO_API_SECRET", "")

CreateFileW = ctypes.windll.kernel32.CreateFileW
ReadFile = ctypes.windll.kernel32.ReadFile
WriteFile = ctypes.windll.kernel32.WriteFile
CloseHandle = ctypes.windll.kernel32.CloseHandle
SetNamedPipeHandleState = ctypes.windll.kernel32.SetNamedPipeHandleState
GetLastError = ctypes.windll.kernel32.GetLastError

GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000
OPEN_EXISTING = 3
PIPE_READMODE_MESSAGE = 2
INVALID_HANDLE_VALUE = ctypes.c_void_p(-1).value


def _pipe():
    if not PIPE:
        raise RuntimeError("请设置环境变量 MIHOMO_PIPE（命名管道完整路径）")
    return PIPE


def _token():
    if not TOKEN:
        raise RuntimeError("请设置环境变量 MIHOMO_API_SECRET（mihomo external-controller secret）")
    return TOKEN


def http(method, path, body=None, token=None):
    h = CreateFileW(_pipe(), GENERIC_READ | GENERIC_WRITE, 0, None, OPEN_EXISTING, 0, None)
    if h == INVALID_HANDLE_VALUE or h == -1:
        raise OSError("CreateFile failed: %d" % GetLastError())
    tok = token or _token()
    try:
        mode = wt.DWORD(PIPE_READMODE_MESSAGE)
        SetNamedPipeHandleState(h, ctypes.byref(mode), None, None)
        if body is None:
            req = ("%s %s HTTP/1.1\r\nHost: localhost\r\nAuthorization: Bearer %s\r\nConnection: close\r\n\r\n"
                   % (method, path, tok)).encode()
        else:
            b = body.encode()
            req = ("%s %s HTTP/1.1\r\nHost: localhost\r\nAuthorization: Bearer %s\r\n"
                   "Content-Type: application/json\r\nContent-Length: %d\r\nConnection: close\r\n\r\n"
                   % (method, path, tok, len(b))).encode() + b
        written = wt.DWORD()
        ok = WriteFile(h, req, len(req), ctypes.byref(written), None)
        if not ok:
            raise OSError("WriteFile failed: %d" % GetLastError())
        chunks = []
        buf = ctypes.create_string_buffer(65536)
        got = wt.DWORD()
        while True:
            ok = ReadFile(h, buf, 65536, ctypes.byref(got), None)
            n = got.value
            if n == 0:
                err = GetLastError()
                if err == 109:  # ERROR_BROKEN_PIPE
                    break
                if not ok:
                    break
                continue
            chunks.append(buf.raw[:n])
            if not ok:
                break
        return b"".join(chunks)
    finally:
        CloseHandle(h)


def decode(raw):
    head, _, rest = raw.partition(b"\r\n\r\n")
    status = head.split(b"\r\n")[0].decode("utf-8", "replace")
    if b"chunked" in head.lower():
        out = bytearray()
        data = rest
        while True:
            i = data.find(b"\r\n")
            if i < 0:
                break
            try:
                size = int(data[:i].split(b";")[0], 16)
            except ValueError:
                break
            if size == 0:
                break
            out += data[i + 2:i + 2 + size]
            data = data[i + 2 + size + 2:]
        rest = bytes(out)
    return status, rest.decode("utf-8", "replace")


if __name__ == "__main__":
    for p in sys.argv[1:]:
        st, body = decode(http("GET", p))
        print("### %s -> %s" % (p, st))
        print(body[:3000])
        print()
