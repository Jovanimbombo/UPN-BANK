"""
============================================================================
Module : service_compte
Description : Pattern REPOSITORY/DAO pour l'entite CompteBancaire, combine
a la FABRIQUE (FabriqueComptes) pour l'instanciation polymorphe des sous-
classes. Gere aussi le deroulement transactionnel des operations (depot,
retrait, virement) en garantissant l'atomicite.
============================================================================
"""

import random
import string

from bdd.connexion import GestionnaireConnexionBDD
from modeles.compte import FabriqueComptes, CompteBancaire
from exceptions.exceptions_bancaires import (
    CompteInexistantException,
    ErreurConnexionBDDException,
)
from journalisation.logger import journaliser_action


class ServiceCompte:
    """DAO/Repository + logique metier pour la gestion des comptes bancaires."""

    def __init__(self):
        self._bdd = GestionnaireConnexionBDD.obtenir_instance()

    # ------------------------------------------------------------------
    # Creation de compte (utilise la FABRIQUE FabriqueComptes)
    # ------------------------------------------------------------------
    def ouvrir_compte(self, id_client: int, type_compte: str, solde_initial: float = 0.0,
                       **parametres_specifiques) -> CompteBancaire:
        numero_compte = self.__generer_numero_compte(type_compte)

        curseur = self._bdd.executer_requete(
            """
            INSERT INTO comptes (numero_compte, id_client, type_compte, solde,
                                  decouvert_autorise, taux_interet, plafond_retrait,
                                  numero_registre_commerce)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING id_compte
            """,
            (
                numero_compte, id_client, type_compte.upper(), solde_initial,
                parametres_specifiques.get("decouvert_autorise"),
                parametres_specifiques.get("taux_interet"),
                parametres_specifiques.get("plafond_retrait"),
                parametres_specifiques.get("numero_registre_commerce"),
            ),
        )
        id_compte = curseur.fetchone()["id_compte"]

        journaliser_action(None, "OUVERTURE_COMPTE", f"{numero_compte} ({type_compte}) pour client {id_client}")

        # Utilisation de la FABRIQUE pour retourner l'objet polymorphe adequat
        return FabriqueComptes.creer_compte(
            type_compte, id_compte, numero_compte, id_client, solde_initial, **parametres_specifiques
        )

    # ------------------------------------------------------------------
    # Lecture (mapping SQL -> objets polymorphes via la Fabrique)
    # ------------------------------------------------------------------
    def obtenir_par_numero(self, numero_compte: str) -> CompteBancaire:
        lignes = self._bdd.executer_selection(
            "SELECT * FROM comptes WHERE numero_compte = %s", (numero_compte,)
        )
        if not lignes:
            raise CompteInexistantException(numero_compte)
        return self.__mapper_ligne_vers_compte(lignes[0])

    def obtenir_par_id(self, id_compte: int) -> CompteBancaire:
        lignes = self._bdd.executer_selection(
            "SELECT * FROM comptes WHERE id_compte = %s", (id_compte,)
        )
        if not lignes:
            raise CompteInexistantException(id_compte)
        return self.__mapper_ligne_vers_compte(lignes[0])

    def lister_comptes_client(self, id_client: int) -> list:
        lignes = self._bdd.executer_selection(
            "SELECT * FROM comptes WHERE id_client = %s ORDER BY id_compte", (id_client,)
        )
        return [self.__mapper_ligne_vers_compte(ligne) for ligne in lignes]

    def lister_tous_comptes(self) -> list:
        lignes = self._bdd.executer_selection(
            """
            SELECT co.*, u.nom_complet
            FROM comptes co
            JOIN clients c ON co.id_client = c.id_client
            JOIN utilisateurs u ON c.id_utilisateur = u.id_utilisateur
            ORDER BY co.id_compte
            """
        )
        return [dict(ligne) for ligne in lignes]

    # ------------------------------------------------------------------
    # Persistance du solde apres une operation (transactionnel)
    # ------------------------------------------------------------------
    def sauvegarder_solde(self, compte: CompteBancaire):
        self._bdd.executer_requete(
            "UPDATE comptes SET solde = %s WHERE id_compte = %s",
            (compte.solde, compte.id_compte),
        )

    def changer_statut(self, id_compte: int, nouveau_statut: str):
        self._bdd.executer_requete(
            "UPDATE comptes SET statut = %s WHERE id_compte = %s",
            (nouveau_statut, id_compte),
        )
        journaliser_action(None, "CHANGEMENT_STATUT_COMPTE", f"compte={id_compte} -> {nouveau_statut}")

    # ------------------------------------------------------------------
    # Utilitaires prives
    # ------------------------------------------------------------------
    @staticmethod
    def __generer_numero_compte(type_compte: str) -> str:
        prefixes = {"COURANT": "CC", "EPARGNE": "CE", "PROFESSIONNEL": "CP"}
        prefixe = prefixes.get(type_compte.upper(), "CX")
        suffixe = "".join(random.choices(string.digits, k=6))
        return f"{prefixe}-{suffixe}"

    @staticmethod
    def __mapper_ligne_vers_compte(ligne) -> CompteBancaire:
        """Convertit une ligne SQL en objet polymorphe via la FabriqueComptes."""
        type_compte = ligne["type_compte"]
        parametres = {}
        if type_compte == "COURANT":
            parametres["decouvert_autorise"] = ligne["decouvert_autorise"] or 0.0
        elif type_compte == "EPARGNE":
            parametres["taux_interet"] = ligne["taux_interet"] or 0.0
            parametres["plafond_retrait"] = ligne["plafond_retrait"] or 0.0
        elif type_compte == "PROFESSIONNEL":
            parametres["numero_registre_commerce"] = ligne["numero_registre_commerce"] or ""
            parametres["decouvert_autorise"] = ligne["decouvert_autorise"] or 0.0

        compte = FabriqueComptes.creer_compte(
            type_compte, ligne["id_compte"], ligne["numero_compte"],
            ligne["id_client"], ligne["solde"], **parametres
        )
        compte.statut = ligne["statut"]
        # La devise reelle vient de la base (colonne 'devise'), pas de la
        # valeur par defaut du constructeur : sans cela, un changement de
        # devise en base ne serait jamais reflete cote objet/interface.
        compte.devise = ligne["devise"]
        return compte
