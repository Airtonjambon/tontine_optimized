"""Vue de gestion des tontines"""
import customtkinter as ctk
from utils.validators import ValidationError

class TontinesView:
    def __init__(self, parent, controller):
        self.parent = parent
        self.controller = controller
    
    def render(self):
        """Affiche la vue de gestion des tontines"""
        # Header
        header_frame = ctk.CTkFrame(self.parent, fg_color="transparent")
        header_frame.pack(fill="x", padx=30, pady=(20, 10))
        
        title = ctk.CTkLabel(
            header_frame, 
            text="Gestion des Tontines", 
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title.pack(side="left")
        
        add_btn = ctk.CTkButton(
            header_frame, 
            text="➕ Nouvelle Tontine",
            width=150,
            height=35,
            command=self.show_add_dialog
        )
        add_btn.pack(side="right")
        
        # Table des tontines
        self.create_tontines_table()
    
    def create_tontines_table(self):
        """Crée le tableau des tontines"""
        table_frame = ctk.CTkFrame(self.parent)
        table_frame.pack(fill="both", expand=True, padx=30, pady=10)
        
        # En-têtes
        headers = ["NOM", "TYPE", "FRÉQUENCE", "MONTANT", "MEMBRES", "STATUT", "ACTIONS"]
        col_widths = [150, 120, 120, 120, 80, 100, 120]
        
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
        
        self.load_tontines_data()
    
    def load_tontines_data(self):
        """Charge les données des tontines"""
        try:
            # Nettoyer
            for widget in self.data_frame.winfo_children():
                widget.destroy()
            
            tontines = self.controller.get_tontines()
            
            if not tontines:
                no_data_label = ctk.CTkLabel(
                    self.data_frame, 
                    text="Aucune tontine créée",
                    font=ctk.CTkFont(size=16),
                    text_color="gray"
                )
                no_data_label.pack(pady=50)
                return
            
            for tontine in tontines:
                self.create_tontine_row(tontine)
                
        except Exception as e:
            error_label = ctk.CTkLabel(
                self.data_frame, 
                text=f"Erreur: {e}", 
                text_color="red"
            )
            error_label.pack(pady=20)
    
    def create_tontine_row(self, tontine):
        """Crée une ligne pour une tontine"""
        row_frame = ctk.CTkFrame(self.data_frame, height=50)
        row_frame.pack(fill="x", pady=2)
        
        col_widths = [150, 120, 120, 120, 80, 100, 120]
        
        # Données
        data = [
            tontine[1],  # Nom
            tontine[2],  # Type
            tontine[3],  # Fréquence
            f"{tontine[4]:,} FCFA",  # Montant
            str(tontine[7]),  # Nb membres
            tontine[5],  # Statut
        ]
        
        for i, (value, width) in enumerate(zip(data, col_widths[:-1])):
            if i == 5:  # Statut avec couleur
                color = "#16a34a" if value == "Active" else "#dc2626"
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
        
        view_btn = ctk.CTkButton(
            actions_frame, 
            text="👁️", 
            width=30, 
            height=30,
            fg_color="#2563eb",
            command=lambda t_id=tontine[0]: self.view_tontine(t_id)
        )
        view_btn.pack(side="left", padx=2)
        
        edit_btn = ctk.CTkButton(
            actions_frame, 
            text="✏️", 
            width=30, 
            height=30,
            fg_color="#f59e0b",
            command=lambda t_id=tontine[0]: self.edit_tontine(t_id)
        )
        edit_btn.pack(side="left", padx=2)
        
        delete_btn = ctk.CTkButton(
            actions_frame, 
            text="🗑️", 
            width=30, 
            height=30,
            fg_color="#dc2626",
            command=lambda t_id=tontine[0]: self.delete_tontine(t_id)
        )
        delete_btn.pack(side="left", padx=2)
    
    def show_add_dialog(self):
        """Affiche le dialogue d'ajout"""
        dialog = TontineDialog(self.parent, self.controller, on_success=self.load_tontines_data)
        dialog.show()
    
    def view_tontine(self, tontine_id):
        """Affiche les détails d'une tontine"""
        dialog = TontineDetailsDialog(self.parent, self.controller, tontine_id)
        dialog.show()
    
    def edit_tontine(self, tontine_id):
        """Édite une tontine"""
        tontine = self.controller.get_tontine_by_id(tontine_id)
        if tontine:
            dialog = TontineDialog(
                self.parent, 
                self.controller, 
                tontine_data=tontine,
                on_success=self.load_tontines_data
            )
            dialog.show()
    
    def delete_tontine(self, tontine_id):
        """Supprime une tontine"""
        # Dialogue de confirmation
        confirm_dialog = ctk.CTkToplevel(self.parent)
        confirm_dialog.title("Confirmation")
        confirm_dialog.geometry("400x200")
        confirm_dialog.transient(self.parent)
        confirm_dialog.grab_set()
        
        ctk.CTkLabel(
            confirm_dialog, 
            text="Êtes-vous sûr de vouloir\\nsupprimer cette tontine ?",
            font=ctk.CTkFont(size=14)
        ).pack(pady=20)
        
        btn_frame = ctk.CTkFrame(confirm_dialog, fg_color="transparent")
        btn_frame.pack(pady=10)
        
        def confirm_delete():
            try:
                self.controller.delete_tontine(tontine_id)
                confirm_dialog.destroy()
                self.load_tontines_data()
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


class TontineDialog:
    """Dialogue d'ajout/édition de tontine"""
    
    def __init__(self, parent, controller, tontine_data=None, on_success=None):
        self.parent = parent
        self.controller = controller
        self.tontine_data = tontine_data
        self.on_success = on_success
        self.dialog = None
    
    def show(self):
        """Affiche le dialogue"""
        self.dialog = ctk.CTkToplevel(self.parent)
        title = "Modifier la tontine" if self.tontine_data else "Nouvelle tontine"
        self.dialog.title(title)
        self.dialog.geometry("400x400")
        self.dialog.transient(self.parent)
        self.dialog.grab_set()
        
        self.create_form()
    
    def create_form(self):
        """Crée le formulaire"""
        # Titre
        title = "Modifier la tontine" if self.tontine_data else "Nouvelle tontine"
        ctk.CTkLabel(
            self.dialog, 
            text=title, 
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(pady=20)
        
        # Formulaire
        form_frame = ctk.CTkScrollableFrame(self.dialog, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=30)
        
        # Nom
        ctk.CTkLabel(form_frame, text="Nom de la tontine *").pack(anchor="w", pady=(15, 5))
        self.nom_entry = ctk.CTkEntry(form_frame, width=420)
        self.nom_entry.pack(anchor="w")
        
        # Type
        ctk.CTkLabel(form_frame, text="Type *").pack(anchor="w", pady=(15, 5))
        self.type_combo = ctk.CTkComboBox(
            form_frame, 
            values=["Classique", "Commerciale", "Solidaire"], 
            width=420
        )
        self.type_combo.pack(anchor="w")
        
        # Fréquence
        ctk.CTkLabel(form_frame, text="Fréquence *").pack(anchor="w", pady=(15, 5))
        self.freq_combo = ctk.CTkComboBox(
            form_frame, 
            values=["Mensuelle", "Hebdomadaire", "Bimensuelle"], 
            width=420
        )
        self.freq_combo.pack(anchor="w")
        
        # Montant
        ctk.CTkLabel(form_frame, text="Montant de cotisation (FCFA) *").pack(anchor="w", pady=(15, 5))
        self.montant_entry = ctk.CTkEntry(form_frame, width=420)
        self.montant_entry.pack(anchor="w")
        
        # Description
        ctk.CTkLabel(form_frame, text="Description").pack(anchor="w", pady=(15, 5))
        self.desc_textbox = ctk.CTkTextbox(form_frame, width=420, height=100)
        self.desc_textbox.pack(anchor="w")
        
        # Pré-remplir si édition
        if self.tontine_data:
            self.nom_entry.insert(0, self.tontine_data[1] or "")
            self.type_combo.set(self.tontine_data[2] or "Classique")
            self.freq_combo.set(self.tontine_data[3] or "Mensuelle")
            self.montant_entry.insert(0, str(self.tontine_data[4] or ""))
            if len(self.tontine_data) > 6 and self.tontine_data[6]:  # description
                self.desc_textbox.insert("1.0", self.tontine_data[6])
        
        # Message d'erreur
        self.error_label = ctk.CTkLabel(
            form_frame, 
            text="", 
            text_color="red",
            font=ctk.CTkFont(size=12)
        )
        self.error_label.pack(pady=10)
        
        # Boutons
        btn_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        btn_frame.pack(side="bottom", pady=20, fill="x")
        
        ctk.CTkButton(
            btn_frame, 
            text="Annuler", 
            width=100,
            command=self.dialog.destroy
        ).pack(side="right", padx=10)
        
        save_text = "Modifier" if self.tontine_data else "Créer"
        ctk.CTkButton(
            btn_frame, 
            text=save_text, 
            width=100,
            command=self.save_tontine
        ).pack(side="right")
    
    def save_tontine(self):
        """Sauvegarde la tontine"""
        try:
            data = {
                'nom': self.nom_entry.get(),
                'type': self.type_combo.get(),
                'frequence': self.freq_combo.get(),
                'montant': self.montant_entry.get(),
                'description': self.desc_textbox.get("1.0", "end").strip()
            }
            
            if self.tontine_data:
                # Modification
                self.controller.update_tontine(self.tontine_data.id, data)
            else:
                # Création
                self.controller.create_tontine(data)
            
            self.dialog.destroy()
            if self.on_success:
                self.on_success()
                
        except ValidationError as e:
            self.error_label.configure(text=str(e))
        except Exception as e:
            self.error_label.configure(text=f"Erreur: {e}")


class TontineDetailsDialog:
    """Dialogue d'affichage des détails d'une tontine"""

    def __init__(self, parent, controller, tontine_id):
        self.parent = parent
        self.controller = controller
        self.tontine_id = tontine_id
        self.dialog = None

    def show(self):
        """Affiche le dialogue"""
        self.dialog = ctk.CTkToplevel(self.parent)
        self.dialog.title("Détails de la Tontine")
        self.dialog.geometry("600x500")
        self.dialog.transient(self.parent)
        self.dialog.grab_set()

        self.create_content()

    def create_content(self):
        """Crée le contenu du dialogue"""
        try:
            # Récupérer les données de la tontine
            tontine = self.controller.get_tontine_by_id(self.tontine_id)
            if not tontine:
                ctk.CTkLabel(self.dialog, text="Tontine non trouvée", text_color="red").pack(pady=50)
                ctk.CTkButton(self.dialog, text="Fermer", command=self.dialog.destroy).pack(pady=10)
                return

            # Titre
            ctk.CTkLabel(
                self.dialog,
                text=f"Tontine: {tontine.nom}",
                font=ctk.CTkFont(size=20, weight="bold")
            ).pack(pady=20)

            # Frame principal
            main_frame = ctk.CTkScrollableFrame(self.dialog, fg_color="transparent")
            main_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

            # Informations générales
            info_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
            info_frame.pack(fill="x", pady=(0, 20))

            ctk.CTkLabel(info_frame, text="Informations générales", font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", pady=(0, 10))

            members = self.controller.get_tontine_members(self.tontine_id)
            details = [
                ("Type", tontine.type),
                ("Fréquence", tontine.frequence),
                ("Montant de cotisation", f"{tontine.montant:,} FCFA"),
                ("Statut", tontine.statut),
                ("Nombre de membres", str(len(members))),
                ("Date de création", tontine.date_creation if hasattr(tontine, 'date_creation') else "N/A"),
            ]

            for label, value in details:
                row_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
                row_frame.pack(fill="x", pady=2)
                ctk.CTkLabel(row_frame, text=f"{label}:", width=150, anchor="w").pack(side="left")
                ctk.CTkLabel(row_frame, text=str(value), anchor="w").pack(side="left", fill="x", expand=True)

            # Description si présente
            if tontine.description:
                desc_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
                desc_frame.pack(fill="x", pady=(10, 0))
                ctk.CTkLabel(desc_frame, text="Description:", font=ctk.CTkFont(weight="bold")).pack(anchor="w")
                ctk.CTkLabel(desc_frame, text=tontine.description, wraplength=500).pack(anchor="w", pady=(5, 0))

            # Membres
            members_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
            members_frame.pack(fill="both", expand=True, pady=(20, 0))

            ctk.CTkLabel(members_frame, text="Membres de la tontine", font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", pady=(0, 10))

            # Récupérer les membres
            if members:
                # En-têtes
                headers_frame = ctk.CTkFrame(members_frame, height=30, fg_color="#1A2B5B")
                headers_frame.pack(fill="x", pady=(0, 5))

                headers = ["NOM", "PRÉNOM", "TÉLÉPHONE", "EMAIL"]
                col_widths = [120, 120, 130, 200]

                for i, (header, width) in enumerate(zip(headers, col_widths)):
                    ctk.CTkLabel(
                        headers_frame,
                        text=header,
                        font=ctk.CTkFont(size=12, weight="bold"),
                        text_color="white",
                        width=width
                    ).grid(row=0, column=i, padx=2, sticky="ew")

                # Liste des membres
                members_scroll = ctk.CTkScrollableFrame(members_frame, height=200)
                members_scroll.pack(fill="both", expand=True)

                for member in members:
                    member_row = ctk.CTkFrame(members_scroll, height=35)
                    member_row.pack(fill="x", pady=1)

                    data = [
                        member[1] or "",  # Nom
                        member[2] or "",  # Prénom
                        member[3] or "",  # Téléphone
                        member[4] or "",  # Email
                    ]

                    for i, (value, width) in enumerate(zip(data, col_widths)):
                        ctk.CTkLabel(member_row, text=value, width=width).grid(row=0, column=i, padx=2, sticky="ew")
            else:
                ctk.CTkLabel(members_frame, text="Aucun membre dans cette tontine", text_color="gray").pack(pady=20)

            # Bouton fermer
            ctk.CTkButton(
                self.dialog,
                text="Fermer",
                width=100,
                command=self.dialog.destroy
            ).pack(pady=20)

        except Exception as e:
            # En cas d'erreur
            ctk.CTkLabel(self.dialog, text=f"Erreur: {e}", text_color="red").pack(pady=50)
            ctk.CTkButton(self.dialog, text="Fermer", command=self.dialog.destroy).pack(pady=10)
