"""
Application Flask - cible controlee pour la demonstration.

Partie Taha : authentification, journal des tentatives, verrouillage,
limitation de debit, et integration des contre-mesures :
  - CAPTCHA : image generee en local (route /captcha), verifiee dans check_captcha()
  - 2FA     : code TOTP (pyotp), verifie en deux etapes via la route /2fa

Tout se pilote depuis config.py. Rien ne doit etre teste ailleurs qu'en local.
"""

import random
import string
import time

import bcrypt
import pyotp
from captcha.image import ImageCaptcha
from flask import (
	Flask, request, jsonify, session, render_template, send_file, redirect, url_for
)
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

import config
import database

app = Flask(__name__)
app.secret_key = config.SECRET_KEY

limiter = Limiter(get_remote_address, app=app, default_limits=[])


def _rate_limit_value():
	return config.RATE_LIMIT


def _rate_limit_exempt():
	# La limitation ne s'applique que si elle est activee dans config.py.
	return not config.RATE_LIMIT_ENABLED

database.init_db()


# --- CAPTCHA ----------------------------------------------------------------

def _new_captcha_text(length=5):
	alphabet = string.ascii_uppercase + string.digits
	return "".join(random.choice(alphabet) for _ in range(length))


@app.route("/captcha")
def captcha():
	"""Genere une image CAPTCHA et stocke sa solution en session."""
	text = _new_captcha_text()
	session["captcha_text"] = text
	image = ImageCaptcha(width=200, height=80)
	data = image.generate(text)
	return send_file(data, mimetype="image/png")


def check_captcha(form):
	"""Vrai si le CAPTCHA est desactive, ou si la saisie correspond a l'image."""
	if not config.CAPTCHA_ENABLED:
		return True
	attendu = session.get("captcha_text", "")
	saisi = form.get("captcha", "")
	session.pop("captcha_text", None)  # usage unique
	return bool(attendu) and saisi.upper() == attendu.upper()


# --- 2FA --------------------------------------------------------------------

def user_has_2fa(user):
	return bool(user["totp_secret"])


def check_2fa_code(user, code):
	return pyotp.TOTP(user["totp_secret"]).verify(code)


# --- Verrouillage de compte -------------------------------------------------

def lock_remaining(username):
	"""Secondes de verrouillage restantes (0 si non verrouille)."""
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
	return render_template("login.html")


@app.route("/login", methods=["POST"])
@limiter.limit(_rate_limit_value, exempt_when=_rate_limit_exempt)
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

	# 4. 2FA : mot de passe bon -> on exige le second facteur (etape separee)
	if config.TWO_FACTOR_ENABLED and user_has_2fa(user):
		session["pending_2fa"] = username
		return jsonify(success=False, error="2fa_required"), 401

	# Succes direct (pas de 2FA)
	database.log_attempt(username, ip, success=True)
	session["user"] = username
	return jsonify(success=True)


@app.route("/2fa", methods=["GET", "POST"])
def two_factor():
	"""Seconde etape de connexion : saisie puis verification du code TOTP."""
	username = session.get("pending_2fa")

	# Affichage de la page
	if request.method == "GET":
		if not username:
			return redirect(url_for("index"))
		return render_template("2fa.html")

	# Verification du code
	ip = get_remote_address()
	if not username:
		return jsonify(success=False, error="no_pending_login"), 400

	user = database.get_user(username)
	code = request.form.get("otp", "")
	if user is not None and user_has_2fa(user) and check_2fa_code(user, code):
		database.log_attempt(username, ip, success=True)
		session.pop("pending_2fa", None)
		session["user"] = username
		return jsonify(success=True)

	database.log_attempt(username, ip, success=False)
	return jsonify(success=False, error="bad_otp"), 401


@app.route("/dashboard")
def dashboard():
	return render_template("dashboard.html")


@app.route("/attempts")
def attempts():
	"""Flux du journal, pour le tableau de bord temps reel."""
	return jsonify(database.recent_attempts())


if __name__ == "__main__":
	app.run(host="127.0.0.1", port=5000, debug=True)
	
	


