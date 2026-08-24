"""
============================================================================
Module : exceptions_bancaires
Description : Hierarchie d'exceptions personnalisees du domaine bancaire.
Toutes les exceptions metier heritent de ExceptionBancaireBase afin de
permettre une capture generique ou specifique selon le besoin.
============================================================================
"""


class ExceptionBancaireBase(Exception):
    """
    Exception racine de toutes les exceptions metier de UPN Bank.
    Permet de capturer TOUTE erreur liee au domaine bancaire avec un
    seul bloc 'except ExceptionBancaireBase'.
    """

    def __init__(self, message: str = "Une erreur bancaire est survenue."):
        self.message = message
        super().__init__(self.message)


# ----------------------------------------------------------------------------
# Exceptions liees aux comptes et aux operations financieres
# ----------------------------------------------------------------------------

class SoldeInsuffisantException(ExceptionBancaireBase):
    """Levee lorsqu'une operation de retrait/virement depasse le solde disponible."""

    def __init__(self, solde_disponible: float, montant_demande: float):
        message = (
            f"Solde insuffisant : solde disponible {solde_disponible:.2f}, "
            f"montant demande {montant_demande:.2f}."
        )
        self.solde_disponible = solde_disponible
        self.montant_demande = montant_demande
        super().__init__(message)


class CompteInexistantException(ExceptionBancaireBase):
    """Levee lorsqu'un compte bancaire recherche n'existe pas en base."""

    def __init__(self, identifiant_compte):
        message = f"Aucun compte trouve pour l'identifiant : {identifiant_compte}."
        self.identifiant_compte = identifiant_compte
        super().__init__(message)


class CompteBloqueException(ExceptionBancaireBase):
    """Levee lorsqu'une operation est tentee sur un compte bloque ou ferme."""

    def __init__(self, numero_compte: str, statut: str):
        message = f"Le compte {numero_compte} est '{statut}' et ne peut pas etre utilise."
        super().__init__(message)


class MontantInvalideException(ExceptionBancaireBase):
    """Levee lorsqu'un montant fourni est negatif, nul ou mal forme."""

    def __init__(self, montant):
        message = f"Le montant fourni est invalide : {montant}."
        super().__init__(message)


class PlafondDepasseException(ExceptionBancaireBase):
    """Levee lorsqu'un retrait depasse le plafond autorise (ex: compte epargne)."""

    def __init__(self, plafond: float, montant_demande: float):
        message = f"Plafond de retrait depasse : plafond {plafond:.2f}, demande {montant_demande:.2f}."
        super().__init__(message)


# ----------------------------------------------------------------------------
# Exceptions liees a l'authentification et aux droits d'acces
# ----------------------------------------------------------------------------

class AuthentificationEchoueeException(ExceptionBancaireBase):
    """Levee lorsque les identifiants de connexion sont incorrects."""

    def __init__(self, nom_utilisateur: str):
        message = f"Echec d'authentification pour l'utilisateur '{nom_utilisateur}'."
        super().__init__(message)


class UtilisateurInactifException(ExceptionBancaireBase):
    """Levee lorsqu'un utilisateur desactive tente de se connecter."""

    def __init__(self, nom_utilisateur: str):
        message = f"Le compte utilisateur '{nom_utilisateur}' est desactive."
        super().__init__(message)


class AccesRefuseException(ExceptionBancaireBase):
    """Levee lorsqu'un utilisateur tente une action hors de son role autorise."""

    def __init__(self, role_requis: str, role_actuel: str):
        message = f"Acces refuse : role requis '{role_requis}', role actuel '{role_actuel}'."
        super().__init__(message)


# ----------------------------------------------------------------------------
# Exceptions liees a la base de donnees
# ----------------------------------------------------------------------------

class ErreurConnexionBDDException(ExceptionBancaireBase):
    """Levee lorsque la connexion a la base de donnees echoue."""

    def __init__(self, details: str = ""):
        message = f"Erreur de connexion a la base de donnees. {details}"
        super().__init__(message)


class ClientInexistantException(ExceptionBancaireBase):
    """Levee lorsqu'un client recherche n'existe pas en base."""

    def __init__(self, identifiant_client):
        message = f"Aucun client trouve pour l'identifiant : {identifiant_client}."
        super().__init__(message)
