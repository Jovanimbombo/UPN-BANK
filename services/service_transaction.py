"""
============================================================================
Module : service_transaction
Description : Orchestre les operations financieres (depot, retrait,
virement) en garantissant l'atomicite transactionnelle : soit toutes les
etapes reussissent, soit aucune modification n'est persistee (rollback).
============================================================================
"""

from bdd.connexion import GestionnaireConnexionBDD
from services.service_compte import ServiceCompte
from modeles.transaction import Transaction, TypeOperation
from exceptions.exceptions_bancaires import ExceptionBancaireBase
from journalisation.logger import journaliser_action, obtenir_logger

logger = obtenir_logger()


class ServiceTransaction:
    """Service metier gerant les operations financieres et leur historisation."""

    def __init__(self):
        self._bdd = GestionnaireConnexionBDD.obtenir_instance()
        self._service_compte = ServiceCompte()

    def deposer(self, numero_compte: str, montant: float, description: str = "",
                id_utilisateur=None) -> Transaction:
        """Effectue un depot et historise l'operation."""
        compte = self._service_compte.obtenir_par_numero(numero_compte)
        try:
            compte.deposer(montant)  # logique polymorphe heritee de CompteBancaire
            self._service_compte.sauvegarder_solde(compte)
            transaction = self.__enregistrer_transaction(
                compte.id_compte, TypeOperation.DEPOT, montant, compte.solde, description
            )
            journaliser_action(id_utilisateur, "DEPOT", f"{numero_compte} : +{montant:.2f}")
            return transaction
        except ExceptionBancaireBase as erreur:
            journaliser_action(id_utilisateur, "DEPOT_ECHOUE", str(erreur), "ERREUR")
            raise

    def retirer(self, numero_compte: str, montant: float, description: str = "",
                id_utilisateur=None) -> Transaction:
        """Effectue un retrait apres verification polymorphe des regles du compte."""
        compte = self._service_compte.obtenir_par_numero(numero_compte)
        try:
            compte.retirer(montant)  # polymorphisme : regles differentes selon le type
            self._service_compte.sauvegarder_solde(compte)
            transaction = self.__enregistrer_transaction(
                compte.id_compte, TypeOperation.RETRAIT, montant, compte.solde, description
            )
            journaliser_action(id_utilisateur, "RETRAIT", f"{numero_compte} : -{montant:.2f}")
            return transaction
        except ExceptionBancaireBase as erreur:
            journaliser_action(id_utilisateur, "RETRAIT_ECHOUE", str(erreur), "ERREUR")
            raise

    def virer(self, numero_compte_source: str, numero_compte_destinataire: str,
              montant: float, description: str = "", id_utilisateur=None):
        """
        Effectue un virement entre deux comptes de maniere ATOMIQUE :
        debite le compte source puis credite le destinataire ; en cas
        d'erreur sur l'une des deux etapes, la transaction SQL est annulee
        (rollback) afin de ne jamais desequilibrer les soldes.
        """
        compte_source = self._service_compte.obtenir_par_numero(numero_compte_source)
        compte_destinataire = self._service_compte.obtenir_par_numero(numero_compte_destinataire)

        connexion = self._bdd.obtenir_connexion()
        try:
            compte_source.retirer(montant)
            compte_destinataire.deposer(montant)

            # Persistance atomique des deux soldes
            self._service_compte.sauvegarder_solde(compte_source)
            self._service_compte.sauvegarder_solde(compte_destinataire)

            self.__enregistrer_transaction(
                compte_source.id_compte, TypeOperation.VIREMENT_EMIS, montant,
                compte_source.solde, description, compte_destinataire.id_compte,
            )
            self.__enregistrer_transaction(
                compte_destinataire.id_compte, TypeOperation.VIREMENT_RECU, montant,
                compte_destinataire.solde, description, compte_source.id_compte,
            )

            connexion.commit()
            journaliser_action(
                id_utilisateur, "VIREMENT",
                f"{numero_compte_source} -> {numero_compte_destinataire} : {montant:.2f}",
            )
        except ExceptionBancaireBase as erreur:
            connexion.rollback()
            journaliser_action(id_utilisateur, "VIREMENT_ECHOUE", str(erreur), "ERREUR")
            raise

    def historique_compte(self, id_compte: int) -> list:
        """Retourne l'historique complet des operations d'un compte, du plus recent au plus ancien."""
        lignes = self._bdd.executer_selection(
            """
            SELECT * FROM transactions
            WHERE id_compte = %s
            ORDER BY date_operation DESC
            """,
            (id_compte,),
        )
        return [
            Transaction(
                id_transaction=ligne["id_transaction"],
                id_compte=ligne["id_compte"],
                type_operation=TypeOperation(ligne["type_operation"]),
                montant=ligne["montant"],
                solde_apres=ligne["solde_apres"],
                description=ligne["description"] or "",
                date_operation=ligne["date_operation"],
                id_compte_destinataire=ligne["id_compte_destinataire"],
            )
            for ligne in lignes
        ]

    def __enregistrer_transaction(self, id_compte, type_operation: TypeOperation, montant: float,
                                   solde_apres: float, description: str,
                                   id_compte_destinataire=None) -> Transaction:
        curseur = self._bdd.executer_requete(
            """
            INSERT INTO transactions (id_compte, id_compte_destinataire, type_operation,
                                       montant, solde_apres, description)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id_transaction
            """,
            (id_compte, id_compte_destinataire, type_operation.value, montant, solde_apres, description),
        )
        return Transaction(
            id_transaction=curseur.fetchone()["id_transaction"], id_compte=id_compte, type_operation=type_operation,
            montant=montant, solde_apres=solde_apres, description=description,
            id_compte_destinataire=id_compte_destinataire,
        )
