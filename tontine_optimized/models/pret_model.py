"""Modèle pour la gestion des prêts"""
from datetime import datetime, timedelta
from models.database import DatabaseManager, Pret, Membre
from utils.validators import Validator, ValidationError
from utils.logger import logger
from sqlalchemy import func

class PretModel:
    def __init__(self):
        self.db = DatabaseManager()
    
    def create(self, data):
        """Crée un nouveau prêt"""
        membre_id = Validator.validate_required(data.get('membre_id'), 'Membre')
        montant = Validator.validate_amount(data.get('montant'))
        taux = self.validate_taux(data.get('taux'))
        date_pret_input = data.get('date_pret', datetime.now())
        date_echeance_input = Validator.validate_required(data.get('date_echeance'), 'Date échéance')
        
        # Normaliser en YYYY-MM-DD pour stockage
        date_pret = Validator.validate_date(date_pret_input)
        date_echeance = Validator.validate_date(date_echeance_input)
        
        session = self.db.get_session()
        try:
            pret = Pret(
                membre_id=int(membre_id),
                montant=int(montant),
                taux=float(taux),
                date_pret=date_pret,
                date_echeance=date_echeance,
                statut='En cours',
                description=data.get('description', '')
            )
            session.add(pret)
            try:
                session.commit()
                return pret.id
            except Exception as e:
                session.rollback()
                raise ValidationError(f"Erreur lors de l'enregistrement du prêt: {e}")
        finally:
            session.close()
    
    def validate_taux(self, taux):
        """Valide le taux d'intérêt"""
        if not taux:
            raise ValidationError("Taux d'intérêt requis")
        
        try:
            taux_float = float(str(taux).replace(',', '.').strip())
            if taux_float < 0 or taux_float > 100:
                raise ValidationError("Taux doit être entre 0 et 100%")
            return taux_float
        except (ValueError, TypeError):
            raise ValidationError("Taux d'intérêt invalide")
    
    def get_all(self, page=1, per_page=50):
        """Récupère tous les prêts"""
        session = self.db.get_session()
        try:
            query = session.query(Pret, Membre.nom, Membre.prenom).join(Membre, Membre.id == Pret.membre_id).order_by(Pret.date_echeance)
            query = query.limit(per_page).offset((page - 1) * per_page)
            prets = query.all()

            # Convertit les résultats en une liste de dictionnaires
            result = []
            for pret, nom, prenom in prets:
                result.append({
                    'id': pret.id,
                    'membre': f"{nom} {prenom}",
                    'montant': pret.montant,
                    'taux': pret.taux,
                    'date_pret': pret.date_pret,
                    'date_echeance': pret.date_echeance,
                    'statut': pret.statut,
                    'description': pret.description
                })
            return result
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des prêts: {e}")
            raise e
        finally:
            session.close()
    
    def get_by_member(self, membre_id):
        """Récupère les prêts d'un membre"""
        session = self.db.get_session()
        try:
            prets = session.query(Pret).filter(Pret.membre_id == membre_id).order_by(Pret.date_pret.desc()).all()
            return prets
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des prêts du membre: {e}")
            raise e
        finally:
            session.close()
    
    def get_overdue_loans(self):
        """Récupère les prêts en retard"""
        session = self.db.get_session()
        try:
            prets = session.query(Pret, Membre.nom, Membre.prenom).join(Membre, Membre.id == Pret.membre_id).filter(Pret.statut == 'En cours', Pret.date_echeance < datetime.now().strftime("%Y-%m-%d")).order_by(Pret.date_echeance).all()
            return prets
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des prêts en retard: {e}")
            raise e
        finally:
            session.close()
    
    def calculate_interest(self, pret_id):
        """Calcule les intérêts d'un prêt"""
        session = self.db.get_session()
        try:
            pret = session.query(Pret).filter(Pret.id == pret_id).first()
            if not pret:
                return None
 
            # Calculer la durée en jours (compat: accepte dd/mm/YYYY et YYYY-MM-DD)
            def parse_date(s):
                for fmt in ("%Y-%m-%d", "%d/%m/%Y"):
                    try:
                        return datetime.strptime(s, fmt)
                    except ValueError:
                        continue
                raise ValueError("Format de date de prêt invalide")
            date_debut = parse_date(pret.date_pret)
            date_fin = parse_date(pret.date_echeance)
            duree_jours = (date_fin - date_debut).days
 
            # Intérêts = Capital × Taux × Durée / 365
            interets = pret.montant * (pret.taux / 100) * (duree_jours / 365)
            return round(interets, 0)
        except Exception as e:
            logger.error(f"Erreur lors du calcul des intérêts: {e}")
            return None
        finally:
            session.close()
    
    def update_status(self, pret_id, new_status):
        """Met à jour le statut d'un prêt"""
        valid_statuses = ['En cours', 'Remboursé', 'En retard', 'Annulé']
        if new_status not in valid_statuses:
            raise ValidationError("Statut invalide")
        
        session = self.db.get_session()
        try:
            pret = session.query(Pret).filter(Pret.id == pret_id).first()
            if not pret:
                return False
 
            pret.statut = new_status
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            logger.error(f"Erreur lors de la mise à jour du statut du prêt: {e}")
            raise e
        finally:
            session.close()
    
    def get_total_active_loans(self, membre_id=None):
        """Calcule le montant total des prêts actifs"""
        session = self.db.get_session()
        try:
            if membre_id:
                total = session.query(func.coalesce(func.sum(Pret.montant), 0)).filter(Pret.membre_id == membre_id, Pret.statut == 'En cours').scalar()
            else:
                total = session.query(func.coalesce(func.sum(Pret.montant), 0)).filter(Pret.statut == 'En cours').scalar()
            return total
        except Exception as e:
            logger.error(f"Erreur lors du calcul du montant total des prêts actifs: {e}")
            raise e
        finally:
            session.close()
    
    def delete(self, pret_id):
        """Supprime un prêt"""
        session = self.db.get_session()
        try:
            pret = session.query(Pret).filter(Pret.id == pret_id).first()
            if not pret:
                return False
 
            session.delete(pret)
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            logger.error(f"Erreur lors de la suppression du prêt: {e}")
            raise e
        finally:
            session.close()