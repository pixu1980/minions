#!/usr/bin/env python3
"""Generate the Minions pixel-art brand assets with no third-party deps.

Draws a 32x32 pixel-art mascot (a yellow capsule worker with goggles and
overalls) and writes it out as the app icon, the in-app logo, the site
favicons and a scalable SVG. Everything is nearest-neighbour upscaled so the
pixels stay square and crisp at every size.

Run from the repo root:

    python3 tools/make-brand-art.py

Outputs:
    build/icon.png            1024x1024 app icon (cream background)
    build/icon.iconset/*.png  macOS iconset (iconutil turns it into .icns)
    build/icon.ico            Windows icon (16..256)
    build/icon.svg            scalable pixel-art icon
    docs/logo.png             in-app logo, transparent background
    docs/assets/logo.png      same file, site copy
    docs/favicon-32.png       site favicons
    docs/favicon-48.png
    docs/favicon-192.png
    docs/assets/favicon-48.png
    docs/favicon.ico
"""

from __future__ import annotations

import os
import struct
import zlib

W = H = 32

PALETTE = {
    "o": "#241B14",  # outline
    "y": "#F5D22B",  # body
    "Y": "#FFE873",  # body highlight
    "s": "#D9AE18",  # body shade
    "m": "#C3CAD3",  # goggle metal
    "M": "#7D8794",  # goggle strap / metal shade
    "w": "#FFFFFF",  # eye white
    "i": "#6B4A2F",  # iris
    "k": "#14100C",  # black (pupil, gloves, boots)
    "b": "#3E6FB0",  # overalls
    "B": "#2C5183",  # overalls shade
    "L": "#5B8FD1",  # overalls highlight
    "c": "#FFF8E7",  # cream background
    "r": "#6E1423",  # brand red
}


def rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))


def build_sprite() -> list[list[str]]:
    """Return the 32x32 sprite as rows of palette keys ('.' = transparent)."""
    grid = [["." for _ in range(W)] for _ in range(H)]

    def px(x: int, y: int, c: str) -> None:
        if 0 <= x < W and 0 <= y < H:
            grid[y][x] = c

    def rect(x0: int, y0: int, x1: int, y1: int, c: str) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px(x, y, c)

    def ellipse(cx: float, cy: float, rx: float, ry: float, c: str) -> None:
        for y in range(H):
            for x in range(W):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    px(x, y, c)

    # Body: a capsule, outline first then fill.
    ellipse(15.5, 15.5, 8.8, 12.8, "o")
    ellipse(15.5, 15.5, 7.8, 11.8, "y")

    # Light on the left, shade on the right, so it reads as a rounded body.
    for y in range(H):
        for x in range(W):
            if grid[y][x] == "y":
                if x <= 11 and y <= 15:
                    px(x, y, "Y")
                elif x >= 20:
                    px(x, y, "s")

    # Goggle strap across the face.
    rect(6, 10, 25, 11, "M")
    rect(6, 10, 7, 11, "o")
    rect(24, 10, 25, 11, "o")

    # One big round lens: metal rim, white eye, small iris and pupil.
    ellipse(15.5, 12.5, 5.7, 4.8, "o")
    ellipse(15.5, 12.5, 4.8, 4.0, "m")
    ellipse(15.5, 12.5, 3.4, 2.9, "w")
    ellipse(15.5, 12.5, 1.7, 1.7, "i")
    ellipse(15.5, 12.5, 0.9, 0.9, "k")
    px(13, 11, "w")
    px(14, 11, "w")

    # A small smile.
    rect(14, 18, 17, 18, "o")
    px(13, 17, "o")
    px(18, 17, "o")

    # Overalls with a front pocket and two straps.
    rect(9, 20, 22, 28, "o")
    rect(10, 20, 21, 27, "b")
    rect(10, 20, 21, 20, "L")
    rect(19, 20, 21, 27, "B")
    rect(10, 16, 11, 20, "o")
    rect(10, 16, 10, 20, "b")
    rect(20, 16, 21, 20, "o")
    rect(21, 16, 21, 20, "b")
    rect(12, 22, 18, 25, "o")
    rect(13, 23, 17, 24, "B")

    # Arms and gloves.
    rect(3, 19, 7, 24, "o")
    rect(4, 19, 6, 23, "y")
    rect(4, 19, 4, 22, "Y")
    rect(3, 25, 7, 27, "o")
    rect(4, 25, 6, 26, "k")
    rect(24, 19, 28, 24, "o")
    rect(25, 19, 27, 23, "y")
    rect(27, 19, 27, 22, "s")
    rect(24, 25, 28, 27, "o")
    rect(25, 25, 27, 26, "k")

    # Legs and boots.
    rect(10, 28, 13, 30, "o")
    rect(10, 28, 12, 29, "b")
    rect(18, 28, 21, 30, "o")
    rect(19, 28, 21, 29, "b")
    rect(9, 30, 14, 31, "o")
    rect(17, 30, 22, 31, "o")

    return grid


def to_rgba(grid: list[list[str]], background: str | None) -> list[list[tuple[int, int, int, int]]]:
    rows: list[list[tuple[int, int, int, int]]] = []
    for y in range(H):
        row: list[tuple[int, int, int, int]] = []
        for x in range(W):
            key = grid[y][x]
            if key == ".":
                if background is None:
                    row.append((0, 0, 0, 0))
                else:
                    row.append((*rgb(background), 255))
            else:
                row.append((*rgb(PALETTE[key]), 255))
        rows.append(row)
    return rows


def upscale(rows: list[list[tuple[int, int, int, int]]], scale: int) -> list[list[tuple[int, int, int, int]]]:
    out: list[list[tuple[int, int, int, int]]] = []
    for row in rows:
        expanded = [px for px in row for _ in range(scale)]
        for _ in range(scale):
            out.append(list(expanded))
    return out


def png_bytes(rows: list[list[tuple[int, int, int, int]]]) -> bytes:
    height = len(rows)
    width = len(rows[0])
    raw = b"".join(b"\x00" + b"".join(bytes(px) for px in row) for row in rows)

    def chunk(tag: bytes, data: bytes) -> bytes:
        return (
            struct.pack(">I", len(data))
            + tag
            + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        )

    return (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )


def write_png(path: str, grid: list[list[str]], background: str | None, size: int) -> bytes:
    scale = max(1, size // W)
    rows = upscale(to_rgba(grid, background), scale)
    data = png_bytes(rows)
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(data)
    return data


def write_ico(path: str, blobs: list[tuple[int, bytes]]) -> None:
    count = len(blobs)
    header = struct.pack("<HHH", 0, 1, count)
    offset = 6 + 16 * count
    entries = b""
    payload = b""
    for size, blob in blobs:
        dimension = 0 if size >= 256 else size
        entries += struct.pack("<BBBBHHII", dimension, dimension, 0, 0, 1, 32, len(blob), offset)
        offset += len(blob)
        payload += blob
    with open(path, "wb") as handle:
        handle.write(header + entries + payload)


def write_svg(path: str, grid: list[list[str]], background: str | None) -> None:
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        'shape-rendering="crispEdges">'
    ]
    if background is not None:
        parts.append(f'<rect width="{W}" height="{H}" fill="{background}"/>')
    for y in range(H):
        for x in range(W):
            key = grid[y][x]
            if key == ".":
                continue
            parts.append(f'<rect x="{x}" y="{y}" width="1" height="1" fill="{PALETTE[key]}"/>')
    parts.append("</svg>")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write("\n".join(parts))


# A 5x7 bitmap font, only the glyphs the wordmark and the social card need.
FONT = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "M": ["10001", "11011", "10101", "10001", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
}


def canvas(width: int, height: int, background: tuple[int, int, int, int]) -> list[list[tuple[int, int, int, int]]]:
    return [[background for _ in range(width)] for _ in range(height)]


def fill_rect(
    pixels: list[list[tuple[int, int, int, int]]],
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    color: tuple[int, int, int, int],
) -> None:
    for y in range(max(0, y0), min(len(pixels), y1 + 1)):
        row = pixels[y]
        for x in range(max(0, x0), min(len(row), x1 + 1)):
            row[x] = color


def draw_text(
    pixels: list[list[tuple[int, int, int, int]]],
    text: str,
    x: int,
    y: int,
    scale: int,
    color: tuple[int, int, int, int],
    spacing: int = 1,
) -> int:
    cursor = x
    for character in text:
        glyph = FONT.get(character)
        if glyph:
            for gy, row in enumerate(glyph):
                for gx, bit in enumerate(row):
                    if bit == "1":
                        fill_rect(
                            pixels,
                            cursor + gx * scale,
                            y + gy * scale,
                            cursor + gx * scale + scale - 1,
                            y + gy * scale + scale - 1,
                            color,
                        )
        cursor += (5 + spacing) * scale
    return cursor


def social_card(grid: list[list[str]]) -> list[list[tuple[int, int, int, int]]]:
    """A 1200x630 link preview: the mascot beside the pixel wordmark."""
    width, height = 1200, 630
    cream = (*rgb(PALETTE["c"]), 255)
    ink = (*rgb(PALETTE["o"]), 255)
    red = (*rgb(PALETTE["r"]), 255)
    muted = (*rgb(PALETTE["M"]), 255)

    pixels = canvas(width, height, cream)
    fill_rect(pixels, 0, 0, width - 1, 23, red)
    fill_rect(pixels, 0, height - 24, width - 1, height - 1, red)

    sprite = to_rgba(grid, None)
    scale = 9
    origin_x, origin_y = 64, 144
    for y in range(H):
        for x in range(W):
            r, g, b, a = sprite[y][x]
            if a:
                fill_rect(
                    pixels,
                    origin_x + x * scale,
                    origin_y + y * scale,
                    origin_x + x * scale + scale - 1,
                    origin_y + y * scale + scale - 1,
                    (r, g, b, 255),
                )

    draw_text(pixels, "MINIONS", 400, 176, 16, ink)
    draw_text(pixels, "AI OFFICE", 404, 330, 6, red)
    draw_text(pixels, "RUN AN OFFICE OF AGENTS", 404, 412, 4, muted)
    draw_text(pixels, "ON YOUR OWN MACHINE", 404, 456, 4, muted)
    return pixels


def main() -> None:
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    os.chdir(root)

    grid = build_sprite()

    # App icon: cream background, all sizes.
    write_png("build/icon.png", grid, PALETTE["c"], 1024)
    write_svg("build/icon.svg", grid, PALETTE["c"])

    iconset = "build/icon.iconset"
    os.makedirs(iconset, exist_ok=True)
    for size, name in (
        (16, "icon_16x16.png"),
        (32, "icon_16x16@2x.png"),
        (32, "icon_32x32.png"),
        (64, "icon_32x32@2x.png"),
        (128, "icon_128x128.png"),
        (256, "icon_128x128@2x.png"),
        (256, "icon_256x256.png"),
        (512, "icon_256x256@2x.png"),
        (512, "icon_512x512.png"),
        (1024, "icon_512x512@2x.png"),
    ):
        write_png(os.path.join(iconset, name), grid, PALETTE["c"], size)

    ico_blobs = [
        (size, write_png(f"/tmp/minions-{size}.png", grid, PALETTE["c"], size))
        for size in (16, 32, 48, 64, 128, 256)
    ]
    write_ico("build/icon.ico", ico_blobs)

    # In-app logo: transparent, so it sits on the titlebar.
    write_png("docs/logo.png", grid, None, 512)
    write_png("docs/assets/logo.png", grid, None, 512)

    # Site favicons.
    write_png("docs/favicon-32.png", grid, PALETTE["c"], 32)
    write_png("docs/favicon-48.png", grid, PALETTE["c"], 48)
    write_png("docs/favicon-192.png", grid, PALETTE["c"], 192)
    write_png("docs/assets/favicon-48.png", grid, PALETTE["c"], 48)
    favicon_blobs = [
        (size, write_png(f"/tmp/minions-fav-{size}.png", grid, PALETTE["c"], size))
        for size in (16, 32, 48, 64)
    ]
    write_ico("docs/favicon.ico", favicon_blobs)

    # Social card, referenced by the README and by the site's og:image tags.
    card = png_bytes(social_card(grid))
    for path in ("docs/media/og-landing.png", "docs/media/og-landing-060.png", "docs/media/og.png"):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as handle:
            handle.write(card)

    print("brand art written")


if __name__ == "__main__":
    main()
