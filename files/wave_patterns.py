"""
Wave-line patterns for ysabelwang.github.io, drawn with matplotlib.

The site header, footer and Recent News cards use images/tides.svg: thin white
lines on slate whose waves are the five main tidal constituents (M2, S2, N2,
K1, O1), with 3 days of "time" across 2880 px. Lines bunch together and fan
apart but never cross. To regenerate it:

    python wave_patterns.py --only silk --tidal --web
    # -> wave_patterns_out/tidal.png        (preview)
    #    wave_patterns_out/tidal_days.png   (same, with day markers)
    #    wave_patterns_out/tidal-web.svg    (copy to images/tides.svg)

Other patterns kept from the design drafts (seamless repeating tiles):

    python wave_patterns.py                # curls, crests, bands, flow, silk
    python wave_patterns.py --only flow    # just one
    python wave_patterns.py --fg "#22324a" --bg "#fff4ea"   # another colourway
    python wave_patterns.py --alpha 0.6    # line opacity for silk / tidal

Outputs go to ./wave_patterns_out/ (<name>.svg, <name>.png, sheet.png).
Needs numpy and matplotlib.
"""
import argparse
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon

TILE_W, TILE_H = 480.0, 320.0      # tile size in "pixels" (data units)
SLATE = "#3e4f66"                  # site's --line colour
WHITE = "#ffffff"


# ---------------------------------------------------------------- helpers
def periodic_offsets():
    """Every element is drawn 9 times (tile and its 8 neighbours) and the axes
    clip to one tile, so shapes crossing an edge reappear on the opposite edge."""
    for dx in (-TILE_W, 0.0, TILE_W):
        for dy in (-TILE_H, 0.0, TILE_H):
            yield dx, dy


def blend(fg, bg, alpha):
    """Monotone: a fainter line is the line colour mixed toward the background,
    not a transparent line, so overlaps at tile edges leave no visible seam."""
    f, b = np.array(matplotlib.colors.to_rgb(fg)), np.array(matplotlib.colors.to_rgb(bg))
    return tuple(alpha * f + (1 - alpha) * b)


BG = SLATE   # set in main(); used by line() to blend faint lines


def line(ax, x, y, fg, lw, alpha=1.0):
    color = blend(fg, BG, alpha) if alpha < 1 else fg
    for dx, dy in periodic_offsets():
        ax.plot(x + dx, y + dy, color=color, lw=lw,
                solid_capstyle="round", solid_joinstyle="round")


def fill(ax, x, y, color, alpha=1.0):
    for dx, dy in periodic_offsets():
        ax.add_patch(Polygon(np.column_stack([x + dx, y + dy]), closed=True,
                             facecolor=color, edgecolor="none", alpha=alpha))


# ---------------------------------------------------------------- 1. curls
def curls(ax, fg, bg):
    """Bundles of lines that sweep in from the left and roll up into spirals."""
    rng = np.random.default_rng(4)
    # gentle background flow lines
    x = np.linspace(0, TILE_W, 241)
    for i in range(10):
        y0 = i * TILE_H / 10 + 8
        y = y0 + 9 * np.sin(2 * np.pi * 2 * x / TILE_W + i) + 5 * np.sin(2 * np.pi * 3 * x / TILE_W)
        line(ax, x, y, fg, 0.9, 0.45)
    centres = [(70, 70), (300, 45), (190, 175), (420, 200), (80, 265), (330, 290)]
    for cx, cy in centres:
        size = rng.uniform(22, 30)
        turns = 1.6
        strands = []
        for k in range(7):                               # 7 parallel strands per curl
            th = np.linspace(0, 2 * np.pi * turns, 200)
            r = 1.5 + k * 3.0 + th / (2 * np.pi * turns) * size
            sx, sy = cx + r * np.cos(th), cy - r * np.sin(th)
            # tail: leaves the outer end of the spiral and flows off to the left, fanning out
            u = np.linspace(0, 150 - k * 8, 70)
            tx = sx[-1] - u
            ty = sy[-1] + (6 + k * 2.2) * np.sin(u / 40) + u * 0.05 * (k - 3)
            strands.append((np.r_[sx, tx], np.r_[sy, ty]))
        # a background-coloured halo under the whole curl lets it sit on top of
        # earlier lines without a hard-edged cut-out
        for sx, sy in strands:
            line(ax, sx, sy, bg, 5.0)
        for sx, sy in strands:
            line(ax, sx, sy, fg, 1.0)
    return ax


# ---------------------------------------------------------------- 2. crests
def crest_shape(px, py, R, base):
    """A breaking-wave crest (y axis points down): a filled ribbon that rises
    from the swell at `base`, rolls over to the right and tapers to a hook.
    Returns the outline and the spiral centreline (for engraving lines)."""
    th = np.linspace(np.pi, -0.75 * np.pi, 160)          # left -> over the top -> curling in
    t = (np.pi - th) / (1.75 * np.pi)                    # 0 -> 1 along the curl
    r = R * np.exp(-0.7 * t)                             # shrinking spiral
    width = 0.7 * R * (1 - t) ** 1.2 + 0.8               # ribbon tapers to a point
    cx, cy = px + r * np.cos(th), py - r * np.sin(th)
    nx, ny = np.cos(th), -np.sin(th)
    ox, oy = cx + nx * width / 2, cy + ny * width / 2
    ix, iy = cx - nx * width / 2, cy - ny * width / 2
    # back of the wave: a smooth slope from the trough up to the start of the curl
    b = np.linspace(0, 1, 40)
    bx = (px - 3.6 * R) + b * (ox[0] - (px - 3.6 * R))
    by = base + (oy[0] - base) * (1 - np.cos(b * np.pi / 2))
    xs = np.r_[bx, ox, ix[::-1], px + 0.2 * R, px - 3.6 * R]
    ys = np.r_[by, oy, iy[::-1], base, base]
    return xs, ys, (cx, cy, th, width)


def crests(ax, fg, bg):
    """Engraved look: rows of swells drawn as hatching, each with solid crests
    that curl over to the right and shed little foam fingers."""
    rows = 3
    rh = TILE_H / rows
    x = np.linspace(0, TILE_W, 241)
    A = 10
    for rrow in range(rows):
        y0 = rrow * rh + rh * 0.62
        shift = (rrow % 2) * TILE_W / 4
        phase = 2 * np.pi * (x - shift) / (TILE_W / 2)
        # hatching below the swell surface, flattening with depth
        for k in range(10):
            y = y0 + k * 5.0 + A * (1 - k / 12) * np.sin(phase)
            line(ax, x, y, fg, 1.6 - k * 0.07)
        for c in range(2):
            px = shift + TILE_W / 2 * (c + 0.75)            # swell peak (smallest y)
            base = y0 - A + 2
            R = 26
            py = base - 0.95 * R
            xs, ys, (cx, cy, th, w) = crest_shape(px, py, R, base)
            fill(ax, xs + 0, ys + 0, bg)                     # knock out hatching behind
            sx, sy = (xs - xs.mean()) * 0.96 + xs.mean(), (ys - ys.mean()) * 0.96 + ys.mean()
            fill(ax, sx, sy, fg)
            # engraving: thin background-coloured lines following the curl
            for f in (-0.25, 0.0, 0.22):
                n = int(len(th) * (0.62 - abs(f) * 0.4))
                line(ax, (cx + np.cos(th) * w * f)[:n], (cy - np.sin(th) * w * f)[:n], bg, 0.8)
            # foam fingers falling from the lip
            lipx, lipy = cx[45], cy[45]
            for j in range(5):
                a = np.linspace(0, 1, 14)
                fx = lipx + 6 + j * 4.5 + 6 * a
                fy = lipy - 2 + j * 3.0 + 9 * a ** 1.6
                line(ax, fx, fy, fg, 1.4)


# ---------------------------------------------------------------- 3. bands
def bands(ax, fg, bg):
    """Bundles of parallel sine lines; line weight varies inside each bundle
    and each bundle has its own strength (monotone stand-in for colour)."""
    n = 7
    bh = TILE_H / n
    weights = [2.4, 1.2, 1.2, 2.4, 0.8, 1.6]
    strength = [1.0, 0.55, 0.8, 0.4, 0.9, 0.6, 0.7]
    x = np.linspace(0, TILE_W, 241)
    for b in range(n):
        for k, wt in enumerate(weights):
            y = b * bh + k * 5.4 + 16 * np.sin(2 * np.pi * x / TILE_W)
            line(ax, x, y, fg, wt, strength[b])


# ---------------------------------------------------------------- 4. flow
def flow(ax, fg, bg):
    """Many fine lines whose amplitude and phase drift slowly from one line to
    the next, so they bunch together and spread apart. Every fifth line is heavier."""
    n = 64
    d = TILE_H / n
    x = np.linspace(0, TILE_W, 241)
    for i in range(n):
        a = 10 + 9 * np.sin(2 * np.pi * 2 * i / n)
        ph = 2 * np.pi * i / n
        y = i * d + a * np.sin(2 * np.pi * 2 * x / TILE_W + ph) + 4 * np.sin(2 * np.pi * x / TILE_W + 2 * ph)
        heavy = i % 5 == 0
        line(ax, x, y, fg, 2.2 if heavy else 0.7, 0.55 if heavy else 1.0)


# ---------------------------------------------------------------- 5. silk
SILK_W, SILK_H = 1440.0, 960.0    # big tile: the repeat is wider than a laptop screen
SILK_ALPHA = 0.80                 # line opacity


def silk_lines(n=66, seed=11, samples=1441, w=SILK_W, h=SILK_H):
    """y-positions of the silk lines, shape (n, samples), that never cross.

    Each line is the previous line plus a gap that is never negative, so lines
    can bunch up and even touch (overlap) but can't pass through each other.
    The gaps at every x add up to exactly one tile height, so the last line
    meets the first line of the next tile and the pattern still repeats.

    Several wave trains with different lengths, directions and depths are
    summed, so the lines look like a few swells running into each other
    instead of one wave repeated.
    """
    rng = np.random.default_rng(seed)
    x = np.linspace(0, w, samples)
    X = 2 * np.pi * x / w
    s = (np.arange(n) / n)[:, None]                      # position down the stack, 0..1
    S = 2 * np.pi * s

    # the swell every line rides on: three wave trains of different lengths
    base = 0 * X
    for k, amp in ((1, 30), (2, 16), (3, 9), (5, 4)):
        base = base + amp * rng.uniform(0.6, 1.0) * np.sin(k * X + rng.uniform(0, 2 * np.pi))

    # gap weights = exp(sum of wave trains in x and depth): always positive, and
    # large swings squeeze neighbouring lines together (bundles) or fan them out.
    # (k, l) = cycles across the tile, cycles down the stack; l != 0 tilts a train.
    expo = 0 * (X + S)
    # More cycles down the stack (l) keep each train's push local, so a bundle
    # forms in one place without dragging the whole stack with it.
    for k, l, amp in ((1, 2, 0.55), (2, 3, 0.5), (2, -3, 0.45), (3, 4, 0.4),
                      (4, -2, 0.3), (5, 5, 0.25), (1, -4, 0.4), (3, -5, 0.3)):
        expo = expo + amp * rng.uniform(0.7, 1.2) * np.sin(k * X + l * S + rng.uniform(0, 2 * np.pi))
    wts = np.exp(0.8 * expo)                            # 0.8 keeps the swells gentle
    gaps = h * wts / wts.sum(axis=0)                     # each column sums to one tile height
    y = base + np.vstack([np.zeros(samples), np.cumsum(gaps, axis=0)[:-1]])
    return x, y


def silk(ax, fg, bg, n=66, seed=11, alpha=None):
    """Sparse, thin, even-weight lines: several swells interacting, bunching
    and spreading, never crossing. Lines are slightly see-through."""
    alpha = SILK_ALPHA if alpha is None else alpha
    x, y = silk_lines(n, seed)
    for yi in y:
        # the lines already span the full width and repeat left-right exactly,
        # so only vertical copies are needed (no doubled ends at the side edges)
        for dy in (-SILK_H, 0.0, SILK_H):
            ax.plot(x, yi + dy, color=fg, lw=0.8, alpha=alpha, solid_capstyle="butt")


PATTERNS = {"curls": curls, "crests": crests, "bands": bands, "flow": flow, "silk": silk}
SIZES = {"silk": (SILK_W, SILK_H)}   # others use TILE_W x TILE_H


def size_of(name):
    return SIZES.get(name, (TILE_W, TILE_H))


TITLES = {"curls": "1 · Curls", "crests": "2 · Engraved crests",
          "bands": "3 · Banded swells", "flow": "4 · Flow lines", "silk": "5 · Silk lines"}


# ---------------------------------------------------------------- output
def new_tile_axes(fig, rect, bg, w=TILE_W, h=TILE_H):
    ax = fig.add_axes(rect)
    ax.set_xlim(0, w)
    ax.set_ylim(h, 0)                      # y down, like the web
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_facecolor(bg)
    ax.add_patch(plt.Rectangle((0, 0), w, h, color=bg, zorder=-10))
    return ax


def draw(name, ax, fg, bg, reps=1):
    """Draw `reps` x `reps` tiles into ax (reps>1 shows the seams are invisible)."""
    for i in range(reps):
        for j in range(reps):
            w, h = size_of(name)
            sub = ax.inset_axes([i / reps, j / reps, 1 / reps, 1 / reps])
            sub.set_xlim(0, w)
            sub.set_ylim(h, 0)
            sub.axis("off")
            PATTERNS[name](sub, fg, bg)


def save_tile(name, fg, bg, out):
    dpi = 100
    w, h = size_of(name)
    fig = plt.figure(figsize=(w / dpi, h / dpi), dpi=dpi, facecolor=bg)
    ax = new_tile_axes(fig, [0, 0, 1, 1], bg, w, h)
    PATTERNS[name](ax, fg, bg)
    for ext in ("svg", "png"):
        fig.savefig(os.path.join(out, f"{name}.{ext}"), facecolor=bg, dpi=dpi * 2)
    plt.close(fig)


def save_sheet(names, fg, bg, out):
    fig = plt.figure(figsize=(14, 4.9 * len(names) / 2 + 0.6), facecolor="#edf1f5")
    cols = 2
    rows = int(np.ceil(len(names) / cols))
    for k, name in enumerate(names):
        r, c = divmod(k, cols)
        left = 0.03 + c * 0.49
        bottom = 1 - (r + 1) / rows + 0.03
        ax = new_tile_axes(fig, [left, bottom, 0.45, 1 / rows - 0.08], bg, *size_of(name))
        draw(name, ax, fg, bg, reps=2)
        fig.text(left, bottom + 1 / rows - 0.045, TITLES[name], fontsize=13,
                 fontweight="bold", color="#22324a")
    fig.savefig(os.path.join(out, "sheet.png"), dpi=110, facecolor=fig.get_facecolor())
    plt.close(fig)


def save_silk_web_svg(path, color="#ffffff", alpha=None, width=1.1, step=6):
    """A small hand-written SVG of the silk tile for the website: transparent
    background (the page supplies the slate), one <path> per line, coordinates
    rounded, so it stays light enough to load as a CSS background."""
    alpha = SILK_ALPHA if alpha is None else alpha
    x, y = silk_lines(samples=int(SILK_W // step) + 1)
    paths = []
    for dy in (-SILK_H, 0.0, SILK_H):
        for yi in y + dy:
            if yi.max() < -4 or yi.min() > SILK_H + 4:
                continue                                  # copy never shows inside the tile
            pts = " ".join(f"{a:.0f} {b:.1f}" for a, b in zip(x, yi))
            paths.append(f'<path d="M{pts}"/>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{SILK_W:.0f}" height="{SILK_H:.0f}" '
           f'viewBox="0 0 {SILK_W:.0f} {SILK_H:.0f}"><g fill="none" stroke="{color}" '
           f'stroke-opacity="{alpha}" stroke-width="{width}">' + "".join(paths) + "</g></svg>")
    with open(path, "w") as f:
        f.write(svg)


# ---------------------------------------------------------------- 6. tidal silk
# Main tidal constituents: period in hours, and a typical relative amplitude
# (semidiurnal-dominated coast, roughly like the US East Coast).
TIDES = {"M2": (12.4206, 1.00), "S2": (12.0000, 0.22), "N2": (12.6583, 0.21),
         "K1": (23.9345, 0.30), "O1": (25.8193, 0.22)}
TIDAL_W, TIDAL_H = 2880.0, 960.0   # one wide image; tides never repeat, so it can't tile sideways
TIDAL_HOURS = 72.0                 # hours of "time" across the image (3 days)


def tidal_lines(n=66, seed=11, samples=2881, w=TIDAL_W, h=TIDAL_H, hours=TIDAL_HOURS):
    """Silk lines where the x axis is time and every wave is a tidal constituent.

    Same no-crossing construction as silk_lines (stacked gaps that are never
    negative and sum to one image height, so it still tiles top-to-bottom).
    The swell all lines ride on is the tide itself (M2+S2+N2+K1+O1), and the
    bunching/fanning comes from the same constituents tilted through the stack.
    Because the periods are incommensurate the pattern never repeats sideways.
    """
    rng = np.random.default_rng(seed)
    x = np.linspace(0, w, samples)
    t = x / w * hours                                    # hours
    s = (np.arange(n) / n)[:, None]
    S = 2 * np.pi * s
    om = {k: 2 * np.pi / p for k, (p, _) in TIDES.items()}

    # the tide: every line rides on this predicted water level
    base = 0 * t
    for k, (p, a) in TIDES.items():
        base = base + 34 * a * np.cos(om[k] * t - rng.uniform(0, 2 * np.pi))

    # each constituent also travels down the stack (l cycles), squeezing lines
    # together where it peaks and spreading them where it troughs
    expo = 0 * (t + S)
    for (k, l, amp) in (("M2", 2, 0.55), ("S2", -3, 0.35), ("N2", 3, 0.3),
                        ("K1", -2, 0.45), ("O1", 4, 0.35), ("M2", -5, 0.25)):
        expo = expo + amp * np.sin(om[k] * t + l * S + rng.uniform(0, 2 * np.pi))
    wts = np.exp(0.8 * expo)
    gaps = h * wts / wts.sum(axis=0)
    y = base + np.vstack([np.zeros(samples), np.cumsum(gaps, axis=0)[:-1]])
    return x, y


def save_tidal(path_png, fg=WHITE, bg=SLATE, alpha=None, label=False):
    alpha = SILK_ALPHA if alpha is None else alpha
    x, y = tidal_lines()
    dpi = 100
    fig = plt.figure(figsize=(TIDAL_W / dpi, TIDAL_H / dpi), dpi=dpi, facecolor=bg)
    ax = new_tile_axes(fig, [0, 0, 1, 1], bg, TIDAL_W, TIDAL_H)
    for yi in y:
        for dy in (-TIDAL_H, 0.0, TIDAL_H):
            ax.plot(x, yi + dy, color=fg, lw=0.8, alpha=alpha, solid_capstyle="butt")
    if label:   # day ticks, only for checking
        for d in range(int(TIDAL_HOURS // 24) + 1):
            xx = d * 24 / TIDAL_HOURS * TIDAL_W
            ax.axvline(xx, color="#f28c38", lw=1.5)
            ax.text(xx + 8, 30, f"day {d}", color="#f28c38", fontsize=14, fontweight="bold")
    fig.savefig(path_png, facecolor=bg, dpi=dpi)
    plt.close(fig)


def save_tidal_web_svg(path, color="#ffffff", alpha=None, width=1.1, step=8):
    """Transparent SVG of tidal.png for the website (the page supplies the slate).
    Repeats top-to-bottom only; tides never repeat, so it must not tile sideways."""
    alpha = SILK_ALPHA if alpha is None else alpha
    x, y = tidal_lines(samples=int(TIDAL_W // step) + 1)
    paths = []
    for dy in (-TIDAL_H, 0.0, TIDAL_H):
        for yi in y + dy:
            if yi.max() < -4 or yi.min() > TIDAL_H + 4:
                continue
            paths.append('<path d="M' + " ".join(f"{a:.0f} {b:.1f}" for a, b in zip(x, yi)) + '"/>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{TIDAL_W:.0f}" height="{TIDAL_H:.0f}" '
           f'viewBox="0 0 {TIDAL_W:.0f} {TIDAL_H:.0f}"><g fill="none" stroke="{color}" '
           f'stroke-opacity="{alpha}" stroke-width="{width}">' + "".join(paths) + "</g></svg>")
    with open(path, "w") as f:
        f.write(svg)


def main():
    global BG, SILK_ALPHA
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--only", choices=list(PATTERNS), help="draw just this pattern")
    p.add_argument("--fg", default=WHITE, help="line colour (default white)")
    p.add_argument("--bg", default=SLATE, help="background colour (default site slate)")
    p.add_argument("--alpha", type=float, default=SILK_ALPHA, help="line opacity for silk and tidal (default 0.8)")
    p.add_argument("--web", action="store_true", help="also write silk-web.svg (transparent, for the website)")
    p.add_argument("--tidal", action="store_true", help="also write tidal.png (waves at real tidal periods, 2880 px = 3 days)")
    p.add_argument("--out", default="wave_patterns_out", help="output folder")
    a = p.parse_args()
    BG = a.bg
    SILK_ALPHA = a.alpha
    os.makedirs(a.out, exist_ok=True)
    names = [a.only] if a.only else list(PATTERNS)
    for n in names:
        save_tile(n, a.fg, a.bg, a.out)
    save_sheet(names, a.fg, a.bg, a.out)
    if a.tidal:
        save_tidal(os.path.join(a.out, "tidal.png"), fg=a.fg, bg=a.bg)
        save_tidal(os.path.join(a.out, "tidal_days.png"), fg=a.fg, bg=a.bg, label=True)
        if a.web:
            save_tidal_web_svg(os.path.join(a.out, "tidal-web.svg"), color=a.fg)
    if a.web:
        save_silk_web_svg(os.path.join(a.out, "silk-web.svg"), color=a.fg)
    print("wrote", ", ".join(names), "to", a.out)


if __name__ == "__main__":
    main()
