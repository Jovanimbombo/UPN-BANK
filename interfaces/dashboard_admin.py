"""
============================================================================
Module : dashboard_admin (interface)
Description : Espace reserve au role ADMINISTRATEUR : vue globale de la
banque, gestion des utilisateurs, journal d'audit, graphiques financiers.
============================================================================
"""

import streamlit as st
import plotly.express as px
import pandas as pd

from services.service_rapport import ServiceRapport
from services.service_authentification import ServiceAuthentification
from modeles.utilisateur import Role


def afficher_dashboard_admin():
    """Point d'entree de l'espace Administrateur."""

    utilisateur = st.session_state["utilisateur_connecte"]

    st.title("🛠️ Espace Administrateur")
    st.caption(
        f"Connecte en tant que {utilisateur.nom_complet} (Administrateur)"
    )

    # ==================================================================
    # ONGLETS PRINCIPAUX
    # ==================================================================

    onglets = st.tabs([
        "📊 Vue d'ensemble",
        "👥 Utilisateurs",
        "📁 Journal d'audit"
    ])

    service_rapport = ServiceRapport()

    # ==================================================================
    # ONGLET 1 : VUE D'ENSEMBLE
    # ==================================================================

    with onglets[0]:

        df_comptes = service_rapport.synthese_globale_banque()

        # --------------------------------------------------------------
        # Statistiques
        # --------------------------------------------------------------

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Nombre de comptes",
            len(df_comptes)
        )

        col2.metric(
            "Solde total",
            (
                f"{df_comptes['Solde'].sum():,.2f} CDF"
                if not df_comptes.empty
                else "0.00 CDF"
            )
        )

        col3.metric(
            "Comptes actifs",
            (
                int(
                    (df_comptes["Statut"] == "ACTIF").sum()
                )
                if not df_comptes.empty
                else 0
            )
        )

        # --------------------------------------------------------------
        # Répartition des soldes
        # --------------------------------------------------------------

        st.subheader(
            "Repartition des soldes par type de compte"
        )

        df_repartition = (
            service_rapport.repartition_par_type_compte()
        )

        if not df_repartition.empty:

            figure = px.pie(
                df_repartition,
                names="Type",
                values="Solde total",
                hole=0.4
            )

            st.plotly_chart(
                figure,
                use_container_width=True
            )

        # --------------------------------------------------------------
        # Liste des comptes
        # --------------------------------------------------------------

        st.subheader(
            "Liste de tous les comptes"
        )

        st.dataframe(
            df_comptes,
            use_container_width=True,
            hide_index=True
        )

        # --------------------------------------------------------------
        # Export CSV
        # --------------------------------------------------------------

        st.download_button(
            "⬇️ Exporter en CSV",
            df_comptes.to_csv(index=False).encode("utf-8"),
            "synthese_comptes.csv",
            "text/csv",
        )

    # ==================================================================
    # ONGLET 2 : GESTION DES UTILISATEURS
    # ==================================================================

    with onglets[1]:

        st.subheader(
            "👥 Tous les utilisateurs du systeme"
        )

        service_authentification = ServiceAuthentification()

        # --------------------------------------------------------------
        # Récupération de tous les utilisateurs
        # --------------------------------------------------------------

        try:

            utilisateurs = (
                service_authentification
                .lister_tous_les_utilisateurs()
            )

        except Exception as erreur:

            st.error(
                f"Erreur lors de la récupération des utilisateurs : {erreur}"
            )

            return

        # --------------------------------------------------------------
        # Vérification
        # --------------------------------------------------------------

        if not utilisateurs:

            st.info(
                "Aucun utilisateur trouve dans la base de donnees."
            )

        else:

            # ----------------------------------------------------------
            # Conversion en DataFrame
            # ----------------------------------------------------------

            df_utilisateurs = pd.DataFrame(
                utilisateurs
            )

            # ==========================================================
            # STATISTIQUES UTILISATEURS
            # ==========================================================

            total_utilisateurs = len(
                df_utilisateurs
            )

            total_admins = int(
                (
                    df_utilisateurs["nom_role"]
                    == Role.ADMINISTRATEUR.value
                ).sum()
            )

            total_agents = int(
                (
                    df_utilisateurs["nom_role"]
                    == Role.AGENT.value
                ).sum()
            )

            total_clients = int(
                (
                    df_utilisateurs["nom_role"]
                    == Role.CLIENT.value
                ).sum()
            )

            total_actifs = int(
                df_utilisateurs["actif"]
                .astype(bool)
                .sum()
            )

            total_inactifs = (
                total_utilisateurs
                - total_actifs
            )

            # ----------------------------------------------------------
            # Affichage des statistiques
            # ----------------------------------------------------------

            col1, col2, col3, col4, col5 = st.columns(5)

            col1.metric(
                "👥 Total",
                total_utilisateurs
            )

            col2.metric(
                "👑 Administrateurs",
                total_admins
            )

            col3.metric(
                "👨‍💼 Agents",
                total_agents
            )

            col4.metric(
                "👤 Clients",
                total_clients
            )

            col5.metric(
                "🟢 Actifs",
                total_actifs
            )

            if total_inactifs > 0:

                st.info(
                    f"🔴 Utilisateurs inactifs : "
                    f"{total_inactifs}"
                )

            st.divider()

            # ==========================================================
            # FILTRE PAR ROLE
            # ==========================================================

            st.subheader(
                "🔎 Filtrer les utilisateurs"
            )

            choix_role = st.selectbox(
                "Afficher",
                [
                    "Tous",
                    "Administrateurs",
                    "Agents",
                    "Clients"
                ],
                key="filtre_role_admin"
            )

            if choix_role == "Administrateurs":

                df_affichage = df_utilisateurs[
                    df_utilisateurs["nom_role"]
                    == Role.ADMINISTRATEUR.value
                ].copy()

            elif choix_role == "Agents":

                df_affichage = df_utilisateurs[
                    df_utilisateurs["nom_role"]
                    == Role.AGENT.value
                ].copy()

            elif choix_role == "Clients":

                df_affichage = df_utilisateurs[
                    df_utilisateurs["nom_role"]
                    == Role.CLIENT.value
                ].copy()

            else:

                df_affichage = (
                    df_utilisateurs.copy()
                )

            # ==========================================================
            # RECHERCHE
            # ==========================================================

            recherche = st.text_input(
                "🔍 Rechercher un utilisateur",
                placeholder="Nom, username ou email...",
                key="recherche_utilisateur_admin"
            )

            if recherche:

                recherche = (
                    recherche
                    .lower()
                    .strip()
                )

                masque = (
                    df_affichage[
                        "nom_utilisateur"
                    ]
                    .astype(str)
                    .str.lower()
                    .str.contains(
                        recherche,
                        na=False
                    )
                    |
                    df_affichage[
                        "nom_complet"
                    ]
                    .astype(str)
                    .str.lower()
                    .str.contains(
                        recherche,
                        na=False
                    )
                    |
                    df_affichage[
                        "email"
                    ]
                    .astype(str)
                    .str.lower()
                    .str.contains(
                        recherche,
                        na=False
                    )
                )

                df_affichage = (
                    df_affichage[masque]
                )

            # ==========================================================
            # TABLEAU
            # ==========================================================

            st.subheader(
                "📋 Liste des utilisateurs"
            )

            colonnes_affichage = [
                "id_utilisateur",
                "nom_utilisateur",
                "nom_complet",
                "email",
                "nom_role",
                "actif",
                "derniere_connexion"
            ]

            colonnes_existantes = [
                colonne
                for colonne in colonnes_affichage
                if colonne in df_affichage.columns
            ]

            df_tableau = df_affichage[
                colonnes_existantes
            ].copy()

            # ----------------------------------------------------------
            # Traduction de l'état
            # ----------------------------------------------------------

            if "actif" in df_tableau.columns:

                df_tableau["actif"] = (
                    df_tableau["actif"]
                    .apply(
                        lambda valeur:
                        "🟢 Actif"
                        if bool(valeur)
                        else "🔴 Inactif"
                    )
                )

            st.dataframe(
                df_tableau,
                use_container_width=True,
                hide_index=True
            )

            # ==========================================================
            # EXPORT
            # ==========================================================

            st.download_button(
                "⬇️ Exporter les utilisateurs en CSV",
                df_tableau
                .to_csv(index=False)
                .encode("utf-8"),
                "utilisateurs.csv",
                "text/csv",
            )

            st.divider()

            # ==========================================================
            # MODIFICATION / SUPPRESSION
            # ==========================================================

            st.subheader(
                "⚙️ Gestion d'un utilisateur"
            )

            # ----------------------------------------------------------
            # Seuls les AGENTS et CLIENTS sont modifiables
            # ----------------------------------------------------------

            utilisateurs_modifiables = [
                u
                for u in utilisateurs
                if u["nom_role"] in (
                    Role.AGENT.value,
                    Role.CLIENT.value
                )
            ]

            if utilisateurs_modifiables:

                choix_utilisateur = st.selectbox(
                    "Sélectionner un agent ou un client",
                    utilisateurs_modifiables,
                    format_func=lambda u:
                    (
                        f"{u['nom_complet']} — "
                        f"{u['nom_utilisateur']} "
                        f"({u['nom_role']})"
                    ),
                    key="utilisateur_a_gerer"
                )

                id_selectionne = (
                    choix_utilisateur[
                        "id_utilisateur"
                    ]
                )

                # ======================================================
                # MODIFICATION
                # ======================================================

                st.subheader(
                    "✏️ Modifier l'utilisateur"
                )

                with st.form(
                    "formulaire_modification_utilisateur"
                ):

                    col1, col2 = st.columns(2)

                    nouveau_nom_utilisateur = (
                        col1.text_input(
                            "Nom d'utilisateur",
                            value=(
                                choix_utilisateur[
                                    "nom_utilisateur"
                                ]
                            )
                        )
                    )

                    nouveau_nom_complet = (
                        col2.text_input(
                            "Nom complet",
                            value=(
                                choix_utilisateur[
                                    "nom_complet"
                                ]
                            )
                        )
                    )

                    nouvel_email = (
                        col1.text_input(
                            "Email",
                            value=(
                                choix_utilisateur[
                                    "email"
                                ]
                            )
                        )
                    )

                    nouveau_mot_de_passe = (
                        col2.text_input(
                            "Nouveau mot de passe",
                            type="password",
                            help=(
                                "Laissez vide pour conserver "
                                "le mot de passe actuel."
                            )
                        )
                    )

                    modifier = (
                        st.form_submit_button(
                            "💾 Enregistrer les modifications",
                            type="primary"
                        )
                    )

                if modifier:

                    if not nouveau_nom_utilisateur.strip():

                        st.error(
                            "Le nom d'utilisateur est obligatoire."
                        )

                    elif not nouveau_nom_complet.strip():

                        st.error(
                            "Le nom complet est obligatoire."
                        )

                    elif not nouvel_email.strip():

                        st.error(
                            "L'adresse email est obligatoire."
                        )

                    else:

                        try:

                            service_authentification.modifier_utilisateur(
                                id_utilisateur=id_selectionne,
                                nom_utilisateur=(
                                    nouveau_nom_utilisateur.strip()
                                ),
                                nom_complet=(
                                    nouveau_nom_complet.strip()
                                ),
                                email=(
                                    nouvel_email.strip()
                                ),
                                mot_de_passe=(
                                    nouveau_mot_de_passe
                                )
                            )

                            st.success(
                                "Utilisateur modifie avec succes."
                            )

                            st.rerun()

                        except Exception as erreur:

                            st.error(
                                f"Erreur lors de la modification : {erreur}"
                            )

                # ======================================================
                # SUPPRESSION
                # ======================================================

                st.divider()

                st.subheader(
                    "🗑️ Supprimer l'utilisateur"
                )

                st.warning(
                    f"Vous êtes sur le point de supprimer "
                    f"**{choix_utilisateur['nom_complet']}** "
                    f"({choix_utilisateur['nom_role']})."
                )

                confirmer_suppression = st.checkbox(
                    "Je confirme vouloir supprimer cet utilisateur.",
                    key=(
                        f"confirmation_suppression_"
                        f"{id_selectionne}"
                    )
                )

                if st.button(
                    "🗑️ Supprimer définitivement",
                    type="secondary",
                    key=(
                        f"bouton_suppression_"
                        f"{id_selectionne}"
                    )
                ):

                    if not confirmer_suppression:

                        st.error(
                            "Veuillez confirmer la suppression."
                        )

                    else:

                        try:

                            service_authentification.supprimer_utilisateur(
                                id_selectionne
                            )

                            st.success(
                                "Utilisateur supprime avec succes."
                            )

                            st.rerun()

                        except Exception as erreur:

                            st.error(
                                f"Erreur lors de la suppression : {erreur}"
                            )

            else:

                st.info(
                    "Aucun agent ou client modifiable."
                )

        # ==============================================================
        # CREATION D'UN AGENT
        # ==============================================================

        st.divider()

        st.subheader(
            "👨‍💼 Creer un nouvel agent"
        )

        with st.form(
            "formulaire_creation_agent"
        ):

            colA, colB = st.columns(2)

            nom_utilisateur = (
                colA.text_input(
                    "Nom d'utilisateur",
                    key="creation_agent_username"
                )
            )

            mot_de_passe = (
                colB.text_input(
                    "Mot de passe temporaire",
                    type="password",
                    key="creation_agent_password"
                )
            )

            nom_complet = (
                colA.text_input(
                    "Nom complet",
                    key="creation_agent_nom"
                )
            )

            email = (
                colB.text_input(
                    "Email",
                    key="creation_agent_email"
                )
            )

            valide = (
                st.form_submit_button(
                    "Créer l'agent",
                    type="primary"
                )
            )

        if valide:

            if (
                nom_utilisateur.strip()
                and mot_de_passe.strip()
                and nom_complet.strip()
                and email.strip()
            ):

                try:

                    service_authentification.creer_utilisateur(
                        nom_utilisateur.strip(),
                        mot_de_passe,
                        nom_complet.strip(),
                        email.strip(),
                        Role.AGENT
                    )

                    st.success(
                        f"Agent '{nom_utilisateur}' "
                        f"cree avec succes."
                    )

                    st.rerun()

                except Exception as erreur:

                    st.error(
                        f"Erreur lors de la creation : {erreur}"
                    )

            else:

                st.warning(
                    "Veuillez remplir tous les champs."
                )

    # ==================================================================
    # ONGLET 3 : JOURNAL D'AUDIT
    # ==================================================================

    with onglets[2]:

        st.subheader(
            "📁 Journal d'audit des actions sensibles"
        )

        try:

            df_audit = (
                service_rapport.journal_audit(
                    limite=300
                )
            )

            st.dataframe(
                df_audit,
                use_container_width=True,
                hide_index=True
            )

        except Exception as erreur:

            st.error(
                f"Erreur lors du chargement du journal : {erreur}"
            )