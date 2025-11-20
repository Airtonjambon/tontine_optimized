"""Modèle pour la gestion des distributions"""
from datetime import datetime
from models.database import DatabaseManager, Distribution, Membre, Tontine
from utils.validators import Validator, ValidationError
from utils.logger import logger
from sqlalchemy import func

class DistributionModel:
    def __init__(self):
        self.db = DatabaseManager()
    
    def create(self, data):
        """Crée une nouvelle distribution après validations métier."""
        beneficiaire_id = Validator.validate_required(data.get('beneficiaire_id'), 'Bénéficiaire')
        montant = Validator.validate_amount(data.get('montant'))
        tontine_id = Validator.validate_required(data.get('tontine_id'), 'Tontine')

        # Normalisation de la date
        date_distribution_input = data.get('date', datetime.now())
        date_distribution = Validator.validate_date(date_distribution_input)

        session = self.db.get_session()
        try:
            # Vérifier appartenance du bénéficiaire à la tontine
            from models.database import TontineMembre
            membership = session.query(TontineMembre).filter(
                TontineMembre.tontine_id == tontine_id,
                TontineMembre.membre_id == beneficiaire_id,
                TontineMembre.statut == 'Actif'
            ).first()
            if not membership:
                raise ValidationError("Le bénéficiaire n'appartient pas à cette tontine ou n'est pas actif")

            # Vérifier éligibilité (pas encore reçu dans le cycle actuel)
            from models.tontine_model import TontineModel
            tontine_model = TontineModel()
            eligible = tontine_model.get_eligible_beneficiaries(tontine_id)
            eligible_ids = [b[0] for b in eligible]
            if beneficiaire_id not in eligible_ids:
                raise ValidationError("Le bénéficiaire n'est pas éligible pour une distribution dans ce cycle")

            # Validation du montant disponible
            fonds_disponibles = tontine_model.get_distribution_amount(tontine_id)
            if int(montant) > fonds_disponibles:
                raise ValidationError(f"Montant demandé ({int(montant):,} FCFA) supérieur aux fonds disponibles ({fonds_disponibles:,} FCFA)")

            distribution = Distribution(
                tontine_id=int(tontine_id),
                beneficiaire_id=int(beneficiaire_id),
                montant=int(montant),
                date_distribution=date_distribution,
                statut=data.get('statut', 'En attente')
            )
            session.add(distribution)
            session.flush()  # Pour obtenir l'ID

            # Marquer le membre comme ayant reçu dans le système de tours
            if data.get('statut') == 'Complété':
                tontine_model.mark_member_as_received(tontine_id, beneficiaire_id)

            try:
                session.commit()
                distribution_id = distribution.id
                logger.info(f"Distribution créée: ID={distribution_id}, Bénéficiaire={beneficiaire_id}, Montant={montant} FCFA")
                return distribution_id
            except Exception as e:
                session.rollback()
                raise ValidationError(f"Erreur lors de l'enregistrement de la distribution: {e}")
        finally:
            session.close()

    def update_status(self, distribution_id, new_status):
        """Met à jour le statut d'une distribution"""
        valid_statuses = ['Complété', 'En attente', 'Annulé', 'Planifié']
        if new_status not in valid_statuses:
            raise ValidationError("Statut invalide")

        session = self.db.get_session()
        try:
            distribution = session.query(Distribution).filter(Distribution.id == distribution_id).first()
            if not distribution:
                raise ValueError("Distribution non trouvée")

            distribution.statut = new_status
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            logger.error(f"Erreur lors de la mise à jour du statut de la distribution: {e}")
            raise e
        finally:
            session.close()

    def get_all(self, page=1, per_page=50):
        """Récupère toutes les distributions"""
        session = self.db.get_session()
        try:
            distributions = session.query(
                Distribution.id,
                Membre.nom + ' ' + Membre.prenom,
                Distribution.montant,
                Distribution.date_distribution,
                Distribution.statut,
                Tontine.nom
            ).join(Membre, Membre.id == Distribution.beneficiaire_id).join(Tontine, Tontine.id == Distribution.tontine_id).order_by(Distribution.date_distribution.desc()).limit(per_page).offset((page - 1) * per_page).all()
            return distributions
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des distributions: {e}")
            raise e
        finally:
            session.close()
    
    def get_by_tontine(self, tontine_id):
        """Récupère les distributions d'une tontine"""
        session = self.db.get_session()
        try:
            distributions = session.query(Distribution.id, Membre.nom + ' ' + Membre.prenom, Distribution.montant, Distribution.date_distribution, Distribution.statut).join(Membre, Membre.id == Distribution.beneficiaire_id).filter(Distribution.tontine_id == tontine_id).order_by(Distribution.date_distribution.desc()).all()
            return distributions
        except Exception as e:
            print(f"Erreur lors de la récupération des distributions de la tontine: {e}")
            raise e
        finally:
            session.close()

    def get_by_member(self, membre_id):
        """Récupère les distributions reçues par un membre"""
        session = self.db.get_session()
        try:
            distributions = session.query(
                Distribution.id,
                Distribution.montant,
                Distribution.date_distribution,
                Distribution.statut,
                Tontine.nom
            ).join(Tontine, Tontine.id == Distribution.tontine_id).filter(Distribution.beneficiaire_id == membre_id).order_by(Distribution.date_distribution.desc()).all()
            return distributions
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des distributions du membre: {e}")
            raise e
        finally:
            session.close()
    
    def delete(self, distribution_id):
        """Supprime une distribution"""
        session = self.db.get_session()
        try:
            distribution = session.query(Distribution).filter(Distribution.id == distribution_id).first()
            if not distribution:
                return False

            session.delete(distribution)
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            logger.error(f"Erreur lors de la suppression de la distribution: {e}")
            raise e
        finally:
            session.close()

    def get_next_distribution_info(self, tontine_id):
        """Retourne les informations pour la prochaine distribution automatique"""
        session = self.db.get_session()
        try:
            # Récupérer le prochain bénéficiaire
            from models.tontine_model import TontineModel
            tontine_model = TontineModel()
            next_beneficiary_id = tontine_model.get_next_beneficiary(tontine_id)

            if not next_beneficiary_id:
                return None

            # Récupérer les infos du bénéficiaire
            from models.database import Membre
            beneficiary = session.query(Membre).filter(Membre.id == next_beneficiary_id).first()
            if not beneficiary:
                return None

            # Calculer le montant de distribution
            amount = tontine_model.get_distribution_amount(tontine_id)

            return {
                'beneficiary_id': next_beneficiary_id,
                'beneficiary_name': f"{beneficiary.nom} {beneficiary.prenom}",
                'amount': amount
            }

        except Exception as e:
            logger.error(f"Erreur lors de la récupération des infos de distribution automatique: {e}")
            return None
        finally:
            session.close()
