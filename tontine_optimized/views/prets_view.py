"""Vue de gestion des prêts"""
import customtkinter as ctk
from utils.validators import ValidationError

class PretsView:
    def __init__(self, parent, controller):
        self.parent = parent
        self.controller = controller
        self.current_page = 1
        self.per_page = 20
    
    def render(self):
        """Affiche la vue de gestion des prêts"""
        # Header
        header_frame = ctk.CTkFrame(self.parent, fg_color="transparent")
        header_frame.pack(fill="x", padx=30, pady=(20, 10))
        
        title = ctk.CTkLabel(
            header_frame, 
            text="Gestion des Prêts", 
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title.pack(side="left")
        
        add_btn = ctk.CTkButton(
            header_frame, 
            text="➕ Nouveau Prêt",
            width=140,
            height=35,
            command=self.show_add_dialog
        )
        add_btn.pack(side="right")
        
        # Statistiques rapides
        self.create_stats_section()
        
        # Table des prêts
        self.create_prets_table()
    
    def create_stats_section(self):
        """Crée la section des statistiques"""
        stats_frame = ctk.CTkFrame(self.parent)
        stats_frame.pack(fill="x", padx=30, pady=10)
        
        try:
            total_active = self.controller.get_total_active_loans()
            overdue_count = len(self.controller.get_overdue_loans())
            
            stats_container = ctk.CTkFrame(stats_frame, fg_color="transparent")
            stats_container.pack(pady=15)
            
            # Total prêts actifs
            active_label = ctk.CTkLabel(
                stats_container,
                text=f"Prêts en cours: {total_active:,} FCFA",
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color="#2563eb"
            )
            active_label.pack(side="left", padx=20)
            
            # Prêts en retard
            overdue_label = ctk.CTkLabel(
                stats_container,
                text=f"Prêts en retard: {overdue_count}",
                font=ctk.CTkFont(size=14, weight="bold"),
                text_color="#dc2626"
            )
            overdue_label.pack(side="left", padx=20)
            
        except:
            ctk.CTkLabel(
                stats_frame, 
                text="Statistiques non disponibles", 
                font=ctk.CTkFont(size=14)
            ).pack(pady=15)
    
    def create_prets_table(self):
        """Crée le tableau des prêts"""
        table_frame = ctk.CTkFrame(self.parent)
        table_frame.pack(fill="both", expand=True, padx=30, pady=10)
        
        # En-têtes
        headers = ["MEMBRE", "MONTANT", "TAUX", "DATE PRÊT", "ÉCHÉANCE", "INTÉRÊTS", "STATUT", "ACTIONS"]
        col_widths = [150, 120, 80, 100, 100, 100, 100, 120]
        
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
        
        self.load_prets_data()
        
        # Pagination
        self.create_pagination(table_frame)
    
    def load_prets_data(self):
        """Charge les données des prêts"""
        try:
            # Nettoyer
            for widget in self.data_frame.winfo_children():
                widget.destroy()
            
            prets = self.controller.get_prets(
                page=self.current_page, 
                per_page=self.per_page
            )
            
            if not prets:
                no_data_label = ctk.CTkLabel(
                    self.data_frame, 
                    text="Aucun prêt enregistré",
                    font=ctk.CTkFont(size=16),
                    text_color="gray"
                )
                no_data_label.pack(pady=50)
                return
            
            for pret in prets:
                self.create_pret_row(pret)
                
        except Exception as e:
            error_label = ctk.CTkLabel(
                self.data_frame, 
                text=f"Erreur: {e}", 
                text_color="red"
            )
            error_label.pack(pady=20)
    
    def create_pret_row(self, pret):
        """Crée une ligne pour un prêt"""
        row_frame = ctk.CTkFrame(self.data_frame, height=50)
        row_frame.pack(fill="x", pady=2)
        
        col_widths = [150, 120, 80, 100, 100, 100, 100, 120]
        
        # Calculer les intérêts
        try:
            pret_id = pret.get('id', 0)
            interets = self.controller.calculate_loan_interest(pret_id)
        except:
            interets = 0
        
        # Données (adaptation pour dictionnaire)
        data = [
            pret.get('membre', 'N/A'),  # Membre
            f"{pret.get('montant', 0):,} FCFA",  # Montant
            f"{pret.get('taux', 0)}%",  # Taux
            pret.get('date_pret', 'N/A'),  # Date prêt
            pret.get('date_echeance', 'N/A'),  # Échéance
            f"{interets:,} FCFA",  # Intérêts
            pret.get('statut', 'N/A'),  # Statut
        ]
        
        for i, (value, width) in enumerate(zip(data, col_widths[:-1])):
            if i == 6:  # Statut avec couleur
                if value == "Remboursé":
                    color = "#16a34a"
                elif value == "En retard":
                    color = "#dc2626"
                elif value == "En cours":
                    color = "#2563eb"
                else:
                    color = "#6b7280"
                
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
        
        # Actions
        actions_frame = ctk.CTkFrame(row_frame, fg_color="transparent", width=col_widths[-1])
        actions_frame.grid(row=0, column=len(col_widths)-1, padx=2)
        
        status_btn = ctk.CTkButton(
            actions_frame,
            text="📝",
            width=30,
            height=30,
            fg_color="#2563eb",
            command=lambda p_id=pret.get('id', 0): self.change_status(p_id)
        )
        status_btn.pack(side="left", padx=2)

        delete_btn = ctk.CTkButton(
            actions_frame,
            text="🗑️",
            width=30,
            height=30,
            fg_color="#dc2626",
            command=lambda p_id=pret.get('id', 0): self.delete_pret(p_id)
        )
        delete_btn.pack(side="left", padx=2)
    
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
            self.load_prets_data()
    
    def next_page(self):
        self.current_page += 1
        self.load_prets_data()
    
    def show_add_dialog(self):
        """Affiche le dialogue d'ajout"""
        dialog = PretDialog(self.parent, self.controller, on_success=self.load_prets_data)
        dialog.show()
    
    def change_status(self, pret_id):
        """Change le statut d'un prêt"""
        status_dialog = ctk.CTkToplevel(self.parent)
        status_dialog.title("Changer le statut")
        status_dialog.geometry("400x250")
        status_dialog.transient(self.parent)
        status_dialog.grab_set()
        
        ctk.CTkLabel(status_dialog, text="Nouveau statut:", font=ctk.CTkFont(size=14)).pack(pady=20)
        
        status_combo = ctk.CTkComboBox(
            status_dialog,
            values=["En cours", "Remboursé", "En retard", "Annulé"],
            width=300
        )
        status_combo.pack(pady=10)
        
        def save_status():
            try:
                new_status = status_combo.get()
                self.controller.update_pret_status(pret_id, new_status)
                status_dialog.destroy()
                self.load_prets_data()
            except Exception as e:
                pass
        
        btn_frame = ctk.CTkFrame(status_dialog, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        ctk.CTkButton(btn_frame, text="Annuler", command=status_dialog.destroy).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="Sauvegarder", command=save_status).pack(side="left", padx=10)
    
    def delete_pret(self, pret_id):
        """Supprime un prêt"""
        confirm_dialog = ctk.CTkToplevel(self.parent)
        confirm_dialog.title("Confirmation")
        confirm_dialog.geometry("400x200")
        confirm_dialog.transient(self.parent)
        confirm_dialog.grab_set()
        
        ctk.CTkLabel(
            confirm_dialog, 
            text="Êtes-vous sûr de vouloir\nsupprimer ce prêt ?",
            font=ctk.CTkFont(size=14)
        ).pack(pady=20)
        
        def confirm_delete():
            try:
                self.controller.delete_pret(pret_id)
                # Safely destroy confirm dialog
                if confirm_dialog and confirm_dialog.winfo_exists():
                    confirm_dialog.destroy()
                else:
                    try:
                        confirm_dialog.destroy()
                    except:
                        pass
                self.load_prets_data()
            except Exception as e:
                pass
        
        btn_frame = ctk.CTkFrame(confirm_dialog, fg_color="transparent")
        btn_frame.pack(pady=10)
        
        ctk.CTkButton(btn_frame, text="Annuler", command=confirm_dialog.destroy).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="Supprimer", fg_color="#dc2626", command=confirm_delete).pack(side="left", padx=10)


class PretDialog:
    """Dialogue d'ajout de prêt"""
    
    def __init__(self, parent, controller, on_success=None):
        self.parent = parent
        self.controller = controller
        self.on_success = on_success
        self.dialog = None
    
    def show(self):
        """Affiche le dialogue"""
        self.dialog = ctk.CTkToplevel(self.parent)
        self.dialog.title("Nouveau prêt")
        # --- MODIFICATION DE LA TAILLE DE LA FENÊTRE ---
        self.dialog.geometry("400x400") 
        # ---------------------------------------------
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        # Centrer la fenêtre
        self.dialog.update_idletasks()
        width = self.dialog.winfo_width()
        height = self.dialog.winfo_height()
        x = (self.dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (height // 2)
        self.dialog.geometry(f"{width}x{height}+{x}+{y}")
        
        self.create_form()
    
    def create_form(self):
        """Crée le formulaire"""
        ctk.CTkLabel(
            self.dialog, 
            text="Nouveau prêt", 
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(pady=20)
        
        form_frame = ctk.CTkScrollableFrame(self.dialog, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=30)
        
        try:
            # Récupérer les membres actifs
            membres = self.controller.get_active_members()
            if not membres:
                ctk.CTkLabel(form_frame, text="Aucun membre actif", text_color="red").pack(pady=20)
                ctk.CTkButton(form_frame, text="Fermer", command=self.dialog.destroy).pack()
                return

            membre_names = [f"{m.get('nom', '')} {m.get('prenom', '')}".strip() for m in membres]
            
            # Membre
            ctk.CTkLabel(form_frame, text="Membre *").pack(anchor="w", pady=(15, 5))
            self.membre_combo = ctk.CTkComboBox(form_frame, values=membre_names, width=620)
            self.membre_combo.pack(anchor="w")
            
            # Montant
            ctk.CTkLabel(form_frame, text="Montant du prêt (FCFA) *").pack(anchor="w", pady=(15, 5))
            self.montant_entry = ctk.CTkEntry(form_frame, width=620)
            self.montant_entry.pack(anchor="w")
            
            # Taux d'intérêt
            ctk.CTkLabel(form_frame, text="Taux d'intérêt (%) *").pack(anchor="w", pady=(15, 5))
            self.taux_entry = ctk.CTkEntry(form_frame, width=620, placeholder_text="Ex: 5.5")
            self.taux_entry.pack(anchor="w")
            
            # Date du prêt
            ctk.CTkLabel(form_frame, text="Date du prêt (DD/MM/YYYY)").pack(anchor="w", pady=(15, 5))
            self.date_pret_entry = ctk.CTkEntry(form_frame, width=620)
            self.date_pret_entry.pack(anchor="w")
            
            from datetime import datetime
            self.date_pret_entry.insert(0, datetime.now().strftime("%d/%m/%Y"))
            
            # Date d'échéance
            ctk.CTkLabel(form_frame, text="Date d'échéance (DD/MM/YYYY) *").pack(anchor="w", pady=(15, 5))
            self.date_echeance_entry = ctk.CTkEntry(form_frame, width=620)
            self.date_echeance_entry.pack(anchor="w")
            
            # Description
            ctk.CTkLabel(form_frame, text="Description/Conditions").pack(anchor="w", pady=(15, 5))
            self.description_textbox = ctk.CTkTextbox(form_frame, width=620, height=100)
            self.description_textbox.pack(anchor="w")
            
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
            ctk.CTkButton(btn_frame, text="Enregistrer", width=120, command=lambda: self.save_pret(membres, membre_names)).pack(side="right")
            
        except Exception as e:
            ctk.CTkLabel(form_frame, text=f"Erreur: {e}", text_color="red").pack(pady=20)
    
    def save_pret(self, membres, membre_names):
        """Sauvegarde le prêt"""
        try:
            selected_name = self.membre_combo.get()
            if selected_name not in membre_names:
                self.error_label.configure(text="Veuillez sélectionner un membre valide")
                return

            membre_index = membre_names.index(selected_name)
            membre_id = membres[membre_index].get('id', membres[membre_index][0] if isinstance(membres[membre_index], (list, tuple)) else membres[membre_index])

            data = {
                'membre_id': membre_id,
                'montant': self.montant_entry.get(),
                'taux': self.taux_entry.get(),
                'date_pret': self.date_pret_entry.get(),
                'date_echeance': self.date_echeance_entry.get(),
                'description': self.description_textbox.get("1.0", "end").strip()
            }

            self.controller.create_pret(data)

            # Safely destroy dialog
            if hasattr(self, 'dialog') and self.dialog and self.dialog.winfo_exists():
                self.dialog.destroy()

            if self.on_success:
                self.on_success()

        except ValidationError as e:
            self.error_label.configure(text=str(e))
        except Exception as e:
            self.error_label.configure(text=f"Erreur: {e}")
