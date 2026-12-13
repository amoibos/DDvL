"""The pictures of the game as RGB bytes: rooms (LAASPIC/p1...p22), title and publisher logo.

A picture of the game is 320x200. Room pictures and the logo have 16 colours in four bit planes,
the title has one byte per pixel.
"""
from pathlib import Path

from .unpack import unpack

WIDTH, HEIGHT = 320, 200
PLANES = 4
COLOURS = 16
PALETTE_BYTES = 2 * COLOURS     # in front of a picture: one word per colour
FULL_INTENSITY = 63             # of a colour channel of the VGA card
NIBBLE_STEP = 9                 # a palette nibble (0..7) in VGA intensities
LOGO_LEFT, LOGO_TOP, LOGO_WIDTH, LOGO_HEIGHT = 112, 50, 96, 100

# the 32 colours of the title picture: red, green, blue
TITLE_PALETTE = bytes.fromhex(
    "0000003020000c0c0c041018041418100c003424040404140404180c0c201010241818282020302c2c3438383c100800"
    "180c002010002414002c1c00342000382808382c103c34180808081010101818182020202424242c2c2c3434343c3c3c")


def rgb(red, green, blue):
    """Three VGA intensities as three bytes."""
    return bytes(value * 255 // FULL_INTENSITY for value in (red, green, blue))


def palette_from_words(raw):
    """The colours in front of a picture: red, blue and green in the nibbles of a word."""
    words = (raw[at] | raw[at + 1] << 8 for at in range(0, PALETTE_BYTES, 2))
    return [rgb(*(((word >> shift) & 0xF) * NIBBLE_STEP & FULL_INTENSITY for shift in (0, 12, 8)))
            for word in words]


def from_planes(planes, width, height, palette):
    """Pixels of a picture stored as four bit planes one behind the other."""
    size = width // 8 * height
    pixels = bytearray()
    for four in zip(*(planes[plane * size:(plane + 1) * size] for plane in range(PLANES))):
        for bit in range(7, -1, -1):
            pixels += palette[sum((byte >> bit & 1) << plane for plane, byte in enumerate(four))]
    return bytes(pixels)


def room_picture(folder, number):
    data = (Path(folder) / "LAASPIC" / f"p{number}").read_bytes()
    return from_planes(unpack(data[PALETTE_BYTES:]), WIDTH, HEIGHT, palette_from_words(data))


def title_picture(folder):
    """None if the game has none."""
    path = Path(folder) / "titel.vga"
    if not path.exists():
        return None
    colours = [rgb(*TITLE_PALETTE[at:at + 3]) for at in range(0, len(TITLE_PALETTE), 3)]
    return b"".join(colours[pixel % len(colours)] for pixel in unpack(path.read_bytes()))


def logo_picture(folder):
    """The logo of the publisher on black, None if the game has none."""
    path = Path(folder) / "attic.dat"
    if not path.exists():
        return None
    data = unpack(path.read_bytes())
    dimmed = bytes(value >> 1 & 0x77 for value in data[:PALETTE_BYTES])
    logo = from_planes(data[PALETTE_BYTES:], LOGO_WIDTH, LOGO_HEIGHT, palette_from_words(dimmed))
    screen = bytearray(WIDTH * HEIGHT * 3)
    for row in range(LOGO_HEIGHT):
        start = ((LOGO_TOP + row) * WIDTH + LOGO_LEFT) * 3
        screen[start:start + LOGO_WIDTH * 3] = logo[row * LOGO_WIDTH * 3:(row + 1) * LOGO_WIDTH * 3]
    return bytes(screen)
