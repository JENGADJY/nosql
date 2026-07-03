# Script de démo — Catalogue de disquaire

Déroulé pour la présentation (répartir les 4 blocs entre les membres du groupe).

---

## 1. Sujet et objectifs (1-2 min)

- **Sujet** : catalogue de disquaire multi-boutiques (vinyles), cas d'usage NoSQL
- **Objectif** : gérer un réseau de magasins avec un catalogue de disques dont
  les attributs varient beaucoup (pressages, tracklists, avis clients) —
  structure difficile à normaliser proprement en SQL classique.
- **Pourquoi MongoDB** : documents flexibles, tableaux embarqués (pressings,
  tracklist, reviews) pour éviter les jointures répétées, tout en gardant
  une vraie relation `records.storeId → stores._id` pour montrer qu'on sait
  aussi référencer entre collections quand ça a du sens.

## 2. Structure et organisation du code (2 min)

Montrer l'arborescence :

```
vinylshop/
├── generate_data.py   # génère + insère les données dans MongoDB
├── queries.py          # les 15 requêtes MongoDB (find/aggregate), pures
├── api.py               # API REST Flask, 5 endpoints qui appellent queries.py
├── app.py                # front Streamlit, consomme l'API pour 5 requêtes
├── requirements.txt
└── README.md
```

Points à souligner :
- **Séparation des responsabilités** : `queries.py` ne connaît que MongoDB
  (aucune dépendance à Flask ou Streamlit) → réutilisable partout.
- **`api.py`** transforme 5 de ces requêtes en endpoints HTTP JSON.
- **`app.py`** appelle l'API pour ces 5-là (`requests.get(...)`), et garde
  un accès direct à Mongo pour les 10 autres requêtes (le sujet demandait
  5 endpoints max, pas 15).

## 3. Les 5 endpoints (3-4 min)

Lancer l'API dans un terminal :

```bash
python api.py
```

Montrer chaque endpoint avec `curl` ou directement dans le navigateur :

| # | Endpoint | Besoin utilisateur couvert |
|---|----------|------------------------------|
| 1 | `GET /api/records?genre=Jazz` | Disques par genre |
| 2 | `GET /api/records/top-rated?limit=5` | Disques les mieux notés |
| 3 | `GET /api/stores/<store_id>/stock` | Stock d'une boutique |
| 4 | `GET /api/stats/genres` | Nombre de références par genre |
| 5 | `GET /api/stats/stock-by-store` | Stock total par boutique |

Exemple de commandes à taper en live :

```bash
curl "http://localhost:5000/api/records?genre=Jazz"
curl "http://localhost:5000/api/records/top-rated?limit=5"
curl "http://localhost:5000/api/stats/genres"
curl "http://localhost:5000/api/stats/stock-by-store"
```

(Pour l'endpoint 3, récupérer d'abord un `store_id` réel via
`curl http://localhost:5000/api/stores`.)

Pour chaque endpoint, bien faire le lien explicite :
> "Cet endpoint appelle `queries.records_by_genre()`, qui fait un `find`
> simple sur le champ `genre`."

## 4. Démo du front Streamlit (3-4 min)

Dans un second terminal (l'API doit rester lancée) :

```bash
streamlit run app.py
```

- Montrer le menu latéral avec les 15 requêtes
- Pour les 5 badgées **"🔌 via API REST"** : ouvrir les DevTools du
  navigateur (onglet Network) pour montrer l'appel HTTP réel vers
  `localhost:5000`
- Pour au moins une requête directe (badgée **"🗄️ accès direct MongoDB"**) :
  expliquer pourquoi elle n'est pas passée en API (choix pédagogique du
  sujet à 5 endpoints max)
- Terminer sur une requête visuelle (bar chart) pour un rendu dynamique

---

## Checklist avant la démo

- [ ] MongoDB lancé (`mongod` actif ou service démarré)
- [ ] `python generate_data.py` exécuté (base peuplée)
- [ ] `python api.py` lancé dans un terminal dédié (port 5000)
- [ ] `streamlit run app.py` lancé dans un second terminal (port 8501)
- [ ] Tester chaque endpoint une fois avant la présentation
- [ ] Chaque membre du groupe sait quel bloc il présente
