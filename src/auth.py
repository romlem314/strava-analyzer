# src/auth.py
"""
Module pour gérer l'authentification OAuth avec Strava
"""

import requests
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import sys
import os

# Importe les credentials (qui ne seront pas sur GitHub)
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config.credentials import STRAVA_CLIENT_ID, STRAVA_CLIENT_SECRET


class StravaAuth:
    """Gère l'authentification OAuth 2.0 avec Strava"""
    
    def __init__(self):
        self.client_id = STRAVA_CLIENT_ID
        self.client_secret = STRAVA_CLIENT_SECRET
        self.redirect_uri = "http://localhost:8000/callback"
        self.authorization_code = None
        self.access_token = None
        
    def get_authorization_url(self):
        """
        Génère l'URL pour que l'utilisateur autorise l'application
        
        Returns:
            str: L'URL d'autorisation Strava
        """
        base_url = "https://www.strava.com/oauth/authorize"
        params = {
            "client_id": self.client_id,
            "redirect_uri": self.redirect_uri,
            "response_type": "code",
            "scope": "read,activity:read_all,profile:read_all"
        }
        
        url = f"{base_url}?client_id={params['client_id']}&redirect_uri={params['redirect_uri']}&response_type={params['response_type']}&scope={params['scope']}"
        return url
    
    def start_callback_server(self):
        """
        Démarre un serveur local temporaire pour recevoir le code d'autorisation
        """
        auth_instance = self
        
        class CallbackHandler(BaseHTTPRequestHandler):
            """Gère la requête de callback de Strava"""
            
            def do_GET(self):
                query_components = parse_qs(urlparse(self.path).query)
                
                if 'code' in query_components:
                    auth_instance.authorization_code = query_components['code'][0]
                    
                    self.send_response(200)
                    self.send_header('Content-type', 'text/html')
                    self.end_headers()
                    self.wfile.write(b"<html><body><h1>Autorisation reussie!</h1><p>Vous pouvez fermer cette fenetre.</p></body></html>")
                else:
                    self.send_response(400)
                    self.end_headers()
            
            def log_message(self, format, *args):
                pass
        
        server = HTTPServer(('localhost', 8000), CallbackHandler)
        print("En attente de l'autorisation...")
        server.handle_request()
        server.server_close()
    
    def exchange_code_for_token(self):
        """
        Échange le code d'autorisation contre un access token
        
        Returns:
            dict: Les tokens et informations de l'athlète
        """
        url = "https://www.strava.com/oauth/token"
        
        data = {
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "code": self.authorization_code,
            "grant_type": "authorization_code"
        }
        
        response = requests.post(url, data=data)
        
        if response.status_code == 200:
            token_data = response.json()
            self.access_token = token_data['access_token']
            return token_data
        else:
            raise Exception(f"Erreur lors de l'échange du code: {response.status_code} - {response.text}")
    
    def authenticate(self):
        """
        Processus complet d'authentification
        
        Returns:
            dict: Les informations d'authentification incluant le token
        """
        print("=== Authentification Strava ===\n")
        
        auth_url = self.get_authorization_url()
        print(f"1. Ouverture du navigateur pour autoriser l'application...")
        print(f"   Si le navigateur ne s'ouvre pas, copiez cette URL:\n   {auth_url}\n")
        
        webbrowser.open(auth_url)
        
        self.start_callback_server()
        
        if not self.authorization_code:
            raise Exception("Aucun code d'autorisation reçu")
        
        print(f"2. Code d'autorisation reçu!\n")
        
        print("3. Échange du code contre un access token...")
        token_data = self.exchange_code_for_token()
        
        print("✅ Authentification réussie!\n")
        print(f"Athlète: {token_data['athlete']['firstname']} {token_data['athlete']['lastname']}")
        
        return token_data


def authenticate_strava():
    """
    Fonction simple pour authentifier l'utilisateur
    
    Returns:
        str: L'access token pour faire des requêtes API
    """
    auth = StravaAuth()
    token_data = auth.authenticate()
    return token_data['access_token']