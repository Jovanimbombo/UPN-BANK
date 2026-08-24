"""
============================================================================
Script : initialiser_bdd.py
Description : Execute 'base_de_donnees.sql' sur la base PostgreSQL distante
configuree dans 'config.py' (ou via DATABASE_URL / variables d'environnement),
puis remplace les mots de passe placeholder par de VRAIS hachages bcrypt.

Utilisation :
    python initialiser_bdd.py
============================================================================
"""

import os
import psycopg2

from bdd.connexion import _lire_configuration_bdd
from securite.hachage import hacher_mot_de_passe

CHEMIN_SCRIPT_SQL = os.path.join(os.path.dirname(__file__), "base_de_donnees.sql")

MOTS_DE_PASSE_DEMO = {
    "admin": "Admin@123",
    "agent1": "Agent@123",
    "client1": "Client@123",
    "client2": "Client@123",
}


def initialiser():
    # 1. Vérification si DATABASE_URL existe dans les variables d'environnement
    db_url = os.getenv("DATABASE_URL")

    if db_url:
        # Correction automatique du schéma si Render fournit 'postgres://' au lieu de 'postgresql://'
        if db_url.startswith("postgres://"):
            db_url = db_url.replace("postgres://", "postgresql://", 1)

        # Ajout du paramètre sslmode directement dans la requête URL si absent
        if "sslmode=" not in db_url:
            separateur = "&" if "?" in db_url else "?"
            db_url = f"{db_url}{separateur}sslmode=require"

        # Connexion via l'URL nettoyée
        connexion = psycopg2.connect(db_url)
    else:
        # Fallback sur la méthode d'origine via _lire_configuration_bdd()
        configuration = _lire_configuration_bdd()
        connexion = psycopg2.connect(
            host=configuration["hote"],
            port=configuration["port"],
            user=configuration["utilisateur"],
            password=configuration["mot_de_passe"],
            dbname=configuration["nom_base"],
            sslmode="require" if configuration["hote"] not in ("localhost", "127.0.0.1") else "prefer",
        )

    curseur = connexion.cursor()

    with open(CHEMIN_SCRIPT_SQL, "r", encoding="utf-8") as fichier_sql:
        script_sql = fichier_sql.read()

    curseur.execute(script_sql)
    connexion.commit()
    print("Script SQL execute : structure et donnees de test creees.")

    for nom_utilisateur, mot_de_passe_clair in MOTS_DE_PASSE_DEMO.items():
        hachage = hacher_mot_de_passe(mot_de_passe_clair)
        curseur.execute(
            "UPDATE utilisateurs SET mot_de_passe_hache = %s WHERE nom_utilisateur = %s",
            (hachage, nom_utilisateur),
        )
    connexion.commit()

    curseur.close()
    connexion.close()

    print("Mots de passe de demonstration haches avec bcrypt.")
    print("Base de donnees PostgreSQL 'upn_bank' initialisee avec succes.")
    print("\nComptes de demonstration :")
    for nom_utilisateur, mot_de_passe_clair in MOTS_DE_PASSE_DEMO.items():
        print(f"  - {nom_utilisateur} / {mot_de_passe_clair}")


if __name__ == "__main__":
    initialiser()