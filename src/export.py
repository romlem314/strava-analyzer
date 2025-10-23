import requests
import pandas as pd
from datetime import datetime, timezone


def get_activities(access_token, start_date=None, end_date=None):
    """
    Récupère les activités Strava entre deux dates précises.
    Les dates doivent être de type datetime.
    Exemple : start_date=datetime(2024, 6, 1), end_date=datetime(2024, 9, 30)
    """

    # Vérification des paramètres
    if not start_date or not end_date:
        raise ValueError("Les paramètres start_date et end_date doivent être fournis.")

    # Conversion des dates en timestamp UNIX (nécessaire pour Strava API)
    after = int(start_date.replace(tzinfo=timezone.utc).timestamp())
    before = int(end_date.replace(tzinfo=timezone.utc).timestamp())

    url = "https://www.strava.com/api/v3/athlete/activities"
    headers = {"Authorization": f"Bearer {access_token}"}

    all_activities = []
    page = 1
    per_page = 100

    while True:
        params = {"after": after, "before": before, "page": page, "per_page": per_page}
        response = requests.get(url, headers=headers, params=params)

        if response.status_code != 200:
            raise Exception(f"Erreur API Strava ({response.status_code}): {response.text}")

        data = response.json()
        if not data:
            break

        all_activities.extend(data)
        page += 1

    # Conversion en DataFrame
    df = pd.DataFrame(all_activities)

    if df.empty:
        print("Aucune activité trouvée dans cette période.")
        return df

    # Conversion des dates et sélection des colonnes pertinentes
    df["start_date_local"] = pd.to_datetime(df["start_date_local"])
    columns_to_keep = [
        "name", "type", "distance", "moving_time", "elapsed_time",
        "total_elevation_gain", "start_date_local", "average_heartrate",
        "max_heartrate", "calories"
    ]
    df = df[[col for col in columns_to_keep if col in df.columns]]

    # Résumé statistique global
    summary = {
        "total_activities": len(df),
        "total_distance_km": df["distance"].sum() / 1000 if "distance" in df else None,
        "total_time_h": df["moving_time"].sum() / 3600 if "moving_time" in df else None,
        "total_elevation_gain_m": df["total_elevation_gain"].sum() if "total_elevation_gain" in df else None,
        "average_hr": df["average_heartrate"].mean() if "average_heartrate" in df else None,
    }

    print("\nRésumé des activités :")
    for key, value in summary.items():
        print(f"  {key}: {value:.2f}" if isinstance(value, (float, int)) else f"  {key}: {value}")

    return df
