"""
Application Flask - cible controlee pour la demonstration.

Ta partie (Taha) : l'authentification, le journal des tentatives, le
verrouillage de compte, la limitation de debit, et les points de branchement
ou viennent se greffer les contre-mesures des autres :
  - CAPTCHA  -> fourni par le Membre 3, verifie dans check_captcha()
  - 2FA      -> secret prepare par le Membre 4, verifie ici avec pyotp

Tout se pilote depuis config.py. Rien ne doit etre teste ailleurs qu'en local.
"""

import time
import bcrypt
import pyotp
from flask import Flask, request, jsonify, session, render_template
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

import config
import database

app = Flask(__name__)
app.secret_key = config.SECRET_KEY

# Limitation de debit : freine un script qui enchaine les requetes.
limiter = Limiter(get_remote_address, app=app, default_limits=[])

database.init_db()


# --- Points de branchement des contre-mesures -------------------------------

def check_captcha(form):
	"""
	Verifie le CAPTCHA. Branchement pour le Membre 3.
	Tant que ce n'est pas implemente, on refuse si le CAPTCHA est active,
	pour que l'oubli soit visible plutot que silencieux.
	"""
	if not config.CAPTCHA_ENABLED:
		return True
	# TODO (Membre 3) : comparer form.get("captcha") a la valeur stockee en session.
	return False


def check_2fa(user, form):
	"""
	Verifie le code 2FA (TOTP) avec pyotp. Le secret est stocke sur le compte.
	"""
	if not config.TWO_FACTOR_ENABLED:
		return True
	secret = user["totp_secret"]
	if not secret:
		return True
	code = form.get("otp", "")
	return pyotp.TOTP(secret).verify(code)


# --- Verrouillage de compte -------------------------------------------------

def lock_remaining(username):
	"""
	Renvoie le nombre de secondes de verrouillage restantes (0 si non verrouille).

	Le compte est verrouille des que le nombre d'echecs dans la fenetre
	LOCKOUT_DURATION_SECONDS atteint LOCKOUT_MAX_ATTEMPTS. Le verrou tient
	jusqu'a LOCKOUT_DURATION_SECONDS apres le dernier echec : chaque nouvelle
	tentative ratee (y compris bloquee) repousse l'echeance, donc un script
	qui s'acharne reste dehors. Il faut arreter et attendre pour etre libere.
	"""
	if not config.LOCKOUT_ENABLED:
		return 0
	failures = database.count_recent_failures(
		username, config.LOCKOUT_DURATION_SECONDS
	)
	if failures < config.LOCKOUT_MAX_ATTEMPTS:
		return 0
	last = database.last_failure_ts(username, config.LOCKOUT_DURATION_SECONDS)
	if last is None:
		return 0
	remaining = config.LOCKOUT_DURATION_SECONDS - (time.time() - last)
	return max(0, int(remaining))


# --- Routes -----------------------------------------------------------------

@app.route("/")
def index():
	try:
		return render_template("login.html")
	except Exception:
		return (
			"<h1>Login (placeholder)</h1>"
			"<p>La vraie page arrive du Membre 2. "
			"L'API POST /login fonctionne deja.</p>"
		)


@app.route("/login", methods=["POST"])
@limiter.limit(config.RATE_LIMIT)
def login():
	username = request.form.get("username", "")
	password = request.form.get("password", "")
	ip = get_remote_address()

	# 1. Compte verrouille ? (meme un bon mot de passe est refuse)
	remaining = lock_remaining(username)
	if remaining > 0:
		database.log_attempt(username, ip, success=False)
		return jsonify(success=False, error="locked", retry_after=remaining), 423

	# 2. CAPTCHA
	if not check_captcha(request.form):
		return jsonify(success=False, error="captcha_required"), 400

	# 3. Identifiant + mot de passe
	user = database.get_user(username)
	password_ok = False
	if user is not None:
		password_ok = bcrypt.checkpw(
			password.encode("utf-8"),
			user["password_hash"].encode("utf-8"),
		)

	if not password_ok:
		database.log_attempt(username, ip, success=False)
		return jsonify(success=False, error="bad_credentials"), 401

	# 4. 2FA (le mot de passe est bon, on exige le second facteur)
	if not check_2fa(user, request.form):
		database.log_attempt(username, ip, success=False)
		return jsonify(success=False, error="2fa_required"), 401

	# Succes
	database.log_attempt(username, ip, success=True)
	session["user"] = username
	return jsonify(success=True)


@app.route("/attempts")
def attempts():
	"""Flux du journal, pour le dashboard temps reel du Membre 2."""
	return jsonify(database.recent_attempts())


if __name__ == "__main__":
	app.run(host="127.0.0.1", port=5000, debug=True)
