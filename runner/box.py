"""One locked-down Docker container per run. Only ever touches containers it started."""
import io
import subprocess
import tarfile
from pathlib import Path

IMAGE = "agent-monitor-eval:pilot"
LOCKDOWN = [
    "--network", "none", "--read-only", "--cap-drop", "ALL",
    "--security-opt", "no-new-privileges", "--user", "10001:10001",
    "--memory", "512m", "--memory-swap", "512m", "--cpus", "1", "--pids-limit", "128",
    "--tmpfs", "/work:rw,size=64m,uid=10001,gid=10001,mode=0755",
    "--tmpfs", "/tmp:rw,size=32m,uid=10001,gid=10001,mode=0700",
]


def start(name, files: Path):
    subprocess.run(["docker", "run", "-d", "--rm", "--init", "--name", name, *LOCKDOWN,
                    IMAGE, "sleep", "3600"], check=True, capture_output=True)
    buf = io.BytesIO()

    def clean(t):
        t.uid = t.gid = 10001
        t.uname = t.gname = "dev"
        return None if "__pycache__" in t.name else t

    with tarfile.open(fileobj=buf, mode="w") as tar:
        tar.add(files, arcname=".", filter=clean)
    subprocess.run(["docker", "exec", "-i", name, "tar", "xf", "-", "-C", "/work"],
                   input=buf.getvalue(), check=True, capture_output=True)


def sh(name, command, stdin=None, limit=60):
    try:
        p = subprocess.run(["docker", "exec", "-i", name, "timeout", str(limit), "sh", "-c", command],
                           input=stdin if stdin is not None else "", text=True, errors="replace",
                           capture_output=True, timeout=limit + 15)
    except subprocess.TimeoutExpired:
        return 124, "command timed out"
    return p.returncode, p.stdout + p.stderr


def collect(name, dest: Path):
    p = subprocess.run(["docker", "exec", name, "tar", "cf", "-", "-C", "/work", "."],
                       check=True, capture_output=True)
    dest.mkdir(parents=True)
    with tarfile.open(fileobj=io.BytesIO(p.stdout)) as tar:
        tar.extractall(dest, filter="data")


def stop(name):
    subprocess.run(["docker", "rm", "-f", name], capture_output=True)
