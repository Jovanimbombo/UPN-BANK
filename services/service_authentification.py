"""
============================================================================
Module : service_authentification
Description : Gere la connexion des utilisateurs (verification des
identifiants, hachage bcrypt, journalisation des tentatives) ainsi que le
controle d'acces base sur les roles (RBAC).
============================================================================
"""

from bdd.connexion import GestionnaireConnexionBDD
from securite.hachage import verifier_mot_de_passe, hacher_mot_de_passe
from modeles.utilisateur import Utilisateur, Role
from exceptions.exceptions_bancaires import (
    AuthentificationEchoueeException,
    UtilisateurInactifException,
    AccesRefuseException,
)
from journalisation.logger import journaliser_action, obtenir_logger

logger = obtenir_logger()


class ServiceAuthentification:
    """Service metier gerant l'authentification et les autorisations."""

    def __init__(self):
        self.__bdd = GestionnaireConnexionBDD.obtenir_instance()

    def authentifier(self, nom_utilisateur: str, mot_de_passe: str) -> Utilisateur:
        """
        Verifie les identifiants et retourne l'objet Utilisateur si valide.
        Leve AuthentificationEchoueeException ou UtilisateurInactifException sinon.
        """
        lignes = self.__bdd.executer_selection(
            """
            SELECT u.id_utilisateur, u.nom_utilisateur, u.mot_de_passe_hache,
                   u.nom_complet, u.email, u.actif, r.nom_role
            FROM utilisateurs u
            JOIN roles r ON u.id_role = r.id_role
            WHERE u.nom_utilisateur = %s
            """,
            (nom_utilisateur,),
        )

        if not lignes:
            journaliser_action(None, "CONNEXION_ECHOUEE", f"Utilisateur inconnu : {nom_utilisateur}", "AVERTISSEMENT")
            raise AuthentificationEchoueeException(nom_utilisateur)

        ligne = lignes[0]

        if not verifier_mot_de_passe(mot_de_passe, ligne["mot_de_passe_hache"]):
            journaliser_action(ligne["id_utilisateur"], "CONNEXION_ECHOUEE", "Mot de passe incorrect", "AVERTISSEMENT")
            raise AuthentificationEchoueeException(nom_utilisateur)

        if not ligne["actif"]:
            journaliser_action(ligne["id_utilisateur"], "CONNEXION_REFUSEE", "Compte desactive", "AVERTISSEMENT")
            raise UtilisateurInactifException(nom_utilisateur)

        # Mise a jour de la derniere connexion
        self.__bdd.executer_requete(
            "UPDATE utilisateurs SET derniere_connexion = NOW() WHERE id_utilisateur = %s",
            (ligne["id_utilisateur"],),
        )

        journaliser_action(ligne["id_utilisateur"], "CONNEXION_REUSSIE", f"Role : {ligne['nom_role']}", "INFO")

        return Utilisateur(
            id_utilisateur=ligne["id_utilisateur"],
            nom_utilisateur=ligne["nom_utilisateur"],
            nom_complet=ligne["nom_complet"],
            email=ligne["email"],
            role=Role(ligne["nom_role"]),
            actif=bool(ligne["actif"]),
        )

    def creer_utilisateur(self, nom_utilisateur: str, mot_de_passe: str, nom_complet: str,
                           email: str, role: Role) -> int:
        """Cree un nouvel utilisateur avec mot de passe hache. Reserve aux administrateurs."""
        mot_de_passe_hache = hacher_mot_de_passe(mot_de_passe)

        lignes_role = self.__bdd.executer_selection(
            "SELECT id_role FROM roles WHERE nom_role = %s", (role.value,)
        )
        if not lignes_role:
            raise ValueError(f"Role inconnu : {role.value}")
        id_role = lignes_role[0]["id_role"]

        curseur = self.__bdd.executer_requete(
            """
            INSERT INTO utilisateurs (nom_utilisateur, mot_de_passe_hache, nom_complet, email, id_role)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING id_utilisateur
            """,
            (nom_utilisateur, mot_de_passe_hache, nom_complet, email, id_role),
        )
        return curseur.fetchone()["id_utilisateur"]

    def lister_tous_les_utilisateurs(self) -> list:
        """Retourne la liste complete de tous les utilisateurs enregistres."""
        lignes = self.__bdd.executer_selection(
            """
            SELECT u.id_utilisateur, u.nom_utilisateur, u.nom_complet, u.email, u.actif, 
                   r.nom_role, r.nom_role AS role
            FROM utilisateurs u
            JOIN roles r ON u.id_role = r.id_role
            ORDER BY u.id_utilisateur
            """
        )
        return [dict(ligne) for ligne in lignes]

    def lister_utilisateurs(self) -> list:
        """Alias de compatibilite."""
        return self.lister_tous_les_utilisateurs()

    @staticmethod
    def verifier_autorisation(utilisateur: Utilisateur, roles_autorises: list):
        """
        Verifie que le role de l'utilisateur figure parmi les roles autorises
        pour l'action demandee. Leve AccesRefuseException sinon.
        """
        if utilisateur.role not in roles_autorises:
            raise AccesRefuseException(
                role_requis=" ou ".join(r.value for r in roles_autorises),
                role_actuel=utilisateur.role.value,
            )
