
import argparse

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
    run.add_argument("cmd", nargs="*")

    args = parser.parse_args()

    print(f"{args.command}: not implemented yet", vars(args))


if __name__ == "__main__":
    main()
