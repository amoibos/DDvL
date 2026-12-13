"""One-off conversion:

    python -m laas.extract PATH/laas.exe [MUSIK.BIN]

The tunes of the game live in the data segment of the program file. This tool cuts them out
as `MUSIK.BIN` (4172 bytes from offset 0x064C of the data segment) and puts the file next to
the other game files. The engine needs it: the parser scripts read from it, without it the
game does not understand commands. Everything else is in the source or in the files of the
game; the engine needs no executable.
"""
import struct
import sys
from pathlib import Path

EXE_SIZE = 188976
DSEG = 0x202F0                    # linear address of the data segment in the loaded image
MUSIC = (0x064C, 0x1698)          # start and end of the tunes in the data segment


def extract(exe_path, target):
    exe = Path(exe_path).read_bytes()
    if len(exe) != EXE_SIZE:
        raise SystemExit(f"{exe_path}: andere Fassung des Spiels (erwartet {EXE_SIZE} Bytes, gefunden {len(exe)})")
    image = exe[struct.unpack_from("<H", exe, 8)[0] * 16:]
    Path(target).write_bytes(image[DSEG + MUSIC[0]:DSEG + MUSIC[1]])


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    exe = Path(sys.argv[1])
    extract(exe, sys.argv[2] if len(sys.argv) > 2 else exe.with_name("MUSIK.BIN"))
