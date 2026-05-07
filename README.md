# News Big Data

Pipeline de données pour la collecte, le traitement et la visualisation d'articles médias à partir du site Hespress.

## Description

Ce projet implémente une architecture de type Médaillon (Bronze / Silver / Gold) pour ingérer, nettoyer et analyser des articles de presse.

- `src/scraper_hespress.py` : collecte les articles de Hespress et exporte un fichier JSON dans la couche Bronze de MinIO.
- `src/bronze_to_silver.py` : nettoie les données Bronze et les stocke dans la couche Silver.
- `src/silver_to_gold.py` : agrège les données Silver pour produire un rapport analytique Gold.
- `src/dashboard.py` : tableau de bord Streamlit qui visualise le rapport Gold.
- `dags/pipeline_media.py` : DAG Apache Airflow qui orchestre le pipeline toutes les 15 minutes.

## Architecture

1. Ingestion (Bronze)
   - Scraping de la section société de Hespress.
   - Enregistrement JSON dans MinIO (`media-data/bronze/`).
2. Transformation (Silver)
   - Nettoyage des titres et contenus.
   - Écriture dans MinIO (`media-data/silver/`).
3. Agrégation (Gold)
   - Calcul de statistiques et mots-clés.
   - Écriture du rapport final dans MinIO (`media-data/gold/daily_news_summary.json`).
4. Visualisation
   - Streamlit affiche les métriques, la répartition par source et le top mots-clés.

## Structure du projet

- `docker-compose.yml` : service MinIO, PostgreSQL, Airflow et dashboard Streamlit.
- `requirements.txt` : dépendances Python utilisées pour le scraping et la visualisation.
- `dags/pipeline_media.py` : définition du DAG Airflow.
- `src/` : scripts d'ingestion, transformation, agrégation et dashboard.

## Prérequis

- Docker
- Docker Compose
- Accès internet pour le scraping du site Hespress

## Installation et exécution

1. Depuis la racine du projet :

```bash
docker-compose up --build
```

2. Accédez aux services :

- Airflow UI : http://localhost:8080
- MinIO Console : http://localhost:9001
- Streamlit Dashboard : http://localhost:8501

## Configuration MinIO

- URL MinIO : `http://localhost:9000`
- Nom d'utilisateur : `admin`
- Mot de passe : `password123`
- Bucket utilisé : `media-data`

## Utilisation

- Le DAG `hespress_medallion_pipeline` s'exécute toutes les 15 minutes.
- Les étapes du pipeline sont :
  1. `ingestion_bronze`
  2. `transformation_silver`
  3. `aggregation_gold`

- Le dashboard lit le fichier Gold : `gold/daily_news_summary.json`.

## Exécution locale (hors Docker)

1. Installez les dépendances :

```bash
pip install -r requirements.txt
```

2. Lancez le script de scraping :

```bash
python src/scraper_hespress.py
```

3. Lancez les transformations :

```bash
python src/bronze_to_silver.py
python src/silver_to_gold.py
```

4. Lancez le dashboard :

```bash
streamlit run src/dashboard.py
```

## Remarques

- Les scripts se basent sur MinIO pour stocker les couches Bronze / Silver / Gold.
- Dans Docker, le service MinIO est accessible par le nom `minio`.
- Le dashboard suppose l'existence du rapport Gold généré par le pipeline.

## Auteurs

- Projet développé pour une architecture de pipeline de données média.
