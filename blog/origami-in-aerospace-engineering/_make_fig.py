"""Figures for the origami-in-aerospace post: the Miura fold.
The folded states are computed from the unit-cell formulas of Schenk & Guest (2013)
and checked: every facet must stay a rigid a-by-b parallelogram with angle gamma."""
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

matplotlib.rcParams.update({
    "font.family": "STIXGeneral", "mathtext.fontset": "stix",
    "svg.fonttype": "path", "font.size": 13,
})
ACC = "#d9480f"; INK = "#222222"; GREY = "#8a8a8a"; TINT = "#fbe3d6"; BLUE = "#1c5d99"

A, B, GAMMA = 1.0, 1.0, np.radians(76)   # crease lengths and acute angle of the parallelogram
NI, NJ = 8, 6                             # facets across (zigzag direction) and along


def cell(theta):
    """Unit-cell dimensions for fold angle theta (0 = flat, pi/2 = fully folded)."""
    q = np.sqrt(1 + np.cos(theta) ** 2 * np.tan(GAMMA) ** 2)
    H = A * np.sin(theta) * np.sin(GAMMA)
    S = B * np.cos(theta) * np.tan(GAMMA) / q
    L = A * np.sqrt(1 - np.sin(theta) ** 2 * np.sin(GAMMA) ** 2)
    V = B / q
    return H, S, L, V


def vertices(theta):
    H, S, L, V = cell(theta)
    P = np.zeros((NI + 1, NJ + 1, 3))
    for i in range(NI + 1):
        for j in range(NJ + 1):
            P[i, j] = (i * S, j * L + (i % 2) * V, (j % 2) * H)
    return P


def check():
    for deg in (0, 10, 30, 45, 60, 80, 89):
        P = vertices(np.radians(deg))
        for i in range(NI):
            for j in range(NJ):
                e1 = P[i + 1, j] - P[i, j]; e2 = P[i, j + 1] - P[i, j]
                e3 = P[i + 1, j + 1] - P[i + 1, j]; e4 = P[i + 1, j + 1] - P[i, j + 1]
                assert abs(np.linalg.norm(e1) - B) < 1e-12 and abs(np.linalg.norm(e4) - B) < 1e-12
                assert abs(np.linalg.norm(e2) - A) < 1e-12 and abs(np.linalg.norm(e3) - A) < 1e-12
                c = abs(e1 @ e2) / (A * B)
                assert abs(c - np.cos(GAMMA)) < 1e-12            # angle preserved
                assert abs(np.dot(np.cross(e1, e2), e4 - e2)) < 1e-12   # facet planar
        H, S, L, V = cell(np.radians(deg))
        print(f"theta={deg:2d}  width={NI*S:6.3f}  length={NJ*L+V:6.3f}  height={H:5.3f}  "
              f"footprint={(NI*S)*(NJ*L+V)/((NI*B*np.sin(GAMMA))*(NJ*A+B*np.cos(GAMMA))):5.1%}")


def save(fig, name):
    for ext in ("svg", "png"):
        fig.savefig(f"images/{name}.{ext}", dpi=200, bbox_inches="tight", pad_inches=0.08,
                    facecolor="white")
    plt.close(fig)


def fig_crease_pattern():
    P = vertices(0.0)[:, :, :2]
    fig, ax = plt.subplots(figsize=(7.2, 5.2))
    # one facet tinted, to show the parallelogram
    quad = [P[2, 1], P[3, 1], P[3, 2], P[2, 2]]
    ax.add_patch(plt.Polygon(quad, fc=TINT, ec="none"))
    mk = dict(color=ACC, lw=1.6, ls=(0, (7, 2.5, 1.5, 2.5)))   # mountain: dash-dot
    vk = dict(color=BLUE, lw=1.6, ls=(0, (5, 3)))              # valley: dashed
    for j in range(1, NJ):                                      # zigzag creases
        k = mk if j % 2 else vk
        ax.plot(P[:, j, 0], P[:, j, 1], **k)
    for i in range(1, NI):                                      # straight creases
        for j in range(NJ):
            k = mk if (i + j) % 2 == 0 else vk
            ax.plot(P[i, j:j + 2, 0], P[i, j:j + 2, 1], **k)
    # outline
    out = np.vstack([P[:, 0], P[NI, 1:], P[::-1, NJ][1:], P[0, ::-1][1:]])
    ax.plot(out[:, 0], out[:, 1], color=INK, lw=1.4)
    # angle mark and labels
    v = P[2, 1]
    t = np.linspace(np.pi / 2 - GAMMA, np.pi / 2, 30)
    ax.plot(v[0] + 0.28 * np.cos(t), v[1] + 0.28 * np.sin(t), color=INK, lw=1)
    ax.text(v[0] + 0.2, v[1] + 0.36, r"$\gamma$", ha="center", va="center", fontsize=15)
    m = (P[2, 1] + P[2, 2]) / 2; ax.text(m[0] - 0.09, m[1], "$a$", ha="right", va="center", fontsize=15)
    m = (P[2, 1] + P[3, 1]) / 2; ax.text(m[0] + 0.02, m[1] - 0.12, "$b$", ha="center", va="top", fontsize=15)
    ax.plot([], [], label="mountain", **mk); ax.plot([], [], label="valley", **vk)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=2, frameon=False, handlelength=3.2)
    ax.set_aspect("equal"); ax.axis("off")
    save(fig, "miura-crease-pattern")


def fig_folding():
    angles = [12, 45, 75]
    fig = plt.figure(figsize=(11, 3.6))
    P0 = vertices(0.0)
    span = max(P0[..., 0].max(), P0[..., 1].max())
    for k, deg in enumerate(angles):
        ax = fig.add_subplot(1, 3, k + 1, projection="3d")
        P = vertices(np.radians(deg))
        polys, cols = [], []
        for i in range(NI):
            for j in range(NJ):
                polys.append([P[i, j], P[i + 1, j], P[i + 1, j + 1], P[i, j + 1]])
                cols.append(TINT if (i + j) % 2 == 0 else "#f4c5a8")
        ax.add_collection3d(Poly3DCollection(polys, facecolors=cols, edgecolors=INK, linewidths=0.7))
        cx, cy = P[..., 0].mean(), P[..., 1].mean()
        ax.set_xlim(cx - span / 2, cx + span / 2); ax.set_ylim(cy - span / 2, cy + span / 2)
        ax.set_zlim(-span / 2 + 0.5, span / 2 + 0.5)
        ax.set_box_aspect((1, 1, 1), zoom=1.45); ax.view_init(elev=32, azim=-58); ax.set_axis_off()
        ax.set_title(rf"$\theta = {deg}^\circ$", y=0.02, fontsize=15)
    fig.subplots_adjust(wspace=-0.12, left=0, right=1, top=1, bottom=0)
    save(fig, "miura-folding")


if __name__ == "__main__":
    check(); fig_crease_pattern(); fig_folding()
