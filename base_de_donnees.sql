-- ============================================================================
-- UPN BANK - SCRIPT DE CREATION DE LA BASE DE DONNEES (PostgreSQL)
-- ============================================================================
-- A executer avec : psql -h HOTE -U UTILISATEUR -d upn_bank -f base_de_donnees.sql
-- (la base 'upn_bank' doit deja exister)
-- ============================================================================

DROP TABLE IF EXISTS journaux_audit CASCADE;
DROP TABLE IF EXISTS transactions CASCADE;
DROP TABLE IF EXISTS comptes CASCADE;
DROP TABLE IF EXISTS clients CASCADE;
DROP TABLE IF EXISTS utilisateurs CASCADE;
DROP TABLE IF EXISTS roles CASCADE;

-- ----------------------------------------------------------------------------
-- TABLE : roles
-- ----------------------------------------------------------------------------
CREATE TABLE roles (
    id_role     SERIAL PRIMARY KEY,
    nom_role    VARCHAR(50) NOT NULL UNIQUE,
    description VARCHAR(255)
);

-- ----------------------------------------------------------------------------
-- TABLE : utilisateurs
-- ----------------------------------------------------------------------------
CREATE TABLE utilisateurs (
    id_utilisateur      SERIAL PRIMARY KEY,
    nom_utilisateur     VARCHAR(100) NOT NULL UNIQUE,
    mot_de_passe_hache  VARCHAR(255) NOT NULL,
    nom_complet         VARCHAR(150) NOT NULL,
    email               VARCHAR(150) NOT NULL UNIQUE,
    id_role             INT NOT NULL REFERENCES roles(id_role),
    actif               BOOLEAN NOT NULL DEFAULT TRUE,
    date_creation       TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    derniere_connexion  TIMESTAMP NULL
);

-- ----------------------------------------------------------------------------
-- TABLE : clients
-- ----------------------------------------------------------------------------
CREATE TABLE clients (
    id_client        SERIAL PRIMARY KEY,
    id_utilisateur   INT NOT NULL UNIQUE REFERENCES utilisateurs(id_utilisateur),
    numero_cni       VARCHAR(50) NOT NULL UNIQUE,
    adresse          VARCHAR(255),
    telephone        VARCHAR(30),
    date_naissance   DATE NULL,
    date_inscription TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ----------------------------------------------------------------------------
-- TABLE : comptes
-- ----------------------------------------------------------------------------
CREATE TABLE comptes (
    id_compte        SERIAL PRIMARY KEY,
    numero_compte    VARCHAR(30) NOT NULL UNIQUE,
    id_client        INT NOT NULL REFERENCES clients(id_client),
    type_compte      VARCHAR(20) NOT NULL CHECK (type_compte IN ('COURANT','EPARGNE','PROFESSIONNEL')),
    solde            NUMERIC(15,2) NOT NULL DEFAULT 0,
    devise           VARCHAR(5) NOT NULL DEFAULT 'CDF',
    decouvert_autorise NUMERIC(15,2) DEFAULT 0,
    taux_interet        NUMERIC(6,4) DEFAULT 0,
    plafond_retrait      NUMERIC(15,2) DEFAULT 0,
    numero_registre_commerce VARCHAR(50),
    statut           VARCHAR(20) NOT NULL DEFAULT 'ACTIF' CHECK (statut IN ('ACTIF','BLOQUE','FERME')),
    date_ouverture   TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ----------------------------------------------------------------------------
-- TABLE : transactions
-- ----------------------------------------------------------------------------
CREATE TABLE transactions (
    id_transaction     SERIAL PRIMARY KEY,
    id_compte          INT NOT NULL REFERENCES comptes(id_compte),
    id_compte_destinataire INT NULL REFERENCES comptes(id_compte),
    type_operation     VARCHAR(20) NOT NULL CHECK (type_operation IN
        ('DEPOT','RETRAIT','VIREMENT_EMIS','VIREMENT_RECU','FRAIS','INTERET')),
    montant            NUMERIC(15,2) NOT NULL,
    solde_apres        NUMERIC(15,2) NOT NULL,
    description        VARCHAR(255),
    date_operation     TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ----------------------------------------------------------------------------
-- TABLE : journaux_audit
-- ----------------------------------------------------------------------------
CREATE TABLE journaux_audit (
    id_journal       SERIAL PRIMARY KEY,
    id_utilisateur   INT NULL REFERENCES utilisateurs(id_utilisateur),
    action           VARCHAR(100) NOT NULL,
    details          VARCHAR(500),
    niveau           VARCHAR(20) NOT NULL DEFAULT 'INFO',
    adresse_ip       VARCHAR(50),
    date_action      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ============================================================================
-- DONNEES INITIALES DE TEST
-- ============================================================================

INSERT INTO roles (nom_role, description) VALUES
('ADMINISTRATEUR', 'Acces complet a la gestion du systeme'),
('AGENT',          'Gestion des clients et des operations courantes'),
('CLIENT',         'Acces a son propre espace bancaire');

-- Les mots de passe sont regeneres en bcrypt par initialiser_bdd.py :
--   admin -> Admin@123 | agent1 -> Agent@123 | client1/client2 -> Client@123
INSERT INTO utilisateurs (nom_utilisateur, mot_de_passe_hache, nom_complet, email, id_role) VALUES
('admin',   'PLACEHOLDER_REGENERE_PAR_INIT_PY', 'Youssef El Admin',  'admin@upnbank.ma',   1),
('agent1',  'PLACEHOLDER_REGENERE_PAR_INIT_PY', 'Salma Bennani',     'agent1@upnbank.ma',  2),
('client1', 'PLACEHOLDER_REGENERE_PAR_INIT_PY', 'Karim Idrissi',     'karim.idrissi@mail.ma', 3),
('client2', 'PLACEHOLDER_REGENERE_PAR_INIT_PY', 'Amina Fassi',       'amina.fassi@mail.ma',   3);

INSERT INTO clients (id_utilisateur, numero_cni, adresse, telephone, date_naissance) VALUES
(3, 'AB123456', '12 Rue Ibn Sina, Rabat',   '0612345678', '1995-03-14'),
(4, 'CD654321', '45 Avenue Hassan II, Fes', '0698765432', '1998-07-22');

INSERT INTO comptes (numero_compte, id_client, type_compte, solde, decouvert_autorise) VALUES
('CC-000001', 1, 'COURANT', 5000.00, 2000.00);

INSERT INTO comptes (numero_compte, id_client, type_compte, solde, taux_interet, plafond_retrait) VALUES
('CE-000002', 1, 'EPARGNE', 15000.00, 0.03, 3000.00);

INSERT INTO comptes (numero_compte, id_client, type_compte, solde, numero_registre_commerce) VALUES
('CP-000003', 2, 'PROFESSIONNEL', 50000.00, 'RC-45781-FES');

INSERT INTO transactions (id_compte, type_operation, montant, solde_apres, description) VALUES
(1, 'DEPOT',   5000.00,  5000.00, 'Depot initial a l ouverture du compte'),
(2, 'DEPOT',   15000.00, 15000.00, 'Depot initial a l ouverture du compte'),
(3, 'DEPOT',   50000.00, 50000.00, 'Depot initial a l ouverture du compte');

INSERT INTO journaux_audit (id_utilisateur, action, details, niveau) VALUES
(1, 'INITIALISATION_BDD', 'Creation de la base de donnees PostgreSQL et insertion des donnees de test', 'INFO');

-- ============================================================================
-- FIN DU SCRIPT
-- ============================================================================
