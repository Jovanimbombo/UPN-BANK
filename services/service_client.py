"""
============================================================================
Module : service_client
Description : Implementation du pattern REPOSITORY/DAO pour l'entite Client.
Isole toute la logique d'acces aux donnees (SQL) du reste de l'application.
============================================================================
"""

from bdd.connexion import GestionnaireConnexionBDD
from modeles.client import Client
from exceptions.exceptions_bancaires import ClientInexistantException
from journalisation.logger import journaliser_action


class ServiceClient:
    """DAO/Repository pour la gestion des clients bancaires."""

    def __init__(self):
        self._bdd = GestionnaireConnexionBDD.obtenir_instance()

    def creer_client(self, id_utilisateur: int, numero_cni: str, adresse: str = "",
                      telephone: str = "", date_naissance: str = "") -> int:
        """Cree une fiche client associee a un utilisateur existant."""
        # PostgreSQL est strict sur le typage : une chaine vide n'est pas une
        # date valide, on la convertit donc en NULL.
        date_naissance_normalisee = date_naissance if date_naissance else None

        curseur = self._bdd.executer_requete(
            """
            INSERT INTO clients (id_utilisateur, numero_cni, adresse, telephone, date_naissance)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id_client
            """,
            (id_utilisateur, numero_cni, adresse, telephone, date_naissance_normalisee),
        )
        journaliser_action(id_utilisateur, "CREATION_CLIENT", f"CNI : {numero_cni}")
        return curseur.fetchone()["id_client"]

    def obtenir_par_id(self, id_client: int) -> Client:
        lignes = self._bdd.executer_selection(
            "SELECT * FROM clients WHERE id_client = %s", (id_client,)
        )
        if not lignes:
            raise ClientInexistantException(id_client)
        return self.__mapper_ligne_vers_client(lignes[0])

    def obtenir_par_utilisateur(self, id_utilisateur: int) -> Client:
        lignes = self._bdd.executer_selection(
            "SELECT * FROM clients WHERE id_utilisateur = %s", (id_utilisateur,)
        )
        if not lignes:
            raise ClientInexistantException(id_utilisateur)
        return self.__mapper_ligne_vers_client(lignes[0])

    def lister_tous(self) -> list:
        """Retourne la liste complete des clients, avec nom et email associes."""
        lignes = self._bdd.executer_selection(
            """
            SELECT c.*, u.nom_complet, u.email, u.actif
            FROM clients c
            JOIN utilisateurs u ON c.id_utilisateur = u.id_utilisateur
            ORDER BY c.id_client
            """
        )
        return [dict(ligne) for ligne in lignes]

    def mettre_a_jour_coordonnees(self, id_client: int, adresse: str, telephone: str):
        self._bdd.executer_requete(
            "UPDATE clients SET adresse = %s, telephone = %s WHERE id_client = %s",
            (adresse, telephone, id_client),
        )
        journaliser_action(None, "MISE_A_JOUR_CLIENT", f"id_client={id_client}")

    @staticmethod
    def __mapper_ligne_vers_client(ligne) -> Client:
        """Convertit une ligne SQL en objet Client (mapping Repository -> Modele)."""
        return Client(
            id_client=ligne["id_client"],
            id_utilisateur=ligne["id_utilisateur"],
            numero_cni=ligne["numero_cni"],
            adresse=ligne["adresse"] or "",
            telephone=ligne["telephone"] or "",
            date_naissance=ligne["date_naissance"] or "",
        )
