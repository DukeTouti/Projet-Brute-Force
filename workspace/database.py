"""
Acces a la base SQLite : creation des tables et fonctions utilitaires.

Deux tables :
  - users    : les comptes (mot de passe hache avec bcrypt, secret 2FA)
  - attempts : le journal de toutes les tentatives de connexion
"""

import sqlite3
import time
import config


def get_connection():
	conn = sqlite3.connect(config.DATABASE)
	conn.row_factory = sqlite3.Row
	return conn


def init_db():
	"""Cree les tables si elles n'existent pas encore."""
	conn = get_connection()
	cur = conn.cursor()
	cur.execute("""
		CREATE TABLE IF NOT EXISTS users (
			id              INTEGER PRIMARY KEY AUTOINCREMENT,
			username        TEXT UNIQUE NOT NULL,
			password_hash   TEXT NOT NULL,
			totp_secret     TEXT,
			note            TEXT
		)
	""")
	cur.execute("""
		CREATE TABLE IF NOT EXISTS attempts (
			id          INTEGER PRIMARY KEY AUTOINCREMENT,
			username    TEXT NOT NULL,
			ip          TEXT,
			success     INTEGER NOT NULL,
			ts          REAL NOT NULL
		)
	""")
	conn.commit()
	conn.close()


def get_user(username):
	conn = get_connection()
	user = conn.execute(
		"SELECT * FROM users WHERE username = ?", (username,)
	).fetchone()
	conn.close()
	return user


def set_totp_secret(username, secret):
	"""Enregistre (ou met a jour) le secret 2FA d'un compte. Pour l'enrolement."""
	conn = get_connection()
	conn.execute(
		"UPDATE users SET totp_secret = ? WHERE username = ?",
		(secret, username),
	)
	conn.commit()
	conn.close()


def log_attempt(username, ip, success):
	"""Enregistre une tentative de connexion dans le journal."""
	conn = get_connection()
	conn.execute(
		"INSERT INTO attempts (username, ip, success, ts) VALUES (?, ?, ?, ?)",
		(username, ip, 1 if success else 0, time.time()),
	)
	conn.commit()
	conn.close()


def count_recent_failures(username, window_seconds):
	"""Compte les echecs recents d'un compte, pour le verrouillage."""
	since = time.time() - window_seconds
	conn = get_connection()
	row = conn.execute(
		"SELECT COUNT(*) AS n FROM attempts "
		"WHERE username = ? AND success = 0 AND ts >= ?",
		(username, since),
	).fetchone()
	conn.close()
	return row["n"]


def last_failure_ts(username, window_seconds):
	"""Horodatage du dernier echec recent (None si aucun), pour le compte a rebours."""
	since = time.time() - window_seconds
	conn = get_connection()
	row = conn.execute(
		"SELECT MAX(ts) AS t FROM attempts "
		"WHERE username = ? AND success = 0 AND ts >= ?",
		(username, since),
	).fetchone()
	conn.close()
	return row["t"]


def recent_attempts(limit=50):
	"""Les dernieres tentatives, pour le tableau de bord."""
	conn = get_connection()
	rows = conn.execute(
		"SELECT username, ip, success, ts FROM attempts "
		"ORDER BY ts DESC LIMIT ?",
		(limit,),
	).fetchall()
	conn.close()
	return [dict(r) for r in rows]


def clear_attempts():
	"""Vide le journal des tentatives. Pratique pour repartir propre en test."""
	conn = get_connection()
	conn.execute("DELETE FROM attempts")
	conn.commit()
	conn.close()
	
	
	

