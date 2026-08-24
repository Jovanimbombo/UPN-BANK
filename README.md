# 🏦 UPN Bank — Système de Gestion Bancaire (MySQL)

Projet de fin de semestre en Programmation Orientée Objet (Python) — Interface Streamlit,
persistance **MySQL / MariaDB distante**.

## Sommaire

1. [Présentation](#présentation)
2. [Architecture](#architecture)
3. [Installation pas à pas](#installation-pas-à-pas)
4. [Lancer l'application](#lancer-lapplication)
5. [Comptes de démonstration](#comptes-de-démonstration)
6. [Scénarios de test par rôle](#scénarios-de-test-par-rôle)
7. [Concepts POO illustrés](#concepts-poo-illustrés)
8. [Dépannage](#dépannage)

---

## Présentation

UPN Bank est une application de gestion bancaire complète développée en Python, illustrant les
concepts avancés de la Programmation Orientée Objet (encapsulation, héritage, polymorphisme,
design patterns), la sécurité (hachage bcrypt, contrôle d'accès par rôle, requêtes paramétrées),
la persistance (base de données **MySQL/MariaDB relationnelle distante**) et une interface
utilisateur moderne avec Streamlit.

## Architecture

```
upn_bank/
├── base_de_donnees.sql        # Script SQL MySQL de création + données de test
├── initialiser_bdd.py         # Initialise la base MySQL avec hachage bcrypt réel
├── config.exemple.py          # Modèle du fichier d'identifiants BDD (à copier en config.py)
├── .gitignore                 # Exclut config.py (identifiants) du dépôt Git
├── app.py                     # Point d'entrée Streamlit (routage par rôle)
├── requirements.txt
├── securite/hachage.py
├── exceptions/exceptions_bancaires.py
├── journalisation/logger.py
├── bdd/connexion.py           # Singleton — connexion MySQL distante
├── modeles/
│   ├── utilisateur.py
│   ├── client.py
│   ├── compte.py              # Héritage + Polymorphisme + Factory
│   └── transaction.py
├── services/                  # Logique métier + DAO/Repository
│   ├── service_authentification.py
│   ├── service_client.py
│   ├── service_compte.py
│   ├── service_transaction.py
│   └── service_rapport.py
└── interfaces/                # Vues Streamlit par rôle
    ├── connexion.py
    ├── dashboard_admin.py
    ├── espace_agent.py
    └── espace_client.py
```

## Installation pas à pas

### Étape 1 — Créer et activer l'environnement virtuel

```bash
cd upn_bank
python3 -m venv venv
source venv/bin/activate          # Windows : venv\Scripts\activate.bat
```

### Étape 2 — Installer les dépendances

```bash
pip install -r requirements.txt
```

Cela installe : `streamlit`, `bcrypt`, `pandas`, `plotly`, `mysql-connector-python`.

### Étape 3 — Préparer le serveur MySQL

Vous avez besoin d'un serveur MySQL ou MariaDB accessible (local pour développer, distant pour la
soutenance/production — voir le *Guide Complet d'Implémentation, Git & Hébergement* fourni
séparément pour des options gratuites comme Railway ou Clever Cloud).

Créez la base de données vide et un utilisateur dédié :

```sql
CREATE DATABASE upn_bank CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'upn_user'@'localhost' IDENTIFIED BY 'VotreMotDePasseSecurise';
GRANT ALL PRIVILEGES ON upn_bank.* TO 'upn_user'@'localhost';
FLUSH PRIVILEGES;
```

> Remplacez `'localhost'` par `'%'` si l'application doit se connecter depuis une autre machine
> que le serveur MySQL lui-même.

### Étape 4 — Configurer les identifiants de connexion

```bash
cp config.exemple.py config.py          # Windows : copy config.exemple.py config.py
```

Éditez `config.py` avec vos vrais identifiants :

```python
CONFIGURATION_BDD = {
    "hote": "localhost",
    "port": 3306,
    "utilisateur": "upn_user",
    "mot_de_passe": "VotreMotDePasseSecurise",
    "nom_base": "upn_bank",
}
```

> ⚠️ **`config.py` ne doit jamais être partagé ni poussé sur Git** (il est exclu par le
> `.gitignore` fourni). Seul `config.exemple.py`, sans vrais identifiants, doit être versionné.

### Étape 5 — Initialiser la base de données

```bash
python initialiser_bdd.py
```

Ce script exécute `base_de_donnees.sql` (création des tables + données de test) puis remplace
les mots de passe placeholder par de **vrais hachages bcrypt** — impossible à faire depuis un
script SQL statique.

### Étape 6 — Démarrer l'application

```bash
streamlit run app.py
```

L'application s'ouvre automatiquement dans votre navigateur à l'adresse `http://localhost:8501`.

---

## Comptes de démonstration

| Rôle            | Identifiant | Mot de passe |
|-----------------|-------------|--------------|
| Administrateur  | `admin`     | `Admin@123`  |
| Agent           | `agent1`    | `Agent@123`  |
| Client          | `client1`   | `Client@123` |
| Client          | `client2`   | `Client@123` |

## Scénarios de test par rôle

### 🛠️ Administrateur (`admin`)
1. Se connecter et consulter l'onglet **Vue d'ensemble** : vérifier le nombre de comptes, le solde
   total et le graphique de répartition par type de compte.
2. Aller dans **Utilisateurs & Clients** et créer un nouvel agent.
3. Aller dans **Journal d'audit** et vérifier que les actions précédentes apparaissent bien
   horodatées.

### 👔 Agent (`agent1`)
1. Créer un nouveau client via l'onglet **Nouveau client**.
2. Ouvrir un compte pour ce client dans **Ouvrir un compte** (tester les 3 types : Courant,
   Épargne, Professionnel).
3. Effectuer un dépôt puis un retrait dans **Opérations** pour ce nouveau compte.

### 👤 Client (`client1`)
1. Consulter le solde de ses comptes (`CC-000001`, `CE-000002`) dans **Mes comptes**.
2. Effectuer un dépôt, puis un retrait dans **Opérations**.
3. Tenter un retrait sur le compte épargne au-delà du plafond de retrait (3000) : vérifier
   l'affichage propre de l'exception `PlafondDepasseException`.
4. Effectuer un virement de `CC-000001` vers `CE-000002` et vérifier la mise à jour des soldes.
5. Télécharger le relevé de compte au format CSV depuis **Relevés & Rapports**.

## Concepts POO illustrés

| Concept | Emplacement |
|---|---|
| Encapsulation | Tous les modèles (`_`/`__` + `@property`) |
| Héritage | `CompteBancaire` → `CompteCourant`/`CompteEpargne`/`CompteProfessionnel` |
| Polymorphisme | `calculer_frais()`, `verifier_retrait_autorise()` redéfinies par sous-classe |
| Classe abstraite | `CompteBancaire(ABC)` avec `@abstractmethod` |
| Pattern Singleton | `bdd/connexion.py` → `GestionnaireConnexionBDD` (connexion MySQL unique) |
| Pattern Factory | `modeles/compte.py` → `FabriqueComptes` |
| Pattern Repository/DAO | `services/service_client.py`, `service_compte.py` |
| Exceptions personnalisées | `exceptions/exceptions_bancaires.py` |
| Sécurité (bcrypt) | `securite/hachage.py` |
| RBAC | `modeles/utilisateur.py` (`Role`) + `ServiceAuthentification.verifier_autorisation()` |
| Logging/Audit | `journalisation/logger.py` + table `journaux_audit` |

---

## Dépannage

| Symptôme | Cause probable | Solution |
|---|---|---|
| `ModuleNotFoundError: No module named 'config'` | `config.py` absent | `cp config.exemple.py config.py` (ou `copy` sous Windows) puis renseignez vos identifiants |
| `ErreurConnexionBDDException: Aucune configuration trouvee` | `config.py` absent ou mal placé | Vérifiez qu'il est bien à la racine du projet, au même niveau que `app.py` |
| `Identifiants MySQL incorrects` | Mauvais utilisateur/mot de passe | Vérifiez `config.py` et les droits accordés (`GRANT ALL...`) |
| `La base de donnees 'upn_bank' n'existe pas` | Base non créée sur le serveur | Exécutez le `CREATE DATABASE` de l'étape 3 |
| `Can't connect to MySQL server on 'hote:3306'` | Serveur MySQL éteint, hôte injoignable, ou pare-feu | Vérifiez que le serveur tourne (`service mysql status` / `service mariadb status`, ou `services.msc` sous Windows) et que le port 3306 est ouvert |
| Connexion `localhost` refusée alors que le serveur tourne | Le serveur écoute uniquement sur `127.0.0.1` et non sur toutes les interfaces | Utilisez `127.0.0.1` explicitement dans `config.py` |
| `Access denied for user 'upn_user'... to database 'upn_bank'` | Le `GRANT ALL PRIVILEGES` n'a pas été appliqué | Reconnectez-vous en root et réexécutez `GRANT ALL PRIVILEGES ON upn_bank.* TO 'upn_user'@'localhost'; FLUSH PRIVILEGES;` |
