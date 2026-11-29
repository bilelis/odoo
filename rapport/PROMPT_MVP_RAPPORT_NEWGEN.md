# PROMPT MAÎTRE — MVP IA + CAPTURES RÉELLES + RAPPORT LATEX (STYLE EXACT `rapport/latex`)
*Adapté à la compétition **NewGen Company — AI Startup Challenge (Hackathon 24H)** et réutilisable pour tout nouveau projet.*

---

## PARTIE A — MES RÉPONSES & BRIEF PROJET *(À remplir avant d'envoyer le prompt)*

```text
[1. IDENTITÉ STARTUP & ÉQUIPE]
- Nom de la Startup / Produit : [Ex : AgroPulse AI]
- Slogan commercial : [Ex : L'irrigation intelligente au service de chaque goutte]
- Logo : [Chemin PNG/SVG si existant, sinon générer logo SVG/PNG haute résolution]
- Équipe (1 à 4 membres) : [Nom Prénom 1, Nom Prénom 2, ...]
- Établissement / Organisme (En-tête gauche/droite) : [Ex : ISAAS Sfax & Université de Sfax — ou logos compétition NewGen Company]
- Encadrant / Mentor (si applicable) : [Nom du mentor ou N/A]
- Année / Édition : [2026 – 2027]

[2. DOMAINE CHOISI (Page 3 — choisir 1 des 6)]
- Domaine : [Agriculture Intelligente | Santé Intelligente | Éducation du Futur | Smart City | Commerce Intelligent | FinTech & Services]
- Cible (Citoyens / Étudiants / Entreprises) : [Ex : Agriculteurs / PME tunisiennes / Étudiants...]

[3. RÉPONSES AUX QUESTIONS DE LA PRÉSENTATION NEWGEN COMPANY (Pages 2, 4 & 8)]
- Problème réel identifié (01 • IDENTIFIER) :
  [Décrivez le blocage concret sur le terrain, pertes de temps/argent actuelles, limites des méthodes sans IA]
- Solution proposée & Rôle RÉEL de l'IA (02 • CONSTRUIRE — API / GenAI / ML / Vision) :
  [Décrivez exactement ce que fait l'IA : prédiction ML, vision par ordinateur, RAG/LLM, scoring temps réel... et les modèles/APIs utilisés]
- Identité & Modèle Économique (03 • CONVAINCRE) :
  - QUI ? (Qui va acheter votre produit ou utiliser votre service ?) : [Segmentez clients payants vs utilisateurs finaux]
  - COMMENT ? (Comment allez-vous gagner votre premier dinar — TND ?) : [Offre/abonnement TND, freemium/B2B/commission, canal d'acquisition Jour 1]
  - POURQUOI ? (Pourquoi votre solution est-elle meilleure qu'une solution classique sans IA ?) : [Gains mesurables : vitesse, précision %, économie TND]
- Impact social et environnemental (5 pts du jury) :
  [Réduction gaspillage, accessibilité, emploi local, sobriété énergétique/hydrique...]

[4. SPÉCIFICATIONS TECHNIQUES DU MVP À DÉVELOPPER]
- Type d'application : [App Web Next.js/React + FastAPI/Python | Dashboard + Chatbot | App Mobile...]
- Stack technique imposée : [Ex : FastAPI + SQLite/PostgreSQL + React/Vite + Tailwind + Gemini/OpenAI/scikit-learn/YOLOv8]
- Port local & URL cible pour les captures : [Ex : http://localhost:3000 / API :8000]
- Jeu de données démo réaliste (en TND / contexte tunisien) : [Ex : 5 à 10 entités réalistes prêtes pour le jury]
```

---

## PARTIE B — INSTRUCTIONS COMPLÈTES POUR L'AGENT (NE PAS MODIFIER)

Tu agis en tant que **Senior AI Systems Engineer, Product Designer & Rédacteur Académique LaTeX**. En te basant sur le brief rempli ci-dessus, réalise **de bout en bout** le **MVP fonctionnel avec IA réelle**, les **captures d'écran réelles**, les **diagrammes UML & graphiques**, le **pitch 5 min** et le **rapport PDF professionnel compilé en XeLaTeX** en respectant **à l'identique** l'architecture et la charte graphique de référence ci-dessous.

---

### ÉTAPE 1 — Construction du MVP fonctionnel & intégration IA réelle (25 + 25 pts jury)
1. **Zéro maquette statique (Règle essentielle Hackathon)** : implémente un backend fonctionnel, une persistance réelle (base de données pré-peuplée en dinars tunisiens `TND / DT` sans `Lorem Ipsum`), un frontend responsive soigné avec l'identité visuelle du produit (**Nom + Logo SVG/PNG + Slogan**), et un **module d'intelligence artificielle réellement exécutable** (inférence ML/Vision ou appel API LLM structuré avec gestion d'erreurs propre — pas de réponses codées en dur).
2. **Qualité & Validation automatisée** : écris et exécute une suite de tests d'intégration vérifiant les endpoints, la logique métier, la non-régression et le moteur IA (`0 failed, 0 error(s)`), et relève le nombre exact de tests, d'assertions et la latence réelle pour les citer fidèlement dans le rapport.
3. **Démarrage & Contrôle live** : lance le serveur local, vérifie que toutes les vues principales chargent sans erreur console ni chargement infini.

### ÉTAPE 2 — Captures d'écran réelles en navigateur (`rapport/captures/`)
1. Ouvre l'application réelle dans un navigateur contrôlé (`1440×900`) et réalise **tous les parcours clés live** (page d'accueil/dashboard, création/formulaire avec calcul ou inférence IA en action, vue résultats/analytics IA, gestion des entités/alertes, état d'erreur ou validation métier contrôlé).
2. Sauvegarde les captures numérotées séquentiellement dans `rapport/captures/` (`01_*.png`, `02_*.png`, ..., `0N_*.png`).
3. Inspecte visuellement chaque PNG capturé pour garantir qu'aucun spinner, écran blanc ni chevauchement n'apparaît.

### ÉTAPE 3 — Diagrammes PlantUML & Graphiques Python (`rapport/latex/diagrams/`)
1. **PlantUML (`.puml` → `.png` à 180 DPI)** avec le thème académique bleu/ardoise exact suivant :
   ```puml
   skinparam dpi 180
   skinparam shadowing false
   skinparam backgroundColor #FFFFFF
   skinparam defaultFontName Arial
   skinparam defaultFontSize 12
   skinparam RoundCorner 8
   skinparam nodesep 45
   skinparam ranksep 50
   skinparam ArrowColor #334155
   skinparam ArrowFontColor #1E293B
   skinparam ArrowFontSize 11
   skinparam class {
     BackgroundColor #FFFFFF
     BorderColor #1E3A5F
     HeaderBackgroundColor #DBEAFE
     FontColor #0F172A
     FontStyle bold
     StereotypeFontColor #334155
     AttributeFontColor #1E293B
   }
   skinparam package {
     BackgroundColor #F8FAFC
     BorderColor #64748B
   }
   skinparam sequence {
     ParticipantBackgroundColor #EFF6FF
     ParticipantBorderColor #1E3A5F
     LifeLineBorderColor #64748B
     BoxBackgroundColor #F8FAFC
     GroupBackgroundColor #F1F5F9
     GroupBorderColor #475569
     NoteBackgroundColor #FEF9C3
     NoteBorderColor #CA8A04
   }
   skinparam activity {
     BackgroundColor #EFF6FF
     BorderColor #1E3A5F
     DiamondBackgroundColor #F1F5F9
     DiamondBorderColor #334155
   }
   skinparam state {
     BackgroundColor #EFF6FF
     BorderColor #1E3A5F
   }
   skinparam usecase {
     BackgroundColor #EFF6FF
     BorderColor #1E3A5F
   }
   ```
   Génère les diagrammes pertinents couvrant : parcours bout-en-bout (`fig_workflow`), RBAC/acteurs, architecture multi-couches + pipeline IA (`fig_architecture`), déploiement, cas d'utilisation général et détaillés, MCD, diagrammes de séquence des flux IA et métier, diagrammes d'états/activité, diagramme de classes et MPD complet.
2. **Graphiques analytiques Python (`matplotlib`, fond blanc `#FFFFFF`)** dans la palette bleue académique (`#0A3668`, `#1D4ED8`, `#0284C7` / `#0EA5E9`), grille pointillée grise légère et étiquettes chiffrées directes :
   - Graphique 1 : Données métier & économie unitaire du jeu d'essai (`DT / TND`).
   - Graphique 2 : Benchmark quantifié **Solution IA vs Approche Classique sans IA** (précision, temps de traitement, coût).
   - Graphique 3 : État d'exploitation live (issu du prototype) et couverture des tests automatisés.

### ÉTAPE 4 — Rédaction & Compilation XeLaTeX (Design & Style EXACTS de `rapport/latex/`)
Crée l'arborescence `rapport/latex/` (`main.tex`, `assets/`, `chapters/`, `diagrams/`) avec **exactement** le préambule, les couleurs, les marges et la structure typographique ci-dessous :

1. **Préambule & Couleurs (`main.tex`)** :
   - Classe `\documentclass[12pt,a4paper,oneside]{report}` compilée sous **XeLaTeX** (`fontspec`, `\setmainfont{Times New Roman}`, `\setmonofont{Consolas}[Scale=0.86]`, `\usepackage[french]{babel}`).
   - Marges & espacements : `\usepackage[margin=2.5cm, headheight=25pt, headsep=10pt]{geometry}`, `\onehalfspacing`, `\raggedbottom`, `\setlength{\parindent}{0pt}`, `\setlength{\parskip}{3.5pt}`, `\setlength{\intextsep}{6pt}`, `\setlength{\textfloatsep}{6pt}`, `\setlength{\floatsep}{6pt}`, `\emergencystretch=3em`, `\tolerance=2000`, `\hbadness=2000`, `\renewcommand{\arraystretch}{1.12}`.
   - Palette exacte :
     - `\definecolor{isaasnavy}{RGB}{10, 54, 104}`
     - `\definecolor{isaasblue}{RGB}{29, 78, 216}`
     - `\definecolor{isaastint}{RGB}{239, 246, 255}`
     - `\definecolor{isaasborder}{RGB}{191, 219, 254}`
   - Légendes & numérotation continue : `\usepackage[labelsep=colon,font=small,skip=4pt]{caption}`, `\captionsetup{labelfont={bf,isaasnavy},textfont={it}}`, `\counterwithout{figure}{chapter}`, `\counterwithout{table}{chapter}`, labels français (`Figure`, `Tableau`, `Chapitre`, `Liste des figures`, `Liste des tableaux`).
   - Hiérarchie : `\thechapter` arabe, `\thesection` romain (`I.`, `II.`), `\thesubsection` arabe (`1.`, `2.`), `\setcounter{tocdepth}{1}` pour un sommaire compact tenant sur 1 page.
   - Titres de chapitres : cartouche `\colorbox{isaastint}` + titre `\Large\bfseries\color{isaasnavy}` + `\titlerule[1.2pt]` en `isaasnavy`, `\titlespacing*{\chapter}{0pt}{-20pt}{10pt}`.
   - En-têtes & pieds de page `isaasbody` et `plain` (`fancyhdr` avec filets `0.6pt` en `isaasnavy`, chapitre à gauche et nom Startup à droite, institution en pied à gauche et `Page \thepage` à droite).
   - Macros figures obligatoires (placement fluide `[htbp]` sans grands blancs en bas de page) :
     ```latex
     \newcommand{\pumlfigure}[3]{%
       \begin{figure}[htbp]\centering
         \includegraphics[width=0.92\textwidth,height=0.33\textheight,keepaspectratio]{#1.png}%
         \caption{#2}\label{#3}%
       \end{figure}}
     \newcommand{\screenfigure}[3]{%
       \begin{figure}[htbp]\centering
         \includegraphics[width=0.92\textwidth,height=0.33\textheight,keepaspectratio]{#1}%
         \caption{#2}\label{#3}%
       \end{figure}}
     ```
2. **Page de garde (`chapters/00_frontmatter.tex`)** :
   - Double cadre `tikzpicture` (`1.6pt` `isaasnavy` à `1.2cm`, `0.5pt` `isaasblue` à `1.35cm`, bandeau plein en haut).
   - En-tête à 3 `minipage` (`0.19\textwidth` logo gauche — `0.58\textwidth` intitulé officiel/compétition centré — `0.19\textwidth` logo droite).
   - Titre du livrable encadré dans un `tcolorbox` (`colback=isaastint, colframe=isaasnavy, boxrule=0.8pt, arc=4pt`), bloc `tabularx` équipe/encadrant et pied de page `Année / Édition`.
   - Page `Remerciements & Dédicaces`, `Sommaire` (1 page), `Liste des figures` (1 page), `Introduction générale` en numérotation romaine (`\pagenumbering{roman}`), puis `\pagenumbering{arabic}` dès le Chapitre 1.
3. **Architecture des Chapitres (répondant à 100 % au jury NewGen Company)** :
   - **Chapitre 1 — Étude préliminaire & Positionnement Challenge** : Contexte, domaine retenu parmi les 6, encadré `tcolorbox` de problématique (`leftrule=3pt`), tableau comparatif structuré (`\thblue` sur en-têtes : *Solution manuelle sans IA* vs *Concurrents* vs *Notre MVP IA*), parcours utilisateur.
   - **Chapitre 2 — Conception globale du système** : Acteurs & RBAC, besoins fonctionnels/non fonctionnels, architecture fonctionnelle par pôles et diagramme de cas d'utilisation général.
   - **Chapitre 3 — Étude technique & Architecture IA** : Environnement matériel/logiciel exact observé, architecture multi-couches & pipeline IA (modèles, APIs, sécurité, latence), diagramme de déploiement.
   - **Chapitre 4 — Analyse des données & Mécanismes IA** : Règles de gestion (`RG01..RGn`), Modèle Conceptuel de Données (MCD), fonctionnement interne des algorithmes/modèles IA utilisés.
   - **Chapitre 5 — Pôle 1 : Socle applicatif, UX & Identité commerciale** : Modélisation UML + graphiques d'économie unitaire (`DT`) + **captures d'écran réelles commentées**.
   - **Chapitre 6 — Pôle 2 : Cœur IA, Automatisation & Décisionnel** : Modélisation dynamique (états, activité, séquences IA) + graphiques comparatifs IA vs sans IA + **captures d'écran réelles du flux IA live**.
   - **Chapitre 7 — Viabilité économique, Pitch Jury 5 min & Validation globale** :
     - Réponses chiffrées aux 3 questions finales du jury (**QUI ?**, **COMMENT gagner le 1er dinar ?**, **POURQUOI mieux sans IA ?**).
     - Matrice de conformité au **barème sur 100 points** (`Innovation 20`, `IA pertinente 25`, `Prototype 25`, `Viabilité 15`, `Pitch 10`, `Impact social/env 5`).
     - Trame chronométrée du **Pitch 5 minutes + scénario démo live**.
     - Résultats exacts des tests automatisés et capture finale de l'application.
   - **Conclusion générale, Bibliographie & Annexe synthétique** : Bilan, perspectives, références vérifiées et cartographie concise des modèles/endpoints API IA.
4. **Règles d'or anti-remplissage (OBLIGATOIRE)** :
   - **Interdiction absolue** de tableaux Scrum/planning méta ("durée de rédaction", "tableau des sprints par semaine", etc.) et **interdiction** de coller du code source brut dans l'annexe.
   - Prose fluide, dense, factuelle ; uniquement des chiffres, symboles, noms de tests et captures **réellement observés**.
5. **Vérification finale PDF** :
   - Compiler 2 fois avec `xelatex -interaction=nonstopmode main.tex`.
   - Exiger `0` erreur fatale, `0` référence `??`, `0` `Overfull \hbox`, et contrôler visuellement les pages clés du `main.pdf` généré.
