
# G-Code Analyzer 🔧

Un outil moderne d'analyse et de visualisation de fichiers G-code pour l'impression 3D, développé en Python avec une interface CustomTkinter élégante.

## ✨ Fonctionnalités

- **📊 Visualisation 3D interactive** des trajectoires d'impression
- **📈 Analyse détaillée des couches** avec graphiques
- **🎬 Animation** du processus d'impression couche par couche
- **🔥 Carte de chaleur** de la densité des mouvements
- **📋 Extraction automatique** des paramètres d'impression
- **💾 Export CSV** des données analysées
- **🎨 Interface moderne** avec mode sombre/clair
- **⚡ Mode ligne de commande** pour automatisation

## 🚀 Installation

### Prérequis
- Python 3.7 ou plus récent
- pip (gestionnaire de paquets Python)

### Installation des dépendances
```bash
pip install -r requirements.txt
```

### Installation manuelle des dépendances
```bash
pip install matplotlib numpy customtkinter Pillow
```

## 📖 Utilisation

### Interface Graphique (Recommandé)
```bash
python main.py
```

### Mode Ligne de Commande

#### Analyse complète avec visualisation
```bash
python main.py --file mon_fichier.gcode --visualize --report
```

#### Export en CSV
```bash
python main.py --file mon_fichier.gcode --export-csv parametres.csv
```

## 🎯 Guide d'Utilisation de l'Interface

1. **Chargement** : Cliquez sur "Charger un fichier G-code"
2. **Visualisation** : Utilisez les boutons pour voir les analyses
3. **Export** : Sauvegardez vos résultats en CSV ou image

## 📊 Paramètres Extraits

- Températures, vitesses, dimensions
- Réglages du slicer détectés
- Statistiques d'impression calculées

## 🔧 Structure du Projet

```
gcode_analyzer/
├── main.py                 # Interface principale
├── gcode_parser.py         # Parser G-code
├── visualizer.py           # Visualisation 3D
├── parameter_extractor.py  # Extraction paramètres
└── requirements.txt        # Dépendances
```

**Développé avec ❤️ et Python**
