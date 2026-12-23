"""Commands to the local film server of Minecraft (this PC only, 127.0.0.1).

    python tools/mc_rcon.py "list" "time set noon"

The password is read from the server's own folder and never printed.
"""
import os
import socket
import struct
import sys

HOME = os.path.join(os.path.expanduser("~"), "mc-film", "server")


class Rcon:
    def __init__(self, host="127.0.0.1", port=25575):
        with open(os.path.join(HOME, "rcon.txt"), encoding="ascii") as f:
            pw = f.read().strip()
        self.s = socket.create_connection((host, port), timeout=10)
        self.n = 0
        self._send(3, pw)
        rid, _, _ = self._read()
        if rid == -1:
            raise RuntimeError("the server refused the password")

    def _send(self, kind, text):
        self.n += 1
        body = struct.pack("<ii", self.n, kind) + text.encode("utf-8") + b"\x00\x00"
        self.s.sendall(struct.pack("<i", len(body)) + body)

    def _read(self):
        raw = self._exact(4)
        (size,) = struct.unpack("<i", raw)
        data = self._exact(size)
        rid, kind = struct.unpack("<ii", data[:8])
        return rid, kind, data[8:-2].decode("utf-8", "replace")

    def _exact(self, n):
        out = b""
        while len(out) < n:
            part = self.s.recv(n - len(out))
            if not part:
                raise RuntimeError("the server closed the line")
            out += part
        return out

    def cmd(self, text):
        self._send(2, text)
        return self._read()[2]

    def close(self):
        self.s.close()


if __name__ == "__main__":
    r = Rcon()
    for c in sys.argv[1:]:
        print(">", c)
        print(r.cmd(c))
    r.close()
