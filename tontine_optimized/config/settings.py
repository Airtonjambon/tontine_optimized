import os

# Base de données
DATABASE_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "tontine.db")

# Interface
WINDOW_SIZE = "1600x900"
THEME = "blue"
APPEARANCE_MODE = "light"

# Sécurité
SESSION_TIMEOUT = 3600  # 1 heure
MIN_PASSWORD_LENGTH = 6

# Pagination
ITEMS_PER_PAGE = 50
DEFAULT_ITEMS_PER_PAGE = 50 # Valeur par défaut

# Validation
EMAIL_REGEX = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
# Format camerounais: +237XXXXXXXX ou 6XXXXXXXX (9 chiffres)
PHONE_REGEX = r'^(\+237|237)?[67]\d{8}$'