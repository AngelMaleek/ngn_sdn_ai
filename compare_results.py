import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

os.makedirs("results", exist_ok=True)

# =========================================
# 1. Resultats experimentaux
# =========================================

data = {
    "Scenario": ["Sans IA", "Avec IA"],
    "Paquets_anormaux_envoyes": [100, 100],
    "Paquets_anormaux_recus": [100, 24],
    "Paquets_anormaux_perdus": [0, 76],
    "Perte_trafic_anormal": [0, 76],
    "Paquets_normaux_envoyes": [10, 10],
    "Paquets_normaux_recus": [10, 10],
    "Perte_trafic_normal": [0, 0],
    "RTT_anormal": [0.116, 0.127],
    "RTT_normal": [0.164, 0.128]
}

df = pd.DataFrame(data)

df.to_csv(
    "results/comparaison_sdn.csv",
    index=False
)

print("\nRESULTATS COMPARATIFS")
print(df.to_string(index=False))

# =========================================
# 2. Comparaison des taux de perte
# =========================================

x = np.arange(2)
width = 0.35

fig, ax = plt.subplots(figsize=(9, 6))

bars1 = ax.bar(
    x - width / 2,
    [0, 0],
    width,
    label="Sans IA",
    color="steelblue"
)

bars2 = ax.bar(
    x + width / 2,
    [76, 0],
    width,
    label="Avec IA",
    color="seagreen"
)

ax.bar_label(bars1, fmt="%.0f%%", padding=3)
ax.bar_label(bars2, fmt="%.0f%%", padding=3)

ax.set_xticks(x)
ax.set_xticklabels([
    "Trafic anormal",
    "Trafic normal"
])

ax.set_ylabel("Taux de perte (%)")
ax.set_ylim(0, 110)
ax.set_title("Comparaison du taux de perte avec et sans IA")
ax.legend()
ax.grid(axis="y", alpha=0.25)

plt.tight_layout()

plt.savefig(
    "results/comparaison_perte.png",
    dpi=300
)

plt.close()

# =========================================
# 3. Comparaison des paquets anormaux
# =========================================

fig, ax = plt.subplots(figsize=(9, 6))

recus = [100, 24]
perdus = [0, 76]

ax.bar(
    df["Scenario"],
    recus,
    label="Paquets recus",
    color="steelblue"
)

ax.bar(
    df["Scenario"],
    perdus,
    bottom=recus,
    label="Paquets perdus",
    color="tomato"
)

ax.set_ylabel("Nombre de paquets")
ax.set_title("Effet de la mitigation sur le trafic anormal")
ax.legend()
ax.set_ylim(0, 115)

plt.tight_layout()

plt.savefig(
    "results/comparaison_paquets.png",
    dpi=300
)

plt.close()

# =========================================
# 4. Comparaison de la latence
# =========================================

fig, ax = plt.subplots(figsize=(9, 6))

bars1 = ax.bar(
    x - width / 2,
    [0.116, 0.164],
    width,
    label="Sans IA",
    color="steelblue"
)

bars2 = ax.bar(
    x + width / 2,
    [0.127, 0.128],
    width,
    label="Avec IA",
    color="seagreen"
)

ax.bar_label(bars1, fmt="%.3f", padding=3)
ax.bar_label(bars2, fmt="%.3f", padding=3)

ax.set_xticks(x)
ax.set_xticklabels([
    "Trafic anormal",
    "Trafic normal"
])

ax.set_ylabel("RTT moyen (ms)")
ax.set_title("Comparaison de la latence avec et sans IA")
ax.set_ylim(0, 0.20)
ax.legend()
ax.grid(axis="y", alpha=0.25)

plt.tight_layout()

plt.savefig(
    "results/comparaison_latence.png",
    dpi=300
)

plt.close()

# =========================================
# 5. Fin du programme
# =========================================

print("\nComparaison terminee avec succes !")

print("\nFichiers generes :")
print("- results/comparaison_sdn.csv")
print("- results/comparaison_perte.png")
print("- results/comparaison_paquets.png")
print("- results/comparaison_latence.png")