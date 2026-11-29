"""Figures for the golden/silver/bronze rectangles post.
Every crease is computed by reflection, and the construction is checked numerically."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Polygon

matplotlib.rcParams.update({
    "font.family": "STIXGeneral", "mathtext.fontset": "stix",
    "svg.fonttype": "path", "font.size": 13,
})
ACC = "#d9480f"; INK = "#222222"; GREY = "#8a8a8a"; TINT = "#fbe3d6"
NAMES = {1: "golden", 2: "silver", 3: "bronze"}

def sigma(n): return (n + np.sqrt(n * n + 4)) / 2

def crease_height(n):
    """Fold the bottom edge of the unit square onto the line from O=(0,0) through
    P=(n/4, 1/2). Return the height at which the crease meets the right edge."""
    u = np.array([n / 4, 0.5]); u /= np.hypot(*u)
    b = np.array([1.0, 0.0]) + u            # bisector direction
    # check it is a true fold: reflecting (1,0) in the crease lands on line OP
    d = b / np.hypot(*b); B = np.array([1.0, 0.0])
    Bp = 2 * (B @ d) * d - B
    assert abs(Bp[0] * u[1] - Bp[1] * u[0]) < 1e-12 and abs(np.hypot(*Bp) - 1) < 1e-12
    return b[1] / b[0]

def check():
    for n in range(1, 7):
        h = crease_height(n)
        print(f"n={n}  crease height={h:.9f}  1/sigma={1/sigma(n):.9f}  sigma={sigma(n):.9f}  "
              f"{'OK' if abs(h - 1/sigma(n)) < 1e-12 else 'FAIL'}   15 cm square -> {15*h:.2f} cm")

def save(fig, name):
    for ext in ("svg", "png"):
        fig.savefig(f"images/{name}.{ext}", dpi=200, bbox_inches="tight", pad_inches=0.08,
                    facecolor="white")
    plt.close(fig)

def clean(ax, xl, yl):
    ax.set_xlim(*xl); ax.set_ylim(*yl); ax.set_aspect("equal"); ax.axis("off")

# ---------- figure 1: the three rectangles, cut into squares ----------
def fig_rectangles():
    fig, ax = plt.subplots(figsize=(8.2, 5.4))
    y = 0
    for n in (3, 2, 1):
        s = sigma(n)
        ax.add_patch(Rectangle((n, y), s - n, 1, fc=TINT, ec="none"))
        ax.add_patch(Rectangle((0, y), s, 1, fc="none", ec=INK, lw=1.6))
        for k in range(1, n + 1):
            ax.plot([k, k], [y, y + 1], color=INK, lw=0.9, ls=(0, (4, 3)))
            ax.text(k - 0.5, y + 0.5, "1", ha="center", va="center", color=GREY, fontsize=15)
        ax.text(s + 0.12, y + 0.5, f"{NAMES[n]}\n$1 : {s:.3f}\\ldots$", ha="left", va="center",
                color=INK, fontsize=14, linespacing=1.4)
        ax.annotate(r"$1/\sigma_%d$" % n, (n + (s - n) / 2, y), xytext=(0, -13),
                    textcoords="offset points", ha="center", va="center", color=ACC, fontsize=13)
        y += 1.55
    clean(ax, (-0.1, 4.75), (-0.35, y - 0.45))
    save(fig, "three-rectangles")

# ---------- figure 2: the construction, step by step (golden) ----------
def square(ax):
    ax.add_patch(Rectangle((0, 0), 1, 1, fc="white", ec=INK, lw=1.6, zorder=1))

def dot(ax, P, label, off, color=INK):
    ax.plot(*P, "o", color=color, ms=5.5, zorder=6)
    ax.annotate(label, P, xytext=off, textcoords="offset points", ha="center", va="center",
                fontsize=15, color=color)

def fig_steps(n=1):
    h = crease_height(n); P = (n / 4, 0.5); slope = 2 / n
    end = (1 / slope, 1) if slope >= 1 else (1, slope)     # where line OP leaves the square
    fig, axs = plt.subplots(1, 4, figsize=(11.5, 3.3))
    thin = dict(color=GREY, lw=1.0, zorder=3)
    new = dict(color=ACC, lw=1.8, ls=(0, (5, 3)), zorder=4)
    for i, ax in enumerate(axs):
        square(ax)
        if i == 3:
            ax.add_patch(Rectangle((0, 0), 1, h, fc=TINT, ec="none", zorder=2))
        ax.plot([0, 1], [0.5, 0.5], **(new if i == 0 else thin))
        if i == 0:
            ax.plot([P[0], P[0]], [0.44, 0.56], **new)
        if i >= 1:
            ax.plot([0, end[0]], [0, end[1]], **(new if i == 1 else thin))
        if i >= 2:
            ax.plot([0, 1], [0, h], **(new if i == 2 else thin))
        if i == 2:   # arrow: bottom edge swings up onto the reference crease
            ax.annotate("", xy=(0.62 * np.cos(np.arctan(slope)), 0.62 * np.sin(np.arctan(slope))),
                        xytext=(0.62, 0), zorder=7,
                        arrowprops=dict(arrowstyle="-|>", color=INK, lw=1.1,
                                        connectionstyle="arc3,rad=0.32"))
        if i == 3:
            ax.plot([0, 1], [h, h], **new)
            ax.text(0.5, h / 2 - 0.13, f"$1 \\times 1/\\sigma_{n}$", ha="center", va="center",
                    fontsize=14, color=INK, zorder=8)
        dot(ax, (0, 0), "$O$", (-10, -9))
        dot(ax, P, "$P$", (9, -10))
        if i >= 2: dot(ax, (1, h), "$Q$", (11, 0), ACC)
        ax.text(0.5, -0.17, f"{i + 1}", ha="center", va="center", fontsize=15, color=GREY)
        clean(ax, (-0.1, 1.13), (-0.25, 1.05))
    fig.subplots_adjust(wspace=0.04)
    save(fig, "construction-steps")

# ---------- figure 3: the midline as a ruler of metallic means ----------
def fig_ruler():
    fig, ax = plt.subplots(figsize=(6.3, 5.6))
    square(ax)
    ax.plot([0, 1], [0.5, 0.5], color=GREY, lw=1.0, zorder=3)
    for n in (1, 2, 3, 4):
        h = crease_height(n); P = (n / 4, 0.5)
        ax.plot([0, P[0]], [0, P[1]], color=GREY, lw=0.9, zorder=3)
        ax.plot([0, 1], [0, h], color=ACC, lw=1.7, zorder=4)
        ax.plot(*P, "o", color=INK, ms=5.5, zorder=6)
        ax.annotate(f"$n={n}$", P, xytext=(26, 0) if n == 4 else (0, 12), textcoords="offset points",
                    ha="center", va="center", fontsize=14, color=INK)
        ax.plot(1, h, "o", color=ACC, ms=5, zorder=6)
        lab = f"$1/\\sigma_{n} = {h:.3f}$" + (f"  ({NAMES[n]})" if n in NAMES else "")
        ax.annotate(lab, (1, h), xytext=(9, 0), textcoords="offset points",
                    ha="left", va="center", fontsize=13, color=ACC)
    dot(ax, (0, 0), "$O$", (-10, -9))
    clean(ax, (-0.08, 1.62), (-0.08, 1.05))
    save(fig, "midline-ruler")

# ---------- figure 4: why it works (drawn for bronze, n = 3) ----------
def fig_proof(n=3):
    h = crease_height(n); u = np.array([n, 2.0]) / np.hypot(n, 2)
    O, B, R, Q, Bp = (0, 0), (1, 0), (1, 2 / n), (1, h), tuple(u)
    assert abs(np.dot(np.subtract(Q, Bp), u)) < 1e-12          # QB' is perpendicular to OR
    assert abs(np.hypot(*np.subtract(Q, Bp)) - h) < 1e-12      # QB' = QB
    fig, ax = plt.subplots(figsize=(5.6, 5.2))
    square(ax)
    ax.add_patch(Polygon([Q, Bp, R], fc=TINT, ec="none", zorder=2))
    ax.plot([0, 1], [0, 2 / n], color=GREY, lw=1.1, zorder=3)
    ax.plot([0, 1], [0, h], color=ACC, lw=1.8, ls=(0, (5, 3)), zorder=4)
    ax.plot([Q[0], Bp[0]], [Q[1], Bp[1]], color=INK, lw=1.2, zorder=4)
    k = 0.035; v = np.array([-u[1], u[0]])                      # right-angle marks
    c = np.array(Bp); m = np.array([c - k * v, c - k * v + k * u, c + k * u])
    ax.plot(m[:, 0], m[:, 1], color=INK, lw=0.9, zorder=5)
    ax.plot([1 - k, 1 - k, 1], [0, k, k], color=INK, lw=0.9, zorder=5)
    dot(ax, O, "$O$", (-10, -9)); dot(ax, B, "$B$", (10, -9)); dot(ax, R, "$R$", (11, 2))
    dot(ax, Q, "$Q$", (11, 0), ACC); dot(ax, Bp, "$B'$", (-9, 11))
    ax.annotate("$h$", (1, h / 2), xytext=(10, 0), textcoords="offset points",
                ha="center", va="center", fontsize=15, color=ACC)
    ax.annotate("$1$", (0.5, 0), xytext=(0, -11), textcoords="offset points",
                ha="center", va="center", fontsize=15, color=INK)
    clean(ax, (-0.1, 1.14), (-0.1, 1.05))
    save(fig, "why-it-works")

if __name__ == "__main__":
    fig_proof()
    
    check(); fig_rectangles(); fig_steps(); fig_ruler()
