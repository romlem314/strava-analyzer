# visualize.py
import os
import subprocess
import argparse

def generate_strava_visualizations(gpx_dir):
    """Génère les visualisations strava_py pour les fichiers GPX dans gpx_dir"""
    if not os.path.exists(gpx_dir):
        raise FileNotFoundError(f"Le dossier {gpx_dir} n'existe pas.")
    cmd = f"stravavis {gpx_dir}"
    print(f"Exécution de la commande: {cmd}")
    subprocess.run(cmd, shell=True, check=True)
    print(f"Visualisations générées dans le dossier courant (recherchez les fichiers strava-*.png)")

def main():
    parser = argparse.ArgumentParser(description="Générer des visualisations Strava à partir de fichiers GPX/FIT.")
    parser.add_argument("--gpx_dir", required=True, help="Dossier contenant les fichiers GPX/FIT")
    args = parser.parse_args()
    generate_strava_visualizations(args.gpx_dir)

if __name__ == "__main__":
    main()
