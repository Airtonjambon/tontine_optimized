import logging
import os
import sys
from datetime import datetime

class Logger:
    """Gestionnaire de logs centralisé"""
    
    def __init__(self):
        self.setup_logger()
    
    def setup_logger(self):
        """Configuration du système de logs"""
        # Créer le dossier logs s'il n'existe pas
        log_dir = "logs"
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)

        # Configurer l'encodage de la console pour UTF-8
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8')
        if hasattr(sys.stderr, 'reconfigure'):
            sys.stderr.reconfigure(encoding='utf-8')

        # Configuration du logger
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(f'{log_dir}/tontine_{datetime.now().strftime("%Y%m%d")}.log', encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        
        self.logger = logging.getLogger('TontineApp')
    
    def info(self, message):
        """Log d'information"""
        self.logger.info(message)
    
    def error(self, message):
        """Log d'erreur"""
        self.logger.error(message)
    
    def warning(self, message):
        """Log d'avertissement"""
        self.logger.warning(message)
    
    def debug(self, message):
        """Log de debug"""
        self.logger.debug(message)

# Instance globale
logger = Logger()