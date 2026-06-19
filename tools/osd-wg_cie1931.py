import matplotlib.pyplot as plt
import numpy as np
from scipy.interpolate import interp1d

# --- Configuration Esthétique Globale ---
plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Helvetica"]

# --- 1. Données Source (CIE 1931 2° - Standard) ---
wavelengths_data = np.arange(380, 701, 5)
locus_data_source = np.array(
    [
        [0.17411, 0.00496],
        [0.17402, 0.00496],
        [0.17380, 0.00491],
        [0.17350, 0.00490],
        [0.17334, 0.00483],
        [0.17295, 0.00481],
        [0.17208, 0.00480],
        [0.17069, 0.00507],
        [0.16840, 0.00624],
        [0.16435, 0.00929],
        [0.15967, 0.01275],
        [0.15472, 0.01594],
        [0.14896, 0.01979],
        [0.14242, 0.02474],
        [0.13550, 0.03061],
        [0.12798, 0.03799],
        [0.12051, 0.04833],
        [0.11197, 0.06316],
        [0.10305, 0.08443],
        [0.09131, 0.11326],
        [0.07823, 0.15233],
        [0.06362, 0.20815],
        [0.04677, 0.29497],
        [0.02700, 0.40428],
        [0.00817, 0.53842],
        [0.00366, 0.65833],
        [0.01387, 0.75019],
        [0.03885, 0.81203],
        [0.07430, 0.83380],
        [0.11416, 0.82621],
        [0.15471, 0.80588],
        [0.19286, 0.78165],
        [0.22961, 0.75435],
        [0.26576, 0.72430],
        [0.30159, 0.69232],
        [0.33735, 0.65887],
        [0.37308, 0.62447],
        [0.40872, 0.58963],
        [0.44404, 0.55473],
        [0.47876, 0.52022],
        [0.51247, 0.48661],
        [0.54477, 0.45445],
        [0.57516, 0.42425],
        [0.60291, 0.39652],
        [0.62702, 0.37251],
        [0.64822, 0.35142],
        [0.66576, 0.33401],
        [0.68006, 0.31976],
        [0.69150, 0.30836],
        [0.70060, 0.29932],
        [0.70795, 0.29204],
        [0.71402, 0.28594],
        [0.71902, 0.28093],
        [0.72302, 0.27696],
        [0.72599, 0.27401],
        [0.72827, 0.27173],
        [0.73003, 0.26997],
        [0.73108, 0.26892],
        [0.73200, 0.26800],
        [0.73270, 0.26730],
        [0.73340, 0.26660],
        [0.73400, 0.26600],
        [0.73440, 0.26560],
        [0.73460, 0.26540],
        [0.73470, 0.26530],
    ]
)

# --- 2. Interpolation ---
interp_x = interp1d(wavelengths_data, locus_data_source[:, 0], kind="cubic")
interp_y = interp1d(wavelengths_data, locus_data_source[:, 1], kind="cubic")
wavelengths_1nm = np.arange(380, 701, 1)
locus_x_final = np.append(interp_x(wavelengths_1nm), interp_x(wavelengths_1nm)[0])
locus_y_final = np.append(interp_y(wavelengths_1nm), interp_y(wavelengths_1nm)[0])

# --- 3. Base de Données Gamuts ---
gamuts_db = {
    "OSDwg": {
        "x": [0.8200, 0.1462, 0.0788],
        "y": [0.3057, 0.9158, -0.1159],
        "color": "black",
        "lw": 2.5,
        "ls": "-",
        "zorder": 10,
        "alpha": 1.0,
    },
    "AWG3": {
        "x": [0.6840, 0.2210, 0.0861],
        "y": [0.3130, 0.8480, -0.1020],
        "color": "#3498DB",
        "lw": 1.5,
        "ls": "-.",
        "zorder": 5,
        "alpha": 1.0,
    },
    "AWG4": {
        "x": [0.7347, 0.1424, 0.0991],
        "y": [0.2653, 0.8576, -0.0573],
        "color": "#9B59B6",
        "lw": 1.5,
        "ls": "-.",
        "zorder": 5,
        "alpha": 1.0,
    },
    "Sony SGamut3.cine": {
        "x": [0.766, 0.225, 0.089],
        "y": [0.275, 0.800, -0.087],
        "color": "#E74C3C",
        "lw": 1.5,
        "ls": "-.",
        "zorder": 5,
        "alpha": 1.0,
    },
    "Rec.2020": {
        "x": [0.708, 0.170, 0.131],
        "y": [0.292, 0.797, 0.046],
        "color": "#2ECC71",
        "lw": 1.5,
        "ls": "-.",
        "zorder": 4,
        "alpha": 1.0,
    },
    "Rec.709": {
        "x": [0.640, 0.300, 0.150],
        "y": [0.330, 0.600, 0.060],
        "color": "#7F8C8D",
        "lw": 1.5,
        "ls": "-.",
        "zorder": 4,
        "alpha": 1.0,
    },
    "DCI-P3": {
        "x": [0.680, 0.265, 0.150],
        "y": [0.320, 0.690, 0.060],
        "color": "#F39C12",
        "lw": 1.5,
        "ls": "-.",
        "zorder": 4,
        "alpha": 1.0,
    },
    "ACES AP1": {
        "x": [0.713, 0.165, 0.128],
        "y": [0.293, 0.830, 0.044],
        "color": "#00BCD4",
        "lw": 1.5,
        "ls": "-.",
        "zorder": 4,
        "alpha": 1.0,
    },
    "ACES AP0": {
        "x": [0.7347, 0.0000, 0.0001],
        "y": [0.2653, 1.0000, -0.0770],
        "color": "#006064",
        "lw": 1.5,
        "ls": "-.",
        "zorder": 4,
        "alpha": 1.0,
    },
    "DaVinci Wide Gamut": {
        "x": [0.8000, 0.1682, 0.0790],
        "y": [0.3130, 0.9877, -0.1155],
        "color": "#D35400",
        "lw": 1.5,
        "ls": "-.",
        "zorder": 4,
        "alpha": 1.0,
    },
}


def plot_gamut_chart(title_text, gamuts_list, filename_suffix):
    """
    Génère deux graphiques : un avec titre, un sans.
    """
    # On boucle deux fois : une fois avec titre (True), une fois sans (False)
    for show_title in [True, False]:
        fig, ax = plt.subplots(figsize=(10, 10))
        ax.set_aspect("equal")
        ax.grid(
            True, which="both", color="#DDDDDD", linestyle="-", linewidth=0.5, alpha=0.5
        )

        if show_title:
            # Police sans-serif forcée via la config globale, poids 'normal'
            ax.set_title(
                title_text, fontsize=14, fontweight="normal", pad=20, color="black"
            )
            file_name = f"{filename_suffix}_Titled.png"
        else:
            file_name = f"{filename_suffix}_Untitled.png"

        ax.set_xlabel("CIE x", fontsize=10, style="normal")
        ax.set_ylabel("CIE y", fontsize=10, style="normal")

        # Locus
        ax.plot(locus_x_final, locus_y_final, color="#333333", linewidth=1.0, zorder=1)
        ax.fill(locus_x_final, locus_y_final, color="#F8F8F8", alpha=1.0, zorder=0)

        # Gamuts
        for name in gamuts_list:
            if name in gamuts_db:
                g = gamuts_db[name]
                x_cycle = g["x"] + [g["x"][0]]
                y_cycle = g["y"] + [g["y"][0]]
                ax.plot(
                    x_cycle,
                    y_cycle,
                    label=name,
                    color=g["color"],
                    linewidth=g["lw"],
                    linestyle=g["ls"],
                    zorder=g["zorder"],
                    alpha=g["alpha"],
                )
                if name == "OSDwg":
                    ax.scatter(
                        g["x"],
                        g["y"],
                        color="black",
                        s=40,
                        zorder=g["zorder"] + 1,
                        marker="o",
                    )

        # White Point
        ax.plot(
            0.3127,
            0.3290,
            "+",
            color="black",
            markersize=12,
            markeredgewidth=1.5,
            label="D65",
            zorder=20,
        )

        legend = ax.legend(
            loc="upper right",
            frameon=True,
            fancybox=False,
            edgecolor="black",
            fontsize=10,
        )
        legend.get_frame().set_linewidth(0.5)
        ax.set_xlim(-0.1, 0.9)
        ax.set_ylim(-0.2, 1.1)

        plt.tight_layout()
        plt.savefig(file_name, dpi=300)  # Exportation haute qualité
        plt.close()  # Fermer pour libérer la mémoire


# --- Exécution ---
# 1. Cinema Camera Comparaison
plot_gamut_chart(
    "OSD Wide Gamut & Cinema Camera Gamut",
    ["OSDwg", "AWG3", "AWG4", "Sony SGamut3.cine"],
    "1_OSDwg_CIE1931graph_CinemaCamera",
)

# 2. Display Comparaison
plot_gamut_chart(
    "OSD Wide Gamut & Display Gamut",
    ["OSDwg", "Rec.2020", "DCI-P3", "Rec.709"],
    "2_OSDwg_CIE1931graph_Display",
)

# 3. Working Spaces Comparaison
plot_gamut_chart(
    "OSD Wide Gamut & Color Working Space Gamut",
    ["OSDwg", "DaVinci Wide Gamut", "ACES AP0", "ACES AP1"],
    "3_OSDwg_CIE1931graph_WorkingSpace",
)
