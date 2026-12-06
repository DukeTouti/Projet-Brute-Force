"""
Configuration centrale du projet.

Le coeur de la demo : chaque protection s'active ou se desactive ici.
Pour la demonstration, on lance l'attaque une fois avec tout a False
(elle reussit), puis on repasse chaque protection a True (elle echoue).
"""

# --- Interrupteurs des contre-mesures ---
CAPTCHA_ENABLED = False       # bloque les robots automatises
LOCKOUT_ENABLED = False       # verrouille le compte apres trop d'echecs
TWO_FACTOR_ENABLED = False    # exige un code temporaire (2FA) apres le mot de passe
RATE_LIMIT_ENABLED = False    # limite le nombre de requetes par minute

# --- Reglages du verrouillage de compte ---
# Regle : LOCKOUT_MAX_ATTEMPTS echecs dans la fenetre LOCKOUT_DURATION_SECONDS
# => le compte est verrouille jusqu'a LOCKOUT_DURATION_SECONDS apres le dernier echec.
LOCKOUT_MAX_ATTEMPTS = 5
LOCKOUT_DURATION_SECONDS = 120

# --- Reglage de la limitation de debit (quand RATE_LIMIT_ENABLED = True) ---
RATE_LIMIT = "10 per minute"

# --- Divers ---
DATABASE = "app.db"
SECRET_KEY = "dev-secret-a-changer"  # pour les sessions Flask
