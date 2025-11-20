"""Système d'authentification"""
import bcrypt
import sqlite3
from datetime import datetime, timedelta
from config.settings import DATABASE_PATH, SESSION_TIMEOUT, MIN_PASSWORD_LENGTH

class AuthenticationError(Exception):
    pass

class AuthManager:
    def __init__(self):
        self.current_user = None
        self.session_start = None
        self.login_attempts = {}  # Pour la limitation de débit
        self._init_auth_table()
    
    def _init_auth_table(self):
        """Initialise la table des utilisateurs avec gestion d'erreurs"""
        try:
            with sqlite3.connect(DATABASE_PATH) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT UNIQUE NOT NULL,
                        password_hash TEXT NOT NULL,
                        role TEXT DEFAULT 'user',
                        created_at TEXT NOT NULL,
                        last_login TEXT
                    )
                """)
                
                # Créer un admin par défaut si aucun utilisateur
                cursor.execute("SELECT COUNT(*) FROM users")
                if cursor.fetchone()[0] == 0:
                    self.create_user("admin", "admin123", "admin")
                
                conn.commit()
        except Exception as e:
            from utils.logger import logger
            logger.error(f"Erreur lors de l'initialisation de la table auth: {e}")
            raise e
    
    def hash_password(self, password):
        """Hash un mot de passe"""
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
    
    def verify_password(self, password, hash_password):
        """Vérifie un mot de passe"""
        return bcrypt.checkpw(password.encode('utf-8'), hash_password.encode('utf-8'))
    
    def create_user(self, username, password, role='user'):
        """Crée un nouvel utilisateur. Un mot de passe valide est requis."""
        if not password or str(password).strip() == "":
            raise AuthenticationError("Mot de passe requis pour créer un utilisateur")
        if len(password) < MIN_PASSWORD_LENGTH:
            raise AuthenticationError(f"Mot de passe trop court (min {MIN_PASSWORD_LENGTH} caractères)")
        
        try:
            with sqlite3.connect(DATABASE_PATH) as conn:
                cursor = conn.cursor()
                password_hash = self.hash_password(password)
                cursor.execute("""
                    INSERT INTO users (username, password_hash, role, created_at)
                    VALUES (?, ?, ?, ?)
                """, (username, password_hash, role, datetime.now().isoformat()))
                conn.commit()
        except sqlite3.IntegrityError:
            raise AuthenticationError("Nom d'utilisateur déjà existant")
        except Exception as e:
            from utils.logger import logger
            logger.error(f"Erreur lors de la création de l'utilisateur: {e}")
            raise AuthenticationError(f"Erreur lors de la création: {e}")
    
    def login(self, username, password):
        """Authentifie un utilisateur avec gestion d'erreurs sécurisée"""
        try:
            # Limitation de débit
            if username in self.login_attempts and self.login_attempts[username]['attempts'] >= 5 and \
                   datetime.now() - self.login_attempts[username]['last_attempt'] < timedelta(minutes=15):
                raise AuthenticationError("Compte verrouillé. Veuillez réessayer après 15 minutes.")
            
            with sqlite3.connect(DATABASE_PATH) as conn:
                cursor = conn.cursor()
                
                cursor.execute("SELECT id, username, password_hash, role FROM users WHERE username = ?", (username,))
                user = cursor.fetchone()
                
                if not user or not self.verify_password(password, user[2]):
                    # Incrémenter le nombre de tentatives
                    if username not in self.login_attempts:
                        self.login_attempts[username] = {'attempts': 0, 'last_attempt': datetime.now()}
                    
                    self.login_attempts[username]['attempts'] += 1
                    self.login_attempts[username]['last_attempt'] = datetime.now()
                    
                    raise AuthenticationError("Nom d'utilisateur ou mot de passe incorrect")
                
                # Réinitialiser le nombre de tentatives en cas de succès
                if username in self.login_attempts:
                    del self.login_attempts[username]
                    
                # Mettre à jour la dernière connexion
                cursor.execute("UPDATE users SET last_login = ? WHERE id = ?", 
                              (datetime.now().isoformat(), user[0]))
                conn.commit()
                
                self.current_user = {
                    'id': user[0],
                    'username': user[1],
                    'role': user[3]
                }
                self.session_start = datetime.now()
                return True
                
        except AuthenticationError:
            raise
        except Exception as e:
            from utils.logger import logger
            logger.error(f"Erreur lors de la connexion: {e}")
            raise AuthenticationError("Erreur lors de la connexion")
    
    def logout(self):
        """Déconnecte l'utilisateur"""
        self.current_user = None
        self.session_start = None
    
    def is_authenticated(self):
        """Vérifie si l'utilisateur est authentifié"""
        if not self.current_user or not self.session_start:
            return False
        
        # Vérifier l'expiration de session
        if datetime.now() - self.session_start > timedelta(seconds=SESSION_TIMEOUT):
            self.logout()
            return False
        
        return True
    
    def require_auth(self):
        """Décorateur pour exiger une authentification"""
        if not self.is_authenticated():
            raise AuthenticationError("Authentification requise")
    
    def has_permission(self, action):
        """Vérifie les permissions (extensible)"""
        if not self.is_authenticated():
            return False
        
        # Admin a tous les droits
        if self.current_user['role'] == 'admin':
            return True
        
        # Autres règles de permissions ici
        return True
    
    def get_user_by_username(self, username):
        """Récupère un utilisateur par son nom d'utilisateur"""
        try:
            with sqlite3.connect(DATABASE_PATH) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT id, username, role FROM users WHERE username = ?", (username,))
                user = cursor.fetchone()
                return user
        except Exception as e:
            from utils.logger import logger
            logger.error(f"Erreur lors de la récupération de l'utilisateur: {e}")
            return None

    def set_user_password(self, username, new_password):
        """Définit le mot de passe d'un utilisateur (usage admin)."""
        if not new_password or len(new_password) < MIN_PASSWORD_LENGTH:
            raise AuthenticationError(f"Mot de passe trop court (min {MIN_PASSWORD_LENGTH} caractères)")
        try:
            with sqlite3.connect(DATABASE_PATH) as conn:
                cursor = conn.cursor()
                password_hash = self.hash_password(new_password)
                cursor.execute("UPDATE users SET password_hash = ? WHERE username = ?", (password_hash, username))
                if cursor.rowcount == 0:
                    raise AuthenticationError("Utilisateur introuvable")
                conn.commit()
                return True
        except AuthenticationError:
            raise
        except Exception as e:
            from utils.logger import logger
            logger.error(f"Erreur lors de la mise à jour du mot de passe: {e}")
            raise AuthenticationError("Impossible de mettre à jour le mot de passe")

    def change_password(self, user_id, old_password, new_password):
        """Change le mot de passe d'un utilisateur après vérification de l'ancien."""
        if not new_password or len(new_password) < MIN_PASSWORD_LENGTH:
            raise AuthenticationError(f"Mot de passe trop court (min {MIN_PASSWORD_LENGTH} caractères)")
        try:
            with sqlite3.connect(DATABASE_PATH) as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT password_hash FROM users WHERE id = ?", (user_id,))
                row = cursor.fetchone()
                if not row:
                    raise AuthenticationError("Utilisateur introuvable")
                if not self.verify_password(old_password, row[0]):
                    raise AuthenticationError("Ancien mot de passe incorrect")
                password_hash = self.hash_password(new_password)
                cursor.execute("UPDATE users SET password_hash = ? WHERE id = ?", (password_hash, user_id))
                conn.commit()
                return True
        except AuthenticationError:
            raise
        except Exception as e:
            from utils.logger import logger
            logger.error(f"Erreur lors du changement de mot de passe: {e}")
            raise AuthenticationError("Impossible de changer le mot de passe")