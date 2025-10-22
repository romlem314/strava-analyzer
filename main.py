# main.py
"""
Point d'entrée principal du projet
"""

from src.auth import authenticate_strava


def main():
    print("🏃‍♂️ Strava Training Analyzer\n")
    
    # Test de l'authentification
    try:
        access_token = authenticate_strava()
        print(f"\n🔑 Token d'accès obtenu: {access_token[:20]}...")
        print("\n✅ Tout fonctionne! Tu peux maintenant faire des requêtes API.")
        
    except Exception as e:
        print(f"\n❌ Erreur: {e}")


if __name__ == "__main__":
    main()