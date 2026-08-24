"""
============================================================================
Module : transaction
Description : Classe representant une operation financiere effectuee sur
un compte (depot, retrait, virement, frais, interet).
============================================================================
"""

from enum import Enum


class TypeOperation(Enum):
    DEPOT = "DEPOT"
    RETRAIT = "RETRAIT"
    VIREMENT_EMIS = "VIREMENT_EMIS"
    VIREMENT_RECU = "VIREMENT_RECU"
    FRAIS = "FRAIS"
    INTERET = "INTERET"


class Transaction:
    """Represente une operation financiere historisee sur un compte."""

    def __init__(self, id_transaction: int, id_compte: int, type_operation: TypeOperation,
                 montant: float, solde_apres: float, description: str = "",
                 date_operation: str = "", id_compte_destinataire: int = None):
        self.__id_transaction = id_transaction
        self.__id_compte = id_compte
        self.__id_compte_destinataire = id_compte_destinataire
        self.__type_operation = type_operation
        self.__montant = montant
        self.__solde_apres = solde_apres
        self.__description = description
        self.__date_operation = date_operation

    @property
    def id_transaction(self) -> int:
        return self.__id_transaction

    @property
    def id_compte(self) -> int:
        return self.__id_compte

    @property
    def id_compte_destinataire(self):
        return self.__id_compte_destinataire

    @property
    def type_operation(self) -> TypeOperation:
        return self.__type_operation

    @property
    def montant(self) -> float:
        return self.__montant

    @property
    def solde_apres(self) -> float:
        return self.__solde_apres

    @property
    def description(self) -> str:
        return self.__description

    @property
    def date_operation(self) -> str:
        return self.__date_operation

    def __repr__(self) -> str:
        return (f"Transaction(id={self.__id_transaction}, type={self.__type_operation.value}, "
                f"montant={self.__montant:.2f}, date='{self.__date_operation}')")
