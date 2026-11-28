import pandas as pd
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
import os

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

# =========================================
# 1. Chargement du dataset et du modele
# =========================================

print("=" * 55)
print("EVALUATION DU MODELE RANDOM FOREST")
print("=" * 55)

dataset = pd.read_csv("dataset_final.csv")

model = joblib.load("sdn_ai_model.pkl")

features = [
    "packet_count",
    "byte_count",
    "duration",
    "packet_rate",
    "byte_rate"
]

# =========================================
# 2. Recuperation des donnees de test
# =========================================

test = dataset[dataset["split"] == "test"]

X_test = test[features]
y_test = test["label"]

print("\nNombre d'observations de test :", len(X_test))

# =========================================
# 3. Prediction
# =========================================

y_pred = model.predict(X_test)

# =========================================
# 4. Calcul des metriques
# =========================================

accuracy = accuracy_score(y_test, y_pred)

precision = precision_score(
    y_test, y_pred, zero_division=0
)

recall = recall_score(
    y_test, y_pred, zero_division=0
)

f1 = f1_score(
    y_test, y_pred, zero_division=0
)

print("\nRESULTATS DE L'EVALUATION")
print("-" * 40)

print(f"Accuracy          : {accuracy * 100:.2f}%")
print(f"Precision         : {precision * 100:.2f}%")
print(f"Taux de detection : {recall * 100:.2f}%")
print(f"F1-score          : {f1 * 100:.2f}%")

print("\nRapport de classification :")

print(classification_report(
    y_test,
    y_pred,
    labels=[0, 1],
    target_names=["Normal", "Anormal"],
    zero_division=0
))

# =========================================
# 5. Matrice de confusion
# =========================================

cm = confusion_matrix(
    y_test,
    y_pred,
    labels=[0, 1]
)

print("\nMatrice de confusion :")
print(cm)

# Creation du dossier des resultats

os.makedirs("results", exist_ok=True)

# Graphique 1 : Matrice de confusion

plt.figure(figsize=(7, 5))

sns.heatmap(
    cm,
    annot=True,
    fmt="d",
    cmap="Blues",
    xticklabels=["Normal", "Anormal"],
    yticklabels=["Normal", "Anormal"]
)

plt.title("Matrice de confusion - Random Forest")
plt.xlabel("Classe predite")
plt.ylabel("Classe reelle")

plt.tight_layout()

plt.savefig(
    "results/confusion_matrix.png",
    dpi=300
)

plt.close()

# =========================================
# 6. Graphique des performances
# =========================================

metrics = [
    "Accuracy",
    "Precision",
    "Recall",
    "F1-score"
]

values = [
    accuracy * 100,
    precision * 100,
    recall * 100,
    f1 * 100
]

plt.figure(figsize=(8, 5))

bars = plt.bar(
    metrics,
    values,
    color=["steelblue", "seagreen", "orange", "purple"]
)

plt.ylim(0, 110)

plt.ylabel("Performance (%)")

plt.title("Performances du modele Random Forest")

for bar, value in zip(bars, values):

    plt.text(
        bar.get_x() + bar.get_width() / 2,
        value + 2,
        f"{value:.2f}%",
        ha="center"
    )

plt.tight_layout()

plt.savefig(
    "results/model_performance.png",
    dpi=300
)

plt.close()

# =========================================
# 7. Importance des caracteristiques
# =========================================

importance = pd.DataFrame({
    "Feature": features,
    "Importance": model.feature_importances_
})

importance = importance.sort_values(
    "Importance",
    ascending=True
)

plt.figure(figsize=(8, 5))

plt.barh(
    importance["Feature"],
    importance["Importance"],
    color="steelblue"
)

plt.title("Importance des caracteristiques")
plt.xlabel("Importance")

plt.tight_layout()

plt.savefig(
    "results/feature_importance.png",
    dpi=300
)

plt.close()

# =========================================
# 8. Repartition des classes
# =========================================

counts = dataset["label"].value_counts().reindex(
    [0, 1], fill_value=0
)

plt.figure(figsize=(7, 5))

bars = plt.bar(
    ["Normal", "Anormal"],
    counts.values,
    color=["seagreen", "indianred"]
)

plt.ylabel("Nombre d'observations")
plt.title("Repartition des classes du dataset")

for bar, value in zip(bars, counts.values):

    plt.text(
        bar.get_x() + bar.get_width() / 2,
        value + 0.2,
        str(value),
        ha="center"
    )

plt.ylim(0, max(counts.values) * 1.2 + 1)

plt.tight_layout()

plt.savefig(
    "results/dataset_distribution.png",
    dpi=300
)

plt.close()

# =========================================
# 9. Sauvegarde des resultats
# =========================================

results = pd.DataFrame({
    "Metric": metrics,
    "Value_percent": values
})

results.to_csv(
    "results/evaluation_results.csv",
    index=False
)

print("\nGraphiques generes avec succes !")

print("\nFichiers crees :")
print("- results/confusion_matrix.png")
print("- results/model_performance.png")
print("- results/feature_importance.png")
print("- results/dataset_distribution.png")
print("- results/evaluation_results.csv")

print("\nEVALUATION TERMINEE AVEC SUCCES !")