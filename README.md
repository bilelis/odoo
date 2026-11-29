# HotelFlow — Conglmen Hotel Management Suite & Marketing Assets

Projet réalisé par **Bilel Ayari** & **Maissa Askri** (ISAAS Sfax — encadrement : **Mme Dorra Yangui**, 2026–2027).

## Structure du Dépôt

- **`odoo_addons/hotel_flow/`** — Module complet **Odoo 19 Community** (LGPL-3) adapté au contexte tunisien (**TND / DT**) :
  - Gestion des chambres (`hotel.room`) et clients (`hotel.guest`)
  - Moteur de réservations transactionnel anti-chevauchement (`SELECT ... FOR UPDATE`, séquences `HF/`) et gel tarifaire
  - Tableau de bord Front-Desk KPI (`hotel.dashboard`)
  - Planning matriciel interactif **Room Tape Chart** sous **OWL 2** (vue 7D/14D/21D, clic rapide, drawer latéral, drag-and-drop avec décalage `+0.35j`)
  - Synchronisation automatisée **Housekeeping** (`hotel.housekeeping`, `HK/`) et **Maintenance** (`hotel.maintenance`, `MT/`)
- **`HotelFlow/`** — Prototype applicatif desktop **Python / PySide6 + SQLite** (`main.py`, contrôleurs, services, modèles et suite de tests).
- **`rapport/`** — Documentation technique et rapport académique compilé sous **XeLaTeX** :
  - [`rapport/latex/main.pdf`](rapport/latex/main.pdf) (rapport 31 pages, 37 figures UML/graphiques/captures réelles)
  - [`rapport/captures/`](rapport/captures/) (captures d'écran Odoo 19 en production locale)
  - [`rapport/PROMPT_MVP_RAPPORT_NEWGEN.md`](rapport/PROMPT_MVP_RAPPORT_NEWGEN.md) (prompt maître réutilisable MVP + rapport pour le challenge *NewGen Company*)
- **`marketing_video/`** — Vidéo promotionnelle verticale **Remotion** (`1080×1920`, voix off & sous-titres en darja tunisienne) :
  - [`marketing_video/out/resultat_final/`](marketing_video/out/resultat_final/) (`hotelflow_promo.mp4`, `hotelflow_promo_nomusic.mp4`, `cover.jpg`, `post.txt`, `resultat_final.md`)
  - [`marketing_video/scripts/build_audio.py`](marketing_video/scripts/build_audio.py) (synthèse TTS `edge-tts` + mix audio `-14.1 LUFS`)
