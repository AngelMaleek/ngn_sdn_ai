import pandas as pd

# Chargement des datasets

normal_1 = pd.read_csv("dataset_normal_2.csv")
normal_2 = pd.read_csv("dataset_normal_3.csv")

anormal_1 = pd.read_csv("dataset_anormal.csv")
anormal_2 = pd.read_csv("dataset_anormal_2.csv")

# Etiquetage du trafic normal

normal_1["label"] = 0
normal_2["label"] = 0

# Etiquetage du trafic anormal

anormal_1["label"] = 1
anormal_2["label"] = 1

# Identification des experiences

normal_1["experience"] = "normal_1"
normal_2["experience"] = "normal_2"

anormal_1["experience"] = "anormal_1"
anormal_2["experience"] = "anormal_2"

# Separation par experience

normal_1["split"] = "train"
anormal_1["split"] = "train"

normal_2["split"] = "test"
anormal_2["split"] = "test"

# Fusion des datasets

dataset = pd.concat(
    [normal_1, normal_2, anormal_1, anormal_2],
    ignore_index=True
)

# Selection des colonnes utiles

colonnes = [
    "packet_count",
    "byte_count",
    "duration",
    "packet_rate",
    "byte_rate",
    "label",
    "experience",
    "split"
]

dataset = dataset[colonnes]

# Nettoyage des donnees

dataset = dataset.dropna()

# Melange des observations

dataset = dataset.sample(
    frac=1,
    random_state=42
).reset_index(drop=True)

# Sauvegarde du dataset final

dataset.to_csv(
    "dataset_final.csv",
    index=False
)

# Affichage des resultats

print("=" * 50)
print("PREPARATION DU DATASET SDN")
print("=" * 50)

print("\nNombre total d'observations :")
print(len(dataset))

print("\nRepartition des classes :")
print(dataset["label"].value_counts())

print("\nRepartition par experience :")
print(dataset["experience"].value_counts())

print("\nRepartition entrainement / test :")
print(pd.crosstab(dataset["split"], dataset["label"]))

print("\nApercu du dataset :")
print(dataset.head(10))

print("\nDataset final cree avec succes !")