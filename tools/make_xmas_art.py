#!/usr/bin/env python3
"""Draws the Christmas sprites in assets/xmas/ from the letter grids below (one letter = one pixel)."""
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "assets/xmas"
COLORS = {
    "R": "#c62839", "r": "#9c1c2c", "W": "#ffffff", "w": "#d5e3ef", "S": "#f3c3a0", "K": "#3d2630",
    "N": "#a9764c", "n": "#855836", "C": "#8f1f2b", "c": "#6f1520", "Y": "#f7c46a", "G": "#d99a2b",
    "B": "#8a5a3c", "b": "#6d4329", "T": "#d9b48f", "D": "#4f3226", "E": "#2f7d55", "e": "#21603f",
    "O": "#e8833a", "P": "#f2867f",
}
ART = {
"santa": """
................RRRRR.......
..............RRRRRRRR......
.............RRRRRRRRR......
.............WWWWWWWWWW.....
............WW.SSSSKSS......
.....KK.......WSSSSSSSS.....
....NNNN......WWWPSWWWW.....
...NNNNNN.....WWWWWWWW......
..NNNNNNNN.....WWWWWWW......
..NNNNNNNNN..RRRWWWWWR......
.NNNNNNNNNN.RRRRRWWWRRRRWK..
.NNNnNNNNNN.RRRRRWWRRRRRWK..
.NNNNnNNNNN.KKKKKYYKKKK.....
CCNNNNNNNNN.RRRRRWWRRRR...CC
CCCCCCCCCCCCCCCCCCCCCCCCCCCC
YYYYYYYYYYYYYYYYYYYYYYYYYYYY
CCCCCCCCCCCCCCCCCCCCCCCCCCC.
.CCCCCCCCCCCCCCCCCCCCCCCCCC.
.cCCCCCCCCCCCCCCCCCCCCCCCc..
..cccccccccccccccccccccc....
.....G......G.......G......G
G....G......G.......G.....GG
GGGGGGGGGGGGGGGGGGGGGGGGGGG.
""",
"reindeer": """
..........D..D..D.D.
..........DD.D.DD.D.
...........DDD..DDD.
.............DD.D...
............BBBB....
...........BBBBBBB..
............BBBKBBB.
............BBBBBBBR
............BBBBTTT.
T..........RRRR.....
TBBBBBBBBBBBRRR.....
.BBBBBBBBBBBBBB.....
.BBBBBBBBBBBBB......
.BBBBBBBBBBBBB......
.BBTTTTTTTTBBB......
.BBB......bBBBB.....
BBbb.......bb.BB....
BB.bb.......bb.BB...
D...D........D..D...
""",
"gift1": """
..Y...Y..
.Y.Y.Y.Y.
..YYYYY..
RRRRYRRRR
RRRRYRRRR
.RRRYRRR.
.YYYYYYY.
.RRRYRRR.
.RRRYRRR.
""",
"gift2": """
..W...W..
.W.W.W.W.
..WWWWW..
EEEEWEEEE
EEEEWEEEE
.EEEWEEE.
.WWWWWWW.
.EEEWEEE.
.EEEWEEE.
""",
"tree": """
........Y........
.......YYY.......
........Y........
.......WWW.......
......WWWEE......
......EEEEe......
.....WWEEEee.....
....WWWWERee.....
....EEEEEEeee....
......EEEee......
.....WWWEEee.....
....WWWWWEEee....
...WWEEEEEEPee...
..WEEYEEEEEEeee..
.....EEEEEee.....
....WWWEEEEee....
...WWWWWWEEEee...
..WWEEREEEEEYee..
.WWEEEEEEEEEEeee.
WEEEEEEYEEEEReeee
.......nnn.......
.......nnn.......
""",
"snowman": """
.....KKKKKK.....
.....KKKKKK.....
.....RRRRRR.....
...KKKKKKKKKK...
.....WWWWWw.....
....WWKWWKWw....
....WWWOOOWw....
....WWWWWWWw....
.....RRRRRR.....
....RRRRRRRR....
D..WWWWWWRRww..D
.DDWWWKWWRRwwDD.
...WWWWWWWWww...
..WWWWKWWWWWww..
..WWWWWWWWWWww..
..WWWWKWWWWWww..
..WWWWWWWWWwww..
...WWWWWWWwww...
""",
"hat": """
.....RRRR....
...RRRRRRR...
..RRRRRRRRR..
WWRRRRRRRRR..
WWRRRRRRRRRR.
.WWWWWWWWWWWW
wWWWWWWWWWWWW
.wwwwwwwwwwww
""",
"candycane": """
..RRWW...
.RRRWWR..
WWR..RRR.
WWW...WWW
RRR...WWW
......RRR
......RRR
......WWW
......WWW
......RRR
......RRR
......WWW
......WWW
......RRR
""",
"stocking": """
.WWWWWWW..
.WWWWWWW..
.wwwwwww..
..RRRRR...
..RRRRR...
..RRRRR...
..RRRRR...
..RRRRRR..
.RRRRRRRR.
WWRRRRRRRR
WWRRRRRRWW
.RRRRRRRWW
""",
}

def svg(grid):
    rows = grid.strip("\n").split("\n")
    width = max(map(len, rows))
    rects = []
    for y, row in enumerate(rows):
        x = 0
        while x < len(row):
            run = 1
            while x + run < len(row) and row[x + run] == row[x]:
                run += 1
            if row[x] != ".":
                rects.append(f'<path fill="{COLORS[row[x]]}" d="M{x} {y}h{run}v1h-{run}z"/>')
            x += run
    size = f'viewBox="0 0 {width} {len(rows)}" width="{width * 4}" height="{len(rows) * 4}"'
    return f'<svg xmlns="http://www.w3.org/2000/svg" {size} shape-rendering="crispEdges">{"".join(rects)}</svg>\n'

def garland():
    """A 160-pixel garland with bulbs and bows, on the same grid as the picture of Bitz's room."""
    dots, bulbs = {}, "RYBO"
    COLORS["B"], blue = "#6fa8dc", COLORS["B"]
    for x in range(160):
        swag = (x % 40) / 40
        y = 1 + round(6 * 4 * swag * (1 - swag))
        for dy in range(4):
            if (x * 7 + dy * 5) % 11 > (1 if dy in (1, 2) else 5):
                dots[x, y + dy] = "e" if (x + dy * 2) % 3 else "E"
        if x % 40 in (8, 16, 24, 32):
            for dx in range(2):
                for dy in range(2):
                    dots[x + dx, y + 3 + dy] = bulbs[(x // 8) % 4]
    for x in (40, 80, 120):
        for row, line in enumerate(["RR.RR", "RRrRR", ".rRr.", ".R.R.", "R...R"]):
            for col, letter in enumerate(line):
                if letter != ".":
                    dots[x - 2 + col, 1 + row] = letter
    grid = "\n".join("".join(dots.get((x, y), ".") for x in range(160)) for y in range(13))
    out = svg(grid)
    COLORS["B"] = blue
    return out


def lights(first):
    """One 144px stretch of the string of lights; two versions with alternate bulbs, so they can twinkle in turn."""
    colors = ["#e2404f", "#f7c46a", "#3f9a6b", "#6fa8dc"]
    drops = [7, 11, 11, 7]
    wire = '<path d="M0 1Q72 19 144 1" fill="none" stroke="#3d4a45" stroke-width="1.5"/>' if first else ""
    bulbs = "".join(
        f'<ellipse cx="{18 + 36 * i}" cy="{drops[i] + 4}" rx="3.6" ry="5" fill="{c}"/>'
        f'<rect x="{16 + 36 * i}" y="{drops[i] - 3}" width="4" height="3.5" fill="#3d4a45"/>'
        for i, c in enumerate(colors) if (i % 2 == 0) == first)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 144 24" width="144" height="24">{wire}{bulbs}</svg>\n'

OUT.mkdir(parents=True, exist_ok=True)
for name, grid in ART.items():
    (OUT / f"{name}.svg").write_text(svg(grid))
(OUT / "garland.svg").write_text(garland())
(OUT / "lights-a.svg").write_text(lights(True))
(OUT / "lights-b.svg").write_text(lights(False))
print("wrote", len(ART) + 3, "files to assets/xmas/")
