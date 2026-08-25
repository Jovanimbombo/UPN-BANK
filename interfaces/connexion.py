"""
============================================================================
Module : connexion (interface)
Description : Formulaire de connexion Streamlit. Gere la session utilisateur
via st.session_state et redirige vers l'espace correspondant au role.
============================================================================
"""

import streamlit as st

from services.service_authentification import ServiceAuthentification
from exceptions.exceptions_bancaires import (
    AuthentificationEchoueeException,
    UtilisateurInactifException,
)


def afficher_page_connexion():
    """Affiche le formulaire de connexion et gere l'authentification."""

    col_gauche, col_centre, col_droite = st.columns([1, 2, 1])

    with col_centre:
        st.markdown("<h1 style='text-align:center;'>🏦 UPN Bank</h1>", unsafe_allow_html=True)
        st.markdown("<p style='text-align:center; color:gray;'>Systeme de Gestion Bancaire</p>", unsafe_allow_html=True)
        st.divider()

        with st.form(key="formulaire_connexion"):
            nom_utilisateur = st.text_input("Nom d'utilisateur", placeholder="ex : client1")
            mot_de_passe = st.text_input("Mot de passe", type="password", placeholder="********")
            bouton_connexion = st.form_submit_button("Se connecter", use_container_width=True, type="primary")

        if bouton_connexion:
            if not nom_utilisateur or not mot_de_passe:
                st.warning("Veuillez renseigner votre nom d'utilisateur et votre mot de passe.")
            else:
                service_auth = ServiceAuthentification()
                try:
                    utilisateur = service_auth.authentifier(nom_utilisateur, mot_de_passe)
                    st.session_state["utilisateur_connecte"] = utilisateur
                    st.session_state["est_authentifie"] = True
                    st.success(f"Bienvenue, {utilisateur.nom_complet} !")
                    st.rerun()
                except AuthentificationEchoueeException:
                    st.error("Nom d'utilisateur ou mot de passe incorrect.")
                except UtilisateurInactifException:
                    st.error("Ce compte utilisateur a ete desactive. Contactez un administrateur.")
        with st.expander("🤴🏾Concepteur de L'App"):
            st.code(
                "👨🏾‍💻NDAMA JOSEPH\n"
                "👨🏾‍💻YOGOLELO AUGUSTIN\n"
                "👨🏾‍💻MUKA REMERDI\n"
                "👨🏾‍💻KABALU SHEKINAH\n"
                "👨🏾‍💻MBOMBO JOVANI\n",
                language="text",
            )


def deconnecter():
    """Reinitialise la session utilisateur (deconnexion)."""
    for cle in ("utilisateur_connecte", "est_authentifie"):
        if cle in st.session_state:
            del st.session_state[cle]
    st.rerun()
