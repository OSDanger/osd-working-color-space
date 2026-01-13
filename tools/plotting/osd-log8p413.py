import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

# --- 1. Définition des Constantes OSD Log8P413 ---
A = 0.058651026393
B = 0.413
C = 15.042763541364
D = 0.005625          # Linear Threshold
E = 0.119744868035    # Log Threshold

# --- 2. Fonctions Mathématiques ---

def scene_linear_to_osd_log(lin):
    """
    Encode la lumière linéaire vers OSD Log8P413.
    Gère la transition Linéaire (Toe) / Logarithmique.
    """
    # Protection contre les valeurs négatives ou nulles pour le log
    safe_lin = np.maximum(lin, 1e-12) 
    
    log_part = np.log2(safe_lin / 0.18) * A + B
    lin_part = C * (lin - D) + E
    
    # Application de la condition (Piecewise)
    return np.where(lin >= D, log_part, lin_part)

def stops_to_linear(stops):
    """Convertit les stops (relatifs au gris moyen) en linéaire."""
    return 0.18 * (2.0 ** stops)

# --- 3. Configuration du Graphique ---
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['Helvetica', 'Arial', 'DejaVu Sans']
plt.rcParams['axes.linewidth'] = 1.0

def plot_osd_curve():
    # Plage étendue pour voir la continuité
    stops = np.linspace(-8, 12, 2000)
    linear_vals = stops_to_linear(stops)
    osd_vals = scene_linear_to_osd_log(linear_vals)

    # Création de la figure
    fig, ax1 = plt.subplots(figsize=(11, 8))

    # Grille de fond (Style technique)
    ax1.grid(True, which='major', color='#DDDDDD', linestyle='-', linewidth=0.8, alpha=0.8)
    ax1.grid(True, which='minor', color='#EEEEEE', linestyle='-', linewidth=0.5, alpha=0.5)

    # --- Stratégie de Tracé ---
    
    # 1. Tracé "Hors limites" (pointillé fin)
    ax1.plot(stops, osd_vals, color='black', linestyle='--', linewidth=1.5, alpha=0.6, label='Out of Range')

    # 2. Tracé "Légal" (0.0 à 1.0) en solide
    mask_legal = (osd_vals >= 0.0) & (osd_vals <= 1.0)
    ax1.plot(stops[mask_legal], osd_vals[mask_legal], color='black', linewidth=2.5, label='Legal Range (0-1)')

    # --- Axes et Étiquettes ---
    ax1.set_xlabel('Relative Exposure (Stops from Mid-Grey)', fontsize=11, weight='bold')
    ax1.set_ylabel('Normalized Signal (Float)', fontsize=11, weight='bold')
    ax1.set_title('OSD Log8P413 Transfer Characteristic', fontsize=14, weight='bold', pad=20)

    # Limites visuelles
    ax1.set_xlim(-8, 12)
    y_min_view, y_max_view = -0.1, 1.1 
    ax1.set_ylim(y_min_view, y_max_view)

    # Ticks
    ax1.xaxis.set_major_locator(MultipleLocator(2))
    ax1.xaxis.set_minor_locator(MultipleLocator(1))
    ax1.yaxis.set_major_locator(MultipleLocator(0.1))
    ax1.yaxis.set_minor_locator(MultipleLocator(0.05))

    # --- Annotations Spécifiques ---

    # A. 18% Reference
    ref_stop = 0.0
    ref_val = B # 0.413
    
    # Lignes de projection
    ax1.plot([ref_stop, ref_stop], [y_min_view, ref_val], color='#666666', linestyle=':', linewidth=1.0)
    ax1.plot([-8, ref_stop], [ref_val, ref_val], color='#666666', linestyle=':', linewidth=1.0)
    
    # Texte et Point
    ax1.text(ref_stop + 0.2, ref_val - 0.03, f'18% Ref ({ref_val:.3f})', 
             color='#444444', fontsize=9, fontweight='bold')
    ax1.plot(ref_stop, ref_val, 'o', color='black', markersize=4)

    # B. Linear Threshold (Style ARRI Minimaliste)
    thresh_stop = -5.0
    thresh_val = E # 0.1197...
    
    # Lignes de projection (identiques au style 18%)
    ax1.plot([thresh_stop, thresh_stop], [y_min_view, thresh_val], color='#666666', linestyle=':', linewidth=1.0)
    ax1.plot([-8, thresh_stop], [thresh_val, thresh_val], color='#666666', linestyle=':', linewidth=1.0)
    
    # Texte positionné proprement au-dessus, aligné à droite pour ne pas toucher la courbe
    ax1.text(thresh_stop - 0.2, thresh_val + 0.02, f'Lin/Log Threshold ({thresh_val:.3f})', 
             color='#444444', fontsize=9, ha='right', style='italic')
             
    # Petit point noir (cohérent avec le 18%)
    ax1.plot(thresh_stop, thresh_val, 'o', color='black', markersize=4)

    # C. Limites 0.0 et 1.0
    ax1.axhline(0.0, color='black', linewidth=0.5)
    ax1.axhline(1.0, color='black', linewidth=0.5)

    # --- Second Axe Y (10-bit Integer) ---
    ax2 = ax1.twinx()
    ax2.set_ylabel('10-bit Integer Encoding (0-1023)', fontsize=11, color='#7f8c8d', weight='bold')
    ax2.set_ylim(y_min_view * 1023, y_max_view * 1023)
    ax2.tick_params(axis='y', labelcolor='#7f8c8d')
    ax2.yaxis.set_major_locator(MultipleLocator(128))

    # Sauvegarde
    plt.tight_layout()
    filename = "OSD_Log8P413_Curve_Refined.png"
    plt.savefig(filename, dpi=300)
    print(f"Graphique généré : {filename}")

if __name__ == "__main__":
    plot_osd_curve()