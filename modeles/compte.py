"""
============================================================================
Module : compte
Description : Hierarchie des comptes bancaires. Illustre :
  - L'ENCAPSULATION (attributs proteges/prives + proprietes)
  - L'HERITAGE (CompteCourant, CompteEpargne, CompteProfessionnel heritent
    de CompteBancaire)
  - LE POLYMORPHISME (chaque sous-classe redefinit calculer_frais() et
    verifier_retrait_autorise())
  - Le DESIGN PATTERN FACTORY (FabriqueComptes) pour instancier le bon
    type de compte sans exposer la logique de creation a l'appelant.

Important :
  - Les montants financiers utilisent Decimal et non float.
  - Cela evite les erreurs d'arrondi et les incompatibilites
    Decimal/float lors des operations bancaires.
============================================================================
"""

from abc import ABC, abstractmethod
from decimal import Decimal, InvalidOperation

from exceptions.exceptions_bancaires import (
    SoldeInsuffisantException,
    MontantInvalideException,
    CompteBloqueException,
    PlafondDepasseException,
)


# ============================================================================
# OUTILS POUR LES MONTANTS
# ============================================================================

def convertir_decimal(valeur) -> Decimal:
    """
    Convertit une valeur numerique en Decimal de maniere fiable.

    On utilise Decimal(str(valeur)) plutot que Decimal(valeur)
    afin d'eviter les problemes de precision des float.

    Exemples :
        100.5          -> Decimal("100.5")
        "100.50"       -> Decimal("100.50")
        Decimal("100") -> Decimal("100")
    """
    if isinstance(valeur, Decimal):
        return valeur

    try:
        return Decimal(str(valeur))
    except (InvalidOperation, ValueError, TypeError):
        raise MontantInvalideException(valeur)


def arrondir_montant(valeur) -> Decimal:
    """
    Arrondit un montant financier a deux decimales.
    """
    valeur = convertir_decimal(valeur)
    return valeur.quantize(Decimal("0.01"))


# ============================================================================
# CLASSE ABSTRAITE : COMPTE BANCAIRE
# ============================================================================

class CompteBancaire(ABC):
    """
    Classe de base ABSTRAITE representant un compte bancaire generique.

    Ne peut pas etre instanciee directement.

    Les sous-classes concretes sont :
        - CompteCourant
        - CompteEpargne
        - CompteProfessionnel
    """

    def __init__(
        self,
        id_compte: int,
        numero_compte: str,
        id_client: int,
        solde=Decimal("0.00"),
        devise: str = "CDF",
        statut: str = "ACTIF",
    ):
        # Attributs proteges
        self._id_compte = id_compte
        self._numero_compte = numero_compte
        self._id_client = id_client

        # Tous les montants financiers sont convertis en Decimal
        self._solde = arrondir_montant(solde)

        self._devise = devise
        self._statut = statut

    # ------------------------------------------------------------------
    # Encapsulation : proprietes
    # ------------------------------------------------------------------

    @property
    def id_compte(self) -> int:
        return self._id_compte

    @property
    def numero_compte(self) -> str:
        return self._numero_compte

    @property
    def id_client(self) -> int:
        return self._id_client

    @property
    def solde(self) -> Decimal:
        return self._solde

    @property
    def devise(self) -> str:
        return self._devise

    @property
    def statut(self) -> str:
        return self._statut

    @statut.setter
    def statut(self, nouveau_statut: str):
        if nouveau_statut not in ("ACTIF", "BLOQUE", "FERME"):
            raise ValueError("Statut de compte invalide.")

        self._statut = nouveau_statut

    # ------------------------------------------------------------------
    # Verification du statut
    # ------------------------------------------------------------------

    def _verifier_compte_actif(self):
        """
        Verification commune :
        le compte doit etre actif pour toute operation.
        """

        if self._statut != "ACTIF":
            raise CompteBloqueException(
                self._numero_compte,
                self._statut
            )

    # ------------------------------------------------------------------
    # Operations bancaires communes
    # ------------------------------------------------------------------

    def deposer(self, montant) -> Decimal:
        """
        Depose un montant sur le compte.

        Le montant est converti en Decimal avant toute operation.
        """

        montant = arrondir_montant(montant)

        if montant <= Decimal("0.00"):
            raise MontantInvalideException(montant)

        self._verifier_compte_actif()

        self._solde += montant

        return self._solde

    def retirer(self, montant) -> Decimal:
        """
        Retire un montant du compte.

        La verification de l'autorisation du retrait est polymorphe :
        chaque sous-classe applique ses propres regles.
        """

        montant = arrondir_montant(montant)

        if montant <= Decimal("0.00"):
            raise MontantInvalideException(montant)

        self._verifier_compte_actif()

        self.verifier_retrait_autorise(montant)

        self._solde -= montant

        return self._solde

    # ------------------------------------------------------------------
    # Methodes abstraites
    # ------------------------------------------------------------------

    @abstractmethod
    def verifier_retrait_autorise(self, montant):
        """
        Verifie si le retrait est autorise selon le type de compte.
        """
        raise NotImplementedError

    @abstractmethod
    def calculer_frais(self) -> Decimal:
        """
        Calcule les frais/agios/interets propres au type de compte.
        """
        raise NotImplementedError

    @abstractmethod
    def type_compte(self) -> str:
        """
        Retourne le libelle du type de compte.
        """
        raise NotImplementedError

    # ------------------------------------------------------------------
    # Representation
    # ------------------------------------------------------------------

    def __repr__(self) -> str:
        return (
            f"{self.type_compte()}("
            f"numero='{self._numero_compte}', "
            f"solde={self._solde:.2f} {self._devise})"
        )


# ============================================================================
# COMPTE COURANT
# ============================================================================

class CompteCourant(CompteBancaire):
    """
    Compte courant :

      - autorise un decouvert ;
      - applique des frais fixes de tenue de compte.
    """

    FRAIS_TENUE_COMPTE = Decimal("15.00")

    def __init__(
        self,
        id_compte: int,
        numero_compte: str,
        id_client: int,
        solde=Decimal("0.00"),
        devise: str = "CDF",
        statut: str = "ACTIF",
        decouvert_autorise=Decimal("0.00"),
    ):
        super().__init__(
            id_compte,
            numero_compte,
            id_client,
            solde,
            devise,
            statut
        )

        self.__decouvert_autorise = arrondir_montant(
            decouvert_autorise
        )

    @property
    def decouvert_autorise(self) -> Decimal:
        return self.__decouvert_autorise

    def verifier_retrait_autorise(self, montant):
        """
        Le solde peut devenir negatif jusqu'au montant
        du decouvert autorise.
        """

        montant = arrondir_montant(montant)

        solde_minimum = -self.__decouvert_autorise

        if self._solde - montant < solde_minimum:
            montant_disponible = (
                self._solde + self.__decouvert_autorise
            )

            raise SoldeInsuffisantException(
                montant_disponible,
                montant
            )

    def calculer_frais(self) -> Decimal:
        """
        Frais fixes de tenue de compte.
        """

        return self.FRAIS_TENUE_COMPTE

    def type_compte(self) -> str:
        return "CompteCourant"


# ============================================================================
# COMPTE EPARGNE
# ============================================================================

class CompteEpargne(CompteBancaire):
    """
    Compte epargne :

      - aucun decouvert autorise ;
      - plafond de retrait par operation ;
      - genere des interets.
    """

    def __init__(
        self,
        id_compte: int,
        numero_compte: str,
        id_client: int,
        solde=Decimal("0.00"),
        devise: str = "CDF",
        statut: str = "ACTIF",
        taux_interet=Decimal("0.03"),
        plafond_retrait=Decimal("3000.00"),
    ):
        super().__init__(
            id_compte,
            numero_compte,
            id_client,
            solde,
            devise,
            statut
        )

        self.__taux_interet = convertir_decimal(taux_interet)

        self.__plafond_retrait = arrondir_montant(
            plafond_retrait
        )

    @property
    def taux_interet(self) -> Decimal:
        return self.__taux_interet

    @property
    def plafond_retrait(self) -> Decimal:
        return self.__plafond_retrait

    def verifier_retrait_autorise(self, montant):
        """
        Aucun decouvert n'est autorise.

        Le montant doit :
          1. respecter le plafond de retrait ;
          2. etre inferieur ou egal au solde disponible.
        """

        montant = arrondir_montant(montant)

        if montant > self.__plafond_retrait:
            raise PlafondDepasseException(
                self.__plafond_retrait,
                montant
            )

        if montant > self._solde:
            raise SoldeInsuffisantException(
                self._solde,
                montant
            )

    def calculer_frais(self) -> Decimal:
        """
        Calcule les interets generes.

        Exemple :
            solde = 10 000
            taux = 0.03

            interets = 300
        """

        interets = self._solde * self.__taux_interet

        return arrondir_montant(interets)

    def type_compte(self) -> str:
        return "CompteEpargne"


# ============================================================================
# COMPTE PROFESSIONNEL
# ============================================================================

class CompteProfessionnel(CompteBancaire):
    """
    Compte professionnel :

      - reserve aux entreprises ;
      - decouvert plus eleve ;
      - frais de gestion proportionnels au solde ;
      - frais plafonnes a 500.
    """

    TAUX_FRAIS_GESTION = Decimal("0.001")

    def __init__(
        self,
        id_compte: int,
        numero_compte: str,
        id_client: int,
        solde=Decimal("0.00"),
        devise: str = "CDF",
        statut: str = "ACTIF",
        numero_registre_commerce: str = "",
        decouvert_autorise=Decimal("10000.00"),
    ):
        super().__init__(
            id_compte,
            numero_compte,
            id_client,
            solde,
            devise,
            statut
        )

        self.__numero_registre_commerce = (
            numero_registre_commerce
        )

        self.__decouvert_autorise = arrondir_montant(
            decouvert_autorise
        )

    @property
    def numero_registre_commerce(self) -> str:
        return self.__numero_registre_commerce

    @property
    def decouvert_autorise(self) -> Decimal:
        return self.__decouvert_autorise

    def verifier_retrait_autorise(self, montant):
        """
        Le compte professionnel peut utiliser son decouvert
        jusqu'a la limite autorisee.
        """

        montant = arrondir_montant(montant)

        solde_minimum = -self.__decouvert_autorise

        if self._solde - montant < solde_minimum:
            montant_disponible = (
                self._solde + self.__decouvert_autorise
            )

            raise SoldeInsuffisantException(
                montant_disponible,
                montant
            )

    def calculer_frais(self) -> Decimal:
        """
        Calcule les frais de gestion.

        Taux :
            0.1 % du solde

        Plafond :
            500
        """

        frais = (
            self._solde * self.TAUX_FRAIS_GESTION
        )

        frais = arrondir_montant(frais)

        return min(
            frais,
            Decimal("500.00")
        )

    def type_compte(self) -> str:
        return "CompteProfessionnel"


# ============================================================================
# DESIGN PATTERN : FACTORY
# ============================================================================

class FabriqueComptes:
    """
    Fabrique responsable de la creation du bon type de compte bancaire.

    L'appelant indique simplement :

        'COURANT'
        'EPARGNE'
        'PROFESSIONNEL'

    et la fabrique instancie automatiquement la classe correspondante.
    """

    @staticmethod
    def creer_compte(
        type_compte: str,
        id_compte: int,
        numero_compte: str,
        id_client: int,
        solde=Decimal("0.00"),
        **parametres_specifiques
    ) -> CompteBancaire:
        """
        Instancie dynamiquement la sous-classe appropriee.

        Args:
            type_compte :
                'COURANT',
                'EPARGNE',
                'PROFESSIONNEL'

            parametres_specifiques :
                - decouvert_autorise
                - taux_interet
                - plafond_retrait
                - numero_registre_commerce
        """

        type_compte = type_compte.upper()

        # --------------------------------------------------------------
        # COMPTE COURANT
        # --------------------------------------------------------------

        if type_compte == "COURANT":

            return CompteCourant(
                id_compte,
                numero_compte,
                id_client,
                solde,
                decouvert_autorise=parametres_specifiques.get(
                    "decouvert_autorise",
                    Decimal("2000.00")
                ),
            )

        # --------------------------------------------------------------
        # COMPTE EPARGNE
        # --------------------------------------------------------------

        elif type_compte == "EPARGNE":

            return CompteEpargne(
                id_compte,
                numero_compte,
                id_client,
                solde,
                taux_interet=parametres_specifiques.get(
                    "taux_interet",
                    Decimal("0.03")
                ),
                plafond_retrait=parametres_specifiques.get(
                    "plafond_retrait",
                    Decimal("3000.00")
                ),
            )

        # --------------------------------------------------------------
        # COMPTE PROFESSIONNEL
        # --------------------------------------------------------------

        elif type_compte == "PROFESSIONNEL":

            return CompteProfessionnel(
                id_compte,
                numero_compte,
                id_client,
                solde,
                numero_registre_commerce=parametres_specifiques.get(
                    "numero_registre_commerce",
                    ""
                ),
                decouvert_autorise=parametres_specifiques.get(
                    "decouvert_autorise",
                    Decimal("10000.00")
                ),
            )

        # --------------------------------------------------------------
        # TYPE INCONNU
        # --------------------------------------------------------------

        else:

            raise ValueError(
                f"Type de compte inconnu : '{type_compte}'."
            )