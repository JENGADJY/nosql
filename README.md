# Catalogue de disquaire — projet MongoDB

Projet NoSQL modélisant un réseau de disquaires (vinyles) avec MongoDB,
requêtes d'agrégation, et une interface Streamlit pour les exposer.

## Pourquoi MongoDB plutôt qu'un SGBD relationnel

- Les pressages, tracklists et avis clients ont un nombre variable d'éléments
  par disque : en SQL il faudrait 3 tables reliées par jointures à chaque
  lecture ; en MongoDB ce sont de simples tableaux embarqués dans le document.
- Le schéma varie selon le type de disque (un maxi électro n'a pas les mêmes
  attributs pertinents qu'un album jazz), ce que MongoDB gère nativement
  sans colonnes NULL.
- La lecture d'une fiche disque complète (infos + tracklist + avis) se fait
  en une seule requête `find`, sans jointure.

## Modèle de données

Deux collections :

- **`stores`** — les boutiques (nom, ville, adresse, spécialités, horaires)
- **`records`** — les disques, chacun référence son magasin via `storeId`
  (relation inter-documents), et embarque `pressings`, `tracklist`, `reviews`
  en tableaux, plus un sous-document `stock`.

Voir le diagramme entité-relation fourni séparément.

## Installation

```bash
pip install -r requirements.txt --break-system-packages
```

Assurez-vous que MongoDB tourne en local sur `mongodb://localhost:27017`
(adapter `MONGO_URI` dans `generate_data.py` et `app.py` sinon).

## Génération et import des données

```bash
python generate_data.py
```

Ceci crée la base `vinylshop` avec 5 boutiques et 30 disques (métadonnées
d'albums réels ; pressages, tracklists, avis et stock sont synthétisés
pour la démonstration).

## Lancer l'application

```bash
python 3 -m streamlit run app.py
```

L'app s'ouvre dans le navigateur (`http://localhost:8501`) avec un menu
latéral permettant de choisir parmi les 15 requêtes du projet.

## Fichiers

- `generate_data.py` — génère et insère les données dans MongoDB
- `queries.py` — les 15 requêtes MongoDB (find + aggregate), réutilisables
  indépendamment de Streamlit
- `app.py` — interface Streamlit qui appelle `queries.py`
- `requirements.txt` — dépendances Python

## Besoins utilisateurs couverts (résumé)

1. Disques par genre
2. Stock d'une boutique précise
3. Disques les mieux notés
4. Disques jamais commentés
5. Pressage le moins cher d'un album
6. Stock total par boutique
7. Recherche d'un morceau dans les tracklists
8. Nombre de références par genre
9. Disques par décennie de sortie
10. Pressages rares (un seul exemplaire)
11. Avis les plus récents
12. Genres forts par boutique (comparaison réseau)
13. Labels les plus représentés
14. Ruptures de stock
15. Durée moyenne des morceaux par genre


http://localhost:5000/
http://localhost:8501/

