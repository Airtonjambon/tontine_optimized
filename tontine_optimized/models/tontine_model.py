"""Modèle pour la gestion des tontines"""
from datetime import datetime
from models.database import DatabaseManager, Tontine, TontineMembre, Membre, TontineCycle, TontineTour
from utils.validators import Validator, ValidationError
from sqlalchemy import func

class TontineModel:
    def __init__(self):
        self.db = DatabaseManager()
    
    def create(self, data):
        """Crée une nouvelle tontine. Le premier cycle sera créé lors de l'ajout du premier membre."""
        nom = Validator.validate_required(data.get('nom'), 'Nom')
        type_tontine = Validator.validate_required(data.get('type'), 'Type')
        frequence = Validator.validate_required(data.get('frequence'), 'Fréquence')
        montant = Validator.validate_amount(data.get('montant'))

        if type_tontine not in ['Classique', 'Commerciale', 'Solidaire']:
            raise ValidationError("Type de tontine invalide")
        if frequence not in ['Mensuelle', 'Hebdomadaire', 'Bimensuelle']:
            raise ValidationError("Fréquence invalide")

        with self.db.transaction() as session:
            tontine = Tontine(
                nom=nom,
                type=type_tontine,
                frequence=frequence,
                montant=int(montant),
                statut='Active',
                description=Validator.escape_html(data.get('description', '')),
                date_creation=datetime.now().strftime("%Y-%m-%d")
            )
            session.add(tontine)
            session.flush()
            return tontine.id
    
    def get_all(self):
        session = self.db.get_session()
        try:
            tontines = session.query(
                Tontine.id, Tontine.nom, Tontine.type, Tontine.frequence, Tontine.montant,
                Tontine.statut, Tontine.description,
                func.count(TontineMembre.membre_id).label('nb_membres')
            ).outerjoin(TontineMembre, Tontine.id == TontineMembre.tontine_id)
            tontines = tontines.group_by(
                Tontine.id, Tontine.nom, Tontine.type, Tontine.frequence,
                Tontine.montant, Tontine.statut, Tontine.description
            ).order_by(Tontine.nom).all()
            return tontines
        finally:
            session.close()
    
    def get_by_id(self, tontine_id):
        session = self.db.get_session()
        try:
            result = session.query(
                Tontine.id, Tontine.nom, Tontine.type, Tontine.frequence, Tontine.montant,
                Tontine.statut, Tontine.description,
                func.count(TontineMembre.membre_id).label('nb_membres'),
                Tontine.date_creation
            ).outerjoin(TontineMembre, Tontine.id == TontineMembre.tontine_id).filter(
                Tontine.id == tontine_id
            ).group_by(
                Tontine.id, Tontine.nom, Tontine.type, Tontine.frequence,
                Tontine.montant, Tontine.statut, Tontine.description, Tontine.date_creation
            ).first()
            return result
        finally:
            session.close()
    
    def update(self, tontine_id, data):
        nom = Validator.validate_required(data.get('nom'), 'Nom')
        type_tontine = Validator.validate_required(data.get('type'), 'Type')
        frequence = Validator.validate_required(data.get('frequence'), 'Fréquence')
        montant = Validator.validate_amount(data.get('montant'))
        
        session = self.db.get_session()
        try:
            tontine = session.query(Tontine).filter(Tontine.id == tontine_id).first()
            if not tontine:
                return False
            tontine.nom = nom
            tontine.type = type_tontine
            tontine.frequence = frequence
            tontine.montant = int(montant)
            tontine.description = Validator.escape_html(data.get('description', ''))
            session.commit()
            return True
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    def delete(self, tontine_id):
        session = self.db.get_session()
        try:
            tontine = session.query(Tontine).filter(Tontine.id == tontine_id).first()
            if not tontine:
                return False
            session.delete(tontine)
            session.commit()
            return True
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    def _get_active_cycle(self, session, tontine_id):
        return session.query(TontineCycle).filter(
            TontineCycle.tontine_id == tontine_id, TontineCycle.statut == 'Actif'
        ).order_by(TontineCycle.numero.desc()).first()

    def _ensure_cycle(self, session, tontine_id):
        cycle = self._get_active_cycle(session, tontine_id)
        if cycle:
            return cycle
        # créer un nouveau cycle avec numero = max + 1
        last = session.query(func.coalesce(func.max(TontineCycle.numero), 0)).filter(
            TontineCycle.tontine_id == tontine_id
        ).scalar()
        new_cycle = TontineCycle(
            tontine_id=tontine_id,
            numero=int(last) + 1,
            date_debut=datetime.now().strftime("%Y-%m-%d"),
            statut='Actif'
        )
        session.add(new_cycle)
        session.flush()
        return new_cycle

    def add_member(self, tontine_id, membre_id):
        session = self.db.get_session()
        try:
            with session.no_autoflush:
                # Vérifier si le membre est déjà dans la tontine
                existing = session.query(TontineMembre).filter(
                    TontineMembre.tontine_id == tontine_id,
                    TontineMembre.membre_id == membre_id
                ).first()
                if existing:
                    raise ValidationError("Le membre est déjà dans cette tontine")

                # ajouter membre
                tm = TontineMembre(
                    tontine_id=tontine_id,
                    membre_id=membre_id,
                    date_adhesion=datetime.now().strftime("%Y-%m-%d")
                )
                session.add(tm)
                # générer/mettre à jour tours du cycle actif (ajout en fin d'ordre)
                cycle = self._ensure_cycle(session, tontine_id)
                max_ordre = session.query(func.coalesce(func.max(TontineTour.ordre), 0)).filter(
                    TontineTour.cycle_id == cycle.id
                ).scalar()
                session.add(TontineTour(
                    cycle_id=cycle.id,
                    ordre=int(max_ordre) + 1,
                    membre_id=membre_id,
                    statut_distribution='En attente'
                ))
            session.commit()
            return True
        except ValidationError:
            session.rollback()
            raise
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def update_member_status(self, tontine_id, membre_id, new_status):
        if new_status not in ['Actif', 'Suspendu', 'Parti']:
            raise ValidationError("Statut invalide.")
        session = self.db.get_session()
        try:
            tm = session.query(TontineMembre).filter(
                TontineMembre.tontine_id == tontine_id,
                TontineMembre.membre_id == membre_id
            ).first()
            if not tm:
                return False
            tm.statut = new_status
            session.commit()
            return True
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()
    
    def get_members(self, tontine_id):
        session = self.db.get_session()
        try:
            return session.query(
                Membre.id, Membre.nom, Membre.prenom, Membre.telephone, Membre.email
            ).join(TontineMembre, Membre.id == TontineMembre.membre_id).filter(
                TontineMembre.tontine_id == tontine_id
            ).order_by(Membre.nom, Membre.prenom).all()
        finally:
            session.close()

    def get_tontines_for_member(self, membre_id):
        session = self.db.get_session()
        try:
            return session.query(
                Tontine.id, Tontine.nom, Tontine.type, Tontine.frequence, Tontine.montant,
                func.coalesce(TontineMembre.statut, 'Actif').label('statut'), TontineMembre.date_adhesion
            ).join(TontineMembre, Tontine.id == TontineMembre.tontine_id).filter(
                TontineMembre.membre_id == membre_id
            ).order_by(Tontine.nom).all()
        finally:
            session.close()
    
    def get_active_tontines(self):
        session = self.db.get_session()
        try:
            return session.query(Tontine.id, Tontine.nom).filter(Tontine.statut == 'Active').order_by(Tontine.nom).all()
        finally:
            session.close()
 
    def get_eligible_beneficiaries(self, tontine_id):
        session = self.db.get_session()
        try:
            # S'assurer qu'un cycle actif existe
            cycle = self._ensure_cycle(session, tontine_id)

            # Membres actifs qui n'ont pas encore reçu dans le cycle actif
            sub = session.query(TontineTour.membre_id).filter(
                TontineTour.cycle_id == cycle.id,
                TontineTour.statut_distribution == 'Complété'
            )
            membres = session.query(Membre.id, Membre.nom, Membre.prenom).join(
                TontineMembre, Membre.id == TontineMembre.membre_id
            ).filter(
                TontineMembre.tontine_id == tontine_id,
                func.coalesce(TontineMembre.statut, 'Actif') == 'Actif',
                ~Membre.id.in_(sub)
            ).order_by(Membre.nom, Membre.prenom).all()
            return membres
        finally:
            session.close()
 
    def get_next_beneficiary(self, tontine_id):
        session = self.db.get_session()
        try:
            cycle = self._get_active_cycle(session, tontine_id)
            if not cycle:
                return None
            tour = session.query(TontineTour).filter(
                TontineTour.cycle_id == cycle.id,
                TontineTour.statut_distribution == 'En attente'
            ).order_by(TontineTour.ordre.asc()).first()
            return tour.membre_id if tour else None
        finally:
            session.close()

    def mark_member_as_received(self, tontine_id, membre_id):
        with self.db.transaction() as session:
            cycle = self._ensure_cycle(session, tontine_id)
            tour = session.query(TontineTour).filter(
                TontineTour.cycle_id == cycle.id,
                TontineTour.membre_id == membre_id
            ).first()
            if not tour or tour.statut_distribution == 'Complété':
                return False
            tour.statut_distribution = 'Complété'
            tour.date_distribution = datetime.now().strftime("%Y-%m-%d")
            # Clôture de cycle si tous complétés
            remaining = session.query(TontineTour).filter(
                TontineTour.cycle_id == cycle.id,
                TontineTour.statut_distribution == 'En attente'
            ).count()
            if remaining == 0:
                cycle.statut = 'Clos'
                cycle.date_fin = datetime.now().strftime("%Y-%m-%d")
            return True
 
    def reset_cycle(self, tontine_id):
        with self.db.transaction() as session:
            # Clore le cycle courant si encore actif puis en créer un nouveau avec même ordre de membres
            active = self._get_active_cycle(session, tontine_id)
            if active and active.statut != 'Clos':
                active.statut = 'Clos'
                active.date_fin = datetime.now().strftime("%Y-%m-%d")
            # nouveau cycle
            new_cycle = self._ensure_cycle(session, tontine_id)
            if new_cycle and session.query(TontineTour).filter(TontineTour.cycle_id == new_cycle.id).count() == 0:
                # Reprendre les membres actifs et créer l'ordre par nom
                membres = session.query(TontineMembre.membre_id).filter(
                    TontineMembre.tontine_id == tontine_id,
                    func.coalesce(TontineMembre.statut, 'Actif') == 'Actif'
                ).all()
                for i, (mid,) in enumerate(membres, start=1):
                    session.add(TontineTour(
                        cycle_id=new_cycle.id,
                        ordre=i,
                        membre_id=mid,
                        statut_distribution='En attente'
                    ))
            return True

    def remove_member_from_tontine(self, tontine_id, membre_id):
        """Retire un membre d'une tontine et met à jour les tours."""
        with self.db.transaction() as session:
            # Supprimer le membre de la tontine
            tm = session.query(TontineMembre).filter(
                TontineMembre.tontine_id == tontine_id,
                TontineMembre.membre_id == membre_id
            ).first()
            if not tm:
                return False
            session.delete(tm)

            # Supprimer les tours du membre dans le cycle actif
            cycle = self._get_active_cycle(session, tontine_id)
            if cycle:
                tours_to_delete = session.query(TontineTour).filter(
                    TontineTour.cycle_id == cycle.id,
                    TontineTour.membre_id == membre_id
                ).all()
                for tour in tours_to_delete:
                    session.delete(tour)

                # Réorganiser l'ordre des tours restants
                remaining_tours = session.query(TontineTour).filter(
                    TontineTour.cycle_id == cycle.id
                ).order_by(TontineTour.ordre).all()

                for i, tour in enumerate(remaining_tours, start=1):
                    tour.ordre = i

            return True

    def get_distribution_amount(self, tontine_id):
        """Calcule le montant à distribuer pour une tontine basé sur les cotisations accumulées"""
        session = self.db.get_session()
        try:
            # Récupérer la tontine
            tontine = session.query(Tontine).filter(Tontine.id == tontine_id).first()
            if not tontine:
                return 0

            # Compter les membres actifs
            active_members_count = session.query(func.count(TontineMembre.membre_id)).filter(
                TontineMembre.tontine_id == tontine_id,
                func.coalesce(TontineMembre.statut, 'Actif') == 'Actif'
            ).scalar()

            if active_members_count == 0:
                return 0

            # Calculer le total des cotisations pour cette tontine
            total_cotisations = session.query(func.coalesce(func.sum(Cotisation.montant), 0)).filter(
                Cotisation.tontine_id == tontine_id
            ).scalar()

            # Calculer le total des distributions déjà effectuées
            total_distributions = session.query(func.coalesce(func.sum(Distribution.montant), 0)).filter(
                Distribution.tontine_id == tontine_id,
                Distribution.statut == 'Complété'
            ).scalar()

            # Fonds disponibles = cotisations - distributions
            fonds_disponibles = total_cotisations - total_distributions

            # Montant par membre = fonds disponibles / membres actifs
            montant_par_membre = fonds_disponibles // active_members_count if active_members_count > 0 else 0

            # Assurer que le montant ne dépasse pas le montant de cotisation de base
            # (sécurité pour éviter les distributions excessives)
            montant_max = tontine.montant * active_members_count
            montant_par_membre = min(montant_par_membre, montant_max // active_members_count) if active_members_count > 0 else 0

            return max(0, montant_par_membre)

        except Exception as e:
            logger.error(f"Erreur lors du calcul du montant de distribution: {e}")
            raise e
        finally:
            session.close()

    def get_cycle_funds_info(self, tontine_id):
        """Retourne les informations financières détaillées d'un cycle"""
        session = self.db.get_session()
        try:
            # Récupérer le cycle actif
            cycle = self._get_active_cycle(session, tontine_id)
            if not cycle:
                return {
                    'cycle_numero': 0,
                    'total_cotisations': 0,
                    'total_distributions': 0,
                    'fonds_disponibles': 0,
                    'membres_actifs': 0,
                    'distributions_effectuees': 0,
                    'distributions_restantes': 0
                }

            # Compter les membres actifs
            membres_actifs = session.query(func.count(TontineMembre.membre_id)).filter(
                TontineMembre.tontine_id == tontine_id,
                func.coalesce(TontineMembre.statut, 'Actif') == 'Actif'
            ).scalar()

            # Total cotisations pour cette tontine
            total_cotisations = session.query(func.coalesce(func.sum(Cotisation.montant), 0)).filter(
                Cotisation.tontine_id == tontine_id
            ).scalar()

            # Total distributions complétées
            total_distributions = session.query(func.coalesce(func.sum(Distribution.montant), 0)).filter(
                Distribution.tontine_id == tontine_id,
                Distribution.statut == 'Complété'
            ).scalar()

            # Distributions dans ce cycle
            distributions_cycle = session.query(func.count(Distribution.id)).filter(
                Distribution.tontine_id == tontine_id,
                Distribution.statut == 'Complété'
            ).scalar()

            return {
                'cycle_numero': cycle.numero,
                'total_cotisations': total_cotisations,
                'total_distributions': total_distributions,
                'fonds_disponibles': total_cotisations - total_distributions,
                'membres_actifs': membres_actifs,
                'distributions_effectuees': distributions_cycle,
                'distributions_restantes': max(0, membres_actifs - distributions_cycle)
            }

        except Exception as e:
            logger.error(f"Erreur lors de la récupération des infos financières du cycle: {e}")
            return {}
        finally:
            session.close()
