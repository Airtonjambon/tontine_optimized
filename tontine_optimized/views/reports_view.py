import customtkinter as ctk
from utils.ui_helpers import UIHelpers
from utils.logger import logger
import os

class ReportsView:
    """Vue pour la gestion des rapports"""
    
    def __init__(self, parent, controller):
        self.parent = parent
        self.controller = controller
        self.current_report = None
        self.tontine_combo = None
        self.preview_text = None
    
    def render(self):
        """Affiche l'interface des rapports"""
        # Titre
        header = ctk.CTkLabel(
            self.parent,
            text="📊 Rapports et Exports",
            font=ctk.CTkFont(size=32, weight="bold"),
            anchor="w"
        )
        header.pack(anchor="nw", padx=30, pady=(20, 0))
        
        # Frame principal
        main_frame = ctk.CTkFrame(self.parent, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=30, pady=20)
        
        # Section génération de rapports
        self.create_reports_section(main_frame)

        # Section aperçu
        self.create_preview_section(main_frame)
    
    def create_reports_section(self, parent):
        """Crée la section de génération de rapports"""
        reports_frame = ctk.CTkFrame(parent)
        reports_frame.pack(fill="x", pady=(0, 10))
        
        title = ctk.CTkLabel(
            reports_frame,
            text="📋 Génération de Rapports",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title.pack(pady=15, padx=20, anchor="w")
        
        # Boutons de rapports
        buttons_frame = ctk.CTkFrame(reports_frame, fg_color="transparent")
        buttons_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        # Rapport financier
        financial_btn = ctk.CTkButton(
            buttons_frame,
            text="💰 Rapport Financier",
            command=self.generate_financial_report,
            width=200,
            height=40
        )
        financial_btn.pack(side="left", padx=(0, 10))
        
        # Rapport des membres
        members_btn = ctk.CTkButton(
            buttons_frame,
            text="👥 Rapport des Membres",
            command=self.generate_members_report,
            width=200,
            height=40
        )
        members_btn.pack(side="left", padx=(0, 10))
        
        # Rapport d'activité
        activity_btn = ctk.CTkButton(
            buttons_frame,
            text="📈 Rapport d'Activité",
            command=self.generate_activity_report,
            width=200,
            height=40
        )
        activity_btn.pack(side="left", padx=(0, 10))
        
        # Options pour rapport financier
        options_frame = ctk.CTkFrame(reports_frame, fg_color="transparent")
        options_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        ctk.CTkLabel(options_frame, text="Tontine (optionnel):").pack(side="left")
        
        try:
            tontines = self.controller.get_tontines()
            tontine_names = ["Toutes les tontines"]
            if tontines:
                for t in tontines:
                    try:
                        # Handle both dict and tuple formats
                        if isinstance(t, dict):
                            name = t.get('nom', 'Inconnue')
                        elif isinstance(t, (list, tuple)) and len(t) > 1:
                            name = str(t[1])  # Assuming nom is at index 1
                        else:
                            name = 'Inconnue'
                        tontine_names.append(name)
                    except Exception:
                        tontine_names.append('Inconnue')

            self.tontine_combo = ctk.CTkComboBox(
                options_frame,
                values=tontine_names,
                width=200
            )
            self.tontine_combo.set("Toutes les tontines")
        except Exception as e:
            logger.error(f"Erreur lors du chargement des tontines: {e}")
            self.tontine_combo = ctk.CTkComboBox(
                options_frame,
                values=["Toutes les tontines"],
                width=200
            )
            self.tontine_combo.set("Toutes les tontines")
        self.tontine_combo.pack(side="left", padx=10)
    
    # Section exports supprimée
    
    def create_preview_section(self, parent):
        """Crée la section d'aperçu des rapports"""
        preview_frame = ctk.CTkFrame(parent)
        preview_frame.pack(fill="both", expand=True)
        
        title = ctk.CTkLabel(
            preview_frame,
            text="👁️ Aperçu du Rapport",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title.pack(pady=15, padx=20, anchor="w")
        
        # Zone de texte pour l'aperçu
        self.preview_text = ctk.CTkTextbox(
            preview_frame,
            height=300,
            font=ctk.CTkFont(family="Courier", size=12),
            wrap="word"
        )
        self.preview_text.pack(fill="both", expand=True, padx=20, pady=(0, 15))
        
        # Boutons d'action
        actions_frame = ctk.CTkFrame(preview_frame, fg_color="transparent")
        actions_frame.pack(fill="x", padx=20, pady=(0, 15))

        export_text_btn = ctk.CTkButton(
            actions_frame,
            text="📄 Exporter en TXT",
            command=self.export_current_report,
            width=150,
            height=35
        )
        export_text_btn.pack(side="left", padx=(0, 10))

        export_pdf_btn = ctk.CTkButton(
            actions_frame,
            text="📕 Exporter en PDF",
            command=self.export_current_report_pdf,
            width=150,
            height=35,
            fg_color="red"
        )
        export_pdf_btn.pack(side="left", padx=(0, 10))

        clear_btn = ctk.CTkButton(
            actions_frame,
            text="🗑️ Effacer",
            command=self.clear_preview,
            width=100,
            height=35,
            fg_color="gray"
        )
        clear_btn.pack(side="left")
    
    def generate_financial_report(self):
        """Génère un rapport financier"""
        try:
            loading = UIHelpers.show_loading(self.parent, "Génération du rapport financier...")
            
            def generate():
                try:
                    # Déterminer la tontine sélectionnée
                    selected_tontine = self.tontine_combo.get()
                    tontine_id = None

                    if selected_tontine != "Toutes les tontines":
                        tontines = self.controller.get_tontines()
                        if tontines:
                            for tontine in tontines:
                                try:
                                    # Handle both dict and tuple formats
                                    if isinstance(tontine, dict):
                                        name = tontine.get('nom', '')
                                        id_val = tontine.get('id', None)
                                    elif isinstance(tontine, (list, tuple)) and len(tontine) > 1:
                                        name = str(tontine[1])  # Assuming nom is at index 1
                                        id_val = tontine[0] if len(tontine) > 0 else None  # Assuming id is at index 0
                                    else:
                                        continue

                                    if name == selected_tontine:
                                        tontine_id = id_val
                                        break
                                except Exception:
                                    continue
                    
                    # Générer le rapport
                    report = self.controller.generate_report('financial', {'tontine_id': tontine_id})
                    
                    UIHelpers.hide_loading(loading)
                    
                    if report:
                        self.display_financial_report(report)
                        UIHelpers.show_success(self.parent, "Rapport généré avec succès!")
                    else:
                        UIHelpers.show_error(self.parent, "Erreur lors de la génération du rapport")
                        
                except Exception as e:
                    UIHelpers.hide_loading(loading)
                    logger.error(f"Erreur génération rapport financier: {e}")
                    UIHelpers.show_error(self.parent, f"Erreur: {e}")
            
            UIHelpers.async_operation(generate)
            
        except Exception as e:
            logger.error(f"Erreur lors de la génération du rapport financier: {e}")
            UIHelpers.show_error(self.parent, f"Erreur: {e}")
    
    def generate_members_report(self):
        """Génère un rapport des membres"""
        try:
            loading = UIHelpers.show_loading(self.parent, "Génération du rapport des membres...")
            
            def generate():
                try:
                    report = self.controller.generate_report('members')
                    UIHelpers.hide_loading(loading)
                    
                    if report:
                        self.display_members_report(report)
                        UIHelpers.show_success(self.parent, "Rapport généré avec succès!")
                    else:
                        UIHelpers.show_error(self.parent, "Erreur lors de la génération du rapport")
                        
                except Exception as e:
                    UIHelpers.hide_loading(loading)
                    logger.error(f"Erreur génération rapport membres: {e}")
                    UIHelpers.show_error(self.parent, f"Erreur: {e}")
            
            UIHelpers.async_operation(generate)
            
        except Exception as e:
            logger.error(f"Erreur lors de la génération du rapport des membres: {e}")
            UIHelpers.show_error(self.parent, f"Erreur: {e}")
    
    def generate_activity_report(self):
        """Génère un rapport d'activité"""
        try:
            loading = UIHelpers.show_loading(self.parent, "Génération du rapport d'activité...")
            
            def generate():
                try:
                    report = self.controller.generate_report('activity', {'days': 30})
                    UIHelpers.hide_loading(loading)
                    
                    if report:
                        self.display_activity_report(report)
                        UIHelpers.show_success(self.parent, "Rapport généré avec succès!")
                    else:
                        UIHelpers.show_error(self.parent, "Erreur lors de la génération du rapport")
                        
                except Exception as e:
                    UIHelpers.hide_loading(loading)
                    logger.error(f"Erreur génération rapport activité: {e}")
                    UIHelpers.show_error(self.parent, f"Erreur: {e}")
            
            UIHelpers.async_operation(generate)
            
        except Exception as e:
            logger.error(f"Erreur lors de la génération du rapport d'activité: {e}")
            UIHelpers.show_error(self.parent, f"Erreur: {e}")
    
    def display_financial_report(self, report):
        """Affiche un rapport financier"""
        try:
            # Ensure report is a dictionary
            if not isinstance(report, dict):
                self.preview_text.delete("1.0", "end")
                self.preview_text.insert("1.0", f"Erreur: Format de rapport invalide\n{report}")
                return

            self.current_report = report
            text = f"=== {report.get('title', 'Rapport Financier')} ===\n"
            text += f"Généré le: {report.get('generated_at', 'N/A')}\n"
            text += "=" * 50 + "\n\n"

            if 'tontine_name' in report:
                text += f"Tontine: {report.get('tontine_name', 'N/A')}\n"
                text += f"Membres: {report.get('members_count', 0)}\n"
                text += f"Total cotisations: {report.get('total_cotisations', 0):,} FCFA\n"
                text += f"Total distributions: {report.get('total_distributions', 0):,} FCFA\n"
                text += f"Solde: {report.get('balance', 0):,} FCFA\n\n"
            else:
                stats = report.get('global_statistics', {})
                text += "STATISTIQUES GLOBALES\n"
                text += f"Membres actifs: {stats.get('membres_actifs', 0)}\n"
                text += f"Total cotisations: {stats.get('total_cotisations', 0):,} FCFA\n"
                text += f"Total distributions: {stats.get('total_distributions', 0):,} FCFA\n"
                text += f"Sanctions en attente: {stats.get('total_sanctions', 0):,} FCFA\n"
                text += f"Prêts en cours: {stats.get('prets_en_cours', 0):,} FCFA\n\n"

                if 'tontines_summary' in report:
                    text += "RÉSUMÉ DES TONTINES\n"
                    tontines_summary = report.get('tontines_summary', [])
                    if isinstance(tontines_summary, list):
                        for tontine in tontines_summary:
                            if isinstance(tontine, dict):
                                text += f"• {tontine.get('name', 'N/A')} ({tontine.get('type', 'N/A')})\n"
                                text += f"  Membres: {tontine.get('members', 0)}\n"
                                text += f"  Total distribué: {tontine.get('total_distributed', 0):,} FCFA\n\n"

            # Use after method to ensure widget exists
            if self.preview_text.winfo_exists():
                self.preview_text.delete("1.0", "end")
                self.preview_text.insert("1.0", text)
        except Exception as e:
            logger.error(f"Erreur affichage rapport financier: {e}")
            try:
                if self.preview_text.winfo_exists():
                    self.preview_text.delete("1.0", "end")
                    self.preview_text.insert("1.0", f"Erreur lors de l'affichage du rapport:\n{str(e)}")
            except Exception:
                pass  # Ignore if widget doesn't exist
    
    def display_members_report(self, report):
        """Affiche un rapport des membres"""
        try:
            # Ensure report is a dictionary
            if not isinstance(report, dict):
                self.preview_text.delete("1.0", "end")
                self.preview_text.insert("1.0", f"Erreur: Format de rapport invalide\n{report}")
                return

            self.current_report = report
            text = f"=== {report.get('title', 'Rapport des Membres')} ===\n"
            text += f"Généré le: {report.get('generated_at', 'N/A')}\n"
            text += "=" * 50 + "\n\n"

            text += f"Total membres: {report.get('total_members', 0)}\n\n"

            text += "RÉPARTITION PAR STATUT\n"
            members_by_status = report.get('members_by_status', {})
            if isinstance(members_by_status, dict):
                for status, count in members_by_status.items():
                    text += f"• {status}: {count}\n"

            text += "\nTOP 10 CONTRIBUTEURS\n"
            top_contributors = report.get('top_contributors', [])
            if isinstance(top_contributors, list):
                for i, member in enumerate(top_contributors, 1):
                    if isinstance(member, dict):
                        text += f"{i}. {member.get('name', 'N/A')}: {member.get('total_cotisations', 0):,} FCFA\n"

            self.preview_text.delete("1.0", "end")
            self.preview_text.insert("1.0", text)
        except Exception as e:
            logger.error(f"Erreur affichage rapport membres: {e}")
            self.preview_text.delete("1.0", "end")
            self.preview_text.insert("1.0", f"Erreur lors de l'affichage du rapport:\n{str(e)}")
    
    def display_activity_report(self, report):
        """Affiche un rapport d'activité"""
        try:
            # Ensure report is a dictionary
            if not isinstance(report, dict):
                if self.preview_text.winfo_exists():
                    self.preview_text.delete("1.0", "end")
                    self.preview_text.insert("1.0", f"Erreur: Format de rapport invalide\n{report}")
                return

            self.current_report = report
            text = f"=== {report.get('title', 'Rapport d\'Activité')} ===\n"
            text += f"Période: {report.get('period', 'N/A')}\n"
            text += f"Généré le: {report.get('generated_at', 'N/A')}\n"
            text += "=" * 50 + "\n\n"

            cotisations = report.get('cotisations_summary', {})
            if isinstance(cotisations, dict):
                text += f"COTISATIONS: {cotisations.get('count', 0)} ({cotisations.get('total_amount', 0):,} FCFA)\n"

            distributions = report.get('distributions_summary', {})
            if isinstance(distributions, dict):
                text += f"DISTRIBUTIONS: {distributions.get('count', 0)} ({distributions.get('total_amount', 0):,} FCFA)\n\n"

            text += "ACTIVITÉS RÉCENTES\n"
            recent_activities = report.get('recent_activities', [])
            if isinstance(recent_activities, list):
                for activity in recent_activities[:15]:
                    if isinstance(activity, dict):
                        text += f"• {activity.get('type', 'N/A')}: {activity.get('description', 'N/A')} ({activity.get('date', 'N/A')})\n"

            if self.preview_text.winfo_exists():
                self.preview_text.delete("1.0", "end")
                self.preview_text.insert("1.0", text)
        except Exception as e:
            logger.error(f"Erreur affichage rapport activité: {e}")
            try:
                if self.preview_text.winfo_exists():
                    self.preview_text.delete("1.0", "end")
                    self.preview_text.insert("1.0", f"Erreur lors de l'affichage du rapport:\n{str(e)}")
            except Exception:
                pass  # Ignore if widget doesn't exist
    
    # Méthode export_data supprimée
    
    def export_current_report(self):
        """Exporte le rapport actuel en fichier texte"""
        if not self.current_report:
            UIHelpers.show_warning(self.parent, "Aucun rapport à exporter")
            return

        try:
            filepath = self.controller.export_report_to_file(self.current_report, format_type='txt')
            if filepath:
                UIHelpers.show_success(self.parent, f"Rapport TXT exporté: {os.path.basename(filepath)}")
            else:
                UIHelpers.show_error(self.parent, "Erreur lors de l'export")
        except Exception as e:
            logger.error(f"Erreur export rapport TXT: {e}")
            UIHelpers.show_error(self.parent, f"Erreur: {e}")

    def export_current_report_pdf(self):
        """Exporte le rapport actuel en PDF"""
        if not self.current_report:
            UIHelpers.show_warning(self.parent, "Aucun rapport à exporter")
            return

        try:
            filepath = self.controller.export_report_to_file(self.current_report, format_type='pdf')
            if filepath:
                UIHelpers.show_success(self.parent, f"Rapport PDF exporté: {os.path.basename(filepath)}")
            else:
                UIHelpers.show_error(self.parent, "Erreur lors de l'export PDF")
        except Exception as e:
            logger.error(f"Erreur export rapport PDF: {e}")
            UIHelpers.show_error(self.parent, f"Erreur: {e}")
    
    def clear_preview(self):
        """Efface l'aperçu"""
        self.preview_text.delete("1.0", "end")
        self.current_report = None