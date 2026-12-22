"""Draw the kente strip used at the top of each page and above the footer.

A kente strip alternates two kinds of cloth: plain stretches where the
lengthwise warp stripes show, and design blocks where the crosswise weft covers
them. This builds one repeat of that on a 9-row grid and writes it as an SVG.

Run: python tools/art.py
"""

from pathlib import Path

COLOURS = {"G": "#E0A800", "E": "#1F6B4A", "R": "#B3202B", "K": "#1B1A17"}
WARP = "RRGEEEGRR"  # stripes running the length of the strip


def warp(width):
    return [WARP] * width


def bars(pattern):
    """Weft bars: one solid colour across the whole strip per column."""
    return [c * 9 for c in pattern]


def steps(ground, motif, centre):
    """A stepped diamond woven over nine columns."""
    columns = []
    for x in range(-4, 5):
        reach = 4 - abs(x)
        columns.append("".join(
            centre if abs(x) + abs(y) <= 1 else motif if abs(y) <= reach else ground
            for y in range(-4, 5)
        ))
    return columns


def checks(a, b, repeats):
    """Three-by-three checks."""
    return [
        "".join(a if (x // 3 + y // 3) % 2 == 0 else b for y in range(9))
        for x in range(3 * repeats)
    ]


EDGE = bars("KKGGKK")
STRIP = (
    warp(54) + EDGE + steps("E", "G", "K") + EDGE
    + warp(54) + EDGE + checks("K", "G", 5) + EDGE
    + warp(54) + EDGE + steps("R", "G", "K") + steps("R", "G", "K") + EDGE
)


def svg(columns):
    paths = {}
    for y in range(9):
        x = 0
        while x < len(columns):  # merge runs of one colour into one rectangle
            colour, start = columns[x][y], x
            while x < len(columns) and columns[x][y] == colour:
                x += 1
            paths.setdefault(colour, []).append(f"M{start} {y}h{x - start}v1h-{x - start}z")
    body = "".join(f'<path fill="{COLOURS[c]}" d="{"".join(d)}"/>' for c, d in paths.items())
    w = len(columns)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="9" '
        f'viewBox="0 0 {w} 9" shape-rendering="crispEdges">{body}</svg>\n'
    )


if __name__ == "__main__":
    out = Path(__file__).resolve().parent.parent / "assets/img/kente.svg"
    out.write_text(svg(STRIP))
    print(f"{out.name}: {len(STRIP)} columns")
