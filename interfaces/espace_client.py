"""
============================================================================
Module : espace_client (interface)
Description : Espace reserve au role CLIENT : consultation des comptes,
depot, retrait, virement, releves et graphiques financiers personnels.
============================================================================
"""

import streamlit as st
import plotly.express as px

from services.service_client import ServiceClient
from services.service_compte import ServiceCompte
from services.service_transaction import ServiceTransaction
from services.service_rapport import ServiceRapport
from exceptions.exceptions_bancaires import ExceptionBancaireBase


def afficher_espace_client():
    """Point d'entree de l'espace Client."""
    utilisateur = st.session_state["utilisateur_connecte"]
    st.title("👤 Espace Client")
    st.caption(f"Bienvenue, {utilisateur.nom_complet}")

    try:
        client = ServiceClient().obtenir_par_utilisateur(utilisateur.id_utilisateur)
    except Exception:
        st.error("Aucune fiche client associee a cet utilisateur.")
        return

    service_compte = ServiceCompte()
    comptes = service_compte.lister_comptes_client(client.id_client)

    if not comptes:
        st.info("Vous ne possedez encore aucun compte bancaire. Contactez votre agence.")
        return

    onglets = st.tabs(["💰 Mes comptes", "💳 Operations", "📄 Historique des transactions"])

    # ------------------------------------------------------------------
    # Onglet 1 : synthese des comptes
    # ------------------------------------------------------------------
    with onglets[0]:
        colonnes = st.columns(len(comptes))
        for colonne, compte in zip(colonnes, comptes):
            with colonne:
                st.metric(
                    label=f"{compte.type_compte()} — {compte.numero_compte}",
                    value=f"{compte.solde:,.2f} {compte.devise}",
                )
                st.caption(f"Statut : {compte.statut}")

        st.divider()
        df_synthese = ServiceRapport().synthese_globale_client(client.id_client)
        if not df_synthese.empty:
            figure = px.bar(df_synthese, x="Numero de compte", y="Solde", color="Type")
            st.plotly_chart(figure, use_container_width=True)

    # ------------------------------------------------------------------
    # Onglet 2 : operations (depot, retrait, virement)
    # ------------------------------------------------------------------
    with onglets[1]:
        numeros_comptes = [c.numero_compte for c in comptes]
        service_transaction = ServiceTransaction()

        

        st.subheader("Retrait")
        with st.form("formulaire_retrait_client"):
            compte_retrait = st.selectbox("Compte a debiter", numeros_comptes, key="sel_retrait")
            montant_retrait = st.number_input("Montant", min_value=0.01, step=50.0, key="montant_retrait")
            valide_retrait = st.form_submit_button("Retirer")
        if valide_retrait:
            try:
                service_transaction.retirer(compte_retrait, montant_retrait, "Retrait client", utilisateur.id_utilisateur)
                st.success("Retrait effectue avec succes.")
                st.rerun()
            except ExceptionBancaireBase as erreur:
                st.error(str(erreur))

        st.subheader("Virement")
        with st.form("formulaire_virement_client"):
            compte_source = st.selectbox("Compte source", numeros_comptes, key="sel_source")
            compte_dest = st.text_input("Numero de compte destinataire", key="txt_dest")
            montant_virement = st.number_input("Montant", min_value=0.01, step=50.0, key="montant_virement")
            valide_virement = st.form_submit_button("Virer")
        if valide_virement:
            try:
                service_transaction.virer(compte_source, compte_dest, montant_virement, "Virement client", utilisateur.id_utilisateur)
                st.success("Virement effectue avec succes.")
                st.rerun()
            except ExceptionBancaireBase as erreur:
                st.error(str(erreur))

    # ------------------------------------------------------------------
    # Onglet 3 : releves et export
    # ------------------------------------------------------------------
    with onglets[2]:
        compte_choisi = st.selectbox("Choisir un compte", [c.numero_compte for c in comptes], key="sel_releve")
        compte_objet = next(c for c in comptes if c.numero_compte == compte_choisi)

        df_releve = ServiceRapport().releve_compte(compte_objet.id_compte)
        st.dataframe(df_releve, use_container_width=True, hide_index=True)

        if not df_releve.empty:
            st.download_button(
                "⬇️ Telecharger l'historique des transactions (CSV)",
                df_releve.to_csv(index=False).encode("utf-8"),
                f"releve_{compte_choisi}.csv",
                "text/csv",
            )
