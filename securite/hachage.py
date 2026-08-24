"""
============================================================================
Module : hachage
Description : Fonctions de securite pour le hachage et la verification des
mots de passe utilisateurs, basees sur la bibliotheque bcrypt (algorithme
resistant aux attaques par force brute grace a son cout de calcul reglable).
============================================================================
"""

import bcrypt


def hacher_mot_de_passe(mot_de_passe_clair: str) -> str:
    """
    Hache un mot de passe en clair avec un sel (salt) genere aleatoirement.

    Args:
        mot_de_passe_clair (str) : Le mot de passe saisi par l'utilisateur.

    Returns:
        str : Le hachage bcrypt encode en UTF-8, pret a etre stocke en BDD.
    """
    if not mot_de_passe_clair or not isinstance(mot_de_passe_clair, str):
        raise ValueError("Le mot de passe fourni est invalide ou vide.")

    # Generation d'un sel avec un facteur de cout de 12 (bon compromis
    # securite / performance pour une application academique).
    sel = bcrypt.gensalt(rounds=12)
    hachage_bytes = bcrypt.hashpw(mot_de_passe_clair.encode("utf-8"), sel)
    return hachage_bytes.decode("utf-8")


def verifier_mot_de_passe(mot_de_passe_clair: str, mot_de_passe_hache: str) -> bool:
    """
    Verifie qu'un mot de passe en clair correspond a un hachage stocke.

    Args:
        mot_de_passe_clair (str) : Mot de passe saisi lors de la tentative de connexion.
        mot_de_passe_hache (str) : Hachage bcrypt recupere depuis la base de donnees.

    Returns:
        bool : True si le mot de passe correspond, False sinon.
    """
    if not mot_de_passe_clair or not mot_de_passe_hache:
        return False

    try:
        return bcrypt.checkpw(
            mot_de_passe_clair.encode("utf-8"),
            mot_de_passe_hache.encode("utf-8"),
        )
    except (ValueError, TypeError):
        # Hachage corrompu ou mal forme -> on considere la verification comme echouee
        return False
