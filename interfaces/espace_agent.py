"""
============================================================================
Module : espace_agent (interface)
Description : Espace reserve au role AGENT : creation de clients, ouverture
de comptes (via la Fabrique), operations courantes pour le compte des clients.
============================================================================
"""

import streamlit as st

from services.service_authentification import ServiceAuthentification
from services.service_client import ServiceClient
from services.service_compte import ServiceCompte
from services.service_transaction import ServiceTransaction
from modeles.utilisateur import Role
from exceptions.exceptions_bancaires import ExceptionBancaireBase


def afficher_espace_agent():
    """Point d'entree de l'espace Agent."""
    utilisateur = st.session_state["utilisateur_connecte"]
    st.title("👨🏾‍💻 Espace Agent")
    st.caption(f"Connecte en tant que {utilisateur.nom_complet} (Agent)")

    onglets = st.tabs(["➕ Nouveau client", "🏦 Ouvrir un compte", "💳 Operations"])

    # ------------------------------------------------------------------
    # Onglet 1 : creation d'un nouveau client
    # ------------------------------------------------------------------
    with onglets[0]:
        st.subheader("Enregistrer un nouveau client")
        with st.form("formulaire_nouveau_client"):
            colA, colB = st.columns(2)
            nom_utilisateur = colA.text_input("Identifiant de connexion")
            mot_de_passe = colB.text_input("Mot de passe initial", type="password")
            nom_complet = colA.text_input("Nom complet")
            email = colB.text_input("Email")
            numero_cni = colA.text_input("Numero CNI")
            telephone = colB.text_input("Telephone")
            adresse = st.text_area("Adresse")
            valide = st.form_submit_button("Enregistrer le client", type="primary")

        if valide:
            if all([nom_utilisateur, mot_de_passe, nom_complet, email, numero_cni]):
                try:
                    id_utilisateur = ServiceAuthentification().creer_utilisateur(
                        nom_utilisateur, mot_de_passe, nom_complet, email, Role.CLIENT
                    )
                    ServiceClient().creer_client(id_utilisateur, numero_cni, adresse, telephone)
                    st.success(f"Client '{nom_complet}' enregistre avec succes.")
                except Exception as erreur:
                    st.error(f"Erreur : {erreur}")
            else:
                st.warning("Veuillez remplir au minimum l'identifiant, le mot de passe, le nom et la CNI.")

    # ------------------------------------------------------------------
    # Onglet 2 : ouverture de compte (utilise la Fabrique de comptes)
    # ------------------------------------------------------------------
    with onglets[1]:
        st.subheader("Ouvrir un nouveau compte bancaire")
        clients = ServiceClient().lister_tous()
        if not clients:
            st.info("Aucun client enregistre pour le moment.")
        else:
            options_clients = {f"{c['nom_complet']} (id={c['id_client']})": c["id_client"] for c in clients}
            with st.form("formulaire_ouverture_compte"):
                client_selectionne = st.selectbox("Client", list(options_clients.keys()))
                type_compte = st.selectbox("Type de compte", ["COURANT", "EPARGNE", "PROFESSIONNEL"])
                solde_initial = st.number_input("Depot initial", min_value=0.0, step=100.0)

                parametres_specifiques = {}
                if type_compte == "COURANT":
                    parametres_specifiques["decouvert_autorise"] = st.number_input("Decouvert autorise", min_value=0.0, value=2000.0)
                elif type_compte == "EPARGNE":
                    parametres_specifiques["taux_interet"] = st.number_input("Taux d'interet annuel", min_value=0.0, max_value=1.0, value=0.03, step=0.005, format="%.3f")
                    parametres_specifiques["plafond_retrait"] = st.number_input("Plafond de retrait", min_value=0.0, value=3000.0)
                elif type_compte == "PROFESSIONNEL":
                    parametres_specifiques["numero_registre_commerce"] = st.text_input("Numero registre de commerce")
                    parametres_specifiques["decouvert_autorise"] = st.number_input("Decouvert autorise", min_value=0.0, value=10000.0)

                valide_compte = st.form_submit_button("Ouvrir le compte", type="primary")

            if valide_compte:
                id_client = options_clients[client_selectionne]
                try:
                    compte = ServiceCompte().ouvrir_compte(id_client, type_compte, solde_initial, **parametres_specifiques)
                    st.success(f"Compte {compte.numero_compte} ({compte.type_compte()}) ouvert avec succes.")
                except ExceptionBancaireBase as erreur:
                    st.error(str(erreur))

    # ------------------------------------------------------------------
    # Onglet 3 : operations courantes pour le compte d'un client
    # ------------------------------------------------------------------
    with onglets[2]:
        st.subheader("Effectuer une operation pour un client")
        numero_compte = st.text_input("Numero de compte", key="agent_numero_compte")

        colD, colR = st.columns(2)
        with colD:
            with st.form("formulaire_depot_agent"):
                montant_depot = st.number_input("Montant a deposer", min_value=0.01, step=50.0)
                description_depot = st.text_input("Description", key="desc_depot")
                valide_depot = st.form_submit_button("Effectuer le depot")
            if valide_depot and numero_compte:
                try:
                    ServiceTransaction().deposer(numero_compte, montant_depot, description_depot, utilisateur.id_utilisateur)
                    st.success("Depot effectue avec succes.")
                except ExceptionBancaireBase as erreur:
                    st.error(str(erreur))

        with colR:
            with st.form("formulaire_retrait_agent"):
                montant_retrait = st.number_input("Montant a retirer", min_value=0.01, step=50.0)
                description_retrait = st.text_input("Description", key="desc_retrait")
                valide_retrait = st.form_submit_button("Effectuer le retrait")
            if valide_retrait and numero_compte:
                try:
                    ServiceTransaction().retirer(numero_compte, montant_retrait, description_retrait, utilisateur.id_utilisateur)
                    st.success("Retrait effectue avec succes.")
                except ExceptionBancaireBase as erreur:
                    st.error(str(erreur))
