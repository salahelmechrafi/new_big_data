import streamlit as st
import boto3
import json
import pandas as pd
import plotly.express as px
from botocore.client import Config
import os

# Configuration de la page
st.set_page_config(page_title="Media Analytics Dashboard", layout="wide")

# --- FONCTION DE CONNEXION MINIO ---
def get_s3_resource():
    # Dans Docker, on utilise le nom du service 'minio'
    # En local, on utilise 'localhost'
    endpoint = 'http://minio:9000'
    
    return boto3.resource('s3',
                        endpoint_url=endpoint,
                        aws_access_key_id='admin',
                        aws_secret_access_key='password123',
                        config=Config(signature_version='s3v4'),
                        region_name='us-east-1')

# --- CHARGEMENT DES DONNÉES ---
def load_gold_data():
    try:
        s3 = get_s3_resource()
        obj = s3.Object('media-data', 'gold/daily_news_summary.json')
        file_content = obj.get()['Body'].read().decode('utf-8')
        return json.loads(file_content)
    except Exception as e:
        st.error(f"⚠️ Impossible de lire la couche Gold : {e}")
        return None

# --- INTERFACE STREAMLIT ---
st.title("📊 Rapport Analytique des Médias (Hespress)")
st.markdown("---")

data = load_gold_data()

if data:
    # 1. Barre de Métriques
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Articles", data['total_articles'])
    with col2:
        st.metric("Date du Rapport", data['report_date'])
    with col3:
        st.metric("Dernière Mise à jour", data['last_update'].split('T')[1][:8])

    st.markdown("###")

    # 2. Graphiques
    left_column, right_column = st.columns(2)

    with left_column:
        st.subheader("📌 Répartition par Source")
        df_source = pd.DataFrame(list(data['articles_by_source'].items()), columns=['Source', 'Nombre'])
        fig_pie = px.pie(df_source, values='Nombre', names='Source', hole=0.4,
                         color_discrete_sequence=px.colors.sequential.RdBu)
        st.plotly_chart(fig_pie, use_container_width=True)

    with right_column:
        st.subheader("📈 Top Mots-clés (Tendance)")
        # Transformation des mots-clés en DataFrame pour Plotly
        df_keywords = pd.DataFrame(list(data['top_keywords'].items()), columns=['Mot', 'Fréquence'])
        df_keywords = df_keywords.sort_values(by='Fréquence', ascending=True)
        
        fig_bar = px.bar(df_keywords, x='Fréquence', y='Mot', orientation='h',
                         color='Fréquence', color_continuous_scale='Blues')
        st.plotly_chart(fig_bar, use_container_width=True)

    # 3. Tableau de données brutes
    st.markdown("---")
    st.subheader("🔍 Détails des mots-clés extraits")
    st.table(df_keywords.sort_values(by='Fréquence', ascending=False))

else:
    st.warning("🔄 En attente de génération des données dans la couche Gold via Airflow...")
    if st.button("Actualiser"):
        st.rerun()