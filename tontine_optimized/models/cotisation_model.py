"""Modèle pour la gestion des cotisations"""
from datetime import datetime
from models.database import DatabaseManager, Cotisation, Membre, Tontine
from utils.validators import Validator, ValidationError
from utils.logger import logger
from sqlalchemy import func

class CotisationModel:
    def __init__(self):
        self.db = DatabaseManager()
    
    def create(self, data):
        """Enregistre une nouvelle cotisation après validation des règles métier."""
        membre_id = Validator.validate_required(data.get('membre_id'), 'Membre')
        montant = Validator.validate_amount(data.get('montant'))
        tontine_id = data.get('tontine_id')
        
        # Normaliser la date
        date_cotisation_input = data.get('date', datetime.now())
        date_cotisation = Validator.validate_date(date_cotisation_input)
        
        session = self.db.get_session()
        try:
            # Vérifier appartenance du membre à la tontine si une tontine est spécifiée
            if tontine_id is not None:
                # Vérifier via SQL direct car modèle TontineMembre est défini dans database
                from models.database import TontineMembre
                membership = session.query(TontineMembre).filter(
                    TontineMembre.tontine_id == tontine_id,
                    TontineMembre.membre_id == membre_id,
                    TontineMembre.statut == 'Actif'
                ).first()
                if not membership:
                    raise ValidationError("Le membre n'appartient pas à cette tontine ou n'est pas actif")
            
            # Empêcher doublon de cotisation pour le même mois/année et la même tontine
            year_month = date_cotisation[:7]  # 'YYYY-MM'
            exists = session.query(Cotisation).filter(
                Cotisation.membre_id == membre_id,
                (Cotisation.tontine_id == tontine_id) if tontine_id is not None else (Cotisation.tontine_id.is_(None)),
                func.strftime('%Y-%m', Cotisation.date_cotisation) == year_month
            ).first()
            if exists:
                raise ValidationError("Cotisation déjà enregistrée pour cette période")
            
            cotisation = Cotisation(
                membre_id=int(membre_id),
                tontine_id=tontine_id,
                montant=int(montant),
                date_cotisation=date_cotisation
            )
            session.add(cotisation)
            session.commit()
            return cotisation.id
        except ValidationError:
            session.rollback()
            raise
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def get_all(self, page=1, per_page=50):
        """Récupère toutes les cotisations avec pagination"""
        session = self.db.get_session()
        try:
            query = session.query(
                Cotisation.id,
                Membre.nom + ' ' + Membre.prenom,
                Cotisation.montant,
                Cotisation.date_cotisation,
                Tontine.nom
            ).join(Membre, Membre.id == Cotisation.membre_id).join(Tontine, Tontine.id == Cotisation.tontine_id).order_by(Cotisation.id.desc())
 
            query = query.limit(per_page).offset((page - 1) * per_page)
            cotisations = query.all()
            return cotisations
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des cotisations: {e}")
            raise e
        finally:
            session.close()
 
    def get_by_member(self, membre_id):
        """Récupère les cotisations d'un membre"""
        session = self.db.get_session()
        try:
            cotisations = session.query(Cotisation.id, Cotisation.montant, Cotisation.date_cotisation, func.coalesce(Tontine.nom, 'Cotisation générale')).outerjoin(Tontine, Tontine.id == Cotisation.tontine_id).filter(Cotisation.membre_id == membre_id).order_by(Cotisation.date_cotisation.desc()).all()
            return cotisations
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des cotisations du membre: {e}")
            raise e
        finally:
            session.close()
 
    def get_by_tontine(self, tontine_id):
        """Récupère les cotisations d'une tontine"""
        session = self.db.get_session()
        try:
            cotisations = session.query(Cotisation.id, Membre.nom + ' ' + Membre.prenom, Cotisation.montant, Cotisation.date_cotisation).join(Membre, Membre.id == Cotisation.membre_id).filter(Cotisation.tontine_id == tontine_id).order_by(Cotisation.date_cotisation.desc()).all()
            return cotisations
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des cotisations de la tontine: {e}")
            raise e
        finally:
            session.close()
 
    def get_total_by_member(self, membre_id):
        """Calcule le total des cotisations d'un membre"""
        session = self.db.get_session()
        try:
            total = session.query(func.coalesce(func.sum(Cotisation.montant), 0)).filter(Cotisation.membre_id == membre_id).scalar()
            return total
        except Exception as e:
            print(f"Erreur lors du calcul du total des cotisations du membre: {e}")
            raise e
        finally:
            session.close()

    def get_total_by_tontine(self, tontine_id):
        """Calcule le total des cotisations d'une tontine"""
        session = self.db.get_session()
        try:
            total = session.query(func.coalesce(func.sum(Cotisation.montant), 0)).filter(Cotisation.tontine_id == tontine_id).scalar()
            return total
        except Exception as e:
            logger.error(f"Erreur lors du calcul du total des cotisations de la tontine: {e}")
            raise e
        finally:
            session.close()
 
    def get_monthly_stats(self, year=None, month=None):
        """Statistiques mensuelles des cotisations"""
        session = self.db.get_session()
        try:
            if not year:
                year = datetime.now().year
            if not month:
                month = datetime.now().month
 
            # Utilise les fonctions de date de SQLite pour extraire l'année et le mois
            result = session.query(
                func.count().label("nb_cotisations"),
                func.coalesce(func.sum(Cotisation.montant), 0).label("total_montant"),
                func.coalesce(func.avg(Cotisation.montant), 0).label("montant_moyen")
            ).filter(func.strftime('%Y', Cotisation.date_cotisation) == str(year), func.strftime('%m', Cotisation.date_cotisation) == f"{month:02d}").first()
 
            return result
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des statistiques mensuelles des cotisations: {e}")
            raise e
        finally:
            session.close()
 
    def delete(self, cotisation_id):
        """Supprime une cotisation"""
        session = self.db.get_session()
        try:
            cotisation = session.query(Cotisation).filter(Cotisation.id == cotisation_id).first()
            if cotisation:
                session.delete(cotisation)
                session.commit()
                return True
            else:
                return False
        except Exception as e:
            session.rollback()
            logger.error(f"Erreur lors de la suppression de la cotisation: {e}")
            raise e
        finally:
            session.close()
 
    def get_count(self):
        """Compte le nombre total de cotisations"""
        session = self.db.get_session()
        try:
            count = session.query(Cotisation).count()
            return count
        except Exception as e:
            logger.error(f"Erreur lors du comptage des cotisations: {e}")
            raise e
        finally:
            session.close()
