#!/usr/bin/env python3
"""Read-only validation of the shared UBI FIT images."""
import pathlib
import struct
import subprocess
import sys
import tempfile

def prop(path, node, name, typ=None):
    args = ["fdtget"]
    if typ:
        args += ["-t", typ]
    return subprocess.check_output(args + [str(path), node, name], text=True).strip()

def nodes(path, node):
    return subprocess.check_output(["fdtget", "-l", str(path), node], text=True).split()

def inspect(path, production):
    data = path.read_bytes()
    assert data[:4] == bytes.fromhex("d00dfeed"), f"{path}: not FIT"
    total = struct.unpack_from(">I", data, 4)[0]
    assert 40 <= total <= len(data), "invalid FIT header size"
    images = {n: prop(path, "/images/"+n, "type") for n in nodes(path, "/images")}
    assert "kernel" in images.values(), images
    fdt = next(n for n,t in images.items() if t == "flat_dt")
    def extract(name):
        node = "/images/"+name
        try:
            start = int(prop(path, node, "data-position", "x"), 16)
        except subprocess.CalledProcessError:
            try:
                start = ((total + 3) & ~3) + int(prop(path, node, "data-offset", "x"), 16)
            except subprocess.CalledProcessError:
                return bytes(int(v,16) for v in prop(path, node, "data", "bx").split())
        size = int(prop(path, node, "data-size", "x"), 16)
        assert start >= 0 and size > 0 and start+size <= len(data), "invalid external FIT payload"
        return data[start:start+size]
    with tempfile.TemporaryDirectory() as tmp:
        dtb = pathlib.Path(tmp)/"board.dtb"
        dtb.write_bytes(extract(fdt))
        assert "fiberhome,hg5580a-ubi" in prop(dtb, "/", "compatible").split()
        bootargs = prop(dtb, "/chosen", "bootargs")
        assert "ubi.block=0,fit" in bootargs and "root=/dev/mtdblock" not in bootargs, bootargs
        assert int(prop(dtb, "/chosen", "rootdisk", "x"),16) != 0
        print(path.name, "bootargs:", bootargs)
    if production:
        root = next(n for n in images if n.startswith("rootfs"))
        assert extract(root)[:4] == b"hsqs", "FIT rootfs is not squashfs"
        # Gross partition upper bound only; actual UBI volume capacity depends
        # on the device's existing volumes, reserved PEBs and bad blocks.
        assert len(data) < 0x0e6e0000, "FIT exceeds the entire UBI partition"
    print(path.name, len(data), "bytes;", images)

inspect(pathlib.Path(sys.argv[1]), True)
inspect(pathlib.Path(sys.argv[2]), False)
