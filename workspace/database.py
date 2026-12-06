"""
Accès à la base SQLite : création des tables et fonctions utilitaires.

Deux tables :
  - users    : les comptes (mot de passe haché avec bcrypt, secret 2FA)
  - attempts : le journal de toutes les tentatives de connexion
"""

import sqlite3
import time
import config


def get_connection():
	conn = sqlite3.connect(config.DATABASE)
	conn.row_factory = sqlite3.Row  # accès aux colonnes par leur nom
	return conn


def init_db():
	"""Crée les tables si elles n'existent pas encore."""
	conn = get_connection()
	cur = conn.cursor()
	cur.execute(""" CREATE TABLE IF NOT EXISTS users (
					id              INTEGER PRIMARY KEY AUTOINCREMENT,
					username        TEXT UNIQUE NOT NULL,
					password_hash   TEXT NOT NULL,
					totp_secret     TEXT,            -- secret 2FA, rempli plus tard
					note            TEXT             -- "faible" / "robuste", pour la démo
		    )""")

	cur.execute(""" CREATE TABLE IF NOT EXISTS attempts (
					id          INTEGER PRIMARY KEY AUTOINCREMENT,
					username    TEXT NOT NULL,
					ip          TEXT,
					success     INTEGER NOT NULL,    -- 0 = échec, 1 = succès
					ts          REAL NOT NULL        -- horodatage (time.time())
		   )""")
		   
	conn.commit()
	conn.close()


def get_user(username):
	conn = get_connection()
	user = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
	
	conn.close()
	return user


def log_attempt(username, ip, success):
	"""Enregistre une tentative de connexion dans le journal."""
	conn = get_connection()
	conn.execute("INSERT INTO attempts (username, ip, success, ts) VALUES (?, ?, ?, ?)", (username, ip, 1 if success else 0, time.time()),)
	
	conn.commit()
	conn.close()


def count_recent_failures(username, window_seconds):
	"""Compte les échecs récents d'un compte, pour le verrouillage."""
	since = time.time() - window_seconds
	conn = get_connection()
	row = conn.execute("SELECT COUNT(*) AS n FROM attempts WHERE username = ? AND success = 0 AND ts >= ?", (username, since),).fetchone()
	
	conn.close()
	return row["n"]


def recent_attempts(limit=50):
	"""Les dernières tentatives, pour le tableau de bord (Membre 2)."""
	conn = get_connection()
	rows = conn.execute("SELECT username, ip, success, ts FROM attempts ORDER BY ts DESC LIMIT ?", (limit,),).fetchall()
	
	conn.close()
	return [dict(r) for r in rows]
	
	
	
	
	
	
