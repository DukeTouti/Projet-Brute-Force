"""
Configuration centrale du projet.

Le coeur de la démo : chaque protection s'active ou se désactive ici.
Pour la démonstration, on lance l'attaque une fois avec tout à False
(elle réussit), puis on repasse chaque protection à True (elle échoue).
"""

# --- Interrupteurs des contre-mesures ---
CAPTCHA_ENABLED = False      # bloque les robots automatisés
LOCKOUT_ENABLED = False      # verrouille le compte après trop d'échecs
TWO_FACTOR_ENABLED = False   # exige un code temporaire (2FA) après le mot de passe

# --- Réglages du verrouillage de compte ---
LOCKOUT_MAX_ATTEMPTS = 5     # nombre d'échecs avant verrouillage
LOCKOUT_WINDOW_SECONDS = 300 # fenêtre d'observation des échecs (5 min)
LOCKOUT_DURATION_SECONDS = 120  # durée du verrouillage (2 min)

# --- Limitation de débit (rate limiting) ---
# S'applique même quand le verrouillage est désactivé, pour freiner le script.
RATE_LIMIT = "10 per minute"

# --- Divers ---
DATABASE = "app.db"
SECRET_KEY = "dev-secret-a-changer"  # pour les sessions Flask
