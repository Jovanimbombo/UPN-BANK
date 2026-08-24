"""
============================================================================
Module : connexion
Description : Implementation du design pattern SINGLETON pour garantir
qu'une seule instance de connexion a la base de donnees PostgreSQL existe
durant tout le cycle de vie de l'application.

La connexion est distante : les identifiants sont lus, dans cet ordre :
1. st.secrets (Streamlit Community Cloud)
2. DATABASE_URL (variable fournie automatiquement par Render)
3. Variables d'environnement individuelles BDD_HOTE, BDD_PORT, etc.
4. config.py (fichier local pour le developpement)
============================================================================
"""

import os
import threading

import psycopg2
import psycopg2.extras

from exceptions.exceptions_bancaires import ErreurConnexionBDDException
from journalisation.logger import obtenir_logger

logger = obtenir_logger()


def _lire_configuration_bdd():
    """Recupere la configuration BDD sous forme de chaine DSN (URL) ou de dictionnaire."""
    # 1. Streamlit Secrets
    try:
        import streamlit as st
        if hasattr(st, "secrets") and "bdd" in st.secrets:
            return {
                "hote": st.secrets["bdd"]["hote"],
                "port": int(st.secrets["bdd"].get("port", 5432)),
                "utilisateur": st.secrets["bdd"]["utilisateur"],
                "mot_de_passe": st.secrets["bdd"]["mot_de_passe"],
                "nom_base": st.secrets["bdd"]["nom_base"],
            }
    except Exception:
        pass

    # 2. DATABASE_URL (Priorité Render / Heroku)
    url_base = os.environ.get("DATABASE_URL")
    if url_base:
        return url_base  # psycopg2 accepte directement l'URL complète

    # 3. Variables d'environnement individuelles
    if os.environ.get("BDD_HOTE"):
        return {
            "hote": os.environ["BDD_HOTE"],
            "port": int(os.environ.get("BDD_PORT", 5432)),
            "utilisateur": os.environ["BDD_UTILISATEUR"],
            "mot_de_passe": os.environ["BDD_MOT_DE_PASSE"],
            "nom_base": os.environ["BDD_NOM_BASE"],
        }

    # 4. Fallback config.py
    try:
        from config import CONFIGURATION_BDD
        return CONFIGURATION_BDD
    except ImportError as erreur:
        raise ErreurConnexionBDDException(
            "Aucune configuration trouvee. Copiez 'config.exemple.py' vers "
            "'config.py' et renseignez vos identifiants PostgreSQL, ou "
            "definissez DATABASE_URL."
        ) from erreur


class GestionnaireConnexionBDD:
    """
    Singleton thread-safe gerant la connexion unique a la base de donnees
    PostgreSQL distante.
    """

    _instance = None
    _verrou = threading.Lock()

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            with cls._verrou:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._connexion = None
                    cls._instance._initialiser_connexion()
        return cls._instance

    @classmethod
    def obtenir_instance(cls):
        """Point d'acces global unique au Singleton."""
        return cls()

    def _initialiser_connexion(self):
        """Etablit la connexion physique a la base de donnees PostgreSQL distante."""
        configuration = _lire_configuration_bdd()
        try:
            if isinstance(configuration, str):
                # Connexion via DSN/URL complète
                self._connexion = psycopg2.connect(configuration, sslmode="require")
            else:
                # Connexion via dictionnaire de parametres
                hote = configuration.get("hote", "localhost")
                ssl_mode = "prefer" if hote in ("localhost", "127.0.0.1") else "require"
                
                self._connexion = psycopg2.connect(
                    host=hote,
                    port=configuration.get("port", 5432),
                    user=configuration.get("utilisateur"),
                    password=configuration.get("mot_de_passe"),
                    dbname=configuration.get("nom_base"),
                    sslmode=ssl_mode,
                )
            
            self._connexion.autocommit = False
            logger.info("Connexion a la base de donnees PostgreSQL etablie avec succes.")
        except psycopg2.Error as erreur:
            logger.error(f"Echec de connexion a la base de donnees : {erreur}")
            raise ErreurConnexionBDDException(str(erreur))

    def obtenir_connexion(self):
        """Retourne l'objet connexion actif, en le reconnectant si necessaire."""
        if self._connexion is None or self._connexion.closed:
            self._initialiser_connexion()
        return self._connexion

    def executer_requete(self, requete: str, parametres: tuple = ()):
        """Execute une requete parametree (INSERT/UPDATE/DELETE)."""
        connexion = self.obtenir_connexion()
        try:
            curseur = connexion.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            curseur.execute(requete, parametres)
            connexion.commit()
            return curseur
        except psycopg2.Error as erreur:
            connexion.rollback()
            logger.error(f"Erreur lors de l'execution de la requete : {erreur}")
            raise ErreurConnexionBDDException(str(erreur))

    def executer_selection(self, requete: str, parametres: tuple = ()):
        """Execute une requete SELECT parametree et retourne toutes les lignes."""
        connexion = self.obtenir_connexion()
        try:
            curseur = connexion.cursor(cursor_factory=psycopg2.extras.RealDictCursor)
            curseur.execute(requete, parametres)
            return curseur.fetchall()
        except psycopg2.Error as erreur:
            logger.error(f"Erreur lors de la selection : {erreur}")
            raise ErreurConnexionBDDException(str(erreur))

    def fermer_connexion(self):
        """Ferme proprement la connexion."""
        if self._connexion is not None and not self._connexion.closed:
            self._connexion.close()
            self._connexion = None
            logger.info("Connexion a la base de donnees fermee.")