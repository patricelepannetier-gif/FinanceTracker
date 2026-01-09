# -*- coding: utf-8 -*-
import streamlit as st
import yfinance as yf
import json
import pandas as pd

def verifier_mot_de_passe():
    """Retourne True si l'utilisateur a saisi le bon mot de passe."""
    if "authentifie" not in st.session_state:
        st.session_state["authentifie"] = False

    if not st.session_state["authentifie"]:
        # Affichage du formulaire de connexion
        st.title("Connexion sécurisée")
        mdp = st.text_input("Veuillez saisir le mot de passe :", type="password")
        if st.button("Se connecter"):
            if mdp == "VOTRE_MOT_DE_PASSE_ICI": # Changez ce mot de passe !
                st.session_state["authentifie"] = True
                st.rerun()
            else:
                st.error("Mot de passe incorrect")
        return False
    return True

# --- LOGIQUE PRINCIPALE ---
if verifier_mot_de_passe():
    # Mettez ici tout le reste de votre code existant (le titre, le chargement JSON, etc.)
    st.success("Accès autorisé")
    # ... la suite du code ...


st.set_page_config(page_title="Mon Portefeuille Finance", layout="wide")

st.title("📊 Suivi de Portefeuille en Temps Réel")

# Chargement des données
try:
    with open('portfolio.json', 'r') as f:
        data = json.load(f)
    
    df_actions = pd.DataFrame(data['actions'])
    
    # Récupération des prix en direct
    def get_live_price(ticker):
        return yf.Ticker(ticker).fast_info['last_price']

    df_actions['Prix Actuel'] = df_actions['ticker'].apply(get_live_price)
    df_actions['Valeur Totale'] = df_actions['quantite'] * df_actions['Prix Actuel']
    df_actions['Performance %'] = ((df_actions['Prix Actuel'] - df_actions['prix_achat']) / df_actions['prix_achat']) * 100

    # Affichage des indicateurs clés (KPI)
    total_investi = (df_actions['quantite'] * df_actions['prix_achat']).sum()
    valeur_actuelle = df_actions['Valeur Totale'].sum()
    plus_value = valeur_actuelle - total_investi

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Investi", f"{total_investi:.2f} €")
    col2.metric("Valeur Actuelle", f"{valeur_actuelle:.2f} €", f"{plus_value:+.2f} €")
    col3.metric("Performance Globale", f"{(plus_value/total_investi)*100:+.2f} %")

    # Tableau interactif
    st.subheader("Détail de vos actifs")
    st.dataframe(df_actions.style.format({
        'Prix Actuel': '{:.2f} €',
        'Valeur Totale': '{:.2f} €',
        'Performance %': '{:+.2f} %'
    }), use_container_width=True)

except FileNotFoundError:
    st.error("Le fichier portfolio.json n'a pas été trouvé.")