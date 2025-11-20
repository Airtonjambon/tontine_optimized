"""Gestionnaire de base de données optimisé avec SQLAlchemy"""
import os
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, Boolean, func, text, inspect, ForeignKey, UniqueConstraint, Index, event
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from contextlib import contextmanager
from datetime import datetime
from config.settings import DATABASE_PATH
from utils.logger import logger

Base = declarative_base()

class DatabaseManager:
    def __init__(self):
        self.engine = None
        self.Session = None
        try:
            # Activer foreign_keys au connect et préparer l'engine
            self.engine = create_engine(
                f'sqlite:///{DATABASE_PATH}',
                connect_args={"check_same_thread": False}
            )

            # Activer PRAGMA foreign_keys à chaque connexion
            @event.listens_for(self.engine, "connect")
            def set_sqlite_pragma(dbapi_connection, connection_record):
                cursor = dbapi_connection.cursor()
                cursor.execute("PRAGMA foreign_keys=ON")
                cursor.close()

            Base.metadata.create_all(self.engine)
            self.Session = sessionmaker(bind=self.engine)
            
            # Vérifier et migrer le schéma si nécessaire
            self._migrate_schema()
            
            logger.info("Base de données initialis��e avec succès via SQLAlchemy")
        except Exception as e:
            logger.error(f"Erreur lors de la connexion à la base de données: {e}")
            raise e

    @contextmanager
    def transaction(self):
        """Context manager pour une transaction atomique multi-tables."""
        session = self.get_session()
        try:
            yield session
            session.commit()
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
    
    def _migrate_schema(self):
        """Migrations simples: colonnes manquantes et tables de cycles/tours si absentes."""
        try:
            session = self.get_session()
            inspector_obj = inspect(self.engine)
            
            # Vérifier la table membres: ajout user_id
            if 'membres' in inspector_obj.get_table_names():
                columns = [c['name'] for c in inspector_obj.get_columns('membres')]
                if 'user_id' not in columns:
                    logger.warning("Ajout de la colonne user_id à la table membres")
                    session.execute(text(
                        "ALTER TABLE membres ADD COLUMN user_id INTEGER"
                    ))
                    session.commit()
            
            # Vérifier la table cotisations
            if 'cotisations' in inspector_obj.get_table_names():
                columns = [c['name'] for c in inspector_obj.get_columns('cotisations')]
                if 'date_cotisation' not in columns:
                    logger.warning("Ajout de la colonne date_cotisation à la table cotisations")
                    session.execute(text(
                        "ALTER TABLE cotisations ADD COLUMN date_cotisation TEXT DEFAULT '2025-01-01'"
                    ))
                    session.commit()
            
            # Vérifier la table distributions
            if 'distributions' in inspector_obj.get_table_names():
                columns = [c['name'] for c in inspector_obj.get_columns('distributions')]
                if 'date_distribution' not in columns:
                    logger.warning("Ajout de la colonne date_distribution à la table distributions")
                    session.execute(text(
                        "ALTER TABLE distributions ADD COLUMN date_distribution TEXT DEFAULT '2025-01-01'"
                    ))
                    session.commit()
            
            # Vérifier la table sanctions
            if 'sanctions' in inspector_obj.get_table_names():
                columns = [c['name'] for c in inspector_obj.get_columns('sanctions')]
                if 'date_sanction' not in columns:
                    logger.warning("Ajout de la colonne date_sanction à la table sanctions")
                    session.execute(text(
                        "ALTER TABLE sanctions ADD COLUMN date_sanction TEXT DEFAULT '2025-01-01'"
                    ))
                    session.commit()

            # Créer tables de cycles/tours si absentes
            if 'tontine_cycles' not in inspector_obj.get_table_names() or 'tontine_tours' not in inspector_obj.get_table_names():
                Base.metadata.create_all(self.engine)
            
            session.close()
        except Exception as e:
            logger.error(f"Erreur lors de la migration du schéma: {e}")
            # Ne pas lever l'exception pour ne pas bloquer le démarrage

    def get_session(self):
        """Retourne une nouvelle session SQLAlchemy"""
        return self.Session()

    def execute_query(self, query, params=None, fetch_one=False, fetch_all=True):
        """Exécute une requête de manière sécurisée"""
        session = self.get_session()
        try:
            result = session.execute(query, params)
            if fetch_one:
                return result.fetchone()
            elif fetch_all:
                return result.fetchall()
            else:
                return None
        except Exception as e:
            logger.error(f"Erreur lors de l'exécution de la requête: {e}")
            raise e
        finally:
            session.close()

    def get_stats(self):
        """Récupère les statistiques optimisées"""
        session = self.get_session()
        try:
            # Nombre total de membres
            total_membres = session.query(Membre).count()

            # Nombre total de tontines
            total_tontines = session.query(Tontine).count()

            # Montant total cotisé
            total_cotisations = session.query(func.sum(Cotisation.montant)).scalar() or 0

            # Montant total distribué
            total_distributions = session.query(func.sum(Distribution.montant)).scalar() or 0

            # Montant total des prêts actifs
            total_prets_actifs = session.query(func.sum(Pret.montant)).filter(Pret.statut == 'En cours').scalar() or 0

            # Montant total des sanctions en attente
            total_sanctions_en_attente = session.query(func.sum(Sanction.montant)).filter(Sanction.statut == 'En attente').scalar() or 0

            return {
                'total_membres': total_membres,
                'total_tontines': total_tontines,
                'total_cotisations': total_cotisations,
                'total_distributions': total_distributions,
                'total_prets_actifs': total_prets_actifs,
                'total_sanctions_en_attente': total_sanctions_en_attente
            }
        except Exception as e:
            logger.error(f"Erreur lors de la récupération des statistiques: {e}")
            return {}
        finally:
            session.close()

# Définition des modèles SQLAlchemy

class Membre(Base):
    __tablename__ = 'membres'
    id = Column(Integer, primary_key=True)
    nom = Column(String, nullable=False)
    prenom = Column(String, nullable=False)
    telephone = Column(String)
    email = Column(String, unique=True)
    statut = Column(String, default='Actif')
    date_inscription = Column(String, nullable=False)
    updated_at = Column(DateTime)
    user_id = Column(Integer)

class Tontine(Base):
    __tablename__ = 'tontines'
    id = Column(Integer, primary_key=True)
    nom = Column(String, nullable=False)
    type = Column(String, nullable=False)
    frequence = Column(String, nullable=False)
    montant = Column(Integer, nullable=False)
    statut = Column(String, default='Active')
    description = Column(Text)
    date_creation = Column(String, nullable=False)

class TontineMembre(Base):
    __tablename__ = 'tontine_membres'
    tontine_id = Column(Integer, primary_key=True)
    membre_id = Column(Integer, primary_key=True)
    date_adhesion = Column(String, nullable=False)
    statut = Column(String, default='Actif')
    __table_args__ = (
        UniqueConstraint('tontine_id', 'membre_id', name='uq_tontine_membre'),
        Index('idx_tontine_membre_tontine', 'tontine_id'),
        Index('idx_tontine_membre_membre', 'membre_id'),
    )

class Cotisation(Base):
    __tablename__ = 'cotisations'
    id = Column(Integer, primary_key=True)
    membre_id = Column(Integer, nullable=False)
    tontine_id = Column(Integer, nullable=False)
    montant = Column(Integer, nullable=False)
    date_cotisation = Column(String, nullable=False)
    __table_args__ = (
        Index('idx_cotisations_membre', 'membre_id'),
        Index('idx_cotisations_tontine', 'tontine_id'),
        Index('idx_cotisations_date', 'date_cotisation'),
    )

class Distribution(Base):
    __tablename__ = 'distributions'
    id = Column(Integer, primary_key=True)
    tontine_id = Column(Integer, nullable=False)
    beneficiaire_id = Column(Integer, nullable=False)
    montant = Column(Integer, nullable=False)
    date_distribution = Column(String, nullable=False)
    statut = Column(String, default='En attente')
    __table_args__ = (
        Index('idx_distributions_tontine', 'tontine_id'),
        Index('idx_distributions_beneficiaire', 'beneficiaire_id'),
        Index('idx_distributions_date', 'date_distribution'),
    )

class Sanction(Base):
    __tablename__ = 'sanctions'
    id = Column(Integer, primary_key=True)
    membre_id = Column(Integer, nullable=False)
    montant = Column(Integer, nullable=False)
    motif = Column(Text)
    date_sanction = Column(String, nullable=False)
    statut = Column(String, default='En attente')
    __table_args__ = (
        Index('idx_sanctions_membre', 'membre_id'),
        Index('idx_sanctions_date', 'date_sanction'),
    )

class Pret(Base):
    __tablename__ = 'prets'
    id = Column(Integer, primary_key=True)
    membre_id = Column(Integer, nullable=False)
    montant = Column(Integer, nullable=False)
    taux = Column(Integer, nullable=False)
    date_pret = Column(String, nullable=False)
    date_echeance = Column(String, nullable=False)
    statut = Column(String, default='En cours')
    description = Column(Text)

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, nullable=False)
    password_hash = Column(String, nullable=False)
    role = Column(String, default='user')
    created_at = Column(String, nullable=False)
    last_login = Column(String)

class TontineCycle(Base):
    __tablename__ = 'tontine_cycles'
    id = Column(Integer, primary_key=True)
    tontine_id = Column(Integer, nullable=False)
    numero = Column(Integer, nullable=False)
    date_debut = Column(String, nullable=False)
    date_fin = Column(String)
    statut = Column(String, default='Actif')  # Actif, Clos
    __table_args__ = (
        UniqueConstraint('tontine_id', 'numero', name='uq_tontine_cycle_num'),
        Index('idx_cycles_tontine', 'tontine_id'),
    )

class TontineTour(Base):
    __tablename__ = 'tontine_tours'
    id = Column(Integer, primary_key=True)
    cycle_id = Column(Integer, nullable=False)
    ordre = Column(Integer, nullable=False)
    membre_id = Column(Integer, nullable=False)
    statut_distribution = Column(String, default='En attente')  # En attente, Complété
    date_distribution = Column(String)
    __table_args__ = (
        UniqueConstraint('cycle_id', 'ordre', name='uq_tour_ordre'),
        UniqueConstraint('cycle_id', 'membre_id', name='uq_tour_membre'),
        Index('idx_tours_cycle', 'cycle_id'),
        Index('idx_tours_membre', 'membre_id'),
    )