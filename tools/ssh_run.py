"""通过 SSH（支持经跳板机）运维东京双 VPS。

环境变量（必填，见 .env.example）：
    EVOXT_HOST        入口 VPS 地址
    SKYLINE_HOST      第二台 VPS 地址（经入口机 direct-tcpip 跳板）
    VPS_SSH_USER      SSH 用户名
    VPS_SSH_KEY_PATH  私钥路径

用法：
    python tools/ssh_run.py "uptime && nft list quotas"
"""
import os
import sys
from pathlib import Path
import paramiko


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

HOST = os.environ.get("EVOXT_HOST", "")
USER = os.environ.get("VPS_SSH_USER", "root")
KEY = os.path.expanduser(os.environ.get("VPS_SSH_KEY_PATH", ""))
SKY = os.environ.get("SKYLINE_HOST", "")
SKY_USER = USER


def _require():
    missing = [k for k, v in [("EVOXT_HOST", HOST), ("VPS_SSH_KEY_PATH", KEY), ("SKYLINE_HOST", SKY)]
               if not v or v.startswith("<")]
    if missing:
        raise RuntimeError("请配置环境变量: " + ", ".join(missing))


def conn():
    _require()
    c = paramiko.SSHClient()
    c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    c.connect(HOST, username=USER, key_filename=KEY, timeout=20,
              banner_timeout=20, auth_timeout=20)
    return c


def sky_shell(c, cmd):
    _require()
    ch = c.get_transport().open_channel("direct-tcpip", (SKY, 22), ("127.0.0.1", 0))
    b = paramiko.SSHClient()
    b.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    b.connect(SKY, username=SKY_USER, key_filename=KEY, sock=ch, timeout=20,
              banner_timeout=20, auth_timeout=20)
    return b


if __name__ == "__main__":
    script = sys.stdin.read() if not sys.argv[1:] else sys.argv[1]
    c = conn()
    si, so, se = c.exec_command(script, timeout=60)
    print(so.read().decode("utf-8", "replace"))
    err = se.read().decode("utf-8", "replace")
    if err.strip():
        print(err, file=sys.stderr)
    c.close()
