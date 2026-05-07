import boto3
import json
import re
from botocore.client import Config
import os

def clean_content(text):
    if not text: return ""
    # Suppression des balises HTML résiduelles 
    text = re.sub(r'<.*?>', '', text)
    # Normalisation : on enlève les espaces multiples et sauts de ligne 
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def transform_to_silver():
    # Détection de l'URL MinIO
    minio_url = 'http://minio:9000' if os.environ.get('AIRFLOW_HOME') else 'http://localhost:9000'
    
    # CORRECTION : Utilisation de endpoint_url
    s3 = boto3.resource('s3',
                        endpoint_url=minio_url, # <-- Changement ici
                        aws_access_key_id='admin',
                        aws_secret_access_key='password123',
                        config=Config(signature_version='s3v4'),
                        region_name='us-east-1')
    
    bucket_name = 'media-data'
    bucket = s3.Bucket(bucket_name)
    
    # On filtre pour ne prendre que les fichiers JSON dans le dossier bronze
    objects = list(bucket.objects.filter(Prefix='bronze/'))
    
    if not objects:
        print("⚠️ Aucun fichier trouvé dans la couche Bronze.")
        return

    for obj in objects:
        # On ignore le "dossier" lui-même s'il apparaît dans la liste
        if obj.key.endswith('.json'):
            print(f"🔄 Transformation de : {obj.key}")
            
            # Lecture
            body = obj.get()['Body'].read().decode('utf-8')
            data = json.loads(body)
            
            # Nettoyage
            for article in data:
                article['content'] = clean_content(article.get('content', ''))
                article['title'] = clean_content(article.get('title', ''))
            
            # Sauvegarde dans Silver
            new_filename = obj.key.replace('bronze/', 'silver/')
            s3.Object(bucket_name, new_filename).put(
                Body=json.dumps(data, ensure_ascii=False, indent=4)
            )
            print(f"✨ Nettoyage terminé et déposé dans : {new_filename}")

if __name__ == "__main__":
    transform_to_silver()