import sys 
import os
import atexit

# Ajouter le répertoire racine au path pour les imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from controllers.main_controller import MainController
from views.main_view import MainView
from utils.logger import logger
def cleanup():
    """Nettoyage lors de la fermeture"""
    try:
        logger.info("Application fermée proprement")
    except Exception as e:
        print(f"Erreur lors du nettoyage: {e}")

def main():
    """Fonction principale avec gestion d'erreurs robuste"""
    # Enregistrer la fonction de nettoyage
    atexit.register(cleanup)
    
    try:
        logger.info("Démarrage de l'application Tontine Manager")
        
        # Initialiser le contrôleur principal
        controller = MainController()
        
        # Initialiser et lancer la vue principale
        app = MainView(controller)
        app.run()
        
    except KeyboardInterrupt:
        logger.info("Application interrompue par l'utilisateur")
        sys.exit(0)
    except ImportError as e:
        logger.error(f"Erreur d'import: {e}")
        print(f"Erreur: Module manquant - {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Erreur critique lors du démarrage: {e}")
        print(f"Erreur critique: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
