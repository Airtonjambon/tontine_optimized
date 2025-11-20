
"""Vue de gestion des membres"""

import customtkinter as ctk

from utils.validators import ValidationError
from config.settings import ITEMS_PER_PAGE, DEFAULT_ITEMS_PER_PAGE
class MembersView:
    def __init__(self, parent, controller):
        self.parent = parent
        self.controller = controller
        self.current_page = 1
        self.items_per_page = ITEMS_PER_PAGE if ITEMS_PER_PAGE else DEFAULT_ITEMS_PER_PAGE
        self.search_term = ""
        self.on_data_change = None  # Callback pour notifier les changements

    def show_message(self, message, message_type="info"):
        """Affiche un message à l'utilisateur"""
        import tkinter.messagebox as messagebox
        if message_type == "error":
            messagebox.showerror("Erreur", message)
        elif message_type == "success":
            messagebox.showinfo("Succès", message)
        else:
            messagebox.showinfo("Information", message)
    def render(self):
        """Affiche la vue de gestion des membres"""
        # Header avec titre et bouton d'ajout
        header_frame = ctk.CTkFrame(self.parent, fg_color="transparent")
        header_frame.pack(fill="x", padx=30, pady=(20, 10))
        title = ctk.CTkLabel(
            header_frame,
            text="Gestion des Membres",
            font=ctk.CTkFont(size=28, weight="bold")
        )

        title.pack(side="left")

        add_btn = ctk.CTkButton(
            header_frame,
            text="➕ Nouveau Membre",
            width=150,
            height=35,
            command=self.show_add_dialog

        )

        add_btn.pack(side="right")
        # Barre de recherche

        search_frame = ctk.CTkFrame(self.parent, fg_color="transparent")
        search_frame.pack(fill="x", padx=30, pady=10)
        ctk.CTkLabel(search_frame, text="Rechercher:").pack(side="left", padx=(0, 10) )
        self.search_entry = ctk.CTkEntry(search_frame, width=300, placeholder_text="Nom, prénom, email...")

        self.search_entry.pack(side="left", padx=(0, 10))

        self.search_entry.bind('<KeyRelease>', self.on_search)

       

        search_btn = ctk.CTkButton(

            search_frame,

            text="🔍",

            width=40,

            command=self.search_members

        )

        search_btn.pack(side="left")

       

        # Table des membres

        self.create_members_table()

   

    def create_members_table(self):

        """Crée le tableau des membres"""

        # Frame pour la table

        table_frame = ctk.CTkFrame(self.parent)

        table_frame.pack(fill="both", expand=True, padx=30, pady=10)

       

        # En-têtes

        headers = ["ID", "NOM", "PRÉNOM", "TÉLÉPHONE", "EMAIL", "STATUT", "DATE INSCRIPTION", "ACTIONS"]

        col_widths = [50, 120, 120, 130, 200, 80, 120, 100]

       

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

       

        # Scrollable frame pour les données

        self.data_frame = ctk.CTkScrollableFrame(table_frame, height=400)

        self.data_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

       

        # Charger les données

        self.load_members_data()

       

        # Pagination

        self.create_pagination(table_frame)

   

    def load_members_data(self):

        """Charge les données des membres"""

        try:

            # Nettoyer complètement le frame

            for widget in self.data_frame.winfo_children():

                widget.destroy()

           

            # Forcer la mise à jour

            self.data_frame.update_idletasks()

           

            # Récupérer les membres

            members = self.controller.get_members(

                page=self.current_page,
                per_page=self.items_per_page,
                search=self.search_term if self.search_term else None

            )

           

            if not members:

                no_data_label = ctk.CTkLabel(

                    self.data_frame,

                    text="Aucun membre trouvé",

                    font=ctk.CTkFont(size=16),

                    text_color="gray"

                )

                no_data_label.pack(pady=50)

                return

           

            # Afficher tous les membres immédiatement

            for member in members:

                self.create_member_row(member)

           

            # Mettre à jour la pagination

            self.update_pagination()

               

        except Exception as e:

            # Nettoyer et afficher l'erreur

            for widget in self.data_frame.winfo_children():

                widget.destroy()

           

            error_label = ctk.CTkLabel(

                self.data_frame,

                text=f"Erreur: {e}",

                text_color="red",

                font=ctk.CTkFont(size=14)

            )

            error_label.pack(pady=20)

   

    def create_member_row(self, member):

        """Crée une ligne pour un membre"""

        row_frame = ctk.CTkFrame(self.data_frame, height=45)

        row_frame.pack(fill="x", pady=2)

       

        col_widths = [50, 120, 120, 130, 200, 80, 120, 100]

       

        # Données du membre

        data = [

            str(member[0]),  # ID

            member[1] or "",  # Nom

            member[2] or "",  # Prénom

            member[3] or "",  # Téléphone

            member[4] or "",  # Email

            member[5] or "",  # Statut

            member[6] or "",  # Date inscription

        ]

       

        # Afficher les données

        for i, (value, width) in enumerate(zip(data, col_widths[:-1])):

            if i == 5:  # Statut avec couleur

                color = "#16a34a" if value == "Actif" else "#dc2626" if value == "Suspendu" else "#f59e0b"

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

       

        # Boutons d'actions

        actions_frame = ctk.CTkFrame(row_frame, fg_color="transparent", width=col_widths[-1])

        actions_frame.grid(row=0, column=len(col_widths)-1, padx=2)

        # Bouton ajouter à tontine

        add_tontine_btn = ctk.CTkButton(

            actions_frame,

            text="🏦",

            width=30,

            height=30,

            fg_color="#16a34a",

            command=lambda m_id=member[0]: self.add_member_to_tontine(m_id)

        )

        add_tontine_btn.pack(side="left", padx=2)

        # Bouton retirer de tontine

        remove_tontine_btn = ctk.CTkButton(

            actions_frame,

            text="🚫",

            width=30,

            height=30,

            fg_color="#f97316",

            command=lambda m_id=member[0]: self.remove_member_from_tontine(m_id)

        )

        remove_tontine_btn.pack(side="left", padx=2)

        # Bouton modifier

        edit_btn = ctk.CTkButton(

            actions_frame,

            text="✏️",

            width=30,

            height=30,

            fg_color="#2563eb",

            command=lambda m_id=member[0]: self.edit_member(m_id)

        )

        edit_btn.pack(side="left", padx=2)

        # Bouton supprimer
        delete_btn = ctk.CTkButton(
            actions_frame,
            text="🗑️",
            width=30,
            height=30,
            fg_color="#dc2626",
            command=lambda m_id=member[0]: self.delete_member(m_id)
        )
        delete_btn.pack(side="left", padx=2)

   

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

   

    def on_search(self, event):

        """Gère la recherche en temps réel"""

        # Annuler la recherche précédente si elle existe

        if hasattr(self, 'search_timer'):

            self.parent.after_cancel(self.search_timer)

       

        # Démarrer une nouvelle recherche après 500ms

        self.search_timer = self.parent.after(500, self._perform_search)

   

    def _perform_search(self):

        """Exécute la recherche"""

        self.search_term = self.search_entry.get().strip()

        self.current_page = 1

        self.load_members_data()

   

    def search_members(self):

        """Lance une recherche"""

        self.search_term = self.search_entry.get().strip()

        self.current_page = 1

        self.load_members_data()

   

    def update_pagination(self):

        """Met à jour les boutons de pagination"""

        # Cette méthode sera appelée après le chargement des données

        pass

   

    def prev_page(self):

        """Page précédente"""

        if self.current_page > 1:

            self.current_page -= 1

            self.load_members_data()

   

    def next_page(self):

        """Page suivante"""

        self.current_page += 1

        self.load_members_data()

   

    def show_add_dialog(self):

        """Affiche le dialogue d'ajout de membre"""

        dialog = MemberDialog(self.parent, self.controller, on_success=self.load_members_data)

        dialog.show()

   

    def edit_member(self, member_id):

        """Édite un membre"""

        member = self.controller.get_member_by_id(member_id)

        if member:

            dialog = MemberDialog(

                self.parent,

                self.controller,

                member_data=member,

                on_success=self.load_members_data

            )

            dialog.show()

   

    def add_member_to_tontine(self, member_id):
        """Ajoute un membre à une tontine"""
        tontines = self.controller.get_tontines()
        if not tontines:
            self.show_message("Aucune tontine disponible.", "error")
            return

        dialog = ctk.CTkToplevel(self.parent)
        dialog.title("Ajouter à une tontine")
        dialog.geometry("400x350")
        dialog.transient(self.parent)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="Sélectionner une tontine:", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=20)

        tontine_frame = ctk.CTkScrollableFrame(dialog, height=200)
        tontine_frame.pack(fill="x", expand=True, padx=20, pady=10)

        selected_tontine_id = None

        def on_select(tontine_id):
            nonlocal selected_tontine_id
            selected_tontine_id = tontine_id
            dialog.destroy()

        for tontine in tontines:
            btn = ctk.CTkButton(
                tontine_frame,
                text=f"{tontine[1]} ({tontine[7]} membres)",
                command=lambda t_id=tontine[0]: on_select(t_id),
                height=35
            )
            btn.pack(fill="x", pady=4, padx=5)

        # Bloquer jusqu'à ce que le dialogue soit fermé
        self.parent.wait_window(dialog)

        if selected_tontine_id:
            try:
                self.controller.add_member_to_tontine(selected_tontine_id, member_id)
                self.show_message("Membre ajouté à la tontine avec succès!", "success")
                self.load_members_data()
                if self.on_data_change:
                    self.on_data_change()
            except Exception as e:
                self.show_message(f"Erreur: {e}", "error")

    def remove_member_from_tontine(self, member_id):
        """Retire un membre d'une tontine"""
        # Récupérer les tontines du membre
        tontines = self.controller.get_tontines_by_member(member_id)
        if not tontines:
            self.show_message("Ce membre n'appartient à aucune tontine.", "error")
            return

        dialog = ctk.CTkToplevel(self.parent)
        dialog.title("Retirer d'une tontine")
        dialog.geometry("400x350")
        dialog.transient(self.parent)
        dialog.grab_set()

        ctk.CTkLabel(dialog, text="Sélectionner une tontine:", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=20)

        tontine_frame = ctk.CTkScrollableFrame(dialog, height=200)
        tontine_frame.pack(fill="x", expand=True, padx=20, pady=10)

        selected_tontine_id = None

        def on_select(tontine_id):
            nonlocal selected_tontine_id
            selected_tontine_id = tontine_id
            dialog.destroy()

        for tontine in tontines:
            btn = ctk.CTkButton(
                tontine_frame,
                text=f"{tontine[1]} ({tontine[5]})",
                command=lambda t_id=tontine[0]: on_select(t_id),
                height=35
            )
            btn.pack(fill="x", pady=4, padx=5)

        # Bloquer jusqu'à ce que le dialogue soit fermé
        self.parent.wait_window(dialog)

        if selected_tontine_id:
            try:
                self.controller.remove_member_from_tontine(selected_tontine_id, member_id)
                self.show_message("Membre retiré de la tontine avec succès!", "success")
                self.load_members_data()
                if self.on_data_change:
                    self.on_data_change()
            except Exception as e:
                self.show_message(f"Erreur: {e}", "error")

   

    def delete_member(self, member_id):

        """Supprime un membre avec confirmation"""

        confirm_dialog = ctk.CTkToplevel(self.parent)

        confirm_dialog.title("Confirmation")

        confirm_dialog.geometry("400x200")

        confirm_dialog.transient(self.parent)

        confirm_dialog.grab_set()

       

        ctk.CTkLabel(

            confirm_dialog,

            text="Êtes-vous sûr de vouloir\nsupprimer ce membre ?",

            font=ctk.CTkFont(size=14)

        ).pack(pady=20)

       

        btn_frame = ctk.CTkFrame(confirm_dialog, fg_color="transparent")

        btn_frame.pack(pady=10)

       

        def confirm_delete():

            confirm_dialog.destroy()

           

            try:

                success = self.controller.delete_member(member_id)

               

                if success:

                    # Rafraîchir immédiatement

                    self.current_page = 1

                    self.search_term = ""

                    self.search_entry.delete(0, 'end')

                    self.load_members_data()

                   

                    # Notifier le changement

                    if self.on_data_change:

                        self.on_data_change()

                else:

                    # Afficher erreur

                    for widget in self.data_frame.winfo_children():

                        widget.destroy()

                   

                    error_label = ctk.CTkLabel(

                        self.data_frame,

                        text="Impossible de supprimer ce membre",

                        text_color="red"

                    )

                    error_label.pack(pady=20)

                   

            except Exception as e:

                # Afficher erreur

                for widget in self.data_frame.winfo_children():

                    widget.destroy()

               

                error_label = ctk.CTkLabel(

                    self.data_frame,

                    text=f"Erreur: {e}",

                    text_color="red"

                )

                error_label.pack(pady=20)

       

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





class MemberDialog:

    """Dialogue d'ajout/édition de membre"""

   

    def __init__(self, parent, controller, member_data=None, on_success=None):

        self.parent = parent

        self.controller = controller

        self.member_data = member_data

        self.on_success = on_success

        self.dialog = None

   

    def show(self):

        """Affiche le dialogue"""

        self.dialog = ctk.CTkToplevel(self.parent)

        title = "Modifier le membre" if self.member_data else "Nouveau membre"

        self.dialog.title(title)

        self.dialog.geometry("400x400")

        self.dialog.transient(self.parent)

        self.dialog.grab_set()

       

        self.create_form()

   

    def create_form(self):
        """Crée le formulaire"""
        # Titre
        title = "Modifier le membre" if self.member_data else "Nouveau membre"
        ctk.CTkLabel(
            self.dialog,
            text=title,
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(pady=20)
        # Formulaire
        form_frame = ctk.CTkScrollableFrame(self.dialog, fg_color="transparent")
        form_frame.pack(fill="both", expand=True, padx=30)
        # Champs
        self.entries = {}
        fields = [
            ("Nom *", "nom"),
            ("Prénom *", "prenom"),
            ("Téléphone", "telephone"),
            ("Email", "email")
        ]

        for label_text, field_name in fields:
            ctk.CTkLabel(form_frame, text=label_text).pack(anchor="w", pady=(15, 5))
            entry = ctk.CTkEntry(form_frame, width=340)
            entry.pack(anchor="w")
            self.entries[field_name] = entry

            # Pré-remplir si édition

            if self.member_data:

                field_index = {"nom": 1, "prenom": 2, "telephone": 3, "email": 4}[field_name]

                value = self.member_data[field_index] or ""

                entry.insert(0, value)

       

        # Statut

        ctk.CTkLabel(form_frame, text="Statut").pack(anchor="w", pady=(15, 5))

        self.statut_combo = ctk.CTkComboBox(

            form_frame,

            values=["Actif", "Inactif", "Suspendu"],

            width=340

        )

        self.statut_combo.pack(anchor="w")

       

        if self.member_data:

            self.statut_combo.set(self.member_data[5] or "Actif")

        else:

            self.statut_combo.set("Actif")

       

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

       

        save_text = "Modifier" if self.member_data else "Créer"

        ctk.CTkButton(

            btn_frame,

            text=save_text,

            width=100,

            command=self.save_member

        ).pack(side="right")

   

    def save_member(self):

        """Sauvegarde le membre"""

        try:

            data = {

                'nom': self.entries['nom'].get(),

                'prenom': self.entries['prenom'].get(),

                'telephone': self.entries['telephone'].get(),

                'email': self.entries['email'].get(),

                'statut': self.statut_combo.get()

            }

           

            if self.member_data:

                # Modification

                success = self.controller.update_member(self.member_data[0], data)

                if success:

                    self.dialog.destroy()

                    if self.on_success:

                        self.on_success()

                else:

                    self.error_label.configure(text="Erreur lors de la modification")

            else:

                # Création

                member_id = self.controller.create_member(data)

                if member_id:

                    self.dialog.destroy()

                    if self.on_success:

                        self.on_success()

                else:

                    self.error_label.configure(text="Erreur lors de la création")

               

        except ValidationError as e:

            self.error_label.configure(text=str(e))

        except Exception as e:

            self.error_label.configure(text=f"Erreur: {e}")