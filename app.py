"""
============================================================================
Application : UPN Bank - Systeme de Gestion Bancaire
Fichier : app.py
Description : Point d'entree principal de l'application Streamlit. Gere le
routage entre les differentes interfaces selon l'etat de la session
(non connecte / Administrateur / Agent / Client).
============================================================================
"""

import streamlit as st

from interfaces.connexion import afficher_page_connexion, deconnecter
from interfaces.dashboard_admin import afficher_dashboard_admin
from interfaces.espace_agent import afficher_espace_agent
from interfaces.espace_client import afficher_espace_client
from modeles.utilisateur import Role

# ----------------------------------------------------------------------------
# Configuration generale de la page
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="UPN Bank - Gestion Bancaire",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)


def initialiser_etat_session():
    """Initialise les cles de st.session_state si elles n'existent pas encore."""
    if "est_authentifie" not in st.session_state:
        st.session_state["est_authentifie"] = False
    if "utilisateur_connecte" not in st.session_state:
        st.session_state["utilisateur_connecte"] = None


def afficher_barre_laterale():
    """Affiche la barre laterale commune (identite + bouton de deconnexion)."""
    utilisateur = st.session_state["utilisateur_connecte"]
    with st.sidebar:
        st.markdown("## 🏦 UPN Bank")
        st.divider()
        st.markdown(f"**Utilisateur :** {utilisateur.nom_complet}")
        st.markdown(f"**Role :** {utilisateur.role.value}")
        st.divider()
        if st.button("🚪 Se deconnecter", use_container_width=True):
            deconnecter()


def router_principal():
    """Route vers l'interface adequate selon le role de l'utilisateur connecte."""
    utilisateur = st.session_state["utilisateur_connecte"]
    afficher_barre_laterale()

    if utilisateur.role == Role.ADMINISTRATEUR:
        afficher_dashboard_admin()
    elif utilisateur.role == Role.AGENT:
        afficher_espace_agent()
    elif utilisateur.role == Role.CLIENT:
        afficher_espace_client()
    else:
        st.error("Role utilisateur non reconnu.")


def main():
    initialiser_etat_session()

    if not st.session_state["est_authentifie"]:
        afficher_page_connexion()
    else:
        router_principal()


if __name__ == "__main__":
    main()
