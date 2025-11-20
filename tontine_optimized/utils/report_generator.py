from datetime import datetime, timedelta
from typing import Dict, Any, List
import os
from utils.logger import logger

class ReportGenerator:
    """Générateur de rapports pour l'application tontine"""
    
    def __init__(self, controller):
        self.controller = controller
        self.reports_dir = "reports"
        self._ensure_reports_directory()
    
    def _ensure_reports_directory(self):
        """Crée le répertoire de rapports s'il n'existe pas"""
        if not os.path.exists(self.reports_dir):
            os.makedirs(self.reports_dir)
    
    def generate_financial_report(self, tontine_id=None, period='monthly') -> Dict[str, Any]:
        """Génère un rapport financier"""
        try:
            report = {
                'title': 'Rapport Financier',
                'generated_at': datetime.now().strftime('%d/%m/%Y %H:%M'),
                'period': period,
                'tontine_id': tontine_id
            }
            
            if tontine_id:
                # Rapport pour une tontine spécifique
                try:
                    tontine = self.controller.get_tontine_by_id(tontine_id)
                    report['tontine_name'] = tontine['nom'] if tontine else 'Inconnue'
                except Exception:
                    report['tontine_name'] = 'Inconnue'
                
                # Statistiques simplifiées pour la tontine
                try:
                    members_count = 0
                    total_cotisations = 0
                    total_distributions = 0
                    
                    # Calculer à partir des données disponibles
                    cotisations = self.controller.get_cotisations(page=1, per_page=1000)
                    distributions = self.controller.get_distributions(page=1, per_page=1000)
                    
                    if cotisations:
                        tontine_cotisations = []
                        for c in cotisations:
                            try:
                                c_dict = self._convert_row_to_dict(c)
                                if c_dict.get('tontine_id') == tontine_id:
                                    tontine_cotisations.append(c_dict)
                            except Exception:
                                continue
                        total_cotisations = sum(c.get('montant', 0) for c in tontine_cotisations if c.get('montant'))
                        members_count = len(set(c.get('membre_id') for c in tontine_cotisations if c.get('membre_id')))
                    
                    if distributions:
                        tontine_distributions = []
                        for d in distributions:
                            try:
                                d_dict = self._convert_row_to_dict(d)
                                if d_dict.get('tontine_id') == tontine_id:
                                    tontine_distributions.append(d_dict)
                            except Exception:
                                continue
                        total_distributions = sum(d.get('montant', 0) for d in tontine_distributions if d.get('montant'))
                    
                    report['members_count'] = members_count
                    report['total_cotisations'] = total_cotisations
                    report['total_distributions'] = total_distributions
                    report['balance'] = total_cotisations - total_distributions
                    
                except Exception as e:
                    logger.error(f"Erreur lors du calcul des stats de tontine: {e}")
                    report['members_count'] = 0
                    report['total_cotisations'] = 0
                    report['total_distributions'] = 0
                    report['balance'] = 0
                
            else:
                # Rapport global
                try:
                    stats = self.controller.get_dashboard_stats()
                    report['global_statistics'] = stats if stats else {}
                except Exception as e:
                    logger.error(f"Erreur lors de la récupération des statistiques: {e}")
                    report['global_statistics'] = {}
                
                # Détails par tontine
                try:
                    tontines = self.controller.get_tontines()
                    report['tontines_summary'] = []
                    
                    if not tontines:
                        return report
                    
                    cotisations = self.controller.get_cotisations(page=1, per_page=1000)
                    distributions = self.controller.get_distributions(page=1, per_page=1000)
                    
                    cotisations = cotisations if cotisations else []
                    distributions = distributions if distributions else []
                    
                    for tontine in tontines:
                        try:
                            tontine_dict = self._convert_row_to_dict(tontine)
                            tontine_id = tontine_dict.get('id')
                            
                            tontine_cotisations = []
                            tontine_distributions = []
                            
                            for c in cotisations:
                                try:
                                    c_dict = self._convert_row_to_dict(c)
                                    if c_dict.get('tontine_id') == tontine_id:
                                        tontine_cotisations.append(c_dict)
                                except Exception:
                                    continue
                            
                            for d in distributions:
                                try:
                                    d_dict = self._convert_row_to_dict(d)
                                    if d_dict.get('tontine_id') == tontine_id:
                                        tontine_distributions.append(d_dict)
                                except Exception:
                                    continue
                            
                            total_distributed = sum(d.get('montant', 0) for d in tontine_distributions if d.get('montant'))
                            members_count = len(set(c.get('membre_id') for c in tontine_cotisations if c.get('membre_id')))
                            
                            report['tontines_summary'].append({
                                'name': tontine_dict.get('nom', 'Inconnue'),
                                'type': tontine_dict.get('type', 'N/A'),
                                'members': members_count,
                                'total_distributed': total_distributed
                            })
                        except Exception:
                            continue
                            
                except Exception as e:
                    logger.error(f"Erreur lors du calcul des tontines: {e}")
                    report['tontines_summary'] = []
            
            return report
            
        except Exception as e:
            logger.error(f"Erreur lors de la génération du rapport financier: {e}")
            return {'title': 'Rapport Financier', 'generated_at': datetime.now().strftime('%d/%m/%Y %H:%M'), 'error': str(e)}
    
    def _convert_row_to_dict(self, row):
        """Convertit une ligne SQLAlchemy en dictionnaire"""
        try:
            if not row:
                return {}
            if isinstance(row, dict):
                return row
            if hasattr(row, 'keys'):
                return dict(row)
            if hasattr(row, '__dict__'):
                return row.__dict__
            if isinstance(row, (list, tuple)):
                # Convert tuple to dict with basic fields
                if len(row) >= 2:
                    return {'id': row[0], 'nom': row[1]}
                return {}
            return {}
        except Exception:
            return {}
    
    def generate_members_report(self) -> Dict[str, Any]:
        """Génère un rapport des membres"""
        try:
            members = self.controller.get_members(page=1, per_page=1000)
            if not members:
                members = []
            
            report = {
                'title': 'Rapport des Membres',
                'generated_at': datetime.now().strftime('%d/%m/%Y %H:%M'),
                'total_members': len(members) if members else 0,
                'members_by_status': {},
                'top_contributors': [],
                'members_details': []
            }
            
            if not members or len(members) == 0:
                return report
            
            # Statistiques par statut
            status_count = {}
            for member in members:
                try:
                    member_dict = self._convert_row_to_dict(member)
                    status = member_dict.get('statut', 'Actif')
                    status_count[status] = status_count.get(status, 0) + 1
                except Exception:
                    continue
                    
            report['members_by_status'] = status_count
            
            # Top contributeurs
            members_with_totals = []
            cotisations = self.controller.get_cotisations(page=1, per_page=1000)
            if not cotisations:
                cotisations = []
            
            # Calculer les totaux par membre
            member_totals = {}
            for cotisation in cotisations:
                try:
                    cot_dict = self._convert_row_to_dict(cotisation)
                    membre_id = cot_dict.get('membre_id')
                    if membre_id:
                        montant = cot_dict.get('montant', 0)
                        member_totals[membre_id] = member_totals.get(membre_id, 0) + (montant if montant else 0)
                except Exception:
                    continue
            
            for member in members[:50]:  # Limiter pour performance
                try:
                    member_dict = self._convert_row_to_dict(member)
                    member_id = member_dict.get('id')
                    if not member_id:
                        continue
                    
                    total = member_totals.get(member_id, 0)
                    nom = member_dict.get('nom', '')
                    prenom = member_dict.get('prenom', '')
                    
                    members_with_totals.append({
                        'name': f"{nom} {prenom}".strip(),
                        'total_cotisations': total,
                        'phone': member_dict.get('telephone', ''),
                        'status': member_dict.get('statut', 'Actif')
                    })
                except Exception:
                    continue
            
            # Trier par total décroissant
            members_with_totals.sort(key=lambda x: x['total_cotisations'], reverse=True)
            report['top_contributors'] = members_with_totals[:10]
            report['members_details'] = members_with_totals
            
            return report
            
        except Exception as e:
            logger.error(f"Erreur lors de la génération du rapport des membres: {e}")
            return {'title': 'Rapport des Membres', 'generated_at': datetime.now().strftime('%d/%m/%Y %H:%M'), 'error': str(e)}
    
    def generate_activity_report(self, days=30) -> Dict[str, Any]:
        """Génère un rapport d'activité"""
        try:
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days)
            
            report = {
                'title': f'Rapport d\'Activité ({days} derniers jours)',
                'generated_at': end_date.strftime('%d/%m/%Y %H:%M'),
                'period': f"{start_date.strftime('%d/%m/%Y')} - {end_date.strftime('%d/%m/%Y')}",
                'cotisations_summary': {},
                'distributions_summary': {},
                'recent_activities': []
            }
            
            try:
                # Résumé des cotisations récentes
                cotisations = self.controller.get_cotisations(page=1, per_page=500)
                cotisations = cotisations if cotisations else []
                
                recent_cotisations = []
                for c in cotisations:
                    try:
                        c_dict = self._convert_row_to_dict(c)
                        date_str = c_dict.get('date_cotisation', c_dict.get('date', ''))
                        if self._is_date_in_period(date_str, start_date, end_date):
                            recent_cotisations.append(c_dict)
                    except Exception:
                        continue
                
                report['cotisations_summary'] = {
                    'count': len(recent_cotisations),
                    'total_amount': sum(c.get('montant', 0) for c in recent_cotisations if c.get('montant')),
                    'average_amount': (sum(c.get('montant', 0) for c in recent_cotisations if c.get('montant')) / len(recent_cotisations)) if recent_cotisations else 0
                }
            except Exception as e:
                logger.error(f"Erreur lors du calcul des cotisations: {e}")
                report['cotisations_summary'] = {'count': 0, 'total_amount': 0, 'average_amount': 0}
            
            try:
                # Résumé des distributions récentes
                distributions = self.controller.get_distributions(page=1, per_page=500)
                distributions = distributions if distributions else []
                
                recent_distributions = []
                for d in distributions:
                    try:
                        d_dict = self._convert_row_to_dict(d)
                        date_str = d_dict.get('date_distribution', d_dict.get('date', ''))
                        if self._is_date_in_period(date_str, start_date, end_date):
                            recent_distributions.append(d_dict)
                    except Exception:
                        continue
                
                report['distributions_summary'] = {
                    'count': len(recent_distributions),
                    'total_amount': sum(d.get('montant', 0) for d in recent_distributions if d.get('montant'))
                }
            except Exception as e:
                logger.error(f"Erreur lors du calcul des distributions: {e}")
                report['distributions_summary'] = {'count': 0, 'total_amount': 0}
            
            try:
                # Activités récentes
                activities = []
                
                for cotisation in recent_cotisations[:15]:
                    try:
                        membre_nom = cotisation.get('membre_nom', cotisation.get('membre', 'N/A'))
                        montant = cotisation.get('montant', 0)
                        activities.append({
                            'type': 'Cotisation',
                            'description': f"{membre_nom} - {montant:,} FCFA",
                            'date': cotisation.get('date_cotisation', cotisation.get('date', ''))
                        })
                    except Exception:
                        continue
                
                for distribution in recent_distributions[:15]:
                    try:
                        beneficiaire = distribution.get('beneficiaire_nom', distribution.get('beneficiaire', 'N/A'))
                        montant = distribution.get('montant', 0)
                        activities.append({
                            'type': 'Distribution',
                            'description': f"{beneficiaire} - {montant:,} FCFA",
                            'date': distribution.get('date_distribution', distribution.get('date', ''))
                        })
                    except Exception:
                        continue
                
                # Trier par date (approximatif)
                report['recent_activities'] = sorted(activities, key=lambda x: x.get('date', ''), reverse=True)[:20]
                
            except Exception as e:
                logger.error(f"Erreur lors de la collecte des activités: {e}")
                report['recent_activities'] = []
            
            return report
            
        except Exception as e:
            logger.error(f"Erreur lors de la génération du rapport d'activité: {e}")
            return {'title': f'Rapport d\'Activité', 'generated_at': datetime.now().strftime('%d/%m/%Y %H:%M'), 'error': str(e)}
    
    def _is_date_in_period(self, date_str: str, start_date: datetime, end_date: datetime) -> bool:
        """Vérifie si une date est dans la période"""
        try:
            if not date_str:
                return False
            
            # Essayer différents formats de date
            date_formats = ['%d/%m/%Y', '%Y-%m-%d', '%d-%m-%Y']
            
            for fmt in date_formats:
                try:
                    date_obj = datetime.strptime(date_str, fmt)
                    return start_date <= date_obj <= end_date
                except ValueError:
                    continue
            
            return False
            
        except Exception:
            return False
    
    def export_report_to_text(self, report: Dict[str, Any], filename: str = None) -> str:
        """Exporte un rapport au format texte"""
        try:
            if not filename:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"rapport_{timestamp}.txt"
            
            filepath = os.path.join(self.reports_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"=== {report.get('title', 'RAPPORT')} ===\n")
                f.write(f"Généré le: {report.get('generated_at', 'N/A')}\n")
                f.write("=" * 50 + "\n\n")
                
                # Écrire le contenu selon le type de rapport
                if 'global_statistics' in report:
                    self._write_global_stats(f, report['global_statistics'])
                
                if 'tontines_summary' in report:
                    self._write_tontines_summary(f, report['tontines_summary'])
                
                if 'members_by_status' in report:
                    self._write_members_stats(f, report)
                
                if 'cotisations_summary' in report:
                    self._write_activity_stats(f, report)
            
            logger.info(f"Rapport exporté: {filepath}")
            return filepath
            
        except Exception as e:
            logger.error(f"Erreur lors de l'export du rapport: {e}")
            return ""
    
    def _write_global_stats(self, f, stats):
        """Écrit les statistiques globales"""
        f.write("STATISTIQUES GLOBALES\n")
        f.write("-" * 20 + "\n")
        f.write(f"Membres actifs: {stats.get('membres_actifs', 0)}\n")
        f.write(f"Total cotisations: {stats.get('total_cotisations', 0):,} FCFA\n")
        f.write(f"Total distributions: {stats.get('total_distributions', 0):,} FCFA\n")
        f.write(f"Sanctions en attente: {stats.get('total_sanctions', 0):,} FCFA\n")
        f.write(f"Prêts en cours: {stats.get('prets_en_cours', 0):,} FCFA\n\n")
    
    def _write_tontines_summary(self, f, tontines):
        """Écrit le résumé des tontines"""
        f.write("RÉSUMÉ DES TONTINES\n")
        f.write("-" * 20 + "\n")
        for tontine in tontines:
            f.write(f"• {tontine['name']} ({tontine['type']})\n")
            f.write(f"  Membres: {tontine['members']}\n")
            f.write(f"  Total distribué: {tontine['total_distributed']:,} FCFA\n\n")
    
    def _write_members_stats(self, f, report):
        """Écrit les statistiques des membres"""
        f.write("STATISTIQUES DES MEMBRES\n")
        f.write("-" * 25 + "\n")
        f.write(f"Total membres: {report['total_members']}\n\n")
        
        f.write("Répartition par statut:\n")
        for status, count in report['members_by_status'].items():
            f.write(f"• {status}: {count}\n")
        
        f.write("\nTop 10 Contributeurs:\n")
        for i, member in enumerate(report['top_contributors'], 1):
            f.write(f"{i}. {member['name']}: {member['total_cotisations']:,} FCFA\n")
        f.write("\n")
    
    def _write_activity_stats(self, f, report):
        """Écrit les statistiques d'activité"""
        f.write("ACTIVITÉS RÉCENTES\n")
        f.write("-" * 18 + "\n")
        
        cotisations = report['cotisations_summary']
        f.write(f"Cotisations: {cotisations['count']} ({cotisations['total_amount']:,} FCFA)\n")
        
        distributions = report['distributions_summary']
        f.write(f"Distributions: {distributions['count']} ({distributions['total_amount']:,} FCFA)\n\n")
        
        f.write("Dernières activités:\n")
        for activity in report['recent_activities'][:10]:
            f.write(f"• {activity['type']}: {activity['description']} ({activity['date']})\n")