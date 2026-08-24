"""
============================================================================
Module : client
Description : Classe representant un client de la banque, associee a un
Utilisateur (relation 1-1) et pouvant posseder plusieurs comptes bancaires.
============================================================================
"""


class Client:
    """Represente un client titulaire de comptes bancaires."""

    def __init__(self, id_client: int, id_utilisateur: int, numero_cni: str,
                 adresse: str = "", telephone: str = "", date_naissance: str = ""):
        self.__id_client = id_client
        self.__id_utilisateur = id_utilisateur
        self.__numero_cni = numero_cni
        self.__adresse = adresse
        self.__telephone = telephone
        self.__date_naissance = date_naissance

    @property
    def id_client(self) -> int:
        return self.__id_client

    @property
    def id_utilisateur(self) -> int:
        return self.__id_utilisateur

    @property
    def numero_cni(self) -> str:
        return self.__numero_cni

    @property
    def adresse(self) -> str:
        return self.__adresse

    @adresse.setter
    def adresse(self, nouvelle_adresse: str):
        self.__adresse = nouvelle_adresse

    @property
    def telephone(self) -> str:
        return self.__telephone

    @telephone.setter
    def telephone(self, nouveau_telephone: str):
        if nouveau_telephone and not nouveau_telephone.replace("+", "").isdigit():
            raise ValueError("Numero de telephone invalide.")
        self.__telephone = nouveau_telephone

    @property
    def date_naissance(self) -> str:
        return self.__date_naissance

    def __repr__(self) -> str:
        return f"Client(id={self.__id_client}, cni='{self.__numero_cni}')"
