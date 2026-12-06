"""
Test du verrouillage de compte.

Prerequis :
  1. Dans config.py : LOCKOUT_ENABLED = True
  2. Repartir d'une base propre :  rm app.db && python3 seed.py
  3. Lancer le serveur :           python3 app.py
  4. Dans un autre terminal :      python3 test_lockout.py

Le script enchaine des mauvais mots de passe sur un compte et montre le
verrouillage se declencher, puis verifie qu'un BON mot de passe est quand
meme refuse tant que le compte est verrouille.
"""

import requests

URL = "http://127.0.0.1:5000/login"
CIBLE = "imane"                 # compte faible du jeu de test
BON_MDP = "azertyuiop"          # son vrai mot de passe (pour l'etape finale)


def essai(mot_de_passe):
	r = requests.post(URL, data={"username": CIBLE, "password": mot_de_passe})
	corps = r.json()
	return r.status_code, corps


def main():
	print(f"Cible : {CIBLE}\n")
	print("1) On enchaine 7 mauvais mots de passe :")
	for i in range(1, 8):
		code, corps = essai(f"mauvais{i}")
		erreur = corps.get("error")
		extra = ""
		if erreur == "locked":
			extra = f"  (deverrouillage dans ~{corps.get('retry_after')}s)"
		print(f"   essai {i} -> HTTP {code}  {erreur}{extra}")

	print("\n2) Le compte est verrouille. On tente le BON mot de passe :")
	code, corps = essai(BON_MDP)
	print(f"   bon mot de passe -> HTTP {code}  {corps.get('error')}")
	if corps.get("error") == "locked":
		print("   => OK : meme avec le bon mot de passe, l'acces est refuse.")
	elif corps.get("success"):
		print("   => Le compte n'etait pas (ou plus) verrouille.")

	print("\nPour verifier le deverrouillage : attends la duree indiquee")
	print("sans aucune tentative, puis relance juste l'etape du bon mot de passe.")


if __name__ == "__main__":
	main()
