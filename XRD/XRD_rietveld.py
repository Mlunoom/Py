import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection


def load_xrd_txt(filepath, delimiter=None, skiprows=0):
    """
    Load XRD data from a .txt file with columns:
        2theta, I_OBS, I_calc, I_diff

    Handles whitespace- or comma-delimited files; adjust `delimiter=","`
    or `skiprows=1` if your file has a header row.
    """
    data = np.loadtxt(filepath, delimiter=delimiter, skiprows=skiprows)
    if data.ndim != 2 or data.shape[1] < 4:
        raise ValueError(
            f"Expected at least 4 columns (2theta, I_OBS, I_calc, I_diff), got shape {data.shape}"
        )
    two_theta = data[:, 0]
    i_obs = data[:, 1]
    i_calc = data[:, 2]
    i_diff = data[:, 3]
    return two_theta, i_obs, i_calc, i_diff


def plot_3d_cake_chart(ax, phases, weights, cmap_name="viridis", height=0.35, explode=0.06):
    """Draw a 3D extruded pie ('cake') chart on a 3D Matplotlib axis."""
    weights = np.asarray(weights, dtype=float)
    if np.any(weights < 0) or weights.sum() == 0:
        raise ValueError("Quantification factors must be non-negative with a positive sum.")
    percentages = (weights / weights.sum()) * 100.0

    cmap = plt.get_cmap(cmap_name)
    colors = [
        cmap(i / max(len(phases) - 1, 1)) if len(phases) > 1 else cmap(0.5)
        for i in range(len(phases))
    ]

    start_angle = 0.0
    n_arc = 40

    for label, pct, color in zip(phases, percentages, colors):
        end_angle = start_angle + (pct / 100.0) * 360.0
        mid_rad = np.deg2rad((start_angle + end_angle) / 2.0)

        dx = explode * np.cos(mid_rad)
        dy = explode * np.sin(mid_rad)

        angles = np.linspace(np.deg2rad(start_angle), np.deg2rad(end_angle), n_arc)
        xs = dx + np.cos(angles)
        ys = dy + np.sin(angles)

        top_verts = [(dx, dy, height)] + [(x, y, height) for x, y in zip(xs, ys)]
        bot_verts = [(dx, dy, 0.0)] + [(x, y, 0.0) for x, y in zip(xs, ys)]

        top_face = Poly3DCollection([top_verts], facecolors=[color], edgecolors="white", linewidths=0.6)
        bot_face = Poly3DCollection(
            [bot_verts],
            facecolors=[np.array(color) * np.array([0.65, 0.65, 0.65, 1.0])],
            edgecolors="none",
            alpha=0.8,
        )
        ax.add_collection3d(bot_face)
        ax.add_collection3d(top_face)

        wall_verts = []
        side_color = np.array(color) * np.array([0.75, 0.75, 0.75, 1.0])
        side_color[3] = 1.0
        for i in range(len(angles) - 1):
            wall_verts.append([
                (xs[i], ys[i], 0.0),
                (xs[i + 1], ys[i + 1], 0.0),
                (xs[i + 1], ys[i + 1], height),
                (xs[i], ys[i], height),
            ])

        wall_verts.append([(dx, dy, 0.0), (xs[0], ys[0], 0.0), (xs[0], ys[0], height), (dx, dy, height)])
        wall_verts.append([(dx, dy, 0.0), (xs[-1], ys[-1], 0.0), (xs[-1], ys[-1], height), (dx, dy, height)])

        ax.add_collection3d(Poly3DCollection(wall_verts, facecolors=[side_color], edgecolors="none"))

        lx = (1.28 + explode) * np.cos(mid_rad)
        ly = (1.28 + explode) * np.sin(mid_rad)
        ax.text(lx, ly, height * 0.6, f"{label}\n{pct:.1f}%", ha="center", va="center", fontsize=9)

        start_angle = end_angle

    ax.set_xlim(-1.6, 1.6)
    ax.set_ylim(-1.6, 1.6)
    ax.set_zlim(0, height * 2.2)
    ax.set_box_aspect((1, 1, 0.45))
    ax.view_init(elev=32, azim=-55)
    ax.axis("off")
    ax.set_title(f"Phase Quantification ({len(phases)} phases found)", pad=10, fontsize=12)


def main():
    # =========================================================================
    # 1. INPUT FILE & PHASE QUANTIFICATION
    # =========================================================================
    xrd_file = "xrd_data.txt"
    two_theta, i_obs, i_calc, i_diff = load_xrd_txt(
        xrd_file,
        delimiter=None,  # Change to "," if CSV/comma-separated
        skiprows=0,      # Change to 1 (or more) if your file has header lines
    )

    phases = ["Phase 1", "Phase 2", "Phase 3"]
    quant_factors = [0.62, 0.25, 0.13]  # Weights, scale factors, or wt%

    if len(phases) != len(quant_factors) or len(phases) == 0:
        raise ValueError("`phases` and `quant_factors` must be non-empty and the same length.")

    # =========================================================================
    # 2. VIRIDIS COLOR MAPPING
    # =========================================================================
    cmap = plt.get_cmap("viridis")
    color_obs = cmap(0.18)
    color_calc = cmap(0.72)
    color_diff = cmap(0.95)

    # =========================================================================
    # 3. PLOTTING
    # =========================================================================
    fig = plt.figure(figsize=(13, 8.5), dpi=150)
    gs = fig.add_gridspec(
        2, 2,
        height_ratios=[3.2, 1.5],
        width_ratios=[1.45, 1.0],
        hspace=0.35,
        wspace=0.2,
    )

    # XRD Observed vs Calculated
    ax_xrd = fig.add_subplot(gs[0, :])
    ax_xrd.scatter(two_theta[::3], i_obs[::3], s=7, color=color_obs, alpha=0.85, label="Observed ($I_{OBS}$)")
    ax_xrd.plot(two_theta, i_calc, color=color_calc, linewidth=1.6, label="Calculated ($I_{calc}$)")
    ax_xrd.set_ylabel("Intensity (a.u.)", fontsize=11)
    ax_xrd.set_title("XRD Comparison (Viridis)", fontsize=13)
    ax_xrd.legend(loc="upper right", frameon=True, fontsize=9)
    ax_xrd.grid(True, linestyle="--", alpha=0.25)

    # Difference curve directly from column 4 (I_diff)
    ax_diff = fig.add_subplot(gs[1, 0], sharex=ax_xrd)
    ax_diff.plot(two_theta, i_diff, color=color_diff, linewidth=1.1, label="Difference ($I_{diff}$)")
    ax_diff.axhline(0.0, color="gray", linewidth=0.8, linestyle=":")
    ax_diff.set_xlabel(r"2$\theta$ (degrees)", fontsize=11)
    ax_diff.set_ylabel("Diff (a.u.)", fontsize=10)
    ax_diff.legend(loc="upper right", frameon=True, fontsize=9)
    ax_diff.grid(True, linestyle="--", alpha=0.25)

    # 3D Cake Chart
    ax_cake = fig.add_subplot(gs[1, 1], projection="3d")
    plot_3d_cake_chart(ax_cake, phases, quant_factors, cmap_name="viridis")

    plt.tight_layout()
    plt.savefig("xrd_viridis_3d_cake.png", dpi=300, bbox_inches="tight")
    plt.show()


if __name__ == "__main__":
    main()
