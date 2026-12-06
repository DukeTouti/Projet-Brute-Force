"""
Script de demonstration de l'attaque par force brute.

=======================================================================
  USAGE PEDAGOGIQUE UNIQUEMENT - TESTS EN LOCAL SUR NOTRE PROPRE APPLI.
  Ne jamais utiliser contre un service reel ou un compte qui n'est pas a
  nous. Ce script refuse toute cible autre que 127.0.0.1 / localhost.
=======================================================================

Principe : on essaie une liste de mots de passe courants (une "wordlist")
les uns apres les autres contre la page de login, et on mesure combien de
temps et combien d'essais il faut pour trouver.

Usage :
	python3 attack_demo.py --user imane
	python3 attack_demo.py --user taha --wordlist wordlist.txt

C'est l'outil de la demonstration : on le lance une fois avec toutes les
protections desactivees (il trouve les mots de passe faibles), puis on
reactive chaque protection dans config.py et on relance (il echoue).
"""

import argparse
import time
from urllib.parse import urlparse

import requests

CIBLES_AUTORISEES = {"127.0.0.1", "localhost"}


def verifier_cible_locale(url):
	hote = urlparse(url).hostname
	if hote not in CIBLES_AUTORISEES:
		raise SystemExit(
			f"Refus : cible '{hote}' non autorisee. "
			"Ce script ne fonctionne que sur 127.0.0.1 / localhost (usage pedagogique)."
		)


def charger_wordlist(chemin):
	with open(chemin, encoding="utf-8") as f:
		return [ligne.strip() for ligne in f if ligne.strip()]


def attaque(url, username, mots):
	print("=" * 60)
	print("  DEMONSTRATION PEDAGOGIQUE - ATTAQUE LOCALE UNIQUEMENT")
	print("=" * 60)
	print(f"Cible    : {url}")
	print(f"Compte   : {username}")
	print(f"Essais   : {len(mots)} mots de passe a tester\n")

	session = requests.Session()
	debut = time.time()
	essais = 0

	for mot in mots:
		essais += 1
		try:
			r = session.post(url, data={"username": username, "password": mot}, timeout=5)
		except requests.RequestException as e:
			print(f"Erreur reseau : {e}. Le serveur est-il lance ?")
			return

		corps = r.json()

		if corps.get("success"):
			duree = time.time() - debut
			print(f"[TROUVE] mot de passe = '{mot}'")
			print(f"  en {essais} essais et {duree:.2f} s "
				  f"({essais / duree:.1f} essais/s)")
			return

		erreur = corps.get("error")
		# Une protection a stoppe l'attaque.
		if erreur in ("locked", "captcha_required", "2fa_required"):
			duree = time.time() - debut
			messages = {
				"locked": "Compte verrouille : trop de tentatives.",
				"captcha_required": "CAPTCHA exige : le robot est bloque.",
				"2fa_required": "Mot de passe trouve, mais 2FA exige : acces refuse.",
			}
			print(f"[BLOQUE] {messages[erreur]}")
			print(f"  apres {essais} essais et {duree:.2f} s")
			print("  => La contre-mesure a fait son travail.")
			return

	duree = time.time() - debut
	print(f"[ECHEC] mot de passe non trouve dans la liste.")
	print(f"  {essais} essais en {duree:.2f} s ({essais / duree:.1f} essais/s)")
	print("  => Mot de passe robuste : il ne figure pas dans la wordlist.")


def main():
	parser = argparse.ArgumentParser(description="Demo brute force (local uniquement).")
	parser.add_argument("--user", required=True, help="identifiant cible")
	parser.add_argument("--url", default="http://127.0.0.1:5000/login",
						help="URL de login (local uniquement)")
	parser.add_argument("--wordlist", default="wordlist.txt",
						help="fichier de mots de passe a tester")
	args = parser.parse_args()

	verifier_cible_locale(args.url)
	mots = charger_wordlist(args.wordlist)
	attaque(args.url, args.user, mots)


if __name__ == "__main__":
	main()
	
	
	
	
	

