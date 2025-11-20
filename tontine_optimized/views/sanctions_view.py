"""Vue de gestion des sanctions"""
import customtkinter as ctk
from utils.validators import ValidationError

class SanctionsView:
    def __init__(self, parent, controller):
        self.parent = parent
        self.controller = controller
        self.current_page = 1
        self.per_page = 20
    
    def render(self):
        """Affiche la vue de gestion des sanctions"""
        # Header
        header_frame = ctk.CTkFrame(self.parent, fg_color="transparent")
        header_frame.pack(fill="x", padx=30, pady=(20, 10))
        
        title = ctk.CTkLabel(
            header_frame, 
            text="Gestion des Sanctions", 
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title.pack(side="left")
        
        add_btn = ctk.CTkButton(
            header_frame, 
            text="➕ Nouvelle Sanction",
            width=160,
            height=35,
            command=self.show_add_dialog
        )
        add_btn.pack(side="right")
        
        # Statistiques rapides
        self.create_stats_section()
        
        # Table des sanctions
        self.create_sanctions_table()
    
    def create_stats_section(self):
        """Crée la section des statistiques"""
        stats_frame = ctk.CTkFrame(self.parent)
        stats_frame.pack(fill="x", padx=30, pady=10)
        
        try:
            total_pending = self.controller.get_pending_sanctions_amount()
            
            ctk.CTkLabel(
                stats_frame, 
                text=f"Total sanctions en attente: {total_pending:,} FCFA", 
                font=ctk.CTkFont(size=16, weight="bold"),
                text_color="#dc2626"
            ).pack(pady=15)
        except:
            ctk.CTkLabel(
                stats_frame, 
                text="Statistiques non disponibles", 
                font=ctk.CTkFont(size=14)
            ).pack(pady=15)
    
    def create_sanctions_table(self):
        """Crée le tableau des sanctions"""
        table_frame = ctk.CTkFrame(self.parent)
        table_frame.pack(fill="both", expand=True, padx=30, pady=10)
        
        # En-têtes
        headers = ["MEMBRE", "MOTIF", "MONTANT", "DATE", "STATUT", "ACTIONS"]
        col_widths = [180, 250, 120, 120, 100, 120]
        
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
        
        self.load_sanctions_data()
        
        # Pagination
        self.create_pagination(table_frame)
    
    def load_sanctions_data(self):
        """Charge les données des sanctions"""
        try:
            # Nettoyer
            for widget in self.data_frame.winfo_children():
                widget.destroy()
            
            sanctions = self.controller.get_sanctions(
                page=self.current_page, 
                per_page=self.per_page
            )
            
            if not sanctions:
                no_data_label = ctk.CTkLabel(
                    self.data_frame, 
                    text="Aucune sanction enregistrée",
                    font=ctk.CTkFont(size=16),
                    text_color="gray"
                )
                no_data_label.pack(pady=50)
                return
            
            for sanction in sanctions:
                self.create_sanction_row(sanction)
                
        except Exception as e:
            error_label = ctk.CTkLabel(
                self.data_frame, 
                text=f"Erreur: {e}", 
                text_color="red"
            )
            error_label.pack(pady=20)
    
    def create_sanction_row(self, sanction):
        """Crée une ligne pour une sanction"""
        row_frame = ctk.CTkFrame(self.data_frame, height=50)
        row_frame.pack(fill="x", pady=2)
        
        col_widths = [180, 250, 120, 120, 100, 120]
        
        # Données
        data = [
            sanction[1],  # Membre
            sanction[2][:30] + "..." if len(sanction[2]) > 30 else sanction[2],  # Motif (tronqué)
            f"{sanction[3]:,} FCFA",  # Montant
            sanction[4],  # Date
            sanction[5],  # Statut
        ]
        
        for i, (value, width) in enumerate(zip(data, col_widths[:-1])):
            if i == 4:  # Statut avec couleur
                color = "#16a34a" if value == "Réglé" else "#dc2626" if value == "En attente" else "#6b7280"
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
            command=lambda s_id=sanction[0]: self.change_status(s_id)
        )
        status_btn.pack(side="left", padx=2)
        
        delete_btn = ctk.CTkButton(
            actions_frame, 
            text="🗑️", 
            width=30, 
            height=30,
            fg_color="#dc2626",
            command=lambda s_id=sanction[0]: self.delete_sanction(s_id)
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
            self.load_sanctions_data()
    
    def next_page(self):
        self.current_page += 1
        self.load_sanctions_data()
    
    def show_add_dialog(self):
        """Affiche le dialogue d'ajout"""
        dialog = SanctionDialog(self.parent, self.controller, on_success=self.load_sanctions_data)
        dialog.show()
    
    def change_status(self, sanction_id):
        """Change le statut d'une sanction"""
        status_dialog = ctk.CTkToplevel(self.parent)
        status_dialog.title("Changer le statut")
        status_dialog.geometry("400x400")
        status_dialog.transient(self.parent)
        status_dialog.grab_set()
        
        ctk.CTkLabel(status_dialog, text="Nouveau statut:", font=ctk.CTkFont(size=14)).pack(pady=20)
        
        status_combo = ctk.CTkComboBox(
            status_dialog,
            values=["En attente", "Réglé", "Annulé"],
            width=300
        )
        status_combo.pack(pady=10)
        
        def save_status():
            try:
                new_status = status_combo.get()
                self.controller.update_sanction_status(sanction_id, new_status)
                status_dialog.destroy()
                self.load_sanctions_data()
            except Exception as e:
                pass
        
        btn_frame =ctk.CTkFrame(status_dialog, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        ctk.CTkButton(btn_frame, text="Annuler", command=status_dialog.destroy).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="Sauvegarder", command=save_status).pack(side="left", padx=10)
    
    def delete_sanction(self, sanction_id):
        """Supprime une sanction"""
        confirm_dialog = ctk.CTkToplevel(self.parent)
        confirm_dialog.title("Confirmation")
        confirm_dialog.geometry("400x200")
        confirm_dialog.transient(self.parent)
        confirm_dialog.grab_set()
        
        ctk.CTkLabel(
            confirm_dialog, 
            text="Êtes-vous sûr de vouloir\nsupprimer cette sanction ?",
            font=ctk.CTkFont(size=14)
        ).pack(pady=20)
        
        def confirm_delete():
            try:
                self.controller.delete_sanction(sanction_id)
                confirm_dialog.destroy()
                self.load_sanctions_data()
            except Exception as e:
                pass
        
        btn_frame = ctk.CTkFrame(confirm_dialog, fg_color="transparent")
        btn_frame.pack(pady=10)
        
        ctk.CTkButton(btn_frame, text="Annuler", command=confirm_dialog.destroy).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="Supprimer", fg_color="#dc2626", command=confirm_delete).pack(side="left", padx=10)


class SanctionDialog:
    """Dialogue d'ajout de sanction"""
    
    def __init__(self, parent, controller, on_success=None):
        self.parent = parent
        self.controller = controller
        self.on_success = on_success
        self.dialog = None
    
    def show(self):
        """Affiche le dialogue"""
        self.dialog = ctk.CTkToplevel(self.parent)
        self.dialog.title("Nouvelle sanction")
        self.dialog.geometry("400x400")
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        self.create_form()
    
    def create_form(self):
        """Crée le formulaire"""
        ctk.CTkLabel(
            self.dialog, 
            text="Nouvelle sanction", 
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
            
            membre_names = [f"{m[1]} {m[2]}" for m in membres]
            
            # Membre
            ctk.CTkLabel(form_frame, text="Membre *").pack(anchor="w", pady=(15, 5))
            self.membre_combo = ctk.CTkComboBox(form_frame, values=membre_names, width=520)
            self.membre_combo.pack(anchor="w")
            
            # Motif
            ctk.CTkLabel(form_frame, text="Motif de la sanction *").pack(anchor="w", pady=(15, 5))
            self.motif_textbox = ctk.CTkTextbox(form_frame, width=520, height=80)
            self.motif_textbox.pack(anchor="w")
            
            # Montant
            ctk.CTkLabel(form_frame, text="Montant de la sanction (FCFA) *").pack(anchor="w", pady=(15, 5))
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
            ctk.CTkButton(btn_frame, text="Enregistrer", width=120, command=lambda: self.save_sanction(membres, membre_names)).pack(side="right")
            
        except Exception as e:
            ctk.CTkLabel(form_frame, text=f"Erreur: {e}", text_color="red").pack(pady=20)
    
    def save_sanction(self, membres, membre_names):
        """Sauvegarde la sanction"""
        try:
            selected_name = self.membre_combo.get()
            if selected_name not in membre_names:
                self.error_label.configure(text="Veuillez sélectionner un membre valide")
                return
            
            membre_index = membre_names.index(selected_name)
            membre_id = membres[membre_index][0]
            
            motif = self.motif_textbox.get("1.0", "end").strip()
            if not motif:
                self.error_label.configure(text="Motif requis")
                return
            
            data = {
                'membre_id': membre_id,
                'motif': motif,
                'montant': self.montant_entry.get(),
                'date': self.date_entry.get(),
                'statut': 'En attente'
            }
            
            self.controller.create_sanction(data)
            self.dialog.destroy()
            if self.on_success:
                self.on_success()
                
        except ValidationError as e:
            self.error_label.configure(text=str(e))
        except Exception as e:
            self.error_label.configure(text=f"Erreur: {e}")