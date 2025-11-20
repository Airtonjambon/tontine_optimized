"""Modèle pour la gestion des sanctions"""
from datetime import datetime
from models.database import DatabaseManager, Sanction, Membre
from utils.validators import Validator, ValidationError
from sqlalchemy import func
 
class SanctionModel:
    def __init__(self):
        self.db = DatabaseManager()
    
    def create(self, data):
        """Crée une nouvelle sanction"""
        membre_id = Validator.validate_required(data.get('membre_id'), 'Membre')
        motif = Validator.validate_required(data.get('motif'), 'Motif')
        montant = Validator.validate_amount(data.get('montant'))
        date_sanction = data.get('date', datetime.now().strftime("%d/%m/%Y"))
        
        Validator.validate_date(date_sanction)
        
        session = self.db.get_session()
        try:
            sanction = Sanction(
                membre_id=int(membre_id),
                motif=motif,
                montant=int(montant),
                date_sanction=date_sanction,
                statut=data.get('statut', 'En attente')
            )
            session.add(sanction)
            session.commit()
            return sanction.id
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_all(self, page=1, per_page=50):
        """Récupère toutes les sanctions"""
        session = self.db.get_session()
        try:
            offset = (page - 1) * per_page
            sanctions = session.query(
                Sanction.id,
                Membre.nom + ' ' + Membre.prenom,
                Sanction.motif,
                Sanction.montant,
                Sanction.date_sanction,
                Sanction.statut
            ).join(Membre, Membre.id == Sanction.membre_id).order_by(Sanction.date_sanction.desc()).limit(per_page).offset(offset).all()
            return sanctions
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des sanctions: {e}")
            raise e
        finally:
            session.close()
    
    def get_by_member(self, membre_id):
        """Récupère les sanctions d'un membre"""
        session = self.db.get_session()
        try:
            sanctions = session.query(Sanction.id, Sanction.motif, Sanction.montant, Sanction.date_sanction, Sanction.statut).filter(Sanction.membre_id == membre_id).order_by(Sanction.date_sanction.desc()).all()
            return sanctions
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des sanctions du membre: {e}")
            raise e
        finally:
            session.close()
    
    def update_status(self, sanction_id, new_status):
        """Met à jour le statut d'une sanction"""
        valid_statuses = ['En attente', 'Réglé', 'Annulé']
        if new_status not in valid_statuses:
            raise ValidationError("Statut invalide")
        
        session = self.db.get_session()
        try:
            sanction = session.query(Sanction).filter(Sanction.id == sanction_id).first()
            if not sanction:
                return False
 
            sanction.statut = new_status
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            print(f"Erreur lors de la mise à jour du statut de la sanction: {e}")
            raise e
        finally:
            session.close()
    
    def get_pending_amount(self, membre_id=None):
        """Calcule le montant total des sanctions en attente"""
        session = self.db.get_session()
        try:
            if membre_id:
                total = session.query(func.coalesce(func.sum(Sanction.montant), 0)).filter(Sanction.membre_id == membre_id, Sanction.statut == 'En attente').scalar()
            else:
                total = session.query(func.coalesce(func.sum(Sanction.montant), 0)).filter(Sanction.statut == 'En attente').scalar()
            return total
        except Exception as e:
            logger.error(f"Erreur lors du calcul du montant total des sanctions en attente: {e}")
            raise e
        finally:
            session.close()
    
    def delete(self, sanction_id):
        """Supprime une sanction"""
        session = self.db.get_session()
        try:
            sanction = session.query(Sanction).filter(Sanction.id == sanction_id).first()
            if not sanction:
                return False
 
            session.delete(sanction)
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            logger.error(f"Erreur lors de la suppression de la sanction: {e}")
            raise e
        finally:
            session.close()