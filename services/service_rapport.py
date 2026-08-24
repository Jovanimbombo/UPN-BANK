"""
============================================================================
Module : service_rapport
Description : Genere les relevees de compte et synthese d'operations sous
forme de DataFrame pandas, exploitables directement par Streamlit pour
l'affichage, les graphiques et l'exportation (CSV/Excel).
============================================================================
"""

import pandas as pd

from bdd.connexion import GestionnaireConnexionBDD


class ServiceRapport:
    """Service de generation de rapports et statistiques financieres."""

    def __init__(self):
        self._bdd = GestionnaireConnexionBDD.obtenir_instance()

    def releve_compte(self, id_compte: int) -> pd.DataFrame:
        """Retourne un DataFrame representant le releve complet d'un compte."""
        lignes = self._bdd.executer_selection(
            """
            SELECT date_operation AS "Date", type_operation AS "Type d'operation",
                   montant AS "Montant", solde_apres AS "Solde apres operation",
                   description AS "Description"
            FROM transactions
            WHERE id_compte = %s
            ORDER BY date_operation DESC
            """,
            (id_compte,),
        )
        return pd.DataFrame([dict(ligne) for ligne in lignes])

    def synthese_globale_client(self, id_client: int) -> pd.DataFrame:
        """Retourne une synthese des soldes de tous les comptes d'un client."""
        lignes = self._bdd.executer_selection(
            """
            SELECT numero_compte AS "Numero de compte", type_compte AS "Type",
                   solde AS "Solde", statut AS "Statut"
            FROM comptes
            WHERE id_client = %s
            """,
            (id_client,),
        )
        return pd.DataFrame([dict(ligne) for ligne in lignes])

    def synthese_globale_banque(self) -> pd.DataFrame:
        """Vue d'ensemble pour l'administrateur : tous les comptes du systeme."""
        lignes = self._bdd.executer_selection(
            """
            SELECT co.numero_compte AS "Numero de compte", co.type_compte AS "Type",
                   co.solde AS "Solde", co.statut AS "Statut", u.nom_complet AS "Titulaire"
            FROM comptes co
            JOIN clients c ON co.id_client = c.id_client
            JOIN utilisateurs u ON c.id_utilisateur = u.id_utilisateur
            ORDER BY co.solde DESC
            """
        )
        return pd.DataFrame([dict(ligne) for ligne in lignes])

    def repartition_par_type_compte(self) -> pd.DataFrame:
        """Agrege le solde total par type de compte (pour graphique en secteurs)."""
        lignes = self._bdd.executer_selection(
            """
            SELECT type_compte AS "Type", SUM(solde) AS "Solde total", COUNT(*) AS "Nombre de comptes"
            FROM comptes
            GROUP BY type_compte
            """
        )
        return pd.DataFrame([dict(ligne) for ligne in lignes])

    def journal_audit(self, limite: int = 200) -> pd.DataFrame:
        """Retourne les dernieres entrees du journal d'audit (reserve a l'administrateur)."""
        lignes = self._bdd.executer_selection(
            """
            SELECT ja.date_action AS "Date", u.nom_utilisateur AS "Utilisateur",
                   ja.action AS "Action", ja.details AS "Details", ja.niveau AS "Niveau"
            FROM journaux_audit ja
            LEFT JOIN utilisateurs u ON ja.id_utilisateur = u.id_utilisateur
            ORDER BY ja.date_action DESC
            LIMIT %s
            """,
            (limite,),
        )
        return pd.DataFrame([dict(ligne) for ligne in lignes])
