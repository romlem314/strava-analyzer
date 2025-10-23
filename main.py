# main.py
"""
Point d'entrée principal du projet Strava Analyzer
"""

import os
import pandas as pd
from datetime import datetime, timedelta
from src.auth import authenticate_strava
import requests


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

    # Conversions utiles
    if "distance" in df.columns:
        df["distance_km"] = df["distance"] / 1000
    if "moving_time" in df.columns:
        df["moving_time_min"] = df["moving_time"] / 60
    if "start_date_local" in df.columns:
        df["start_date_local"] = pd.to_datetime(df["start_date_local"]).dt.strftime("%Y-%m-%d %H:%M")

    # Création du dossier export
    start_str = start_date.strftime("%Y-%m-%d")
    end_str = end_date.strftime("%Y-%m-%d")

    export_dir = os.path.join(os.getcwd(), "data", "exports", athlete_name)
    os.makedirs(export_dir, exist_ok=True)

    output_filename = f"activities_{start_str}_to_{end_str}.csv"
    output_path = os.path.join(export_dir, output_filename)

    df.to_csv(output_path, index=False)
    print(f"Export terminé : {output_path}")

    return df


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

        # Récupération automatique du nom de l'athlète
        athlete_name = get_athlete_name(access_token)
        print(f"Athlète connecté : {athlete_name}")

        # Choix interactif des dates
        print("\nEntrez une période à analyser (laisser vide pour 90 derniers jours) :")
        start_date = ask_date("Date de début (YYYY-MM-DD) : ")
        end_date = ask_date("Date de fin (YYYY-MM-DD) : ")

        if not end_date:
            end_date = datetime.now()
        if not start_date:
            start_date = end_date - timedelta(days=90)

        print(f"\nPériode choisie : {start_date.date()} → {end_date.date()}")

        # Export des activités
        df = get_strava_activities(access_token, start_date, end_date, athlete_name)

        if not df.empty:
            print(f"\n{len(df)} activités récupérées et sauvegardées.")
        else:
            print("Aucune donnée à afficher.")

    except Exception as e:
        print(f"Erreur: {e}")


if __name__ == "__main__":
    main()
