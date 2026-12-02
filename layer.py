import io
import os
import tarfile


def _clean(info):
    # remove metadata that changes between builds but not content
    info.mtime = 0
    info.uid = info.gid = 0
    info.uname = info.gname = ""
    return info


def make_layer(src_dir):
    # 1. collect every path under src_dir
    paths = []
    for dirpath, dirnames, filenames in os.walk(src_dir):
        for name in dirnames + filenames:
            paths.append(os.path.join(dirpath, name))

    # 2. write them in sorted order into an in-memory tar
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.GNU_FORMAT) as tar:
        for path in sorted(paths):
            arcname = os.path.relpath(path, src_dir)
            tar.add(path, arcname=arcname, recursive=False, filter=_clean)
    return buf.getvalue()


def extract_layer(data, dest_dir):
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        tar.extractall(dest_dir, filter="tar")