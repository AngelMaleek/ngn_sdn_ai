# Détection d'anomalies réseau par IA dans SDN

## Présentation du projet

Ce projet est réalisé dans le cadre du module NGN et IA
du Mastère Recherche en Systèmes Pervasifs Intelligents.

L'objectif est de développer un système intelligent capable
de détecter des anomalies réseau dans une architecture SDN
et de déclencher automatiquement un mécanisme de mitigation
à l'aide du protocole OpenFlow.

## Technologies utilisées

- Python 3.11
- Mininet
- Ryu SDN Controller
- Open vSwitch
- OpenFlow 1.3
- Random Forest
- Scikit-learn
- Pandas
- NumPy
- Matplotlib
- Seaborn
- Debian / WSL 2

## Architecture du réseau

Le réseau expérimental est composé de :

- Un contrôleur SDN Ryu.
- Un commutateur Open vSwitch (s1).
- Trois hôtes virtuels (h1, h2 et h3).
- Un modèle Random Forest intégré au contrôleur.

```mermaid
graph TD
    C["Ryu Controller + Random Forest"]
    S["Open vSwitch - s1"]
    H1["h1 - 10.0.0.1"]
    H2["h2 - 10.0.0.2"]
    H3["h3 - 10.0.0.3"]
    C <-->|OpenFlow 1.3| S
    S --- H1
    S --- H2
    S --- H3
```

## Fonctionnalités

- Collecte des statistiques réseau en temps réel.
- Construction d'un dataset à partir de mesures OpenFlow.
- Classification du trafic normal et inhabituel.
- Entraînement et évaluation du modèle Random Forest.
- Détection des anomalies en temps réel.
- Mitigation automatique et ciblée avec OpenFlow.
- Enregistrement des prédictions dans des fichiers CSV.
- Comparaison des performances avec et sans IA.
- Visualisation graphique des résultats.

## Dataset

Le dataset contient 56 observations collectées
dans le réseau émulé Mininet.

| Classe | Nombre d'observations |
|---|---:|
| Trafic normal | 28 |
| Trafic inhabituel | 28 |
| Total | 56 |

Les caractéristiques utilisées sont :

- packet_count
- byte_count
- duration
- packet_rate
- byte_rate

Les données sont séparées par session expérimentale :

- Entraînement : 28 observations.
- Test : 28 observations.

## Résultats du modèle Random Forest

| Métrique | Résultat sur le jeu de test |
|---|---:|
| Accuracy | 100 % |
| Precision | 100 % |
| Recall | 100 % |
| F1-score | 100 % |

### Matrice de confusion

![Matrice de confusion](results/confusion_matrix.png)

### Performances du modèle

![Performances](results/model_performance.png)

### Importance des caractéristiques

![Importance](results/feature_importance.png)

## Comparaison avec et sans IA

| Critère | Sans IA | Avec IA et mitigation |
|---|---:|---:|
| Paquets inhabituels envoyés | 100 | 100 |
| Paquets inhabituels reçus | 100 | 24 |
| Perte du trafic inhabituel | 0 % | 76 % |
| Perte du trafic légitime | 0 % | 0 % |
| RTT moyen du trafic légitime | 0.164 ms | 0.128 ms |
| Détection automatique | Non | Oui |
| Blocage automatique | Non | Oui |

### Comparaison du taux de perte

![Taux de perte](results/comparaison_perte.png)

### Comparaison des paquets

![Paquets](results/comparaison_paquets.png)

### Comparaison de la latence

![Latence](results/comparaison_latence.png)

## Structure du projet

```text
NGN_SDN_AI/
├── sdn_monitor.py
├── prepare_dataset.py
├── train_model.py
├── evaluate_model.py
├── sdn_ai_controller.py
├── sdn_ai_mitigation.py
├── compare_results.py
├── dataset_final.csv
├── sdn_ai_model.pkl
├── requirements.txt
├── README.md
├── .gitignore
├── results/
└── rapport/
```

## Installation

Cloner le dépôt :

```bash
git clone https://github.com/AngelMaleek/ngn_sdn_ai.git
cd ngn_sdn_ai
```

Installer Mininet et Open vSwitch sous Debian :

```bash
sudo apt update
sudo apt install mininet openvswitch-switch git -y
sudo service openvswitch-switch start
```

Créer un environnement virtuel avec Python 3.11 :

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

Préparer les dépendances de compilation :

```bash
python -m pip install setuptools==67.6.1 pbr==5.11.1 wheel
```

Installer les dépendances :

```bash
python -m pip install --no-build-isolation -r requirements.txt
```

### Note de compatibilité

La version de Ryu utilisée présente une incompatibilité
de dépendances avec Eventlet.

Dans notre environnement expérimental, Ryu a été installé
séparément, puis Eventlet 0.33.3 et dnspython 2.4.2
ont été installés pour permettre son exécution.

Le fichier requirements.txt constitue un relevé des
versions de l'environnement utilisé. Son installation
directe peut nécessiter des ajustements.

## Exécution du projet

### Entraînement du modèle

```bash
python train_model.py
```

### Évaluation du modèle

```bash
python evaluate_model.py
```

### Démarrage du contrôleur intelligent

```bash
ryu-manager --ofp-tcp-listen-port 6653 sdn_ai_mitigation.py
```

Dans un deuxième terminal, démarrer Mininet :

```bash
sudo mn --topo single,3 --mac --controller remote,ip=127.0.0.1,port=6653 --switch ovs,protocols=OpenFlow13,failMode=secure
```

### Vérification de la connectivité

```bash
pingall
```

### Génération des graphiques comparatifs

```bash
python compare_results.py
```

## Limites et perspectives

Les résultats sont obtenus dans un environnement
expérimental isolé avec un dataset réduit.

Le trafic inhabituel correspond à un profil ICMP accéléré
et non à une véritable attaque DoS saturant le réseau.

Le taux de détection de 100 % concerne uniquement
le jeu de test utilisé.

Le mécanisme de mitigation cible une source connue
dans la topologie expérimentale.

Les perspectives comprennent :

- L'augmentation de la taille du dataset.
- La diversification des scénarios d'anomalies.
- L'identification automatique des sources.
- La comparaison avec d'autres modèles de Machine Learning.
- L'évaluation sur des réseaux plus complexes.

## Rapport du projet

Le rapport détaillé est disponible dans le dossier rapport :

[Consulter le rapport PDF](rapport/Rapport_NGN_SDN_IA_final.pdf)

## Auteur

Malak Brahem

Mastère Recherche - Systèmes Pervasifs Intelligents

Module : NGN et IA

Année universitaire : 2026-2027