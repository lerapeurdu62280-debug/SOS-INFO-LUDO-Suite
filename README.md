# ⚡ SOS INFO LUDO — Windows Optimizer & Technicien Suite

<div align="center">

![Version](https://img.shields.io/badge/Version-3.0-00D4FF?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.9+-00FFB2?style=for-the-badge&logo=python)
![Windows](https://img.shields.io/badge/Windows-10%2F11-0078D4?style=for-the-badge&logo=windows)
![License](https://img.shields.io/badge/License-MIT-FF6B00?style=for-the-badge)

**Suite complète d'outils Windows — Application Client + Application Technicien**

*Développé par SOS INFO LUDO | 📞 06.59.59.05.15*

</div>

---

## 📦 Deux applications en une suite

### 🖥️ SOS INFO LUDO — Windows Optimizer v3.0
> Application destinée aux **utilisateurs / clients**

| Module | Description |
|--------|-------------|
| 🏠 Tableau de bord | Jauges circulaires animées CPU/RAM/GPU/Disque en temps réel |
| 🖥️ Matériel | CPU, RAM, GPU, Disques, Réseau, Batterie, Températures |
| 🧹 Nettoyage | 12 types de nettoyage avec analyse d'espace récupérable |
| ⚡ Performances | RAM, plans d'alimentation, effets visuels, processus |
| 🌐 Réseau | IP, outils réseau, ping, sécurité, trafic |
| 🔧 Tweaks | 40+ tweaks : vie privée, performances, gaming, interface, registre |
| 📊 Processus | Gestionnaire avec filtre et kill |
| 🚀 Démarrage | Programmes au démarrage avec désactivation |
| 💾 Disques | Jauges par partition, TRIM, CHKDSK, recherche gros fichiers |
| 🛡️ Sécurité | Score de sécurité, pare-feu, Defender, UAC |
| 📡 Accès distant | Installation AnyDesk en 1 clic pour support technique |
| 📄 Rapport PDF | Génération de rapport PC complet (TXT + PDF) |
| 📋 Historique | Historique persistant de toutes les actions |
| 🛠️ Outils système | 16 raccourcis outils Windows + terminal de commandes |

### 🔧 SOS INFO LUDO — Technicien v1.0
> Application destinée aux **techniciens informatique**

| Module | Description |
|--------|-------------|
| 💿 Clé USB Bootable | Catalogue ISOs + Rufus auto-téléchargé + détection clés USB |
| 🔍 Diagnostic & Réparation | Jauges diagnostic, SFC, DISM, CHKDSK, test RAM, clé produit |
| 💾 Récupération données | Recuva, PhotoRec, TestDisk, Shadow Copies, partitions perdues |
| 🔌 Drivers & MàJ | Liste pilotes, Snappy Driver, DDU, historique WU |
| 🌐 Réseau avancé | IP, diagnostic, sécurité, mots de passe WiFi |
| 📄 Rapport client PDF | Fiche d'intervention professionnelle avec PDF |
| 📓 Journal interventions | Notes persistantes par client avec statuts |
| 📶 Test de vitesse | Download, Upload, Ping, Jitter avec jauges animées |
| 🔑 Profils WiFi | Liste tous les réseaux WiFi enregistrés avec mots de passe |

---

## 🚀 Installation rapide

### Prérequis
- **Windows 10 ou 11** (64-bit)
- **Python 3.9 à 3.12** — [Télécharger Python](https://www.python.org/downloads/) *(cochez "Add to PATH")*
- Droits **Administrateur** recommandés

### Option 1 — Lancer directement

```bash
# 1. Cloner le dépôt
git clone https://github.com/lerapeurdu62280-debug/SOS-INFO-LUDO-Optimizer.git
cd SOS-INFO-LUDO-Optimizer

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Lancer l'application client
python main.py

# 4. Lancer l'application technicien
python SOS_TECHNICIEN/technicien.py
```

### Option 2 — Script d'installation automatique

```bash
# Double-cliquez sur install.bat
# Puis double-cliquez sur launch.bat
```

### Option 3 — Télécharger le .exe compilé

> 📦 Voir la section **[Releases](../../releases)** pour les fichiers .exe prêts à l'emploi

---

## 🛠️ Compilation en .exe

```bash
# App Client
python build_exe.py

# App Technicien
cd SOS_TECHNICIEN
python BUILD_EXE.bat
```

Le fichier `.exe` sera généré dans le dossier `dist/`.

---

## 📋 Dépendances

```
customtkinter>=5.2.0    # Interface graphique moderne
psutil>=5.9.0           # Informations système
Pillow>=10.0.0          # Gestion images
GPUtil>=1.4.0           # Informations GPU NVIDIA (optionnel)
reportlab>=4.0.0        # Génération PDF (optionnel)
pyinstaller>=6.0.0      # Compilation .exe
```

---

## 📸 Fonctionnalités phares

- 🌍 **Multilingue** — Français / English (sélection au démarrage)
- ⬡ **Jauges circulaires Canvas** animées en temps réel
- 🎨 **Design cyberpunk-industrial** avec thème dark premium
- 💾 **Historique persistant** entre les sessions
- 📄 **Génération PDF professionnelle** avec tableau et mise en forme
- 🔒 **Fichier unique** — aucun import externe de modules locaux
- ⚡ **Splash screen** animé avec pulsation

---

## ⚠️ Avertissements

- Certaines fonctions nécessitent les **droits Administrateur**
- Les tweaks système peuvent nécessiter un **redémarrage** pour prendre effet
- L'outil WiFi affiche les mots de passe de **votre propre PC uniquement**
- Créez un **point de restauration** avant d'utiliser les tweaks système

---

## 📞 Contact & Support

**SOS INFO LUDO**
- 📞 Téléphone : **06.59.59.05.15**
- 🐙 GitHub : [lerapeurdu62280-debug](https://github.com/lerapeurdu62280-debug)

---

## 📄 Licence

MIT License — Libre d'utilisation, modification et distribution avec attribution.

---

<div align="center">

⚡ **SOS INFO LUDO** — *Optimisez votre Windows comme un pro !*

</div>
