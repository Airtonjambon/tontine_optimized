import customtkinter as ctk
from utils.validators import ValidationError

class DistributionsView:
    def __init__(self, parent, controller):
        self.parent = parent
        self.controller = controller
        self.current_page = 1
        self.per_page = 20

    def render(self):
        """Affiche la vue de gestion des distributions"""
        # Header
        header_frame = ctk.CTkFrame(self.parent, fg_color="transparent")
        header_frame.pack(fill="x", padx=30, pady=(20, 10))

        title = ctk.CTkLabel(
            header_frame,
            text="Gestion des Distributions",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title.pack(side="left")

        # Bouton pour déclencher la prochaine distribution automatique
        auto_btn = ctk.CTkButton(
            header_frame,
            text="🎯 Distribution Automatique",
            width=200,
            height=35,
            fg_color="#16a34a",
            command=self.show_auto_distribution_dialog
        )
        auto_btn.pack(side="right", padx=(0, 10))

        add_btn = ctk.CTkButton(
            header_frame,
            text="➕ Nouvelle Distribution",
            width=180,
            height=35,
            command=self.show_add_dialog
        )
        add_btn.pack(side="right")

        # Table des distributions
        self.create_distributions_table()

    def create_distributions_table(self):
        """Crée le tableau des distributions"""
        table_frame = ctk.CTkFrame(self.parent)
        table_frame.pack(fill="both", expand=True, padx=30, pady=10)

        # En-têtes
        headers = ["ID", "BÉNÉFICIAIRE", "MONTANT", "DATE", "TONTINE", "STATUT"]
        col_widths = [80, 180, 120, 120, 150, 100]

        header_frame = ctk.CTkFrame(table_frame, height=40, fg_color="#1A2B5B")
        header_frame.pack(fill="x", pady=(10, 5), padx=10)

        for i, (header, width) in enumerate(zip(headers, col_widths)):
            label = ctk.CTkLabel(
                header_frame,
                text=header,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="white",
                width=width
            )
            label.grid(row=0, column=i, padx=2, sticky="ew")

        # Données
        self.data_frame = ctk.CTkScrollableFrame(table_frame, height=400)
        self.data_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.load_distributions_data()

        # Pagination
        self.create_pagination(table_frame)

    def load_distributions_data(self):
        """Charge les données des distributions"""
        try:
            # Nettoyer
            for widget in self.data_frame.winfo_children():
                widget.destroy()

            distributions = self.controller.get_distributions(
                page=self.current_page,
                per_page=self.per_page
            )

            if not distributions:
                no_data_label = ctk.CTkLabel(
                    self.data_frame,
                    text="Aucune distribution enregistrée",
                    font=ctk.CTkFont(size=16),
                    text_color="gray"
                )
                no_data_label.pack(pady=50)
                return

            for distribution in distributions:
                self.create_distribution_row(distribution)

        except Exception as e:
            error_label = ctk.CTkLabel(
                self.data_frame,
                text=f"Erreur: {e}",
                text_color="red"
            )
            error_label.pack(pady=20)

    def create_distribution_row(self, distribution):
        """Crée une ligne pour une distribution"""
        try:
            row_frame = ctk.CTkFrame(self.data_frame, height=50)
            row_frame.pack(fill="x", pady=2)

            col_widths = [80, 180, 120, 120, 150, 100]

            # Gérer les différents types de retour
            try:
                montant = distribution[2]
                if isinstance(montant, (int, float)):
                    montant_str = f"{int(montant):,} FCFA"
                else:
                    montant_str = str(montant)
            except (IndexError, TypeError, ValueError):
                montant_str = "0 FCFA"

            # Données
            data = [
                str(distribution[0]) if distribution[0] else "N/A",  # ID
                str(distribution[1]) if distribution[1] else "N/A",  # Bénéficiaire
                montant_str,  # Montant
                str(distribution[3]) if distribution[3] else "N/A",  # Date
                str(distribution[5]) if len(distribution) > 5 and distribution[5] else "N/A",  # Tontine
                str(distribution[4]) if len(distribution) > 4 and distribution[4] else "N/A",  # Statut
            ]

            for i, (value, width) in enumerate(zip(data, col_widths)):
                if i == 5:  # Statut avec couleur
                    color = "#16a34a" if value == "Complété" else "#f59e0b" if value == "En attente" else "#dc2626"
                    label = ctk.CTkLabel(
                        row_frame,
                        text=value,
                        width=width,
                        fg_color=color,
                        text_color="white",
                        corner_radius=10
                    )
                else:
                    label = ctk.CTkLabel(row_frame, text=value, width=width)

                label.grid(row=0, column=i, padx=2, sticky="ew")

        except Exception as e:
            # Afficher une erreur au lieu de crasher
            error_frame = ctk.CTkFrame(self.data_frame, height=50)
            error_frame.pack(fill="x", pady=2)
            error_label = ctk.CTkLabel(error_frame, text=f"Erreur: {str(e)[:100]}", text_color="red")
            error_label.pack(fill="x", padx=10)

    def create_pagination(self, parent):
        """Crée les contrôles de pagination"""
        pagination_frame = ctk.CTkFrame(parent, fg_color="transparent")
        pagination_frame.pack(fill="x", padx=10, pady=5)

        prev_btn = ctk.CTkButton(
            pagination_frame,
            text="◀ Précédent",
            width=100,
            command=self.prev_page,
            state="disabled" if self.current_page <= 1 else "normal"
        )
        prev_btn.pack(side="left")

        page_info = ctk.CTkLabel(
            pagination_frame,
            text=f"Page {self.current_page}",
            font=ctk.CTkFont(size=12)
        )
        page_info.pack(side="left", padx=20)

        next_btn = ctk.CTkButton(
            pagination_frame,
            text="Suivant ▶",
            width=100,
            command=self.next_page
        )
        next_btn.pack(side="left")

    def prev_page(self):
        if self.current_page > 1:
            self.current_page -= 1
            self.load_distributions_data()

    def next_page(self):
        self.current_page += 1
        self.load_distributions_data()

    def show_auto_distribution_dialog(self):
        """Affiche le dialogue de distribution automatique"""
        dialog = AutoDistributionDialog(self.parent, self.controller, on_success=self.load_distributions_data)
        dialog.show()

    def show_add_dialog(self):
        """Affiche le dialogue d'ajout manuel"""
        dialog = DistributionDialog(self.parent, self.controller, on_success=self.load_distributions_data)
        dialog.show()


class AutoDistributionDialog:
    """Dialogue pour déclencher une distribution automatique"""

    def __init__(self, parent, controller, on_success=None):
        self.parent = parent
        self.controller = controller
        self.on_success = on_success
        self.dialog = None

    def show(self):
        """Affiche le dialogue"""
        self.dialog = ctk.CTkToplevel(self.parent)
        self.dialog.title("Distribution Automatique")
        self.dialog.geometry("500x400")
        self.dialog.transient(self.parent)
        self.dialog.grab_set()

        self.create_form()

    def create_form(self):
        """Crée le formulaire"""
        ctk.CTkLabel(
            self.dialog,
            text="Distribution Automatique",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(pady=20)

        form_frame = ctk.CTkScrollableFrame(self.dialog, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=30)

        try:
            # Récupérer les tontines actives
            self.tontines = self.controller.get_active_tontines()
            if not self.tontines:
                ctk.CTkLabel(form_frame, text="Aucune tontine active", text_color="red").pack(pady=20)
                ctk.CTkButton(form_frame, text="Fermer", command=self.dialog.destroy).pack()
                return

            self.tontine_names = [t[1] for t in self.tontines]

            # Tontine
            ctk.CTkLabel(form_frame, text="Sélectionner la tontine *").pack(anchor="w", pady=(15, 5))
            self.tontine_combo = ctk.CTkComboBox(form_frame, values=self.tontine_names, width=520, command=self.on_tontine_selected)
            self.tontine_combo.pack(anchor="w")

            # Informations sur la prochaine distribution
            self.info_frame = ctk.CTkFrame(form_frame, fg_color="#f3f4f6")
            self.info_frame.pack(fill="x", pady=20, padx=10)

            self.info_label = ctk.CTkLabel(
                self.info_frame,
                text="Sélectionnez une tontine pour voir les informations de distribution",
                font=ctk.CTkFont(size=12),
                text_color="#6b7280"
            )
            self.info_label.pack(pady=10, padx=10)

            # Date
            ctk.CTkLabel(form_frame, text="Date de distribution").pack(anchor="w", pady=(15, 5))
            self.date_entry = ctk.CTkEntry(form_frame, width=520)
            self.date_entry.pack(anchor="w")

            from datetime import datetime
            self.date_entry.insert(0, datetime.now().strftime("%d/%m/%Y"))

            # Message d'erreur
            self.error_label = ctk.CTkLabel(
                form_frame,
                text="",
                text_color="red",
                font=ctk.CTkFont(size=12)
            )
            self.error_label.pack(pady=15)

            # Boutons
            btn_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
            btn_frame.pack(side="bottom", pady=20, fill="x")

            ctk.CTkButton(btn_frame, text="Annuler", width=100, command=self.dialog.destroy).pack(side="right", padx=10)
            self.distribute_btn = ctk.CTkButton(
                btn_frame,
                text="Distribuer",
                width=120,
                fg_color="#16a34a",
                command=self.perform_auto_distribution
            )
            self.distribute_btn.pack(side="right")
            self.distribute_btn.configure(state="disabled")

        except Exception as e:
            ctk.CTkLabel(form_frame, text=f"Erreur: {e}", text_color="red").pack(pady=20)

    def on_tontine_selected(self, selected_tontine):
        """Met à jour les informations quand une tontine est sélectionnée"""
        if selected_tontine and hasattr(self, 'tontines'):
            # Trouver l'ID de la tontine
            for t in self.tontines:
                if t[1] == selected_tontine:
                    tontine_id = t[0]
                    break
            else:
                return

            # Récupérer les informations de la prochaine distribution
            try:
                from models.distribution_model import DistributionModel
                dist_model = DistributionModel()
                next_info = dist_model.get_next_distribution_info(tontine_id)

                if next_info:
                    self.info_label.configure(
                        text=f"Prochaine distribution:\n"
                             f"Bénéficiaire: {next_info['beneficiary_name']}\n"
                             f"Montant: {next_info['amount']:,} FCFA",
                        text_color="#065f46"
                    )
                    self.selected_beneficiary_id = next_info['beneficiary_id']
                    self.calculated_amount = next_info['amount']
                    self.distribute_btn.configure(state="normal")
                else:
                    self.info_label.configure(
                        text="Aucune distribution disponible pour cette tontine.\n"
                             "Tous les membres ont déjà reçu leur distribution dans ce cycle.",
                        text_color="#dc2626"
                    )
                    self.distribute_btn.configure(state="disabled")

            except Exception as e:
                self.error_label.configure(text=f"Erreur: {e}")

    def perform_auto_distribution(self):
        """Effectue la distribution automatique"""
        try:
            selected_tontine = self.tontine_combo.get()
            if selected_tontine not in self.tontine_names:
                self.error_label.configure(text="Veuillez sélectionner une tontine valide")
                return

            if not hasattr(self, 'selected_beneficiary_id'):
                self.error_label.configure(text="Aucune distribution disponible")
                return

            # Trouver l'ID de la tontine
            tontine_index = self.tontine_names.index(selected_tontine)
            tontine_id = self.tontines[tontine_index][0]

            data = {
                'beneficiaire_id': self.selected_beneficiary_id,
                'montant': self.calculated_amount,
                'date': self.date_entry.get(),
                'tontine_id': tontine_id
            }

            self.controller.create_distribution(data)
            self.dialog.destroy()
            if self.on_success:
                self.on_success()

        except ValidationError as e:
            self.error_label.configure(text=str(e))
        except Exception as e:
            self.error_label.configure(text=f"Erreur: {e}")


class DistributionDialog:
    """Dialogue d'ajout manuel de distribution"""

    def __init__(self, parent, controller, on_success=None):
        self.parent = parent
        self.controller = controller
        self.on_success = on_success
        self.dialog = None

    def show(self):
        """Affiche le dialogue"""
        self.dialog = ctk.CTkToplevel(self.parent)
        self.dialog.title("Nouvelle distribution manuelle")
        self.dialog.geometry("400x400")
        self.dialog.transient(self.parent)
        self.dialog.grab_set()

        self.create_form()

    def create_form(self):
        """Crée le formulaire"""
        ctk.CTkLabel(
            self.dialog,
            text="Nouvelle distribution manuelle",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(pady=20)

        form_frame = ctk.CTkScrollableFrame(self.dialog, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=30)

        try:
            # Récupérer les tontines actives
            self.tontines = self.controller.get_active_tontines()
            if not self.tontines:
                ctk.CTkLabel(form_frame, text="Aucune tontine active", text_color="red").pack(pady=20)
                ctk.CTkButton(form_frame, text="Fermer", command=self.dialog.destroy).pack()
                return

            self.tontine_names = [t[1] for t in self.tontines]

            # Tontine
            ctk.CTkLabel(form_frame, text="Tontine *").pack(anchor="w", pady=(15, 5))
            self.tontine_combo = ctk.CTkComboBox(form_frame, values=self.tontine_names, width=520, command=self.on_tontine_selected)
            self.tontine_combo.pack(anchor="w")

            # Bénéficiaire
            ctk.CTkLabel(form_frame, text="Bénéficiaire *").pack(anchor="w", pady=(15, 5))
            self.beneficiaire_combo = ctk.CTkComboBox(form_frame, values=[], width=520)
            self.beneficiaire_combo.pack(anchor="w")

            # Montant
            ctk.CTkLabel(form_frame, text="Montant (FCFA) *").pack(anchor="w", pady=(15, 5))
            self.montant_entry = ctk.CTkEntry(form_frame, width=520)
            self.montant_entry.pack(anchor="w")

            # Date
            ctk.CTkLabel(form_frame, text="Date (DD/MM/YYYY)").pack(anchor="w", pady=(15, 5))
            self.date_entry = ctk.CTkEntry(form_frame, width=520)
            self.date_entry.pack(anchor="w")

            from datetime import datetime
            self.date_entry.insert(0, datetime.now().strftime("%d/%m/%Y"))

            # Message d'erreur
            self.error_label = ctk.CTkLabel(
                form_frame,
                text="",
                text_color="red",
                font=ctk.CTkFont(size=12)
            )
            self.error_label.pack(pady=15)

            # Boutons
            btn_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
            btn_frame.pack(side="bottom", pady=20, fill="x")

            ctk.CTkButton(btn_frame, text="Annuler", width=100, command=self.dialog.destroy).pack(side="right", padx=10)
            ctk.CTkButton(btn_frame, text="Enregistrer", width=120, command=self.save_distribution).pack(side="right")

        except Exception as e:
            ctk.CTkLabel(form_frame, text=f"Erreur: {e}", text_color="red").pack(pady=20)

    def on_tontine_selected(self, selected_tontine):
        """Met à jour la liste des bénéficiaires quand une tontine est sélectionnée"""
        if selected_tontine and hasattr(self, 'tontines'):
            # Trouver l'ID de la tontine
            for t in self.tontines:
                if t[1] == selected_tontine:
                    tontine_id = t[0]
                    break
            else:
                return

            # Récupérer les bénéficiaires éligibles
            try:
                eligible = self.controller.get_eligible_beneficiaries(tontine_id)
                beneficiaire_names = [f"{b[1]} {b[2]}" for b in eligible]
                self.beneficiaire_combo.configure(values=beneficiaire_names)
                if beneficiaire_names:
                    self.beneficiaire_combo.set(beneficiaire_names[0])
                else:
                    self.beneficiaire_combo.set("")

                # Calculer et afficher le montant suggéré
                distribution_amount = self.controller.get_tontine_distribution_amount(tontine_id)
                self.montant_entry.delete(0, 'end')
                self.montant_entry.insert(0, str(distribution_amount))

            except Exception as e:
                self.error_label.configure(text=f"Erreur: {e}")

    def save_distribution(self):
        """Sauvegarde la distribution"""
        try:
            selected_tontine = self.tontine_combo.get()
            if selected_tontine not in self.tontine_names:
                self.error_label.configure(text="Veuillez sélectionner une tontine valide")
                return

            selected_beneficiaire = self.beneficiaire_combo.get()
            if not selected_beneficiaire:
                self.error_label.configure(text="Veuillez sélectionner un bénéficiaire")
                return

            # Trouver les IDs
            tontine_index = self.tontine_names.index(selected_tontine)
            tontine_id = self.tontines[tontine_index][0]

            # Récupérer les bénéficiaires éligibles pour trouver l'ID
            eligible = self.controller.get_eligible_beneficiaries(tontine_id)
            beneficiaire_names = [f"{b[1]} {b[2]}" for b in eligible]

            # Trouver l'ID du bénéficiaire
            beneficiaire_index = beneficiaire_names.index(selected_beneficiaire)
            beneficiaire_id = eligible[beneficiaire_index][0]

            data = {
                'tontine_id': tontine_id,
                'beneficiaire_id': beneficiaire_id,
                'montant': int(self.montant_entry.get()),
                'date': self.date_entry.get()
            }

            self.controller.create_distribution(data)
            self.dialog.destroy()
            if self.on_success:
                self.on_success()

        except ValidationError as e:
            self.error_label.configure(text=str(e))
        except Exception as e:
            self.error_label.configure(text=f"Erreur: {e}")
