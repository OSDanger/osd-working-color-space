#!/usr/bin/env python3
"""
Multi-Gamut Perceptual Plots (CAM16-UCS)
Supports: OSDwg, DaVinci WG, AWG3, AWG4, ACES AP0, ACES AP1.
Export organisé par dossier avec axes verrouillés.
"""

import sys
import os
import numpy as np
import matplotlib.pyplot as plt
import argparse

# 1. Vérification de base
try:
    import colour
except ImportError:
    print("Erreur critique: La librairie 'colour-science' est requise.")
    print("pip install colour-science")
    sys.exit(1)

# ---------------------------
# CONFIGURATION ET LIMITES
# ---------------------------

TARGET_WHITEPOINT = colour.CCS_ILLUMINANTS['CIE 1931 2 Degree Standard Observer']['D65']
ACES_WHITEPOINT = np.array([0.32168, 0.33767])

# Paramètres de rendu CAM16
CAM16_VIEWING = dict(
    L_A=64.0,     # 64 cd/m2
    Y_b=20.0,     # Background gris moyen
    surround="Average",
    discount_illuminant=False
)

# --- LIMITES D'AXES UNIVERSELLES ---
# Pour comparer les gamuts, on fixe les échelles
AXIS_LIMIT_AB = 140       # Pour les slices (a et b)
AXIS_LIMIT_DE_RAMPS = 50.0 # Pour la linéarité (Delta E)
AXIS_LIMIT_DE_ANISO = 18.0 # Pour la sensibilité locale (Delta E)

# ---------------------------
# DEFINITION DES GAMUTS
# ---------------------------

def create_gamut_manual(name, primaries, whitepoint):
    return colour.RGB_Colourspace(
        name,
        primaries,
        whitepoint,
        use_derived_matrix_RGB_to_XYZ=True
    )

def get_gamuts():
    gamuts = {}

    # --- 1. OSDwg (Définition officielle par Primaires) ---
    # Note: Le Point Blanc spécifié (0.3127, 0.3290) correspond au D65 standard.
    OSD_PRIMARIES = np.array([
        [0.8200,  0.3057],  # Rouge
        [0.1462,  0.9158],  # Vert
        [0.0788, -0.1159],  # Bleu
    ])
    OSD_WHITEPOINT = np.array([0.3127, 0.3290])

    gamuts['OSDwg'] = create_gamut_manual(
        'OSDwg',
        OSD_PRIMARIES,
        OSD_WHITEPOINT
    )
    
    # 2. ACES AP0
    try:
        from colour.models import RGB_COLOURSPACE_ACES2065_1
        gamuts['ACES AP0'] = RGB_COLOURSPACE_ACES2065_1
        gamuts['ACES AP0'].whitepoint = ACES_WHITEPOINT
    except ImportError:
        gamuts['ACES AP0'] = create_gamut_manual(
            'ACES AP0',
            np.array([[0.7347, 0.2653], [0.0000, 1.0000], [0.0001, -0.0770]]),
            ACES_WHITEPOINT
        )

    # 3. ACES AP1
    try:
        from colour.models import RGB_COLOURSPACE_ACESCG
        gamuts['ACES AP1'] = RGB_COLOURSPACE_ACESCG
        gamuts['ACES AP1'].whitepoint = ACES_WHITEPOINT
    except ImportError:
        gamuts['ACES AP1'] = create_gamut_manual(
            'ACES AP1',
            np.array([[0.713, 0.293], [0.165, 0.830], [0.128, 0.044]]),
            ACES_WHITEPOINT
        )

    # 4. DaVinci WG
    try:
        from colour.models import RGB_COLOURSPACE_DAVINCI_WIDE_GAMUT
        gamuts['DWG'] = RGB_COLOURSPACE_DAVINCI_WIDE_GAMUT
    except ImportError:
        gamuts['DWG'] = create_gamut_manual(
            'DaVinci Wide Gamut',
            np.array([[0.8000, 0.3130], [0.1682, 0.9877], [0.0790, -0.1155]]),
            TARGET_WHITEPOINT
        )

    # 5. AWG3
    try:
        from colour.models import RGB_COLOURSPACE_ALEXA_WIDE_GAMUT
        gamuts['AWG3'] = RGB_COLOURSPACE_ALEXA_WIDE_GAMUT
    except ImportError:
        gamuts['AWG3'] = create_gamut_manual(
            'ALEXA Wide Gamut',
            np.array([[0.6840, 0.3130], [0.2210, 0.8480], [0.0861, -0.1020]]),
            TARGET_WHITEPOINT
        )

    # 6. AWG4
    try:
        from colour.models import RGB_COLOURSPACE_ALEXA_WIDE_GAMUT_4
        gamuts['AWG4'] = RGB_COLOURSPACE_ALEXA_WIDE_GAMUT_4
    except ImportError:
        gamuts['AWG4'] = create_gamut_manual(
            'ALEXA Wide Gamut 4',
            np.array([[0.7347, 0.2653], [0.1424, 0.8576], [0.0991, -0.0308]]),
            TARGET_WHITEPOINT
        )

    return gamuts

# ---------------------------
# MOTEUR DE CONVERSION
# ---------------------------

def process_rgb_to_cam16ucs(rgb_linear, gamut_obj):
    # PLUS BESOIN DU BLOC "IF OSDwg" ICI
    # La librairie va utiliser la matrice dérivée automatiquement des primaires.
    
    XYZ = colour.RGB_to_XYZ(
        rgb_linear,
        gamut_obj.whitepoint,
        gamut_obj.whitepoint,
        gamut_obj.matrix_RGB_to_XYZ
    )
    source_wp = gamut_obj.whitepoint

    # Adaptation Chromatique (CAT02)
    # Si le gamut n'est pas D65, on adapte vers D65 (Target)
    if not np.allclose(source_wp, TARGET_WHITEPOINT, atol=1e-5):
        XYZ_w_source = colour.xy_to_XYZ(source_wp)
        XYZ_w_target = colour.xy_to_XYZ(TARGET_WHITEPOINT)
        
        XYZ = colour.adaptation.chromatic_adaptation_VonKries(
            XYZ,
            XYZ_w_source,
            XYZ_w_target,
            transform='CAT02' 
        )

    # ... (Le reste de la fonction CAM16 reste identique) ...
    from colour import XYZ_to_CAM16UCS, VIEWING_CONDITIONS_CAM16
    surround = CAM16_VIEWING['surround']
    if isinstance(surround, str):
        try:
            surround = VIEWING_CONDITIONS_CAM16[surround.capitalize()]
        except KeyError:
            surround = VIEWING_CONDITIONS_CAM16['Average']

    XYZ_100 = XYZ * 100.0
    XYZ_w_100 = colour.xy_to_XYZ(TARGET_WHITEPOINT) * 100.0

    Jpapbp = XYZ_to_CAM16UCS(
        XYZ_100,
        XYZ_w=XYZ_w_100,
        L_A=CAM16_VIEWING['L_A'],
        Y_b=CAM16_VIEWING['Y_b'],
        surround=surround,
        discount_illuminant=CAM16_VIEWING['discount_illuminant']
    )

    return Jpapbp

# ---------------------------
# OUTILS DE PLOT
# ---------------------------

COLORS = {
    'R': 'tab:red', '+R': 'tab:red',
    'G': 'tab:green', '+G': 'tab:green',
    'B': 'tab:blue', '+B': 'tab:blue',
    'C': 'tab:cyan', '-R': 'tab:cyan',
    'M': 'tab:purple', '-G': 'tab:purple',
    'Y': 'darkorange', '-B': 'darkorange',
}

def get_color(label):
    return COLORS.get(label, 'black')

def sample_rgb_cube(n_samples, seed=42):
    rng = np.random.default_rng(seed)
    return rng.random((n_samples, 3), dtype=np.float64)

def plot_gamut_slices(gamut_name, gamut_obj, out_prefix):
    rgb = sample_rgb_cube(100000) 
    jab = process_rgb_to_cam16ucs(rgb, gamut_obj)
    J, a, b = jab[..., 0], jab[..., 1], jab[..., 2]
    
    bands = [(10, 20), (20, 30), (30, 40), (40, 50), (50, 60), (60, 70), (70, 80), (80, 90), (90, 100)]

    for lo, hi in bands:
        mask = (J >= lo) & (J < hi)
        if np.count_nonzero(mask) < 0: continue
        
        plt.figure(figsize=(6,6))
        plt.scatter(a[mask], b[mask], s=1, alpha=0.1, c='blue') 
        plt.title(f"Gamut slice in CAM16UCS : {gamut_name} @ J={lo}-{hi}")
        plt.xlabel("a (Green-Red)")
        plt.ylabel("b (Blue-Yellow)")
        
        # VERROUILLAGE DES AXES (a, b)
        plt.axis([-AXIS_LIMIT_AB, AXIS_LIMIT_AB, -AXIS_LIMIT_AB, AXIS_LIMIT_AB])
        
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(f"{out_prefix}_{gamut_name.replace(' ','')}_slice_{lo}_{hi}.png", dpi=200)
        plt.close()

def plot_radial_ramps(gamut_name, gamut_obj, out_prefix):
    steps = 100
    neutral = 0.18
    dirs = {
        "R": np.array([1, 0, 0]), "G": np.array([0, 1, 0]), "B": np.array([0, 0, 1]),
        "C": np.array([0, 1, 1]), "M": np.array([1, 0, 1]), "Y": np.array([1, 1, 0]),
    }
    plt.figure(figsize=(8,5))
    for k in dirs:
        v = dirs[k]
        m = np.max(v)
        dirs[k] = v / m if m > 0 else v

    for label, d in dirs.items():
        t = np.linspace(0.0, 1.0, steps)
        rgb = neutral + (t[:, None] * (d[None, :] - neutral))
        rgb = np.clip(rgb, 0, 1)
        jab = process_rgb_to_cam16ucs(rgb, gamut_obj)
        diff = jab[1:] - jab[:-1]
        de = np.sqrt(np.sum(diff**2, axis=-1))
        plt.plot(np.arange(len(de)), de, label=label, color=get_color(label), linewidth=1.5)

    plt.title(f"Linearity (Neutral -> Full Color Ramps) in CAM16UCS: {gamut_name}")
    plt.ylabel("Delta E (per step)")
    plt.xlabel("Step Index")
    
    # VERROUILLAGE DE L'AXE Y
    plt.ylim(0, AXIS_LIMIT_DE_RAMPS)
    
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{out_prefix}_{gamut_name.replace(' ','')}_ramps_deltaE.png", dpi=200)
    plt.close()

def plot_anisotropy(gamut_name, gamut_obj, out_prefix):
    steps = 100
    center = 0.18
    step_size = 0.01
    dirs = {
        "+R": np.array([1, 0, 0]), "-R": np.array([-1, 0, 0]),
        "+G": np.array([0, 1, 0]), "-G": np.array([0, -1, 0]),
        "+B": np.array([0, 0, 1]), "-B": np.array([0, -1, 0]), # Corrigé ici : -1, 0, 0 était utilisé deux fois
    }
    plt.figure(figsize=(8,5))
    for label, d in dirs.items():
        idx = np.arange(steps)
        rgb = np.full((steps, 3), center) + (idx[:, None] * step_size * d[None, :])
        rgb = np.clip(rgb, 0, 1) 
        jab = process_rgb_to_cam16ucs(rgb, gamut_obj)
        diff = jab[1:] - jab[:-1]
        de = np.sqrt(np.sum(diff**2, axis=-1))
        plt.plot(np.arange(len(de)), de, label=label, color=get_color(label), linewidth=1.5)

    plt.title(f"Anisotropy (around 0.18) in CAM16UCS: {gamut_name}")
    plt.ylabel("Delta E")
    plt.xlabel("Step")
    
    # VERROUILLAGE DE L'AXE Y
    plt.ylim(0, AXIS_LIMIT_DE_ANISO)
    
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(f"{out_prefix}_{gamut_name.replace(' ','')}_anisotropy_deltaE.png", dpi=200)
    plt.close()

# ---------------------------
# MAIN
# ---------------------------

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="export", help="Dossier racine d'export")
    args = parser.parse_args()

    gamuts = get_gamuts()
    print(f"Gamuts chargés: {list(gamuts.keys())}")
    print("-" * 40)

    for name, obj in gamuts.items():
        # Création dossier spécifique
        safe_name = name.replace(" ", "_")
        gamut_folder = os.path.join(args.out, safe_name)
        os.makedirs(gamut_folder, exist_ok=True)
        
        # Préfixe fichier
        current_prefix = os.path.join(gamut_folder, "plot")

        print(f"Processing {name} -> {gamut_folder}...")
        try:
            plot_gamut_slices(name, obj, current_prefix)
            plot_radial_ramps(name, obj, current_prefix)
            plot_anisotropy(name, obj, current_prefix)
        except Exception as e:
            print(f"!!! Erreur sur {name}: {e}")
            import traceback
            traceback.print_exc()

    print("Terminé.")

if __name__ == "__main__":
    main()