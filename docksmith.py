
import argparse
import sys
from images import list_images, remove_image
from images import list_images, remove_image, import_rootfs
import os
from runtime import run_container

def main():
    parser = argparse.ArgumentParser(prog="docksmith")

    sub = parser.add_subparsers(dest="command", required=True)

    build = sub.add_parser("build", help="build an image")
    build.add_argument("-t", "--tag", required=True)
    build.add_argument("context")

    sub.add_parser("images", help="list images")

    rmi = sub.add_parser("rmi", help="remove an image")
    rmi.add_argument("image")

    run = sub.add_parser("run", help="run a container")
    run.add_argument("image")
    run.add_argument("cmd", nargs=argparse.REMAINDER)

    imp = sub.add_parser("import", help="import a rootfs tarball as an image")
    imp.add_argument("tarball")
    imp.add_argument("tag")

    args = parser.parse_args()

        # 5. Do something based on the command
    if args.command == "images":
        print(f"{'TAG':<20} LAYERS")
        for img in list_images():
            print(f"{img['tag']:<20} {len(img['layers'])}")
    elif args.command == "rmi":
        try:
            remove_image(args.image)
            print(f"removed {args.image}")
        except (FileNotFoundError, ValueError) as e:
            print(f"error: {e}", file=sys.stderr)
            sys.exit(1)
    elif args.command == "import":
        image_id = import_rootfs(args.tarball, args.tag)
        print(f"imported {args.tag} ({image_id[:12]})")
    elif args.command == "run":
        if os.geteuid() != 0:
            print("error: run needs root (use sudo)", file=sys.stderr)
            sys.exit(1)
        try:
            sys.exit(run_container(args.image, args.cmd))
        except FileNotFoundError:
            print(f"error: no such image {args.image!r}", file=sys.stderr)
            sys.exit(1)
    else:
        print(f"{args.command}: not implemented yet", vars(args))


if __name__ == "__main__":
    main()
