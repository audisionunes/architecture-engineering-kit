"""Verify actual synthetic classfile major and minor versions."""
import argparse
import os
from pathlib import Path
import struct
import sys


def check_classes(root, release, names):
    if release not in (17, 21, 25) or not names:
        raise ValueError("unsupported release or empty class list")
    expected = release + 44
    for name in names:
        path = root / name
        with path.open("rb") as file:
            header = file.read(8)
        if len(header) != 8:
            raise ValueError("short classfile: " + str(path))
        magic, minor, major = struct.unpack(">IHH", header)
        if (magic, minor, major) != (0xCAFEBABE, 0, expected):
            raise ValueError(f"wrong classfile version for {path}: minor={minor}, major={major}, expected={expected}")
        print(f"classfile {path}: major={major}, minor={minor}, release={release}", file=sys.stderr)


def check_if_requested(root, names):
    value = os.environ.get("AEK_JAVA_RELEASE")
    if value is not None:
        check_classes(root, int(value), names)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--release", type=int, required=True, choices=(17, 21, 25))
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("classes", nargs="+")
    args = parser.parse_args()
    check_classes(args.root, args.release, args.classes)


if __name__ == "__main__":
    main()
