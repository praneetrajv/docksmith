import hashlib
import os

ROOT = os.environ.get("DOCKSMITH_ROOT", os.path.expanduser("~/.docksmith"))


def blob_path(digest, root=ROOT):
    return os.path.join(root, "blobs", "sha256", digest)


def put_blob(data, root=ROOT):
    digest = hashlib.sha256(data).hexdigest()
    path = blob_path(digest, root)
    if os.path.exists(path):
        return digest  # already stored: deduplication

    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(data)
    os.replace(tmp, path)  # atomic rename
    return digest


def get_blob(digest, root=ROOT):
    with open(blob_path(digest, root), "rb") as f:
        return f.read()