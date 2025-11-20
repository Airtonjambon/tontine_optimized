"""Générateur de rapports PDF pour l'application tontine"""
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os
from datetime import datetime
from utils.logger import logger

class PDFGenerator:
    """Générateur de rapports PDF"""

    def __init__(self, controller):
        self.controller = controller
        self.reports_dir = "reports"
        self._ensure_reports_directory()

        # Styles
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()

    def _ensure_reports_directory(self):
        """Crée le répertoire de rapports s'il n'existe pas"""
        if not os.path.exists(self.reports_dir):
            os.makedirs(self.reports_dir)

    def _setup_custom_styles(self):
        """Configure les styles personnalisés"""
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=1,  # Center
            textColor=colors.darkblue
        )

        self.subtitle_style = ParagraphStyle(
            'CustomSubtitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=20,
            textColor=colors.darkgreen
        )

        self.normal_style = self.styles['Normal']
        self.normal_style.fontSize = 10

    def generate_financial_report_pdf(self, report_data, tontine_name=None):
        """Génère un rapport financier PDF"""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"rapport_financier_{timestamp}.pdf"
            filepath = os.path.join(self.reports_dir, filename)

            doc = SimpleDocTemplate(filepath, pagesize=A4)
            elements = []

            # Titre
            title = f"Rapport Financier"
            if tontine_name:
                title += f" - {tontine_name}"
            elements.append(Paragraph(title, self.title_style))
            elements.append(Spacer(1, 12))

            # Informations générales
            elements.append(Paragraph(f"Généré le: {report_data.get('generated_at', 'N/A')}", self.normal_style))
            elements.append(Paragraph(f"Période: {report_data.get('period', 'N/A')}", self.normal_style))
            elements.append(Spacer(1, 20))

            # Données financières
            if tontine_name and tontine_name != 'Inconnue':
                # Rapport pour une tontine spécifique
                elements.append(Paragraph("Statistiques de la Tontine", self.subtitle_style))
                elements.append(Spacer(1, 12))

                data = [
                    ["Métrique", "Valeur"],
                    ["Membres actifs", str(report_data.get('members_count', 0))],
                    ["Total cotisations", f"{report_data.get('total_cotisations', 0):,} FCFA"],
                    ["Total distributions", f"{report_data.get('total_distributions', 0):,} FCFA"],
                    ["Solde", f"{report_data.get('balance', 0):,} FCFA"]
                ]
            else:
                # Rapport global
                elements.append(Paragraph("Statistiques Globales", self.subtitle_style))
                elements.append(Spacer(1, 12))

                stats = report_data.get('global_statistics', {})
                data = [
                    ["Métrique", "Valeur"],
                    ["Membres actifs", str(stats.get('membres_actifs', 0))],
                    ["Total cotisations", f"{stats.get('total_cotisations', 0):,} FCFA"],
                    ["Total distributions", f"{stats.get('total_distributions', 0):,} FCFA"],
                    ["Sanctions en attente", f"{stats.get('total_sanctions', 0):,} FCFA"],
                    ["Prêts en cours", f"{stats.get('prets_en_cours', 0):,} FCFA"]
                ]

            table = Table(data)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 14),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            elements.append(table)

            # Résumé des tontines (si global)
            if not tontine_name or tontine_name == 'Inconnue':
                tontines_summary = report_data.get('tontines_summary', [])
                if tontines_summary:
                    elements.append(PageBreak())
                    elements.append(Paragraph("Résumé des Tontines", self.subtitle_style))
                    elements.append(Spacer(1, 12))

                    tontine_data = [["Nom", "Type", "Membres", "Total Distribué"]]
                    for tontine in tontines_summary:
                        if isinstance(tontine, dict):
                            tontine_data.append([
                                tontine.get('name', 'N/A'),
                                tontine.get('type', 'N/A'),
                                str(tontine.get('members', 0)),
                                f"{tontine.get('total_distributed', 0):,} FCFA"
                            ])

                    tontine_table = Table(tontine_data)
                    tontine_table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('GRID', (0, 0), (-1, -1), 1, colors.black)
                    ]))
                    elements.append(tontine_table)

            doc.build(elements)
            logger.info(f"Rapport financier PDF généré: {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Erreur génération PDF rapport financier: {e}")
            return None

    def generate_members_report_pdf(self, report_data):
        """Génère un rapport des membres PDF"""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"rapport_membres_{timestamp}.pdf"
            filepath = os.path.join(self.reports_dir, filename)

            doc = SimpleDocTemplate(filepath, pagesize=A4)
            elements = []

            # Titre
            elements.append(Paragraph("Rapport des Membres", self.title_style))
            elements.append(Spacer(1, 12))

            # Informations générales
            elements.append(Paragraph(f"Généré le: {report_data.get('generated_at', 'N/A')}", self.normal_style))
            elements.append(Paragraph(f"Total membres: {report_data.get('total_members', 0)}", self.normal_style))
            elements.append(Spacer(1, 20))

            # Répartition par statut
            elements.append(Paragraph("Répartition par Statut", self.subtitle_style))
            elements.append(Spacer(1, 12))

            members_by_status = report_data.get('members_by_status', {})
            if members_by_status:
                status_data = [["Statut", "Nombre"]]
                for status, count in members_by_status.items():
                    status_data.append([status, str(count)])

                status_table = Table(status_data)
                status_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                elements.append(status_table)
                elements.append(Spacer(1, 20))

            # Top contributeurs
            top_contributors = report_data.get('top_contributors', [])
            if top_contributors:
                elements.append(Paragraph("Top 10 Contributeurs", self.subtitle_style))
                elements.append(Spacer(1, 12))

                contributor_data = [["Rang", "Nom", "Total Cotisations"]]
                for i, member in enumerate(top_contributors[:10], 1):
                    if isinstance(member, dict):
                        contributor_data.append([
                            str(i),
                            member.get('name', 'N/A'),
                            f"{member.get('total_cotisations', 0):,} FCFA"
                        ])

                contributor_table = Table(contributor_data)
                contributor_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                elements.append(contributor_table)

            doc.build(elements)
            logger.info(f"Rapport membres PDF généré: {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Erreur génération PDF rapport membres: {e}")
            return None

    def generate_activity_report_pdf(self, report_data):
        """Génère un rapport d'activité PDF"""
        try:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"rapport_activite_{timestamp}.pdf"
            filepath = os.path.join(self.reports_dir, filename)

            doc = SimpleDocTemplate(filepath, pagesize=A4)
            elements = []

            # Titre
            elements.append(Paragraph("Rapport d'Activité", self.title_style))
            elements.append(Spacer(1, 12))

            # Informations générales
            elements.append(Paragraph(f"Période: {report_data.get('period', 'N/A')}", self.normal_style))
            elements.append(Paragraph(f"Généré le: {report_data.get('generated_at', 'N/A')}", self.normal_style))
            elements.append(Spacer(1, 20))

            # Statistiques d'activité
            elements.append(Paragraph("Statistiques d'Activité", self.subtitle_style))
            elements.append(Spacer(1, 12))

            cotisations = report_data.get('cotisations_summary', {})
            distributions = report_data.get('distributions_summary', {})

            activity_data = [
                ["Type d'Activité", "Nombre", "Montant Total"],
                ["Cotisations", str(cotisations.get('count', 0)), f"{cotisations.get('total_amount', 0):,} FCFA"],
                ["Distributions", str(distributions.get('count', 0)), f"{distributions.get('total_amount', 0):,} FCFA"]
            ]

            activity_table = Table(activity_data)
            activity_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))
            elements.append(activity_table)
            elements.append(Spacer(1, 20))

            # Activités récentes
            recent_activities = report_data.get('recent_activities', [])
            if recent_activities:
                elements.append(Paragraph("Activités Récentes", self.subtitle_style))
                elements.append(Spacer(1, 12))

                activity_list_data = [["Type", "Description", "Date"]]
                for activity in recent_activities[:20]:  # Limiter à 20 activités
                    if isinstance(activity, dict):
                        activity_list_data.append([
                            activity.get('type', 'N/A'),
                            activity.get('description', 'N/A'),
                            activity.get('date', 'N/A')
                        ])

                activity_list_table = Table(activity_list_data)
                activity_list_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 8),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))
                elements.append(activity_list_table)

            doc.build(elements)
            logger.info(f"Rapport activité PDF généré: {filepath}")
            return filepath

        except Exception as e:
            logger.error(f"Erreur génération PDF rapport activité: {e}")
            return None
