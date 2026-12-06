"""
Enrolement 2FA d'un compte.

Genere un secret TOTP pour un compte, l'enregistre en base, et produit un
QR code a scanner avec Google Authenticator (ou Microsoft Authenticator, Authy).

Usage :
	python3 enroll_2fa.py <identifiant>
Exemple :
	python3 enroll_2fa.py taha

Le QR est enregistre dans qr_<identifiant>.png. Scanne-le avec l'appli, puis
active 2FA dans config.py (TWO_FACTOR_ENABLED = True) pour la demo.
"""

import sys
import pyotp
import qrcode

import database


def enroll(username):
	user = database.get_user(username)
	if user is None:
		print(f"Compte introuvable : {username}")
		print("Lance d'abord : python3 seed.py")
		return

	secret = pyotp.random_base32()
	database.set_totp_secret(username, secret)

	uri = pyotp.TOTP(secret).provisioning_uri(
		name=username, issuer_name="Projet Brute Force"
	)
	fichier = f"qr_{username}.png"
	qrcode.make(uri).save(fichier)

	print(f"Compte      : {username}")
	print(f"Secret TOTP : {secret}")
	print(f"URI         : {uri}")
	print(f"QR code      -> {fichier}  (scanne-le avec Google Authenticator)")
	print("Puis mets TWO_FACTOR_ENABLED = True dans config.py pour la demo.")


if __name__ == "__main__":
	if len(sys.argv) != 2:
		print("Usage : python3 enroll_2fa.py <identifiant>")
		sys.exit(1)
	database.init_db()
	enroll(sys.argv[1])
	
	
	
	

