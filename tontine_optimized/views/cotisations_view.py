"""Vue de gestion des cotisations"""
import customtkinter as ctk
from utils.validators import ValidationError

class CotisationsView:
    def __init__(self, parent, controller):
        self.parent = parent
        self.controller = controller
        self.current_page = 1
        self.per_page = 20
    
    def render(self):
        """Affiche la vue de gestion des cotisations"""
        # Header
        header_frame = ctk.CTkFrame(self.parent, fg_color="transparent")
        header_frame.pack(fill="x", padx=30, pady=(20, 10))
        
        title = ctk.CTkLabel(
            header_frame, 
            text="Gestion des Cotisations", 
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title.pack(side="left")
        
        add_btn = ctk.CTkButton(
            header_frame, 
            text="➕ Nouvelle Cotisation",
            width=170,
            height=35,
            command=self.show_add_dialog
        )
        add_btn.pack(side="right")
        
        # Statistiques rapides
        self.create_stats_section()
        
        # Table des cotisations
        self.create_cotisations_table()
    
    def create_stats_section(self):
        """Crée la section des statistiques"""
        stats_frame = ctk.CTkFrame(self.parent)
        stats_frame.pack(fill="x", padx=30, pady=10)
        
        ctk.CTkLabel(
            stats_frame, 
            text="Statistiques du mois", 
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=10)
        
        # TODO: Implémenter les vraies statistiques
        stats_container = ctk.CTkFrame(stats_frame, fg_color="transparent")
        stats_container.pack(pady=10)
        
        # Placeholder pour les stats
        ctk.CTkLabel(
            stats_container,
            text="Total du mois: 0 FCFA | Nombre de cotisations: 0",
            font=ctk.CTkFont(size=12)
        ).pack()
    
    def create_cotisations_table(self):
        """Crée le tableau des cotisations"""
        table_frame = ctk.CTkFrame(self.parent)
        table_frame.pack(fill="both", expand=True, padx=30, pady=10)
        
        # En-têtes
        headers = ["ID", "MEMBRE", "MONTANT", "TONTINE", "DATE", "ACTIONS"]
        col_widths = [50, 200, 120, 150, 120, 100]
        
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
        self.data_frame = ctk.CTkScrollableFrame(table_frame, height=350)
        self.data_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        
        # Pagination
        self.create_pagination(table_frame)
        
        # Charger les données
        self.load_cotisations_data()
    
    def load_cotisations_data(self):
        """Charge les données des cotisations"""
        try:
            # Nettoyer
            for widget in self.data_frame.winfo_children():
                widget.destroy()
            
            cotisations = self.controller.get_cotisations(
                page=self.current_page, 
                per_page=self.per_page
            )
            
            if not cotisations:
                no_data_label = ctk.CTkLabel(
                    self.data_frame, 
                    text="Aucune cotisation enregistrée",
                    font=ctk.CTkFont(size=16),
                    text_color="gray"
                )
                no_data_label.pack(pady=50)
                return
            
            for cotisation in cotisations:
                self.create_cotisation_row(cotisation)
                
        except Exception as e:
            error_label = ctk.CTkLabel(
                self.data_frame, 
                text=f"Erreur: {e}", 
                text_color="red"
            )
            error_label.pack(pady=20)
    
    def create_cotisation_row(self, cotisation):
        """Crée une ligne pour une cotisation"""
        try:
            row_frame = ctk.CTkFrame(self.data_frame, height=45)
            row_frame.pack(fill="x", pady=2)
            
            col_widths = [50, 200, 120, 120, 150, 100]
            
            # Données - gérer les différents types de retour
            try:
                montant = cotisation[2]
                if isinstance(montant, (int, float)):
                    montant_str = f"{int(montant):,} FCFA"
                else:
                    montant_str = str(montant)
            except (IndexError, TypeError, ValueError):
                montant_str = "0 FCFA"
            
            data = [
                str(cotisation[0]),  # ID
                str(cotisation[1]) if cotisation[1] else "N/A",  # Membre
                montant_str,  # Montant
                str(cotisation[3]) if cotisation[3] else "N/A",  # Date
                str(cotisation[4]) if cotisation[4] else "Générale",  # Tontine
            ]
            
            for i, (value, width) in enumerate(zip(data, col_widths[:-1])):
                label = ctk.CTkLabel(row_frame, text=value, width=width)
                label.grid(row=0, column=i, padx=2, sticky="ew")
            
            # Actions
            actions_frame = ctk.CTkFrame(row_frame, fg_color="transparent", width=col_widths[-1])
            actions_frame.grid(row=0, column=len(col_widths)-1, padx=2)
            
            delete_btn = ctk.CTkButton(
                actions_frame, 
                text="🗑️", 
                width=30, 
                height=30,
                fg_color="#dc2626",
                command=lambda c_id=cotisation[0]: self.delete_cotisation(c_id)
            )
            delete_btn.pack(side="left", padx=2)
        except Exception as e:
            # Afficher une erreur dans la ligne au lieu de crasher
            error_frame = ctk.CTkFrame(self.data_frame, height=45)
            error_frame.pack(fill="x", pady=2)
            error_label = ctk.CTkLabel(error_frame, text=f"Erreur: {str(e)[:100]}", text_color="red")
            error_label.pack(fill="x", padx=10)
    
    def create_pagination(self, parent):
        """Crée les contrôles de pagination"""
        pagination_frame = ctk.CTkFrame(parent, fg_color="transparent")
        pagination_frame.pack(fill="x", padx=10, pady=5)
        
        # Bouton précédent
        prev_btn = ctk.CTkButton(
            pagination_frame,
            text="◀ Précédent",
            width=100,
            command=self.prev_page,
            state="disabled" if self.current_page <= 1 else "normal"
        )
        prev_btn.pack(side="left")
        
        # Info page
        page_info = ctk.CTkLabel(
            pagination_frame,
            text=f"Page {self.current_page}",
            font=ctk.CTkFont(size=12)
        )
        page_info.pack(side="left", padx=20)
        
        # Bouton suivant
        next_btn = ctk.CTkButton(
            pagination_frame,
            text="Suivant ▶",
            width=100,
            command=self.next_page
        )
        next_btn.pack(side="left")
    
    def prev_page(self):
        """Page précédente"""
        if self.current_page > 1:
            self.current_page -= 1
            self.load_cotisations_data()
    
    def next_page(self):
        """Page suivante"""
        self.current_page += 1
        self.load_cotisations_data()
    
    def show_add_dialog(self):
        """Affiche le dialogue d'ajout"""
        dialog = CotisationDialog(self.parent, self.controller, on_success=self.load_cotisations_data)
        dialog.show()
    
    def delete_cotisation(self, cotisation_id):
        """Supprime une cotisation"""
        # Dialogue de confirmation
        confirm_dialog = ctk.CTkToplevel(self.parent)
        confirm_dialog.title("Confirmation")
        confirm_dialog.geometry("400x200")
        confirm_dialog.transient(self.parent)
        confirm_dialog.grab_set()
        
        ctk.CTkLabel(
            confirm_dialog, 
            text="Êtes-vous sûr de vouloir\\nsupprimer cette cotisation ?",
            font=ctk.CTkFont(size=14)
        ).pack(pady=20)
        
        btn_frame = ctk.CTkFrame(confirm_dialog, fg_color="transparent")
        btn_frame.pack(pady=10)
        
        def confirm_delete():
            try:
                self.controller.delete_cotisation(cotisation_id)
                confirm_dialog.destroy()
                self.load_cotisations_data()
            except Exception as e:
                pass
        
        ctk.CTkButton(
            btn_frame, 
            text="Annuler", 
            command=confirm_dialog.destroy
        ).pack(side="left", padx=10)
        
        ctk.CTkButton(
            btn_frame, 
            text="Supprimer", 
            fg_color="#dc2626",
            command=confirm_delete
        ).pack(side="left", padx=10)


class CotisationDialog:
    """Dialogue d'ajout de cotisation"""

    def __init__(self, parent, controller, on_success=None):
        self.parent = parent
        self.controller = controller
        self.on_success = on_success
        self.dialog = None
        self.current_tontines = []

    def show(self):
        """Affiche le dialogue"""
        self.dialog = ctk.CTkToplevel(self.parent)
        self.dialog.title("Nouvelle cotisation")
        self.dialog.geometry("400x450")
        self.dialog.transient(self.parent)
        self.dialog.grab_set()

        self.create_form()

    def create_form(self):
        """Crée le formulaire"""
        # Titre
        ctk.CTkLabel(
            self.dialog,
            text="Enregistrer une cotisation",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(pady=20)

        # Formulaire
        form_frame = ctk.CTkScrollableFrame(self.dialog, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=30)

        # Récupérer les membres actifs
        try:
            membres = self.controller.get_active_members()
            if not membres:
                ctk.CTkLabel(
                    form_frame,
                    text="Aucun membre actif trouvé",
                    text_color="red"
                ).pack(pady=20)

                ctk.CTkButton(
                    form_frame,
                    text="Fermer",
                    command=self.dialog.destroy
                ).pack(pady=10)
                return

            membre_names = [f"{m[1]} {m[2]}" for m in membres]

            # Membre
            ctk.CTkLabel(form_frame, text="Membre *").pack(anchor="w", pady=(15, 5))
            self.membre_combo = ctk.CTkComboBox(
                form_frame,
                values=membre_names,
                width=380,
                command=self.on_member_selected
            )
            self.membre_combo.pack(anchor="w")

            # Tontine
            ctk.CTkLabel(form_frame, text="Tontine *").pack(anchor="w", pady=(15, 5))
            self.tontine_combo = ctk.CTkComboBox(
                form_frame,
                values=["Sélectionnez d'abord un membre"],
                width=380,
                state="disabled",
                command=self.on_tontine_selected
            )
            self.tontine_combo.pack(anchor="w")

            # Montant
            ctk.CTkLabel(form_frame, text="Montant (FCFA) *").pack(anchor="w", pady=(15, 5))
            self.montant_entry = ctk.CTkEntry(form_frame, width=380)
            self.montant_entry.pack(anchor="w")

            # Date
            ctk.CTkLabel(form_frame, text="Date (DD/MM/YYYY)").pack(anchor="w", pady=(15, 5))
            self.date_entry = ctk.CTkEntry(form_frame, width=380, placeholder_text="12/05/2025")
            self.date_entry.pack(anchor="w")

            # Pré-remplir la date actuelle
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

            ctk.CTkButton(
                btn_frame,
                text="Annuler",
                width=100,
                command=self.dialog.destroy
            ).pack(side="right", padx=10)

            ctk.CTkButton(
                btn_frame,
                text="Enregistrer",
                width=120,
                command=lambda: self.save_cotisation(membres, membre_names)
            ).pack(side="right")

        except Exception as e:
            ctk.CTkLabel(
                form_frame,
                text=f"Erreur: {e}",
                text_color="red"
            ).pack(pady=20)

    def on_member_selected(self, selected_name):
        """Appelé quand un membre est sélectionné"""
        try:
            # Récupérer l'ID du membre
            membres = self.controller.get_active_members()
            membre_names = [f"{m[1]} {m[2]}" for m in membres]
            membre_index = membre_names.index(selected_name)
            membre_id = membres[membre_index][0]

            # Récupérer les tontines du membre
            tontines = self.controller.get_tontines_by_member(membre_id)
            self.current_tontines = tontines

            if tontines:
                tontine_names = [t[1] for t in tontines]
                self.tontine_combo.configure(values=tontine_names, state="normal")
                self.tontine_combo.set(tontine_names[0])  # Sélectionner la première par défaut
            else:
                self.tontine_combo.configure(values=["Aucune tontine"], state="disabled")
                self.error_label.configure(text="Le membre n'appartient à aucune tontine")

        except Exception as e:
            self.error_label.configure(text=f"Erreur lors de la sélection: {e}")

    def on_tontine_selected(self, selected_tontine):
        """Appelé quand une tontine est sélectionnée"""
        try:
            if not selected_tontine or selected_tontine == "Sélectionnez d'abord un membre" or selected_tontine == "Aucune tontine":
                return

            # Trouver les données de la tontine sélectionnée
            tontine_names = [t[1] for t in self.current_tontines]
            if selected_tontine in tontine_names:
                tontine_index = tontine_names.index(selected_tontine)
                tontine_data = self.current_tontines[tontine_index]

                # Le montant est à l'index 4 (montant de la tontine)
                montant_tontine = tontine_data[4] if len(tontine_data) > 4 else 0

                # Pré-remplir le champ montant
                self.montant_entry.delete(0, 'end')
                self.montant_entry.insert(0, str(montant_tontine))

                # Effacer les messages d'erreur
                self.error_label.configure(text="")

        except Exception as e:
            self.error_label.configure(text=f"Erreur lors de la sélection de la tontine: {e}")

    def save_cotisation(self, membres, membre_names):
        """Sauvegarde la cotisation"""
        try:
            # Validation du membre sélectionné
            selected_name = self.membre_combo.get()
            if selected_name not in membre_names:
                self.error_label.configure(text="Veuillez sélectionner un membre valide")
                return

            # Validation de la tontine sélectionnée
            selected_tontine = self.tontine_combo.get()
            if not selected_tontine or selected_tontine == "Sélectionnez d'abord un membre" or selected_tontine == "Aucune tontine":
                self.error_label.configure(text="Veuillez sélectionner une tontine valide")
                return

            # Récupérer l'ID du membre
            membre_index = membre_names.index(selected_name)
            membre_id = membres[membre_index][0]

            # Récupérer l'ID de la tontine
            tontine_names = [t[1] for t in self.current_tontines]
            tontine_index = tontine_names.index(selected_tontine)
            tontine_id = self.current_tontines[tontine_index][0]

            data = {
                'membre_id': membre_id,
                'tontine_id': tontine_id,
                'montant': self.montant_entry.get(),
                'date': self.date_entry.get()
            }

            self.controller.create_cotisation(data)

            self.dialog.destroy()
            if self.on_success:
                self.on_success()

        except ValidationError as e:
            self.error_label.configure(text=str(e))
        except Exception as e:
            self.error_label.configure(text=f"Erreur: {e}")
