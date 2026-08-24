"""
============================================================================
Module : utilisateur
Description : Classe representant un utilisateur du systeme (Administrateur,
Agent ou Client) avec gestion des roles pour le controle d'acces (RBAC).
============================================================================
"""

from enum import Enum


class Role(Enum):
    """Enumeration des roles disponibles dans le systeme (RBAC)."""
    ADMINISTRATEUR = "ADMINISTRATEUR"
    AGENT = "AGENT"
    CLIENT = "CLIENT"


class Utilisateur:
    """
    Represente un utilisateur authentifie du systeme UPN Bank.
    Encapsulation stricte : tous les attributs sont prives et exposes
    uniquement via des proprietes (@property).
    """

    def __init__(self, id_utilisateur: int, nom_utilisateur: str, nom_complet: str,
                 email: str, role: Role, actif: bool = True):
        self.__id_utilisateur = id_utilisateur
        self.__nom_utilisateur = nom_utilisateur
        self.__nom_complet = nom_complet
        self.__email = email
        self.__role = role
        self.__actif = actif

    # ------------------------------------------------------------------
    # Accesseurs (getters) - lecture seule pour l'identite et le role
    # ------------------------------------------------------------------
    @property
    def id_utilisateur(self) -> int:
        return self.__id_utilisateur

    @property
    def nom_utilisateur(self) -> str:
        return self.__nom_utilisateur

    @property
    def nom_complet(self) -> str:
        return self.__nom_complet

    @property
    def email(self) -> str:
        return self.__email

    @property
    def role(self) -> Role:
        return self.__role

    @property
    def actif(self) -> bool:
        return self.__actif

    # ------------------------------------------------------------------
    # Mutateurs controles (setters) avec validation metier
    # ------------------------------------------------------------------
    @email.setter
    def email(self, nouvel_email: str):
        if "@" not in nouvel_email:
            raise ValueError("Adresse email invalide.")
        self.__email = nouvel_email

    @actif.setter
    def actif(self, valeur: bool):
        self.__actif = bool(valeur)

    # ------------------------------------------------------------------
    # Methodes de controle d'acces base sur les roles
    # ------------------------------------------------------------------
    def est_administrateur(self) -> bool:
        return self.__role == Role.ADMINISTRATEUR

    def est_agent(self) -> bool:
        return self.__role == Role.AGENT

    def est_client(self) -> bool:
        return self.__role == Role.CLIENT

    def __repr__(self) -> str:
        return f"Utilisateur(id={self.__id_utilisateur}, nom='{self.__nom_utilisateur}', role={self.__role.value})"
