"""
Ce script crée la base de données et y insère des comptes pour tester.

PS : ces comptes sont des exemples en attendant le vrai jeu de test
préparé par ELKHADRAJ Yahia (rôle « Risques »). Remplacer la liste ci-dessous
quand il l'envoie, puis relancer :  python seed.py

À chaque execution de ce script cela efface et recrée les comptes mais ne touche pas au journal des tentatives.
"""

import bcrypt
import database

# (identifiant, mot de passe, type de faiblesse illustrée)
# Jeu de test volontairement varié : chaque compte faible illustre une
# catégorie d'erreur différente, plus trois mots de passe robustes témoins.
TEST_ACCOUNTS = [
    # --- Comptes faibles (devraient tomber à l'attaque) ---
    ("yassir", "yassir2003",      "faible : prénom + année de naissance"),
    ("yahia",  "yahia",           "faible : mot de passe identique au login"),
    ("achraf", "123456789",       "faible : top 3 mondial des mots de passe"),
    ("sara",   "football",        "faible : mot du dictionnaire"),
    ("imane",  "azertyuiop",      "faible : suite de clavier"),
    ("admin",  "admin",           "faible : compte admin, mot de passe par défaut"),
    ("root",   "toor",            "faible : grand classique (root/toor)"),
    ("invite", "0000",            "faible : code PIN court"),
    ("test",   "Password1",       "faible : faux sens de sécurité, présent dans les wordlists"),

    # --- Comptes robustes (devraient résister) ---
    ("taha",   "9mX!qK3@vR7z#Lp2",               "robuste : aléatoire, 16 caractères"),
    ("salma",  "Correct-Cheval-Pile-Agrafe-72!", "robuste : longue phrase de passe"),
    ("backup", "z8#Gt!2vQ^eW4r$Y6uM0",           "robuste : aléatoire, 20 caractères"),
]


def hash_password(plain):
	return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def seed():
	database.init_db()
	conn = database.get_connection()
	
	for username, password, note in TEST_ACCOUNTS:
		conn.execute("DELETE FROM users WHERE username = ?", (username,))
		conn.execute("INSERT INTO users (username, password_hash, note) VALUES (?, ?, ?)", (username, hash_password(password), note),)
		
	conn.commit()
	conn.close()

	print(f"{len(TEST_ACCOUNTS)} comptes de test créés.")


if __name__ == "__main__":
	seed()
	
	
	
	

