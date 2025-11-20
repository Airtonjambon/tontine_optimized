"""Contrôleur principal amélioré de l'application"""
from models.membre_model import MembreModel
from models.tontine_model import TontineModel
from models.cotisation_model import CotisationModel
from models.distribution_model import DistributionModel
from models.sanction_model import SanctionModel
from models.pret_model import PretModel
from models.database import DatabaseManager
from utils.auth import AuthManager, AuthenticationError
from utils.validators import ValidationError
from utils.logger import logger



class MainController:
    def __init__(self):
        try:
            self.auth = AuthManager()
            self.db = DatabaseManager()
            self.membre_model = MembreModel()
            self.tontine_model = TontineModel()
            self.cotisation_model = CotisationModel()
            self.distribution_model = DistributionModel()
            self.sanction_model = SanctionModel()
            self.pret_model = PretModel()
            logger.info("Contrôleur principal initialisé avec succès")
            
        except Exception as e:
            logger.error(f"Erreur lors de l'initialisation du contrôleur: {e}")
            raise e
    
    # Authentification
    def login(self, username, password):
        """Authentifie un utilisateur"""
        try:
            return self.auth.login(username, password)
        except AuthenticationError as e:
            raise e
    
    def logout(self):
        """Déconnecte l'utilisateur"""
        self.auth.logout()
    
    def is_authenticated(self):
        """Vérifie l'authentification"""
        return self.auth.is_authenticated()
    
    def get_current_user(self):
        """Récupère l'utilisateur actuel"""
        return self.auth.current_user
    
    def require_auth(self):
        """Exige une authentification"""
        self.auth.require_auth()
    
    # Statistiques améliorées
    def get_dashboard_stats(self):
        """Récupère les statistiques améliorées du tableau de bord"""
        self.require_auth()
        try:
            # Stats de base
            db_stats = self.db.get_stats()

            # Mapper les clés pour correspondre à ce que la vue attend
            stats = {
                'membres_actifs': db_stats.get('total_membres', 0),
                'total_cotisations': db_stats.get('total_cotisations', 0),
                'total_distributions': db_stats.get('total_distributions', 0),
                'total_sanctions': db_stats.get('total_sanctions_en_attente', 0),
                'prets_en_cours': db_stats.get('total_prets_actifs', 0)
            }

            # Ajouter les notifications
            stats['notifications'] = self.get_notifications()

            # Ajouter les alertes
            stats['alerts'] = self._get_dashboard_alerts()

            return stats

        except Exception as e:
            logger.error(f"Erreur lors de la récupération des statistiques: {e}")
            return {}
    
    def _get_dashboard_alerts(self):
        """Génère les alertes pour le tableau de bord"""
        alerts = []
        
        try:
            # Prêts en retard
            overdue_loans = self.get_overdue_loans()
            if overdue_loans:
                alerts.append({
                    'type': 'warning',
                    'message': f"{len(overdue_loans)} prêt(s) en retard",
                    'action': 'view_loans'
                })
            
            # Sanctions non réglées
            pending_sanctions = self.get_pending_sanctions_amount()
            if pending_sanctions > 0:
                alerts.append({
                    'type': 'info',
                    'message': f"{pending_sanctions:,} FCFA de sanctions en attente",
                    'action': 'view_sanctions'
                })
            
            return alerts
            
        except Exception as e:
            logger.error(f"Erreur lors de la génération des alertes: {e}")
            return []
    
    # Gestion des membres
    def create_member(self, data):
        """Crée un nouveau membre"""
        self.require_auth()
        try:
            return self.membre_model.create(data)
        except ValidationError as e:
            raise e
    
    def get_members(self, page=1, per_page=50, search=None):
        """Récupère la liste des membres"""
        self.require_auth()
        return self.membre_model.get_all(page, per_page, search)
    
    def get_member_by_id(self, membre_id):
        """Récupère un membre par ID"""
        self.require_auth()
        return self.membre_model.get_by_id(membre_id)
    
    def update_member(self, membre_id, data):
        """Met à jour un membre"""
        self.require_auth()
        try:
            return self.membre_model.update(membre_id, data)
        except ValidationError as e:
            raise e
    
    def delete_member(self, membre_id):
        """Supprime un membre"""
        self.require_auth()
        return self.membre_model.delete(membre_id)
    
    def search_members(self, term):
        """Recherche des membres"""
        self.require_auth()
        return self.membre_model.search(term)
    
    def get_active_members(self):
        """Récupère les membres actifs"""
        self.require_auth()
        return self.membre_model.get_active_members()
    
    def delete_all_members(self):
        """Supprime tous les membres et toutes les données"""
        self.require_auth()
        return self.membre_model.delete_all()
    
    def get_member_by_username(self, username):
        """Récupère un membre par son nom d'utilisateur associé"""
        self.require_auth()
        try:
            # Récupérer l'utilisateur
            user = self.auth.get_user_by_username(username)
            if not user:
                return None
            
            # Chercher le membre avec le même nom/prénom que l'utilisateur
            # Le username est généré comme "nom.prenom"
            parts = username.split('.')
            if len(parts) >= 2:
                nom = parts[0].capitalize()
                prenom = '.'.join(parts[1:]).capitalize()
                
                # Rechercher dans les membres
                members = self.get_members()
                if members:
                    for member in members:
                        if member[1].lower() == nom.lower() and member[2].lower() == prenom.lower():
                            return member
            
            return None
        except Exception as e:
            logger.error(f"Erreur lors de la récupération du membre par username: {e}")
            return None
    
    # Gestion des tontines
    def create_tontine(self, data):
        """Crée une nouvelle tontine"""
        self.require_auth()
        try:
            return self.tontine_model.create(data)
        except ValidationError as e:
            raise e
    
    def get_tontines(self):
        """Récupère toutes les tontines"""
        self.require_auth()
        return self.tontine_model.get_all()
    
    def get_tontine_by_id(self, tontine_id):
        """Récupère une tontine par ID"""
        self.require_auth()
        return self.tontine_model.get_by_id(tontine_id)
    
    def update_tontine(self, tontine_id, data):
        """Met à jour une tontine"""
        self.require_auth()
        try:
            return self.tontine_model.update(tontine_id, data)
        except ValidationError as e:
            raise e
    
    def delete_tontine(self, tontine_id):
        """Supprime une tontine"""
        self.require_auth()
        return self.tontine_model.delete(tontine_id)
    
    def add_member_to_tontine(self, tontine_id, membre_id):
        """Ajoute un membre à une tontine"""
        self.require_auth()
        return self.tontine_model.add_member(tontine_id, membre_id)

    def remove_member_from_tontine(self, tontine_id, membre_id):
        """Retire un membre d'une tontine"""
        self.require_auth()
        return self.tontine_model.remove_member_from_tontine(tontine_id, membre_id)
    
    def get_tontine_members(self, tontine_id):
        """Récupère les membres d'une tontine"""
        self.require_auth()
        return self.tontine_model.get_members(tontine_id)

    def get_tontines_by_member(self, membre_id):
        """Récupère les tontines auxquelles appartient un membre"""
        self.require_auth()
        return self.tontine_model.get_tontines_for_member(membre_id)

    def get_active_tontines(self):
        """Récupère les tontines actives"""
        self.require_auth()
        return self.tontine_model.get_active_tontines()

    def get_eligible_beneficiaries(self, tontine_id):
        """Récupère les bénéficiaires éligibles pour une tontine"""
        self.require_auth()
        return self.tontine_model.get_eligible_beneficiaries(tontine_id)

    def get_tontine_distribution_amount(self, tontine_id):
        """Calcule le montant à distribuer pour une tontine basé sur les cotisations accumulées"""
        self.require_auth()
        return self.tontine_model.get_distribution_amount(tontine_id)

    def get_cycle_funds_info(self, tontine_id):
        """Récupère les informations financières détaillées d'un cycle"""
        self.require_auth()
        return self.tontine_model.get_cycle_funds_info(tontine_id)
    
    # Gestion des cotisations
    def create_cotisation(self, data):
        """Enregistre une cotisation"""
        self.require_auth()
        try:
            return self.cotisation_model.create(data)
        except ValidationError as e:
            raise e
    
    def get_cotisations(self, page=1, per_page=50):
        """Récupère les cotisations"""
        self.require_auth()
        return self.cotisation_model.get_all(page, per_page)
    
    def get_cotisations_by_member(self, membre_id):
        """Récupère les cotisations d'un membre"""
        self.require_auth()
        return self.cotisation_model.get_by_member(membre_id)
    
    def get_member_total_cotisations(self, membre_id):
        """Calcule le total des cotisations d'un membre"""
        self.require_auth()
        return self.cotisation_model.get_total_by_member(membre_id)
    
    def delete_cotisation(self, cotisation_id):
        """Supprime une cotisation"""
        self.require_auth()
        return self.cotisation_model.delete(cotisation_id)
    
    # Gestion des distributions
    def create_distribution(self, data):
        """Enregistre une distribution"""
        self.require_auth()
        try:
            return self.distribution_model.create(data)
        except ValidationError as e:
            raise e
    
    def get_distributions(self, page=1, per_page=50):
        """Récupère les distributions"""
        self.require_auth()
        return self.distribution_model.get_all(page, per_page)
    
    def update_distribution_status(self, distribution_id, new_status):
        """Met à jour le statut d'une distribution"""
        self.require_auth()
        return self.distribution_model.update_status(distribution_id, new_status)
    
    def delete_distribution(self, distribution_id):
        """Supprime une distribution"""
        self.require_auth()
        return self.distribution_model.delete(distribution_id)
    
    # Gestion des sanctions
    def create_sanction(self, data):
        """Enregistre une sanction"""
        self.require_auth()
        try:
            return self.sanction_model.create(data)
        except ValidationError as e:
            raise e
    
    def get_sanctions(self, page=1, per_page=50):
        """Récupère les sanctions"""
        self.require_auth()
        return self.sanction_model.get_all(page, per_page)
    
    def update_sanction_status(self, sanction_id, new_status):
        """Met à jour le statut d'une sanction"""
        self.require_auth()
        return self.sanction_model.update_status(sanction_id, new_status)
    
    def get_pending_sanctions_amount(self):
        """Calcule le montant total des sanctions en attente"""
        self.require_auth()
        return self.sanction_model.get_pending_amount()
    
    def delete_sanction(self, sanction_id):
        """Supprime une sanction"""
        self.require_auth()
        return self.sanction_model.delete(sanction_id)
    
    # Gestion des prêts
    def create_pret(self, data):
        """Enregistre un prêt"""
        self.require_auth()
        try:
            return self.pret_model.create(data)
        except ValidationError as e:
            raise e
    
    def get_prets(self, page=1, per_page=50):
        """Récupère les prêts"""
        self.require_auth()
        return self.pret_model.get_all(page, per_page)
    
    def update_pret_status(self, pret_id, new_status):
        """Met à jour le statut d'un prêt"""
        self.require_auth()
        return self.pret_model.update_status(pret_id, new_status)
    
    def get_total_active_loans(self):
        """Calcule le montant total des prêts actifs"""
        self.require_auth()
        return self.pret_model.get_total_active_loans()
    
    def get_overdue_loans(self):
        """Récupère les prêts en retard"""
        self.require_auth()
        return self.pret_model.get_overdue_loans()
    
    def calculate_loan_interest(self, pret_id):
        """Calcule les intérêts d'un prêt"""
        self.require_auth()
        return self.pret_model.calculate_interest(pret_id)
    
    def delete_pret(self, pret_id):
        """Supprime un prêt"""
        self.require_auth()
        return self.pret_model.delete(pret_id)
    
    # Nouvelles fonctionnalités
    def get_notifications(self):
        """Récupère toutes les notifications"""
        self.require_auth()
        return []
    

    
    def export_data(self, data_type, format_type='csv'):
        """Exporte les données au format spécifié"""
        self.require_auth()
        try:
            from utils.export_manager import ExportManager
            export_manager = ExportManager(self)
            
            if format_type == 'csv':
                if data_type == 'members':
                    return export_manager.export_members_csv()
                elif data_type == 'cotisations':
                    return export_manager.export_cotisations_csv()
                elif data_type == 'financial':
                    return export_manager.export_financial_report_csv()
            elif format_type == 'json':
                return export_manager.export_json(data_type)
            
            return None
        except Exception as e:
            logger.error(f"Erreur lors de l'export: {e}")
            return None
    
    def generate_report(self, report_type, params=None):
        """Génère un rapport"""
        self.require_auth()
        try:
            from utils.report_generator import ReportGenerator
            report_generator = ReportGenerator(self)
            
            if report_type == 'financial':
                tontine_id = params.get('tontine_id') if params else None
                period = params.get('period', 'monthly') if params else 'monthly'
                return report_generator.generate_financial_report(tontine_id, period)
            elif report_type == 'members':
                return report_generator.generate_members_report()
            elif report_type == 'activity':
                days = params.get('days', 30) if params else 30
                return report_generator.generate_activity_report(days)
            
            return {}
        except Exception as e:
            logger.error(f"Erreur lors de la génération du rapport: {e}")
            return {}
    
    def export_report_to_file(self, report_data, filename=None, format_type='txt'):
        """Exporte un rapport vers un fichier"""
        self.require_auth()
        try:
            if format_type == 'pdf':
                from utils.pdf_generator import PDFGenerator
                pdf_generator = PDFGenerator(self)

                report_type = report_data.get('title', '').lower()
                if 'financier' in report_type:
                    tontine_name = report_data.get('tontine_name')
                    return pdf_generator.generate_financial_report_pdf(report_data, tontine_name)
                elif 'membres' in report_type:
                    return pdf_generator.generate_members_report_pdf(report_data)
                elif 'activité' in report_type:
                    return pdf_generator.generate_activity_report_pdf(report_data)
                else:
                    # Fallback to text export
                    from utils.report_generator import ReportGenerator
                    report_generator = ReportGenerator(self)
                    return report_generator.export_report_to_text(report_data, filename)
            else:
                # Export texte par défaut
                from utils.report_generator import ReportGenerator
                report_generator = ReportGenerator(self)
                return report_generator.export_report_to_text(report_data, filename)
        except Exception as e:
            logger.error(f"Erreur lors de l'export du rapport: {e}")
            return None

    # APIs self-service pour le tableau de bord personnel
    def get_my_profile(self):
        """Récupère le profil du membre connecté"""
        self.require_auth()
        try:
            current_user = self.get_current_user()
            member = self.get_member_by_username(current_user['username'])
            return {'member': member}
        except Exception as e:
            logger.error(f"Erreur lors de la récupération du profil: {e}")
            return None

    def get_my_overview(self):
        """Récupère l'aperçu des statistiques personnelles du membre connecté"""
        self.require_auth()
        try:
            current_user = self.get_current_user()
            member = self.get_member_by_username(current_user['username'])
            if not member:
                return {}

            member_id = member[0]

            # Calculer les statistiques
            total_cotisations = self.get_member_total_cotisations(member_id)
            total_prets_actifs = self.pret_model.get_total_active_loans_by_member(member_id)
            total_sanctions_en_attente = self.sanction_model.get_pending_amount_by_member(member_id)

            return {
                'total_cotisations': total_cotisations,
                'total_prets_actifs': total_prets_actifs,
                'total_sanctions_en_attente': total_sanctions_en_attente
            }
        except Exception as e:
            logger.error(f"Erreur lors de la récupération de l'aperçu: {e}")
            return {}

    def get_my_cotisations(self):
        """Récupère les cotisations du membre connecté"""
        self.require_auth()
        try:
            current_user = self.get_current_user()
            member = self.get_member_by_username(current_user['username'])
            if not member:
                return []

            member_id = member[0]
            return self.get_cotisations_by_member(member_id)
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des cotisations: {e}")
            return []
    
