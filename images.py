import hashlib
import json
import os
import re

from store import ROOT

TAG_RE = re.compile(r"^[a-z0-9][a-z0-9._-]*$")


def _image_path(tag, root):
    if not TAG_RE.match(tag):
        raise ValueError(f"invalid tag {tag!r}")
    return os.path.join(root, "images", tag + ".json")


def save_image(tag, layers, config, root=ROOT):
    manifest = {"tag": tag, "layers": layers, "config": config}
    data = json.dumps(manifest, sort_keys=True).encode()
    path = _image_path(tag, root)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
    return hashlib.sha256(data).hexdigest()  # image ID


def load_image(tag, root=ROOT):
    with open(_image_path(tag, root)) as f:
        return json.load(f)


def list_images(root=ROOT):
    folder = os.path.join(root, "images")
    if not os.path.isdir(folder):
        return []
    tags = [name[:-5] for name in os.listdir(folder) if name.endswith(".json")]
    return [load_image(tag, root) for tag in sorted(tags)]


def remove_image(tag, root=ROOT):
    os.remove(_image_path(tag, root))