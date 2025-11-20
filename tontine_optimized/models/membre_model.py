"""Modèle pour la gestion des membres"""
from datetime import datetime
from models.database import DatabaseManager, Membre
from utils.validators import Validator, ValidationError
from utils.auth import AuthManager
from utils.logger import logger
from sqlalchemy import func, text

class MembreModel:
    def __init__(self):
        self.db = DatabaseManager()
        self.auth = AuthManager()
    
    def create(self, data):
        """Crée un nouveau membre avec validation et crée un utilisateur associé"""
        validated_data = Validator.validate_member_data(data)
        validated_data['date_inscription'] = datetime.now().strftime("%d/%m/%Y")

        try:
            session = self.db.get_session()
            # Trouver le plus petit ID disponible pour éviter les gaps
            lowest_id = self._get_lowest_available_id()
            membre = Membre(
                id=lowest_id,
                nom=validated_data['nom'],
                prenom=validated_data['prenom'],
                telephone=validated_data.get('telephone'),
                email=validated_data.get('email'),
                statut=validated_data['statut'],
                date_inscription=validated_data['date_inscription']
            )
            session.add(membre)
            try:
                session.commit()
                membre_id = membre.id
                
                # Créer automatiquement un utilisateur pour le membre
                try:
                    username = self._generate_username(validated_data['nom'])
                    # Aucun mot de passe n'étant disponible ici, on n'essaie plus de créer automatiquement l'utilisateur.
                except Exception as auth_error:
                    # Ne pas bloquer la création du membre si l'utilisateur existe déjà
                    print(f"Avertissement: Impossible de créer l'utilisateur: {auth_error}")
                
                return membre_id
            except Exception as e:
                session.rollback()
                if "UNIQUE constraint failed: membres.nom, membres.prenom" in str(e):
                    raise ValidationError("Un membre avec ce nom et prénom existe déjà")
                elif "UNIQUE constraint failed: membres.email" in str(e):
                    raise ValidationError("Cette adresse email est déjà utilisée")
                else:
                    raise ValidationError(f"Erreur lors de la création du membre: {e}")
            finally:
                session.close()
        except Exception as e:
            raise e
    
    def _generate_username(self, nom):
        """Génère un nom d'utilisateur unique à partir du nom"""
        return nom.lower().replace(" ", "")

    def get_by_user_username(self, username):
        """Heuristique pour retrouver un membre à partir du username.
        Essais: correspondance sur nom simple, puis sur nom.prenom.
        """
        session = self.db.get_session()
        try:
            # Essai 1: username = nom sans espaces
            nom_guess = username.strip().lower().replace('.', ' ').split(' ')[0]
            membre = session.query(Membre).filter(func.lower(Membre.nom) == nom_guess).first()
            if membre:
                return (membre.id, membre.nom, membre.prenom, membre.telephone, membre.email, membre.statut, membre.date_inscription)
            # Essai 2: username = nom.prenom
            parts = username.split('.')
            if len(parts) >= 2:
                nom = parts[0]
                prenom = '.'.join(parts[1:])
                membre = session.query(Membre).filter(func.lower(Membre.nom) == nom.lower(), func.lower(Membre.prenom) == prenom.lower()).first()
                if membre:
                    return (membre.id, membre.nom, membre.prenom, membre.telephone, membre.email, membre.statut, membre.date_inscription)
            return None
        except Exception as e:
            logger.error(f"Erreur lors de la recherche du membre par username: {e}")
            raise e
        finally:
            session.close()
 
    
    def get_all(self, page=1, per_page=50, search=None):
        """Récupère tous les membres avec pagination et recherche"""
        session = self.db.get_session()
        try:
            query = session.query(Membre)
            if search:
                search_term = f"%{search}%"
                query = query.filter(Membre.nom.like(search_term) | Membre.prenom.like(search_term) | Membre.email.like(search_term))
 
            total = query.count()
 
            query = query.order_by(Membre.id).limit(per_page).offset((page - 1) * per_page)
 
            membres = query.all()
 
            return [(m.id, m.nom, m.prenom, m.telephone, m.email, m.statut, m.date_inscription) for m in membres]
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des membres: {e}")
            raise e
        finally:
            session.close()
 
    
    def get_by_id(self, membre_id):
        """Récupère un membre par ID"""
        session = self.db.get_session()
        try:
            membre = session.query(Membre).filter(Membre.id == membre_id).first()
            if membre:
                return (membre.id, membre.nom, membre.prenom, membre.telephone, membre.email, membre.statut, membre.date_inscription, membre.updated_at)
            else:
                return None
        except Exception as e:
            print(f"Erreur lors de la récupération du membre: {e}")
            raise e
        finally:
            session.close()
 
    
    def update(self, membre_id, data):
        """Met à jour un membre"""
        validated_data = Validator.validate_member_data(data)
 
        """Met à jour un membre"""
        session = self.db.get_session()
        try:
            membre = session.query(Membre).filter(Membre.id == membre_id).first()
            if not membre:
                return False
 
            membre.nom = validated_data['nom']
            membre.prenom = validated_data['prenom']
            membre.telephone = validated_data.get('telephone')
            membre.email = validated_data.get('email')
            membre.statut = validated_data['statut']
            membre.updated_at = datetime.now()
 
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            logger.error(f"Erreur lors de la mise à jour du membre: {e}")
            raise e
        finally:
            session.close()
 
    
    def delete(self, membre_id):
        """Supprime un membre et toutes ses données liées, puis renumérote les IDs"""
        session = self.db.get_session()
        try:
            membre = session.query(Membre).filter(Membre.id == membre_id).first()
            if not membre:
                return False

            # Supprimer toutes les données liées en cascade
            session.delete(membre)
            session.commit()

            # Renuméroter les IDs des membres restants
            self._renumber_member_ids(session)

            return True
        except Exception as e:
            session.rollback()
            logger.error(f"Erreur lors de la suppression du membre: {e}")
            raise e
        finally:
            session.close()
 
    
    def get_count(self, search=None):
        """Compte le nombre total de membres"""
        session = self.db.get_session()
        try:
            query = session.query(Membre)
            if search:
                search_term = f"%{search}%"
                query = query.filter(Membre.nom.like(search_term) | Membre.prenom.like(search_term) | Membre.email.like(search_term))
 
            return query.count()
        except Exception as e:
            logger.error(f"Erreur lors du comptage des membres: {e}")
            raise e
        finally:
            session.close()
 
    
    def search(self, term):
        """Recherche des membres"""
        session = self.db.get_session()
        try:
            search_term = f"%{term}%"
            membres = session.query(Membre).filter(
                Membre.nom.like(search_term) | Membre.prenom.like(search_term) | Membre.telephone.like(search_term) | Membre.email.like(search_term)
            ).order_by(Membre.id).all()
 
            return [(m.id, m.nom, m.prenom, m.telephone, m.email, m.statut) for m in membres]
        except Exception as e:
            logger.error(f"Erreur lors de la recherche des membres: {e}")
            raise e
        finally:
            session.close()
 
    
    def get_active_members(self):
        """Récupère uniquement les membres actifs"""
        session = self.db.get_session()
        try:
            membres = session.query(Membre.id, Membre.nom, Membre.prenom).filter(Membre.statut == 'Actif').order_by(Membre.id).all()
            return membres
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des membres actifs: {e}")
            raise e
        finally:
            session.close()
 
    
    def delete_all(self):
        """Supprime TOUS les membres et toutes les données de l'application"""
        session = self.db.get_session()
        try:
            session.query(Membre).delete()
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            logger.error(f"Erreur lors de la suppression complète: {e}")
            raise e
        finally:
            session.close()

    def _get_lowest_available_id(self):
        """Trouve le plus petit ID disponible pour éviter les gaps après suppression"""
        session = self.db.get_session()
        try:
            # Récupérer tous les IDs existants
            existing_ids = session.query(Membre.id).order_by(Membre.id).all()
            existing_ids = [row[0] for row in existing_ids]

            # Trouver le plus petit ID manquant
            id = 1
            while id in existing_ids:
                id += 1
            return id
        except Exception as e:
            logger.error(f"Erreur lors de la recherche de l'ID disponible: {e}")
            # En cas d'erreur, retourner un ID basé sur le max + 1
            max_id = session.query(func.max(Membre.id)).scalar() or 0
            return max_id + 1
        finally:
            session.close()

    def _renumber_member_ids(self, session):
        """Renumérote tous les IDs des membres de manière séquentielle"""
        try:
            # Récupérer tous les membres triés par ID actuel
            membres = session.query(Membre).order_by(Membre.id).all()

            # Renuméroter de 1 à n
            for new_id, membre in enumerate(membres, start=1):
                if membre.id != new_id:
                    # Mettre à jour l'ID
                    old_id = membre.id
                    membre.id = new_id

                    # Mettre à jour les références dans les autres tables
                    # tontine_membres
                    session.execute(text("UPDATE tontine_membres SET membre_id = :new_id WHERE membre_id = :old_id"), {"new_id": new_id, "old_id": old_id})
                    # cotisations
                    session.execute(text("UPDATE cotisations SET membre_id = :new_id WHERE membre_id = :old_id"), {"new_id": new_id, "old_id": old_id})
                    # distributions
                    session.execute(text("UPDATE distributions SET beneficiaire_id = :new_id WHERE beneficiaire_id = :old_id"), {"new_id": new_id, "old_id": old_id})
                    # sanctions
                    session.execute(text("UPDATE sanctions SET membre_id = :new_id WHERE membre_id = :old_id"), {"new_id": new_id, "old_id": old_id})
                    # prets
                    session.execute(text("UPDATE prets SET membre_id = :new_id WHERE membre_id = :old_id"), {"new_id": new_id, "old_id": old_id})
                    # tontine_tours
                    session.execute(text("UPDATE tontine_tours SET membre_id = :new_id WHERE membre_id = :old_id"), {"new_id": new_id, "old_id": old_id})

            session.commit()
        except Exception as e:
            session.rollback()
            logger.error(f"Erreur lors de la renumérotation des IDs: {e}")
            raise e
