# AI-Code-Check (ACC) 🤖🔍

**Détecteur de code source généré par Intelligence Artificielle**

Un projet complet (Full-Stack) comprenant une application mobile Flutter et un backend FastAPI avec un moteur d'analyse hybride (Heuristiques + Machine Learning). L'objectif est d'estimer avec précision la probabilité qu'un fichier source (Python, JavaScript, Dart, etc.) ait été généré par un LLM (ChatGPT, Copilot, Claude) ou écrit par un humain.

---

## 📖 Sommaire
1. [Contexte et Objectifs](#contexte-et-objectifs)
2. [Fonctionnalités Principales](#fonctionnalités-principales)
3. [Architecture Technologique](#architecture-technologique)
4. [Explication de l'Architecture (Fichier par Fichier)](#explication-de-larchitecture-fichier-par-fichier)
    - [Backend (FastAPI + IA)](#1-backend-fastapi--ia)
    - [Frontend (Flutter)](#2-frontend-flutter)
5. [Le Moteur d'Intelligence Artificielle](#le-moteur-dintelligence-artificielle)
6. [Guide d'Installation et d'Utilisation](#guide-dinstallation-et-dutilisation)

---

## 🎯 Contexte et Objectifs

Avec l'avènement des LLM, la génération de code par l'IA est devenue courante. **AI-Code-Check** vise à fournir un outil d'analyse permettant aux professeurs, développeurs ou entreprises de détecter la provenance d'un code source. 

Le système ne se base pas uniquement sur un modèle boîte noire, mais sur une **approche hybride** garantissant l'explicabilité :
1. **Règles Heuristiques** : Vérifie la présence de patterns spécifiques (trop de commentaires, docstrings parfaits, nommage trop clinique).
2. **Machine Learning (Random Forest)** : Analyse 17 caractéristiques structurelles et statistiques pour déduire la probabilité d'une génération IA.

---

## ✨ Fonctionnalités Principales

- **Application Mobile Flutter** fluide, moderne, avec support du mode Sombre/Clair.
- **Authentification Sécurisée** par JWT (JSON Web Tokens) et hachage de mot de passe (bcrypt).
- **Analyse Multilangage** : Supporte Python, JavaScript, TypeScript, Dart, Java, C++, Go, et bien d'autres.
- **Rapports Détaillés** : Jauge de score IA, graphique en radar (Radar Chart) montrant la répartition des caractéristiques détectées, et mise en évidence des "patterns suspects".
- **Historique et Statistiques** : Suivi des analyses passées, avec dashboard résumant le nombre d'analyses et le score moyen.

---

## 🛠 Architecture Technologique

**Frontend (Mobile)**
- Framework : **Flutter**
- Gestion d'état : **Riverpod 3.x**
- Navigation : **GoRouter**
- Réseau : **Dio** (avec intercepteurs JWT)
- Stockage Local : **Hive** (pour tokens et préférences)

**Backend (API & ML)**
- Framework API : **FastAPI**
- Base de données : **SQLite** avec **SQLAlchemy** (ORM)
- Machine Learning : **scikit-learn** (Random Forest)
- Parsing Code : **AST** (Abstract Syntax Tree), Expressions Régulières

---

## 📁 Explication de l'Architecture (Fichier par Fichier)

### 1. Backend (FastAPI + IA)
Chemin : `projet flutter/backend/`

#### Fichiers à la racine :
*   `main.py` : Le point d'entrée de l'application FastAPI. Il configure l'application, active les CORS et enregistre les différentes routes (authentification, analyse, statistiques).
*   `requirements.txt` : Liste de toutes les dépendances Python nécessaires (FastAPI, scikit-learn, sqlalchemy, passlib, etc.).
*   `train_model.py` : Script capital qui génère des données synthétiques, scanne les fichiers de test, entraîne le modèle de Machine Learning (Random Forest) et sauvegarde le modèle dans `.joblib`.
*   `test_api.py` : Script de test complet (End-to-End). Il simule un utilisateur (inscription, connexion), envoie des fichiers à analyser (humain vs IA) et affiche les résultats dans la console.

#### Dossier `app/` (Cœur du Backend) :
*   `__init__.py` : Fichier vide, indique que le dossier est un module Python.
*   `config.py` : Gère la configuration globale via Pydantic (Clé secrète JWT, expiration des tokens, algorithme).
*   `database.py` : Configure la connexion à la base de données SQLite via SQLAlchemy.
*   `models.py` : Définit les tables de la base de données (table `User` et table `Analysis`).
*   `schemas.py` : Contient les modèles Pydantic pour valider et sérialiser les données entrantes/sortantes (ex: `UserCreate`, `AnalysisResult`).
*   `auth.py` : Contient toute la logique de sécurité : création de tokens JWT, vérification de mot de passe (bcrypt) et la dépendance `get_current_user` pour protéger les endpoints.

#### Dossier `app/routes/` (Endpoints API) :
*   `auth_routes.py` : Définit les endpoints liés aux utilisateurs (`/register`, `/login`, `/me`, `/profile`).
*   `analysis_routes.py` : Gère l'upload de fichiers (`/file`), appelle le moteur IA pour l'analyse, sauvegarde le résultat en DB et gère l'historique de l'utilisateur.

#### Dossier `app/ai_engine/` (Moteur d'Intelligence Artificielle) :
*   `feature_extractor.py` : Classe vitale. Elle prend le code source en entrée et utilise AST et des expressions régulières pour extraire **17 caractéristiques** (densité de commentaires, longueur des fonctions, entropie, consistance du nommage, etc.).
*   `heuristic_rules.py` : Applique un système de pondération basé sur des règles strictes. Si le code contient des patterns comme "Example usage" ou des docstrings parfaits à 100%, le score heuristique augmente.
*   `ml_classifier.py` : Charge le modèle `Random Forest` pré-entraîné (`acc_model.joblib`), lui passe les features extraites et retourne une probabilité ML.
*   `analyzer.py` : C'est le chef d'orchestre (`ScoreAggregator`). Il appelle l'extracteur, puis combine le score Heuristique et le score ML pour générer le score final, le verdict (humain, IA, incertain) et un texte de résumé complet.

---

### 2. Frontend (Flutter)
Chemin : `projet flutter/ai_code_check/`

#### Fichiers à la racine de `lib/` :
*   `main.dart` : Point d'entrée de l'application Flutter. Initialise le stockage local `Hive` (pour les tokens et le thème) puis lance l'application.
*   `app.dart` : Widget principal qui configure `MaterialApp.router`, gère les thèmes (sombre/clair) et connecte `GoRouter`.

#### Dossier `lib/core/` (Configurations fondamentales) :
*   `constants/app_colors.dart` : Charte graphique, dégradés, et couleurs dynamiques selon les scores IA (vert/jaune/rouge).
*   `constants/app_sizes.dart` : Système d'espacement standardisé pour l'UI.
*   `network/api_client.dart` : Configure `Dio` (client HTTP). Contient un **Intercepteur** qui injecte automatiquement le token JWT dans toutes les requêtes, et gère les déconnexions si le token expire.
*   `network/api_endpoints.dart` : Centralise toutes les URL de l'API FastAPI.
*   `router/app_router.dart` : Gestion des routes via `GoRouter`. Il sécurise la navigation (redirection vers `/login` si non authentifié) et met en place le menu de navigation en bas (`ShellRoute`).
*   `theme/app_theme.dart` : Définit les thèmes `light` et `dark` de toute l'application.
*   `theme/theme_provider.dart` : Fournit la logique (Riverpod) pour basculer entre mode clair et sombre, avec sauvegarde dans `Hive`.

#### Dossier `lib/shared/` :
*   `widgets/shell_screen.dart` : Le composant qui contient la **Bottom Navigation Bar** personnalisée et animée. Il englobe tous les écrans principaux (Accueil, Analyse, Historique, Profil).

#### Dossier `lib/features/` (Les écrans et la logique métier) :
*   **`splash/splash_screen.dart`** : Écran de chargement initial avec animation de logo et dégradé. Vérifie silencieusement la présence du token JWT pour rediriger.
*   **`auth/`** :
    *   `models/user_model.dart` : Représentation de l'utilisateur.
    *   `providers/auth_provider.dart` : (Riverpod) Gère l'inscription, la connexion, la sauvegarde du JWT dans Hive, et la déconnexion.
    *   `presentation/screens/login_screen.dart` & `register_screen.dart` : Écrans de formulaires sécurisés.
*   **`analysis/`** :
    *   `models/analysis_models.dart` : Contient les classes (Result, Stats, FeatureDetail) pour mapper le JSON renvoyé par FastAPI.
    *   `providers/analysis_provider.dart` : (Riverpod) Gère la logique complexe d'envoi du fichier (Multipart form-data) et gère l'état de chargement (0% à 100%).
    *   `presentation/screens/import_screen.dart` : Interface d'upload. Utilise `file_picker` pour sélectionner le code source, affiche un aperçu, détecte l'extension.
    *   `presentation/screens/analyzing_screen.dart` : Écran d'attente stylisé pendant que FastAPI travaille.
    *   `presentation/screens/result_screen.dart` : **L'écran le plus riche**. Affiche une jauge de score dessinée en `CustomPaint`, un graphique radar via `fl_chart`, et la liste détaillée des attributs extraits et patterns suspects détectés.
*   **`home/presentation/screens/home_screen.dart`** : Dashboard avec des widgets affichant les statistiques globales de l'utilisateur et un bouton d'action rapide.
*   **`history/presentation/screens/history_screen.dart`** : Liste déroulante des anciennes analyses (récupérées de la BD), avec icônes colorées selon le verdict.
*   **`profile/presentation/screens/profile_screen.dart`** : Gestion du compte, modification du nom, toggle du Dark Mode et bouton de déconnexion.

---

## 🧠 Le Moteur d'Intelligence Artificielle

La force du projet repose sur l'hybridation :
1.  **L'Extracteur de Features** analyse la "grammaire" du code : taille des variables, nombre de commentaires, profondeur de l'indentation, vocabulaire unique (entropie). Les IA ont tendance à écrire un code très "propre", avec des commentaires explicatifs systématiques et des noms de variables standardisés.
2.  Le **Random Forest** (modèle d'arbres de décision) est entraîné à reconnaître ces statistiques.
3.  L'**Heuristique** vient confirmer ce score si elle trouve des indices typiques comme `# Example usage`, typage strict systématique, ou commentaires didactiques (patterns que les LLM adorent générer).

---

## 🚀 Guide d'Installation et d'Utilisation

### Étape 1 : Préparer et lancer le Backend

1. Ouvrez un terminal dans le dossier `backend`.
2. Créez un environnement virtuel Python et activez-le :
   ```bash
   python -m venv venv
   .\venv\Scripts\activate      # Sur Windows
   ```
3. Installez les dépendances :
   ```bash
   pip install -r requirements.txt
   ```
4. **Entraînez le modèle IA** (nécessaire à la première utilisation) :
   ```bash
   python train_model.py
   ```
   *(Cela va générer le fichier `acc_model.joblib` dans le dossier ai_engine/model/)*
5. Lancez le serveur FastAPI :
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```
   L'API tournera sur `http://localhost:8000`.

### Étape 2 : Lancer l'application Mobile (Flutter)

1. Ouvrez un autre terminal dans le dossier `ai_code_check`.
2. Mettez à jour les packages :
   ```bash
   flutter pub get
   ```
3. Lancez l'application sur un émulateur ou appareil branché :
   ```bash
   flutter run
   ```

*(Note: Sur Android, si vous testez avec un émulateur, l'application pointe vers `10.0.2.2:8000` par défaut dans `api_endpoints.dart`, ce qui est l'équivalent de `localhost` pour l'émulateur.)*

### Étape 3 : Scénario d'utilisation
1. **Inscrivez-vous** sur l'écran d'accueil Flutter.
2. Rendez-vous dans l'onglet **Analyser**.
3. **Sélectionnez un fichier** (vous pouvez utiliser `backend/test_samples/ai_generated_sample.py` pour le test).
4. Cliquez sur **Lancer l'analyse**.
5. Observez la jauge de résultat, les graphiques et les patterns détectés sur l'écran final !
