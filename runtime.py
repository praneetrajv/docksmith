import ctypes
import os
import shutil
import sys
import tempfile

from images import load_image
from layer import extract_layer
from store import ROOT, get_blob

libc = ctypes.CDLL("libc.so.6", use_errno=True)
MS_REC = 16384
MS_PRIVATE = 262144
DEFAULT_PATH = "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"


def _mount(source, target, fstype, flags=0):
    enc = lambda s: s.encode() if s else None
    if libc.mount(enc(source), enc(target), enc(fstype), flags, None) != 0:
        err = ctypes.get_errno()
        raise OSError(err, os.strerror(err), target)


def prepare_rootfs(image, dest, root=ROOT):
    for digest in image["layers"]:          # in order: later layers win
        extract_layer(get_blob(digest, root), dest)


def _child(rootfs, cmd, env, workdir):
    try:
        os.unshare(os.CLONE_NEWNS)
        _mount(None, "/", None, MS_REC | MS_PRIVATE)
        os.chroot(rootfs)
        os.chdir(workdir)
        os.makedirs("/proc", exist_ok=True)
        _mount("proc", "/proc", "proc")
        os.execvpe(cmd[0], cmd, env)        # never returns if it works
    except Exception as e:
        print(f"container error: {e}", file=sys.stderr)
        os._exit(127)


def run_container(tag, cmd, root=ROOT):
    image = load_image(tag, root)
    config = image["config"]
    cmd = cmd or config["cmd"]
    env = {"PATH": DEFAULT_PATH, **config["env"]}

    containers = os.path.join(root, "containers")
    os.makedirs(containers, exist_ok=True)
    rootfs = tempfile.mkdtemp(prefix="ctr-", dir=containers)
    try:
        prepare_rootfs(image, rootfs, root)
        os.unshare(os.CLONE_NEWPID)
        pid = os.fork()
        if pid == 0:
            _child(rootfs, cmd, env, config["workdir"])
        _, status = os.waitpid(pid, 0)
        return os.waitstatus_to_exitcode(status)
    finally:
        shutil.rmtree(rootfs, ignore_errors=True)