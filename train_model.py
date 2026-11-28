import pandas as pd
import joblib

from sklearn.ensemble import RandomForestClassifier

# ========================================
# 1. Chargement du dataset
# ========================================

print("=" * 50)
print("ENTRAINEMENT DU MODELE RANDOM FOREST")
print("=" * 50)

dataset = pd.read_csv("dataset_final.csv")

print("\nDataset charge avec succes !")
print("Nombre d'observations :", len(dataset))

# ========================================
# 2. Selection des caracteristiques
# ========================================

features = [
    "packet_count",
    "byte_count",
    "duration",
    "packet_rate",
    "byte_rate"
]

# ========================================
# 3. Separation entrainement / test
# ========================================

train = dataset[dataset["split"] == "train"]
test = dataset[dataset["split"] == "test"]

X_train = train[features]
y_train = train["label"]

X_test = test[features]
y_test = test["label"]

print("\nNombre de donnees d'entrainement :")
print(len(X_train))

print("\nNombre de donnees de test :")
print(len(X_test))

print("\nRepartition des classes :")
print(pd.crosstab(dataset["split"], dataset["label"]))

# ========================================
# 4. Creation du modele Random Forest
# ========================================

model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    class_weight="balanced"
)

# ========================================
# 5. Entrainement du modele
# ========================================

print("\nEntrainement en cours...")

model.fit(X_train, y_train)

print("Entrainement termine avec succes !")

# ========================================
# 6. Sauvegarde du modele
# ========================================

joblib.dump(model, "sdn_ai_model.pkl")

print("\nModele sauvegarde : sdn_ai_model.pkl")

# ========================================
# 7. Importance des caracteristiques
# ========================================

importance = pd.DataFrame({
    "Caracteristique": features,
    "Importance": model.feature_importances_
})

importance = importance.sort_values(
    by="Importance",
    ascending=False
)

print("\nImportance des caracteristiques :")
print(importance)

importance.to_csv(
    "feature_importance.csv",
    index=False
)

print("\nProjet : Detection d'anomalies SDN")
print("Algorithme : Random Forest")
print("Nombre d'arbres : 100")

print("\nMODELE IA CREE AVEC SUCCES !")