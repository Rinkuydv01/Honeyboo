import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import numpy as np

plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman', 'DejaVu Serif']
plt.rcParams['mathtext.fontset'] = 'stix'

def make_fig1_pipeline(out_path="docs/figures/fig1_pipeline.png"):
    fig, ax = plt.subplots(figsize=(6.4, 4.4), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7.2)
    ax.axis('off')

    def box(x, y, w, h, title, sub="", fc="#F8FAFC", ec="#334155", tc="#0F172A", lw=1.2):
        p = FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.08,rounding_size=0.14",
            facecolor=fc, edgecolor=ec, linewidth=lw
        )
        ax.add_patch(p)
        if sub:
            ax.text(x + w / 2, y + h * 0.62, title, ha='center', va='center',
                    fontsize=8.5, fontweight='bold', color=tc)
            ax.text(x + w / 2, y + h * 0.28, sub, ha='center', va='center',
                    fontsize=7.0, color="#475569")
        else:
            ax.text(x + w / 2, y + h / 2, title, ha='center', va='center',
                    fontsize=8.5, fontweight='bold', color=tc)

    def arrow(x1, y1, x2, y2, label="", lx=0, ly=0):
        arr = FancyArrowPatch((x1, y1), (x2, y2),
                              arrowstyle='-|>', mutation_scale=11,
                              linewidth=1.1, color="#334155")
        ax.add_patch(arr)
        if label:
            ax.text(lx, ly, label, ha='center', va='center', fontsize=6.8, color="#475569", style='italic')

    # Top row: Video Input -> Preprocessing -> Detection
    box(0.3, 5.7, 2.5, 1.0, "1. Video Input", "MP4 / AVI / Webcam", fc="#FEF3C7", ec="#B45309")
    box(3.75, 5.7, 2.5, 1.0, "2. Preprocessing", "Resize <= 960 px, Skip", fc="#F1F5F9", ec="#475569")
    box(7.2, 5.7, 2.5, 1.0, "3. Bee Detection", "YOLOv8n / Sim. Mode", fc="#EFF6FF", ec="#1D4ED8")

    arrow(2.88, 6.2, 3.67, 6.2)
    arrow(6.33, 6.2, 7.12, 6.2)

    # Middle row: Tracking -> Line Crossing -> Cooldown Filter
    box(7.2, 3.5, 2.5, 1.05, "4. ByteTrack", "2-Stage IoU + Velocity", fc="#EFF6FF", ec="#1D4ED8")
    box(3.65, 3.5, 2.7, 1.05, "5. Line Crossing", "2D Cross-Product Gate", fc="#ECFDF5", ec="#047857")
    box(0.3, 3.5, 2.5, 1.05, "6. Noise Filtering", "L >= 3, Cooldown >= 25f", fc="#ECFDF5", ec="#047857")

    arrow(8.45, 5.62, 8.45, 4.63)
    arrow(7.12, 4.02, 6.43, 4.02)
    arrow(3.57, 4.02, 2.88, 4.02)

    # Bottom row: SQLite Storage -> Analytics -> Dashboard & Annotated Video
    box(0.3, 1.25, 2.5, 1.05, "7. SQLite Storage", "Events & 1m/5m/15m Bins", fc="#F8FAFC", ec="#334155")
    box(3.65, 1.25, 2.7, 1.05, "8. Anomaly Engine", "Rolling Z-Score & Drops", fc="#FFF7ED", ec="#C2410C")
    box(7.2, 1.25, 2.5, 1.05, "9. User Outputs", "React UI & Annotated MP4", fc="#FEF3C7", ec="#B45309")

    arrow(1.55, 3.42, 1.55, 2.38)
    arrow(2.88, 1.77, 3.57, 1.77)
    arrow(6.43, 1.77, 7.12, 1.77)

    # Secondary link: Annotated MP4 directly from Line Crossing / Noise Filter
    ax.annotate("", xy=(8.45, 2.38), xytext=(5.0, 3.42),
                arrowprops=dict(arrowstyle="-|>", color="#64748B", lw=0.9, ls="--",
                                connectionstyle="arc3,rad=-0.12"))
    ax.text(6.85, 2.74, "HUD Frame Annotation", fontsize=6.8, color="#475569", style='italic',
            ha='center', bbox=dict(boxstyle='round,pad=0.15', facecolor='white', edgecolor='none', alpha=0.9))

    # Scientific disclaimer strip at bottom
    p_disc = FancyBboxPatch(
        (0.3, 0.2), 9.4, 0.65,
        boxstyle="round,pad=0.05,rounding_size=0.08",
        facecolor="#FEF9C3", edgecolor="#CA8A04", linewidth=0.9
    )
    ax.add_patch(p_disc)
    ax.text(5.0, 0.52,
            "Observational Boundary: Alerts report traffic deviations only — never automated colony disease diagnoses.",
            ha='center', va='center', fontsize=7.4, fontweight='bold', color="#78350F")

    plt.tight_layout(pad=0.2)
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()


def make_fig2_geometry(out_path="docs/figures/fig2_geometry.png"):
    fig, ax = plt.subplots(figsize=(6.0, 4.2), dpi=300)
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 7)
    ax.axis('off')

    # Shaded regions: Outside (top) and Hive Interior (bottom)
    ax.add_patch(patches.Rectangle((0.4, 3.5), 9.2, 3.1, facecolor="#FFFBEB", edgecolor="none", alpha=0.85))
    ax.add_patch(patches.Rectangle((0.4, 0.4), 9.2, 3.1, facecolor="#ECFDF5", edgecolor="none", alpha=0.85))
    ax.add_patch(patches.Rectangle((0.4, 0.4), 9.2, 6.2, facecolor="none", edgecolor="#94A3B8", linewidth=0.9))

    ax.text(0.65, 6.25, "OUTSIDE REGION  (Foraging Airspace)", fontsize=8.0, fontweight='bold', color="#B45309")
    ax.text(0.65, 0.65, "HIVE INTERIOR  (Inside Colony)", fontsize=8.0, fontweight='bold', color="#047857")

    # Virtual Entrance Line A -> B
    ax.plot([1.4, 8.6], [3.5, 3.5], color="#D97706", linewidth=2.6, zorder=4)
    ax.scatter([1.4, 8.6], [3.5, 3.5], color="#0F172A", s=45, zorder=5)
    ax.text(1.3, 3.72, r"$A\,(x_A, y_A)$", fontsize=8.5, ha='center', fontweight='bold', color="#0F172A")
    ax.text(8.7, 3.72, r"$B\,(x_B, y_B)$", fontsize=8.5, ha='center', fontweight='bold', color="#0F172A")
    ax.text(5.0, 3.68, "Virtual Entrance Line  $AB$", fontsize=7.8, ha='center', color="#92400E", style='italic')

    # Interior probe point
    ax.annotate("", xy=(4.75, 2.2), xytext=(4.75, 3.5),
                arrowprops=dict(arrowstyle="-|>", color="#059669", lw=1.4, ls="--"))
    ax.scatter([4.75], [2.2], color="#059669", s=40, zorder=5)
    ax.text(4.75, 1.82, r"$\mathbf{p}_{\mathrm{probe}}$" + "\n" + r"$(\sigma_{\mathrm{inside}} = \mathrm{sign}(S(\mathbf{p}_{\mathrm{probe}})))$",
            fontsize=7.4, color="#047857", va='top', ha='center')

    # Trajectory 1: INCOMING (left)
    ax.plot([2.2, 2.45], [5.4, 4.35], color="#059669", lw=1.8)
    ax.annotate("", xy=(2.75, 2.45), xytext=(2.45, 4.35),
                arrowprops=dict(arrowstyle="-|>", color="#059669", lw=2.0))
    ax.scatter([2.2, 2.45, 2.75], [5.4, 4.35, 2.45], color="#059669", s=32, zorder=6)
    ax.text(1.9, 4.5, r"$\mathbf{p}_{\mathrm{prev}}$", fontsize=8.2, color="#047857")
    ax.text(2.92, 2.45, r"$\mathbf{p}_{\mathrm{curr}}$", fontsize=8.2, color="#047857")
    ax.text(2.45, 5.65, "INCOMING\n(Valid Crossing)", fontsize=7.8, fontweight='bold', color="#047857", ha='center')

    # Trajectory 2: OUTGOING (middle-right)
    ax.plot([6.8, 6.95], [1.6, 2.65], color="#EA580C", lw=1.8)
    ax.annotate("", xy=(7.25, 4.65), xytext=(6.95, 2.65),
                arrowprops=dict(arrowstyle="-|>", color="#EA580C", lw=2.0))
    ax.scatter([6.8, 6.95, 7.25], [1.6, 2.65, 4.65], color="#EA580C", s=32, zorder=6)
    ax.text(6.38, 2.6, r"$\mathbf{p}_{\mathrm{prev}}$", fontsize=8.2, color="#C2410C")
    ax.text(7.42, 4.65, r"$\mathbf{p}_{\mathrm{curr}}$", fontsize=8.2, color="#C2410C")
    ax.text(7.25, 5.15, "OUTGOING\n(Valid Crossing)", fontsize=7.8, fontweight='bold', color="#C2410C", ha='center')

    # Trajectory 3: Grazing / Hovering (rejected, right)
    t = np.linspace(0, 1, 20)
    gx = 7.8 + 1.1 * t
    gy = 4.15 + 0.18 * np.sin(t * 2 * np.pi)
    ax.plot(gx, gy, color="#64748B", lw=1.5, ls=':')
    ax.scatter([gx[0], gx[-1]], [gy[0], gy[-1]], color="#64748B", s=26)
    ax.text(8.35, 4.55, "Parallel Hover\n(Rejected)", fontsize=7.2, color="#475569", ha='center', style='italic')

    plt.tight_layout(pad=0.2)
    plt.savefig(out_path, dpi=300, bbox_inches='tight')
    plt.close()


if __name__ == "__main__":
    make_fig1_pipeline()
    make_fig2_geometry()
    print("Generated fig1_pipeline.png and fig2_geometry.png successfully.")
