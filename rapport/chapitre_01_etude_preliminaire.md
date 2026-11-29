# RAPPORT DE PROJET DE FIN D'ANNÉE (PFA)

---

## Page de Garde

**RÉPUBLIQUE TUNISIENNE**  
**MINISTÈRE DE L'ENSEIGNEMENT SUPÉRIEUR ET DE LA RECHERCHE SCIENTIFIQUE**  
**UNIVERSITÉ DE SFAX**  
**INSTITUT SUPÉRIEUR D'ADMINISTRATION DES AFFAIRES DE SFAX (ISAAS)**

---

**Projet de Fin d'Année**  
*En vue de l'obtention de la Licence en Informatique de Gestion*  
**Parcours : Business Intelligence**

### Sujet :
**Conception et développement d'une solution ERP de gestion des réservations et opérations hôtelières sous Odoo 19 Community**  
*(Cas d'étude : Conglmen Hotel — Module HotelFlow)*

**Présenté par :**  
Bilel Ayari  
Maissa Askri  

**Dirigé par :**  
[À COMPLÉTER : Nom et prénom de l'encadrant(e) académique ISAAS]

**Année universitaire : 2026 – 2027**

---

## Remerciements

Nous adressons nos sincères remerciements à notre encadrant(e), **[À COMPLÉTER : Nom de l'encadrant(e) académique]**, pour son accompagnement méthodologique, sa disponibilité et la pertinence de ses orientations tout au long de la réalisation de ce projet de fin d'année.

Nous exprimons également notre reconnaissance envers l'ensemble du corps enseignant et administratif de l'**Institut Supérieur d'Administration des Affaires de Sfax (ISAAS)** pour la qualité de la formation dispensée en Informatique de Gestion et en Business Intelligence.

Enfin, nous remercions nos familles et nos proches pour leur soutien moral constant et leurs encouragements durant l'élaboration de ce travail.

---

## Dédicaces

*À nos parents, pour leur soutien indéfectible, leur patience et leurs sacrifices qui ont rendu possible notre parcours universitaire.*  
*À nos frères, sœurs, ami(e)s et collègues de promotion, en témoignage de notre amitié et de notre esprit d'entraide.*

**Bilel Ayari & Maissa Askri**

---

## Table des matières *(Synthèse)*

- Remerciements & Dédicaces
- Liste des figures & Liste des tableaux
- Introduction générale
- Chapitre 1 : Étude préliminaire
- Chapitre 2 : Conception globale du système
- Chapitre 3 : Étude technique
- Chapitre 4 : Analyse et modélisation des données
- Chapitre 5 : Sprint 1 — Gestion du référentiel hôtelier (Chambres & Clients)
- Chapitre 6 : Sprint 2 — Cœur transactionnel des réservations et Tableau de bord KPI
- Chapitre 7 : Sprint 3 — Tape Chart interactif OWL, Housekeeping et Maintenance
- Conclusion générale, Bibliographie & Annexes

*(La pagination définitive sera générée automatiquement sous Microsoft Word après mise en forme.)*

---

## Liste des figures *(Chapitre 1)*

- **Figure 1** : Diagramme de Gantt de planification des trois Sprints *(Chapitre 1)*

*(Les figures 2 à 30 planifiées lors de la validation initiale sont introduites progressivement dans les chapitres 2 à 7.)*

## Liste des tableaux *(Chapitre 1)*

- **Tableau 1** : Étude comparative des solutions existantes *(Chapitre 1)*
- **Tableau 2** : Répartition des rôles Scrum au sein de l'équipe projet *(Chapitre 1)*
- **Tableau 3** : Planification globale des trois Sprints *(Chapitre 1)*

---

# Introduction générale

La transformation numérique du secteur hôtelier impose aujourd'hui aux établissements, quelle que soit leur taille, de disposer d'outils de gestion intégrés capables de centraliser les réservations, la disponibilité des chambres, la relation client et la coordination des équipes opérationnelles. Dans un environnement concurrentiel où la réactivité à l'accueil et la fiabilité de la facturation en dinars tunisiens (TND) conditionnent directement la satisfaction des clients et la rentabilité, le recours à des fichiers isolés ou à des supports papier constitue un frein majeur à la performance.

C'est dans ce contexte que s'inscrit notre Projet de Fin d'Année, réalisé dans un cadre académique autour du cas d'étude **Conglmen Hotel**. La problématique centrale réside dans le risque élevé d'erreurs opérationnelles — en particulier les chevauchements de réservations, l'absence de synchronisation entre l'occupation des chambres et l'état de propreté (*Housekeeping*), le suivi informel des pannes (*Maintenance*) et l'incohérence des tarifs appliqués. L'objectif du projet est donc de concevoir, modéliser et implémenter **HotelFlow** (`hotel_flow`), un module applicatif complet intégré à l'ERP **Odoo 19 Community**, offrant un tableau de bord décisionnel temps réel, un planning visuel interactif (*Tape Chart*), un moteur transactionnel fiable et une gestion unifiée des opérations d'étage et de maintenance.

Ce rapport est structuré en sept chapitres complémentaires :
- Le **Chapitre 1** présente le cadre du projet, la problématique, l'étude comparative de l'existant, les concepts hôteliers clés, la méthodologie Scrum et l'architecture retenue.
- Le **Chapitre 2** identifie les acteurs, formalise les besoins fonctionnels et non fonctionnels, établit le *Product Backlog* et modélise le diagramme de cas d'utilisation général.
- Le **Chapitre 3** détaille l'étude technique, l'environnement matériel, l'architecture multi-couches, le déploiement et la justification de la pile technologique Odoo 19.
- Le **Chapitre 4** expose l'analyse et la modélisation conceptuelle des données (règles de gestion, MCD et dictionnaire des données).
- Le **Chapitre 5** décrit la conception, l'implémentation et les tests du **Sprint 1** consacré au référentiel des chambres et des clients.
- Le **Chapitre 6** présente le **Sprint 2** dédié au moteur de réservations anti-conflits et au tableau de bord opérationnel KPI.
- Le **Chapitre 7** couvre le **Sprint 3** portant sur le *Tape Chart* interactif sous OWL 2, le *Housekeeping*, la *Maintenance* et la validation automatisée globale.
- La **Conclusion générale** dresse le bilan des acquis, les difficultés surmontées et les perspectives d'évolution du système.

---

# Chapitre 1 : Étude préliminaire

## I. Introduction

Toute démarche d'ingénierie logicielle rigoureuse débute par une phase de cadrage visant à comprendre le métier visé, à diagnostiquer les insuffisances des pratiques actuelles et à définir le périmètre précis de la solution à bâtir. Dans ce premier chapitre, nous présentons le cas d'étude **Conglmen Hotel**, formulons la problématique centrale et les objectifs assignés au système, puis conduisons une analyse comparative des solutions existantes. Nous exposons ensuite les notions fondamentales de la gestion hôtelière, la méthodologie Agile Scrum adoptée ainsi que le patron architectural retenu pour l'implémentation sous Odoo 19 Community.

## II. Cadre du projet et cas d'étude (*Conglmen Hotel*)

Le présent travail constitue un **projet académique sans entreprise d'accueil**, réalisé à l'Institut Supérieur d'Administration des Affaires de Sfax (ISAAS). Afin d'ancrer la conception dans des exigences réalistes d'exploitation hôtelière en Tunisie, nous avons modélisé un cas d'étude complet baptisé **Conglmen Hotel**.

Dans ce scénario métier, l'établissement **Conglmen Hotel** opère exclusivement en **dinars tunisiens (TND / DT)** et propose trois catégories d'hébergement (*Single*, *Double* et *Suite*) destinées à une clientèle individuelle et d'affaires. L'organisation interne s'appuie sur une équipe de réception assurant l'accueil et les réservations, une direction supervisant le taux d'occupation et les revenus, ainsi que des équipes de ménage (*Housekeeping*) et de maintenance technique chargées de la remise en état des chambres.

## III. Contexte et problématique

Dans un établissement hôtelier géré à l'aide d'outils bureautiques dispersés ou de registres manuels, les opérations quotidiennes souffrent de plusieurs limites structurelles :

- **Risque critique de double réservation** : l'absence de contrôle transactionnel automatisé sur les intervalles de dates favorise les chevauchements de séjours pour une même chambre lors de saisies simultanées ou rapides.
- **Calculs manuels sujets aux erreurs** : le décompte du nombre de nuitées, le calcul du montant total en TND et le suivi des modifications de tarifs génèrent des écarts de facturation.
- **Altération des tarifs historiques** : la mise à jour du prix catalogue d'une chambre risque de modifier rétroactivement le montant de réservations déjà conclues si le tarif n'est pas figé à la création.
- **Absence de visibilité temps réel à l'accueil** : les réceptionnistes ne disposent pas d'une vue chronologique consolidée permettant de visualiser d'un seul coup d'œil les arrivées, les départs du jour, les rotations le jour même et les chambres indisponibles.
- **Rupture de communication entre réception, ménage et technique** : une chambre libérée au *Check-Out* peut être réattribuée par erreur avant son nettoyage complet, tandis qu'un incident technique n'est pas automatiquement répercuté sur la disponibilité commerciale de la chambre.
- **Difficulté de suivi de l'historique client** : les données d'identité, les séjours passés et le chiffre d'affaires généré par chaque client restent éclatés.

Ces dysfonctionnements conduisent à formuler la **problématique centrale** suivante :

> **Comment concevoir et intégrer au sein d'un ERP modulaire une solution unifiée, fiable et ergonomique permettant de sécuriser les réservations sans chevauchement, d'automatiser la tarification en TND et de synchroniser en temps réel le front-office, le housekeeping et la maintenance ?**

## IV. Objectifs du projet

Pour répondre à cette problématique, nous fixons les objectifs suivants :

1. **Centraliser le référentiel hôtelier** : gérer les chambres (numéro unique, type, capacité, tarif TND, statut d'occupation et propreté) ainsi que le répertoire des clients et leur historique de séjours.
2. **Sécuriser le processus de réservation** : garantir l'intégrité des dates, le respect de la capacité d'accueil, le blocage strict des conflits par verrouillage transactionnel et la conservation du prix convenu au moment de la réservation.
3. **Automatiser le cycle opérationnel complet** : orchestrer les transitions *Pending → Confirmed → Checked In → Completed* (ou *Cancelled*), incluant la génération automatique des tâches de nettoyage au *Check-Out* et le blocage automatique des chambres lors d'incidents de maintenance.
4. **Offrir une interface décisionnelle et visuelle moderne** : fournir un tableau de bord KPI en temps réel ainsi qu'un *Tape Chart* interactif sous OWL 2 permettant de visualiser le planning sur plusieurs jours, réserver en un clic et réaffecter des séjours par glisser-déposer.

## V. Étude de l'existant et limites

### 1. Présentation des solutions étudiées

- **Gestion manuelle (registres papier et tableurs Excel)** : approche traditionnelle reposant sur des feuilles de calcul ou des carnets d'accueil. Bien que peu coûteuse au départ, elle n'offre ni contrôle d'accès par rôle, ni blocage automatique des chevauchements, ni liaison temps réel avec l'état de nettoyage ou de maintenance.
- **Cloudbeds** : plateforme PMS cloud commerciale destinée aux hôtels indépendants et auberges. Elle propose un calendrier de réservations, la gestion des séjours et des fonctionnalités de tarification, mais repose sur un abonnement récurrent en devises étrangères et offre une personnalisation limitée du modèle de données interne.
- **Mews** : système PMS cloud moderne axé sur l'automatisation du front-desk et l'ergonomie des flux de travail. Très complet sur le plan visuel, il reste un logiciel propriétaire fermé dont l'adaptation spécifique aux règles locales ou l'intégration dans un SI universitaire ou ERP interne est contrainte.
- **Odoo 19 Community standard (sans module hôtelier dédié)** : ERP open source puissant couvrant nativement les contacts, les ventes, la comptabilité et le point de vente. Toutefois, dans sa distribution standard Community, Odoo ne fournit aucun module métier natif gérant les chambres, la prévention transactionnelle des chevauchements hôteliers, le *Tape Chart* ou le workflow *Housekeeping / Maintenance*.

### 2. Tableau comparatif

Le **Tableau 1** synthétise la comparaison des quatre solutions existantes selon sept critères clés.

**Tableau 1 : Étude comparative des solutions existantes**

| Critère | Gestion manuelle / Excel | Cloudbeds | Mews | Odoo 19 standard (sans module) |
|---|---|---|---|---|
| **Contrôle anti-chevauchement atomique** | Absent (manuel) | Oui | Oui | Non natif pour chambres |
| **Tape Chart interactif multi-jours** | Limité / statique | Oui | Oui | Absent |
| **Tarification figée à la réservation (TND)** | Manuelle | Oui | Oui | Non dédiée |
| **Synchronisation Check-Out → Housekeeping** | Aucune | Oui | Oui | Absente |
| **Blocage automatique Maintenance** | Manuel | Partiel | Oui | Absent |
| **Personnalisation code & base PostgreSQL** | Nulle | Fermée | Fermée | Totale (Open Source) |
| **Coût de licence logicielle** | Faible | Abonnement élevé | Abonnement élevé | Gratuit (LGPL-3) |

### 3. Limites des solutions existantes

L'analyse du **Tableau 1** met en évidence deux écueils majeurs : d'un côté, les outils bureautiques et Odoo nu ne répondent pas aux contraintes critiques du métier hôtelier (intégrité temporelle des réservations, propreté avant *Check-In*, *Tape Chart*) ; de l'autre, les PMS commerciaux en mode SaaS engendrent des coûts récurrents importants et ne permettent pas une maîtrise complète du code source ni des données.

## VI. Solution proposée

Nous proposons le développement du module **HotelFlow** (`hotel_flow`), intégré nativement à **Odoo 19 Community** et configuré en **dinars tunisiens (TND)**. Cette solution combine la robustesse d'un ERP open source (sécurité par groupes, séquences automatiques, journalisation *chatter*, PostgreSQL) avec des interfaces modernes adaptées au cas **Conglmen Hotel** : un tableau de bord opérationnel KPI, un planning **Tape Chart** interactif développé avec **OWL 2**, des vues Kanban/Liste/Calendrier/Pivot/Graphique pour les réservations, et des modules couplés de **Housekeeping** et de **Maintenance**.

## VII. Concepts fondamentaux du domaine hôtelier

- **PMS (*Property Management System*)** : progiciel de gestion hôtelière centralisant l'inventaire des chambres, les dossiers clients, les réservations, les arrivées/départs et le suivi opérationnel.
- **Tape Chart (planning en peigne)** : représentation matricielle plaçant les chambres en lignes et les dates en colonnes, affichant les séjours sous forme de barres horizontales décalées à la demi-journée afin de visualiser sans chevauchement les départs du matin et les arrivées de l'après-midi.
- **Nuitée et gel tarifaire** : unité de séjour calculée par différence entre date de départ et date d'arrivée (`check_out_date - check_in_date`) ; le tarif unitaire validé au moment de la réservation reste conservé sur le dossier même si le prix catalogue de la chambre évolue ultérieurement.
- **Housekeeping et *Out of Order* (Maintenance)** : le *Housekeeping* gère l'état de propreté (*Clean*, *Dirty*, *Cleaning*, *Inspected*) indépendamment de l'occupation commerciale, tandis que le statut *Maintenance* retire temporairement une chambre défectueuse de l'inventaire commercialisable.

## VIII. Méthodologie de conduite de projet

### 1. Choix de la démarche Agile Scrum

Pour mener à bien ce projet de manière structurée et évolutive, nous avons adopté une approche **Agile** basée sur le cadre méthodologique **Scrum**. Contrairement au modèle en cascade qui fige les spécifications dès le début, Scrum privilégie des itérations courtes (*Sprints*) livrant chacune un incrément logiciel fonctionnel, testable et démontrable, tout en facilitant l'intégration de retours continus (ajout du *Tape Chart* OWL, puis des modules *Housekeeping* et *Maintenance*).

### 2. Artefacts et rôles Scrum

Les trois artefacts principaux de Scrum encadrent nos travaux : le **Product Backlog** (liste priorisée des 10 fonctionnalités et 30 *User Stories*), les **Sprint Backlogs** (tâches détaillées par itération) et les **Incréments** validés à l'issue des tests. Le **Tableau 2** précise la répartition des rôles.

**Tableau 2 : Répartition des rôles Scrum au sein de l'équipe projet**

| Rôle Scrum | Responsable(s) | Responsabilités principales |
|---|---|---|
| **Product Owner** | [À COMPLÉTER : Encadrant(e) / Équipe] | Définition de la vision produit *Conglmen Hotel*, priorisation du Product Backlog et validation des incréments. |
| **Scrum Master** | Bilel Ayari & Maissa Askri *(en rotation)* | Animation des points d'avancement, levée des blocages techniques Odoo 19 et suivi du rythme des Sprints. |
| **Équipe de développement** | Bilel Ayari & Maissa Askri | Analyse, modélisation UML/données, développement Python/XML/OWL 2/SCSS et exécution des tests unitaires et d'intégration. |

### 3. Planification des Sprints

Le projet est découpé en **trois Sprints** totalisant onze semaines, synthétisés dans le **Tableau 3** et illustrés par le diagramme de Gantt de la **Figure 1**.

**Tableau 3 : Planification globale des trois Sprints**

| Sprint | Objectif principal | Période | Durée |
|---|---|---|---|
| **Sprint 1** | SOCLE `hotel_flow`, sécurité, gestion des chambres (`hotel.room`) et des clients (`hotel.guest`) | [À COMPLÉTER : Dates Sprint 1] (S1–S3) | 3 semaines |
| **Sprint 2** | Moteur de réservations anti-chevauchement (`hotel.reservation`), tarification TND et Tableau de bord KPI (`hotel.dashboard`) | [À COMPLÉTER : Dates Sprint 2] (S4–S7) | 4 semaines |
| **Sprint 3** | *Tape Chart* interactif sous OWL 2, modules *Housekeeping* & *Maintenance* et tests automatisés Odoo 19 | [À COMPLÉTER : Dates Sprint 3] (S8–S11) | 4 semaines |

La **Figure 1** présente l'ordonnancement temporel des activités préparatoires et des trois Sprints sur la durée globale du projet. À titre indicatif, le diagramme prend pour point de départ la rentrée universitaire (`2026-09-14`), sur une base ouvrée de cinq jours par semaine (`[À COMPLÉTER : Date officielle de démarrage du PFA]`).

```plantuml
@startgantt
title Figure 1 : Diagramme de Gantt de planification des trois Sprints
language fr
Project starts 2026-09-14
saturday are closed
sunday are closed

[Étude préliminaire et conception globale] lasts 10 days
[Sprint 1 : Référentiel Chambres & Clients] lasts 15 days
[Sprint 1 : Référentiel Chambres & Clients] starts at [Étude préliminaire et conception globale]'s end

[Sprint 2 : Réservations & Dashboard KPI] lasts 20 days
[Sprint 2 : Réservations & Dashboard KPI] starts at [Sprint 1 : Référentiel Chambres & Clients]'s end

[Sprint 3 : Tape Chart OWL, Housekeeping & Maintenance] lasts 20 days
[Sprint 3 : Tape Chart OWL, Housekeeping & Maintenance] starts at [Sprint 2 : Réservations & Dashboard KPI]'s end

[Tests globaux et rédaction du rapport] lasts 10 days
[Tests globaux et rédaction du rapport] starts at [Sprint 3 : Tape Chart OWL, Housekeeping & Maintenance]'s end
@endgantt
```

*Figure 1 : Diagramme de Gantt de planification des trois Sprints.*

Comme l'illustre la **Figure 1**, l'enchaînement des trois Sprints suit une progression incrémentale maîtrisée : la mise en place du socle référentiel (Sprint 1) précède la logique transactionnelle des réservations et des KPI (Sprint 2), laquelle sert ensuite d'assise aux composants interactifs avancés du front-desk (Sprint 3). Ce découpage séquentiel permet de livrer à chaque fin d'itération un module Odoo 19 fonctionnel et vérifiable avant d'aborder l'intégration finale et la soutenance.

## IX. Patron d'architecture et formalisme de modélisation

### 1. Architecture logicielle d'Odoo 19 (MVC/MVT + OWL 2)

Le module `hotel_flow` s'appuie sur le patron architectural natif d'**Odoo 19 Community**, fondé sur une organisation **Modèle – Vue – Contrôleur (MVC / MVT)** enrichie par le framework réactif **OWL 2** (*Odoo Web Library*) :
- **Couche Modèle (ORM Python / PostgreSQL)** : les classes `hotel.room`, `hotel.guest`, `hotel.reservation`, `hotel.housekeeping`, `hotel.maintenance` et `hotel.dashboard` définissent la structure des tables, les champs calculés, les contraintes SQL et les règles de gestion métier.
- **Couche Vue (XML / QWeb / SCSS / OWL)** : les vues déclaratives (`list`, `form`, `kanban`, `calendar`, `pivot`, `graph`, `searchpanel`) ainsi que le composant OWL `HotelTapeChart` assurent la présentation ergonomique côté navigateur.
- **Couche Contrôleur / Services RPC** : les requêtes du client web transitent en JSON-RPC vers le serveur Odoo qui exécute les méthodes métier décorées (`@api.model`, actions d'objet) au sein de transactions PostgreSQL atomiques.

### 2. Formalisme de modélisation UML

Conformément aux bonnes pratiques de génie logiciel orienté objet, la modélisation du système est réalisée en **UML** en se limitant aux trois diagrammes essentiels : les **diagrammes de cas d'utilisation** pour capturer les besoins fonctionnels, les **diagrammes de séquence** pour décrire les interactions dynamiques entre acteur, interface, modèle Odoo et base de données, et les **diagrammes de classes** pour structurer les entités métier (complétés par la modélisation MCD/MLD/MPD des données).

## X. Conclusion

Ce premier chapitre a permis de poser le cadrage académique du cas d'étude **Conglmen Hotel**, de justifier la création du module **HotelFlow** face aux insuffisances des outils existants et de définir la démarche Scrum articulée en trois Sprints. Fort de ces bases méthodologiques et architecturales, nous abordons dans le **Chapitre 2** la spécification détaillée des acteurs, des besoins fonctionnels et non fonctionnels, ainsi que le *Product Backlog* et le diagramme de cas d'utilisation général.
