# main.py
"""
Point d'entrée principal du projet Strava Analyzer
"""
import os
import pandas as pd
from datetime import datetime, timedelta
from src.auth import authenticate_strava
import requests
from config.credentials import STRAVA_SESSION_COOKIE


def get_athlete_name(access_token):
    """Récupère le nom de l'athlète connecté via l'API Strava"""
    response = requests.get(
        "https://www.strava.com/api/v3/athlete",
        headers={"Authorization": f"Bearer {access_token}"}
    )
    if response.status_code != 200:
        raise Exception(f"Impossible de récupérer l'athlète : {response.text}")
    athlete = response.json()
    firstname = athlete.get("firstname", "unknown")
    lastname = athlete.get("lastname", "")
    return f"{firstname}_{lastname}".strip().replace(" ", "_").lower()

def get_activity_streams(access_token, activity_id):
    """Récupère les streams (vitesse, FC, altitude, etc.) pour une activité donnée"""
    url = f"https://www.strava.com/api/v3/activities/{activity_id}/streams"
    headers = {"Authorization": f"Bearer {access_token}"}
    params = {
        "keys": "time,distance,altitude,velocity_smooth,heartrate,cadence,latlng",
        "key_by_type": True
    }
    response = requests.get(url, headers=headers, params=params)
    if response.status_code != 200:
        print(f"Erreur lors de la récupération des streams pour l'activité {activity_id}: {response.text}")
        return None
    try:
        streams = response.json()
        if not streams:
            print(f"Aucun stream disponible pour l'activité {activity_id}.")
            return None
        return streams
    except ValueError:
        print(f"Réponse invalide (pas un JSON) pour l'activité {activity_id}.")
        return None

def process_streams(streams, activity_id):
    """Traite les streams pour en extraire des insights (ex: allure par km, zones de FC)"""
    if not streams:
        return None
    df_streams = pd.DataFrame()
    for stream_type, stream_data in streams.items():
        df_streams[stream_type] = stream_data["data"]
    if "distance" in df_streams.columns and "time" in df_streams.columns:
        df_streams["allure_min_km"] = (df_streams["time"].diff() / 60) / (df_streams["distance"].diff() / 1000)
        df_streams["allure_min_km"] = df_streams["allure_min_km"].rolling(window=10, min_periods=1).mean()
    if "heartrate" in df_streams.columns:
        df_streams["fc_zone"] = pd.cut(
            df_streams["heartrate"],
            bins=[0, 120, 140, 160, 180, 200, 220],
            labels=["Zone 1", "Zone 2", "Zone 3", "Zone 4", "Zone 5", "Zone 6"]
        )
    return df_streams

def export_streams_to_csv(df_streams, activity_id, athlete_name):
    """Exporte les streams dans un CSV dédié"""
    export_dir = os.path.join(os.getcwd(), "data", "exports", athlete_name, "streams")
    os.makedirs(export_dir, exist_ok=True)
    output_path = os.path.join(export_dir, f"streams_activity_{activity_id}.csv")
    df_streams.to_csv(output_path, index=False)
    print(f"Streams exportés pour l'activité {activity_id} : {output_path}")
    return output_path

def download_activity_gpx(access_token, activity_id, export_dir):
    """Télécharge le fichier GPX d'une activité via le lien trouvé dans le HTML"""
    # 1. Vérifie si l'activité a des données GPS
    activity_url = f"https://www.strava.com/api/v3/activities/{activity_id}"
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.get(activity_url, headers=headers)
    if response.status_code != 200:
        print(f"Erreur lors de la récupération des détails de l'activité {activity_id}: {response.text}")
        return None
    activity = response.json()
    if not activity.get("map", {}).get("summary_polyline"):
        print(f"Aucune donnée GPS pour l'activité {activity_id}. GPX non disponible.")
        return None

    # 2. Récupère la page web de l'activité
    strava_web_url = f"https://www.strava.com/activities/{activity_id}"
    try:
        # Utilise le cookie de session
        session = requests.Session()
        session.cookies.set("_strava4_session", STRAVA_SESSION_COOKIE)
        response = session.get(strava_web_url)
        if response.status_code != 200:
            print(f"Impossible d'accéder à la page de l'activité {activity_id}. Code HTTP : {response.status_code}")
            return None

        # 3. Extrait le lien de téléchargement du GPX
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(response.text, "html.parser")
        export_link = soup.find("a", href=lambda href: href and "/export_gpx" in href)
        if not export_link:
            print(f"Lien de téléchargement GPX introuvable pour l'activité {activity_id}.")
            return None

        # 4. Télécharge le GPX via le lien trouvé
        gpx_download_url = f"https://www.strava.com{export_link['href']}"
        response = session.get(gpx_download_url, stream=True)
        if response.status_code != 200:
            print(f"Erreur lors du téléchargement du GPX pour l'activité {activity_id}. Code HTTP : {response.status_code}")
            return None

        # 5. Sauvegarde le fichier GPX
        filename = f"activity_{activity_id}.gpx"
        filepath = os.path.join(export_dir, filename)
        with open(filepath, "wb") as f:
            for chunk in response.iter_content(chunk_size=128):
                f.write(chunk)
        print(f"GPX sauvegardé : {filepath}")
        return filepath

    except Exception as e:
        print(f"Erreur lors du téléchargement du GPX pour l'activité {activity_id} : {e}")
        return None




def get_strava_activities(access_token, start_date=None, end_date=None, athlete_name="athlete"):
    """
    Récupère les activités Strava entre deux dates (optionnelles)
    Gère la pagination automatiquement
    Sauvegarde dans un CSV structuré : data/exports/<athlete>/<fichier>
    """
    print("Récupération des activités...")
    headers = {"Authorization": f"Bearer {access_token}"}
    url = "https://www.strava.com/api/v3/athlete/activities"
    per_page = 200
    page = 1
    all_activities = []
    after = int(start_date.timestamp()) if start_date else None
    before = int(end_date.timestamp()) if end_date else None
    while True:
        params = {"per_page": per_page, "page": page}
        if after:
            params["after"] = after
        if before:
            params["before"] = before
        response = requests.get(url, headers=headers, params=params)
        if response.status_code != 200:
            raise Exception(f"Erreur API Strava : {response.text}")
        activities = response.json()
        if not activities:
            break
        all_activities.extend(activities)
        page += 1
    if not all_activities:
        print("Aucune activité trouvée pour cette période.")
        return pd.DataFrame()
    df = pd.DataFrame(all_activities)
    possible_columns = [
        "id", "name", "type", "start_date_local", "distance", "moving_time",
        "elapsed_time", "total_elevation_gain", "average_speed",
        "max_speed", "average_heartrate", "max_heartrate", "calories"
    ]
    columns = [col for col in possible_columns if col in df.columns]
    df = df[columns]
    if "distance" in df.columns:
        df["distance_km"] = df["distance"] / 1000
    if "moving_time" in df.columns:
        df["moving_time_min"] = df["moving_time"] / 60
    if "start_date_local" in df.columns:
        df["start_date_local"] = pd.to_datetime(df["start_date_local"]).dt.strftime("%Y-%m-%d %H:%M")
    export_dir = os.path.join(os.getcwd(), "data", "exports", athlete_name)
    os.makedirs(export_dir, exist_ok=True)
    start_str = start_date.strftime("%Y-%m-%d")
    end_str = end_date.strftime("%Y-%m-%d")
    output_filename = f"activities_{start_str}_to_{end_str}.csv"
    output_path = os.path.join(export_dir, output_filename)
    df.to_csv(output_path, index=False)
    print(f"Export terminé : {output_path}")
    if input("\nVoulez-vous aussi exporter les streams (vitesse, FC, etc.) pour chaque activité ? (o/n) ").lower() == "o":
        for activity_id in df["id"]:
            print(f"Récupération des streams pour l'activité {activity_id}...")
            streams = get_activity_streams(access_token, activity_id)
            if streams:
                df_streams = process_streams(streams, activity_id)
                if df_streams is not None:
                    export_streams_to_csv(df_streams, activity_id, athlete_name)
    if input("\nVoulez-vous aussi télécharger les fichiers GPX/FIT pour chaque activité ? (o/n) ").lower() == "o":
        gpx_export_dir = os.path.join(os.getcwd(), "data", "exports", athlete_name, "gpx")
        os.makedirs(gpx_export_dir, exist_ok=True)
        for activity_id in df["id"]:
            print(f"Téléchargement du GPX pour l'activité {activity_id}...")
            download_activity_gpx(access_token, activity_id, gpx_export_dir)
    return df

def generate_insights(df_activities, athlete_name):
    """Génère des insights à partir des activités et des streams"""
    if df_activities.empty:
        print("Aucune activité à analyser.")
        return
    runs_5k = df_activities[(df_activities["type"] == "Run") & (df_activities["distance_km"] >= 4.5) & (df_activities["distance_km"] <= 5.5)]
    if not runs_5k.empty:
        runs_5k = runs_5k.sort_values("start_date_local")
        runs_5k["pace_min_km"] = runs_5k["moving_time_min"] / runs_5k["distance_km"]
        print("\n--- Insight : Progression sur 5km ---")
        print(runs_5k[["start_date_local", "distance_km", "pace_min_km"]])
    streams_dir = os.path.join(os.getcwd(), "data", "exports", athlete_name, "streams")
    if os.path.exists(streams_dir):
        fc_zones = {"Zone 1": 0, "Zone 2": 0, "Zone 3": 0, "Zone 4": 0, "Zone 5": 0, "Zone 6": 0}
        for filename in os.listdir(streams_dir):
            if filename.endswith(".csv"):
                df_stream = pd.read_csv(os.path.join(streams_dir, filename))
                if "fc_zone" in df_stream.columns:
                    zones = df_stream["fc_zone"].value_counts().to_dict()
                    for zone in fc_zones:
                        fc_zones[zone] += zones.get(zone, 0)
        print("\n--- Insight : Temps passé en zones de FC ---")
        for zone, time in fc_zones.items():
            print(f"{zone}: {time} points de données")

def ask_date(prompt):
    """Demande une date à l'utilisateur et la convertit, ou None si vide"""
    value = input(prompt).strip()
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d")
    except ValueError:
        print("Format invalide. Utilise le format YYYY-MM-DD.")
        return ask_date(prompt)

def main():
    print("Strava Training Analyzer\n")
    try:
        access_token = authenticate_strava()
        athlete_name = get_athlete_name(access_token)
        print(f"Athlète connecté : {athlete_name}")
        print("\nEntrez une période à analyser (laisser vide pour 90 derniers jours) :")
        start_date = ask_date("Date de début (YYYY-MM-DD) : ")
        end_date = ask_date("Date de fin (YYYY-MM-DD) : ")
        if not end_date:
            end_date = datetime.now()
        if not start_date:
            start_date = end_date - timedelta(days=90)
        print(f"\nPériode choisie : {start_date.date()} → {end_date.date()}")
        df = get_strava_activities(access_token, start_date, end_date, athlete_name)
        if not df.empty:
            print(f"\n{len(df)} activités récupérées et sauvegardées.")
            if input("\nVoulez-vous générer des insights ? (o/n) ").lower() == "o":
                generate_insights(df, athlete_name)
        else:
            print("Aucune donnée à afficher.")
    except Exception as e:
        print(f"Erreur: {e}")

if __name__ == "__main__":
    main()
