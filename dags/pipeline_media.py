from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import sys
import os

# Ajout du dossier src au chemin système pour importer tes scripts
sys.path.append('/opt/airflow/src')
try:
    from scraper_hespress import scrape_hespress_batch, upload_to_bronze
    from bronze_to_silver import transform_to_silver
    from silver_to_gold import generate_gold_analytics
except ImportError as e:
    print(f"❌ Erreur persistante : {e}")

# Importation des fonctions développées précédemment
from scraper_hespress import scrape_hespress_batch, upload_to_bronze
from bronze_to_silver import transform_to_silver
from silver_to_gold import generate_gold_analytics

# --- FONCTIONS WRAPPERS POUR AIRFLOW ---

def task_ingestion_bronze():
    """Récupère les articles et les stocke dans la couche Bronze"""
    articles = scrape_hespress_batch()
    if articles:
        upload_to_bronze(articles)
    else:
        print("⚠️ Aucun article collecté.")

def task_transformation_silver():
    """Nettoie les données et les déplace vers la couche Silver"""
    transform_to_silver()

def task_aggregation_gold():
    """Génère les statistiques pour la couche Gold"""
    generate_gold_analytics()

# --- CONFIGURATION DU DAG ---

default_args = {
    'owner': 'admin',
    'depends_on_past': False,
    'start_date': datetime(2026, 5, 7),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG(
    'hespress_medallion_pipeline',
    default_args=default_args,
    description='Pipeline de données presse suivant l\'architecture Médaillon',
    schedule_interval=timedelta(minutes=15), # Exécution toutes les 15 minutes [cite: 11]
    catchup=False,
    tags=['news', 'hespress', 'big_data']
) as dag:

    # 1. Étape d'Ingestion (Batch)
    ingestion = PythonOperator(
        task_id='ingestion_bronze',
        python_callable=task_ingestion_bronze
    )

    # 2. Étape de Nettoyage (Transformation)
    transformation = PythonOperator(
        task_id='transformation_silver',
        python_callable=task_transformation_silver
    )

    # 3. Étape d'Agrégation (Analytique)
    aggregation = PythonOperator(
        task_id='aggregation_gold',
        python_callable=task_aggregation_gold
    )

    # Définition du flux de données (Dependencies)
    # Bronze -> Silver -> Gold [cite: 89, 143]
    ingestion >> transformation >> aggregation