import boto3
import json
from collections import Counter
from botocore.client import Config
import os
from datetime import datetime

def generate_gold_analytics():
    # Détection de l'URL MinIO
    minio_url = 'http://minio:9000' if os.environ.get('AIRFLOW_HOME') else 'http://localhost:9000'
    
    # CORRECTION : Utilisation de endpoint_url
    # À corriger dans ton script Gold
    s3 = boto3.resource('s3',
                    endpoint_url=minio_url,  # <-- Il faut ajouter "_url" ici
                    aws_access_key_id='admin',
                    aws_secret_access_key='password123',
                    config=Config(signature_version='s3v4'),
                    region_name='us-east-1')
    
    bucket_name = 'media-data'
    bucket = s3.Bucket(bucket_name)
    all_articles = []

    # 1. Collecte de tous les articles nettoyés dans Silver
    print("🧹 Lecture de la couche Silver...")
    for obj in bucket.objects.filter(Prefix='silver/'):
        if obj.key.endswith('.json'):
            body = obj.get()['Body'].read().decode('utf-8')
            all_articles.extend(json.loads(body))

    if not all_articles:
        print("⚠️ Aucun article trouvé pour générer les stats.")
        return

    # 2. Création de statistiques (Articles par Source)
    sources = [a.get('source', 'Inconnue') for a in all_articles]
    stats_source = dict(Counter(sources))

    # 3. Top Mots-clés (Extraction plus fine)
    # On nettoie un peu plus : on enlève les mots très courts et les chiffres
    titles = " ".join([a['title'] for a in all_articles if a.get('title')])
    words = [w for w in titles.split() if len(w) > 4 and not w.isdigit()]
    top_keywords = dict(Counter(words).most_common(15))

    gold_data = {
        "report_date": datetime.now().strftime("%Y-%m-%d"),
        "total_articles": len(all_articles),
        "articles_by_source": stats_source,
        "top_keywords": top_keywords,
        "last_update": datetime.now().isoformat()
    }

    # 4. Sauvegarde de la table analytique finale
    s3.Object(bucket_name, 'gold/daily_news_summary.json').put(
        Body=json.dumps(gold_data, ensure_ascii=False, indent=4)
    )
    
    print(f"🏆 Succès ! Table Gold générée avec {len(all_articles)} articles.")

if __name__ == "__main__":
    generate_gold_analytics()