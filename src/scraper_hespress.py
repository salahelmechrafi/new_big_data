import requests
from bs4 import BeautifulSoup
import json
from datetime import datetime
import boto3
from botocore.client import Config
import os

def scrape_hespress_batch():
    url = "https://www.hespress.com/societe"
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept-Language': 'fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7'
    }
    
    print(f"🌐 Connexion à {url}...")
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
    except Exception as e:
        print(f"❌ Erreur de connexion : {e}")
        return []

    soup = BeautifulSoup(response.content, 'html.parser')
    
    # --- LOGIQUE DE DÉTECTION DES LIENS (Celle qui a fonctionné au debug) ---
    all_links = soup.find_all('a', href=True)
    # On filtre les liens longs qui contiennent l'URL de base et qui sont des articles
    articles_links = []
    for l in all_links:
        href = l['href']
        if "https://www.hespress.com/" in href and len(href) > 50 and href.endswith(".html"):
            if href not in articles_links:
                articles_links.append(href)
    
    articles_links = articles_links[:5] # On garde les 5 premiers
    print(f"🔍 {len(articles_links)} articles identifiés. Extraction en cours...")
    
    batch_data = []
    for link in articles_links:
        try:
            res = requests.get(link, headers=headers, timeout=10)
            s = BeautifulSoup(res.content, 'html.parser')
            
            # Extraction du titre (h1) et du contenu (article-content)
            title_tag = s.find('h1')
            content_div = s.select_one('.article-content') or s.select_one('.entry-content')
            
            if title_tag:
                data = {
                    "title": title_tag.text.strip(),
                    "author": "Hespress",
                    "date_publication": datetime.now().isoformat(),
                    "content": " ".join([p.text.strip() for p in content_div.find_all('p')]) if content_div else "Contenu non trouvé",
                    "source": "Hespress",
                    "url": link
                }
                batch_data.append(data)
                print(f"✅ Extrait : {data['title'][:50]}...")
        except Exception as e:
            print(f"⚠️ Erreur sur l'article {link}: {e}")
    
    return batch_data

def upload_to_bronze(data):
    if not data:
        print("⚠️ Aucune donnée à envoyer vers le Data Lake.")
        return

    # Utilisation de 'minio' si dans Docker, sinon 'localhost'
    minio_url = 'http://minio:9000' if os.environ.get('AIRFLOW_HOME') else 'http://localhost:9000'
    
    try:
        s3 = boto3.resource('s3',
                            endpoint_url=minio_url,
                            aws_access_key_id='admin',
                            aws_secret_access_key='password123',
                            config=Config(signature_version='s3v4'),
                            region_name='us-east-1')

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"bronze/hespress_{timestamp}.json"
        
        s3.Object('media-data', filename).put(
            Body=json.dumps(data, ensure_ascii=False, indent=4)
        )
        print(f"🚀 SUCCESS : Fichier déposé dans MinIO ➔ {filename}")
        
    except Exception as e:
        print(f"❌ Erreur MinIO : {e}")

if __name__ == "__main__":
    articles = scrape_hespress_batch()
    upload_to_bronze(articles)