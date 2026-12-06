"""
Application Flask — cible contrôlée pour la démonstration.

Ta partie (Taha) : l'authentification, le journal des tentatives, le
verrouillage de compte, la limitation de débit, et les points de branchement
où viennent se greffer les contre-mesures des autres :
  - CAPTCHA  -> fourni par le Membre 3, vérifié dans check_captcha()
  - 2FA      -> secret préparé par le Membre 4, vérifié ici avec pyotp

Tout se pilote depuis config.py. Rien ne doit être testé ailleurs qu'en local.
"""

import bcrypt
import pyotp
from flask import Flask, request, jsonify, session, render_template
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

import config
import database

app = Flask(__name__)
app.secret_key = config.SECRET_KEY

# Limitation de débit : freine un script qui enchaîne les requêtes.
limiter = Limiter(get_remote_address, app=app, default_limits=[])

database.init_db()


# --- Points de branchement des contre-mesures -------------------------------

def check_captcha(form):
	"""
	Vérifie le CAPTCHA. Branchement pour le Membre 3.
	Tant que ce n'est pas implémenté, on refuse si le CAPTCHA est activé,
	pour que l'oubli soit visible plutôt que silencieux.
	"""
	if not config.CAPTCHA_ENABLED:
		return True
	# TODO (Membre 3) : comparer form.get("captcha") à la valeur stockée en session.
	return False


def check_2fa(user, form):
	"""
	Vérifie le code 2FA (TOTP) avec pyotp. Le secret est stocké sur le compte.
	"""
	if not config.TWO_FACTOR_ENABLED:
		return True
	secret = user["totp_secret"]
	if not secret:
		# Pas de secret configuré pour ce compte : on laisse passer.
		return True
	code = form.get("otp", "")
	return pyotp.TOTP(secret).verify(code)


# --- Verrouillage de compte -------------------------------------------------

def is_locked(username):
	if not config.LOCKOUT_ENABLED:
		return False
	failures = database.count_recent_failures(
		username, config.LOCKOUT_WINDOW_SECONDS
	)
	return failures >= config.LOCKOUT_MAX_ATTEMPTS


# --- Routes -----------------------------------------------------------------

@app.route("/")
def index():
	# Page de connexion fournie par le Membre 2 (login.html).
	# Placeholder tant qu'elle n'est pas là.
	try:
		return render_template("login.html")
	except Exception:
		return (
			"<h1>Login (placeholder)</h1>"
			"<p>La vraie page arrive du Membre 2. "
			"L'API POST /login fonctionne déjà.</p>"
		)


@app.route("/login", methods=["POST"])
@limiter.limit(config.RATE_LIMIT)
def login():
	username = request.form.get("username", "")
	password = request.form.get("password", "")
	ip = get_remote_address()

	# 1. Compte verrouillé ?
	if is_locked(username):
		database.log_attempt(username, ip, success=False)
		return jsonify(success=False, error="locked"), 423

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

	# Succès
	database.log_attempt(username, ip, success=True)
	session["user"] = username
	return jsonify(success=True)


@app.route("/attempts")
def attempts():
	"""Flux du journal, pour le dashboard temps réel du Membre 2."""
	return jsonify(database.recent_attempts())


if __name__ == "__main__":
	# Local uniquement.
	app.run(host="127.0.0.1", port=5000, debug=True)
	
	
	
	
	
	
