"""
============================================================================
Module : logger
Description : Configuration centralisee du module 'logging' de Python pour
assurer la tracabilite technique (fichier journal.log) ainsi qu'une fonction
d'audit metier qui enregistre les actions sensibles dans la table
'journaux_audit' de la base de donnees.
============================================================================
"""

import logging
import os

# ----------------------------------------------------------------------------
# Configuration du logger technique (fichier + console)
# ----------------------------------------------------------------------------

DOSSIER_LOGS = os.path.join(os.path.dirname(os.path.dirname(__file__)), "logs")
os.makedirs(DOSSIER_LOGS, exist_ok=True)
CHEMIN_FICHIER_LOG = os.path.join(DOSSIER_LOGS, "journal.log")

logger_upn_bank = logging.getLogger("upn_bank")
logger_upn_bank.setLevel(logging.INFO)

if not logger_upn_bank.handlers:
    formatteur = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s"
    )

    gestionnaire_fichier = logging.FileHandler(CHEMIN_FICHIER_LOG, encoding="utf-8")
    gestionnaire_fichier.setFormatter(formatteur)
    logger_upn_bank.addHandler(gestionnaire_fichier)

    gestionnaire_console = logging.StreamHandler()
    gestionnaire_console.setFormatter(formatteur)
    logger_upn_bank.addHandler(gestionnaire_console)


def obtenir_logger() -> logging.Logger:
    """Retourne l'instance unique du logger applicatif UPN Bank."""
    return logger_upn_bank


# ----------------------------------------------------------------------------
# Journalisation d'audit metier (persistee en base de donnees)
# ----------------------------------------------------------------------------

def journaliser_action(id_utilisateur, action: str, details: str = "", niveau: str = "INFO"):
    """
    Enregistre une action sensible a la fois dans le fichier de log technique
    et dans la table 'journaux_audit' de la base de donnees.

    Args:
        id_utilisateur (int | None) : Identifiant de l'utilisateur a l'origine de l'action.
        action (str) : Nom court de l'action (ex: 'CONNEXION_REUSSIE', 'RETRAIT').
        details (str) : Details complementaires (ex: montant, numero de compte).
        niveau (str) : 'INFO', 'AVERTISSEMENT' ou 'ERREUR'.
    """
    # Import local pour eviter une dependance circulaire avec bdd.connexion
    from bdd.connexion import GestionnaireConnexionBDD

    logger_upn_bank.log(
        logging.INFO if niveau == "INFO" else logging.WARNING if niveau == "AVERTISSEMENT" else logging.ERROR,
        f"[{action}] utilisateur={id_utilisateur} | {details}",
    )

    try:
        connexion = GestionnaireConnexionBDD.obtenir_instance().obtenir_connexion()
        curseur = connexion.cursor()
        curseur.execute(
            """
            INSERT INTO journaux_audit (id_utilisateur, action, details, niveau)
            VALUES (%s, %s, %s, %s)
            """,
            (id_utilisateur, action, details, niveau),
        )
        connexion.commit()
    except Exception as erreur:
        # On ne bloque jamais l'application si la journalisation BDD echoue :
        # on trace uniquement l'incident dans le fichier de log.
        logger_upn_bank.error(f"Echec de journalisation en base de donnees : {erreur}")
