"""Vue principale de l'application"""
import os
import customtkinter as ctk
from views.login_view import LoginView
from views.dashboard_view import DashboardView
from views.personal_dashboard_view import PersonalDashboardView
from views.members_view import MembersView
from views.tontines_view import TontinesView
from views.cotisations_view import CotisationsView
from views.distributions_view import DistributionsView
from views.sanctions_view import SanctionsView
from views.prets_view import PretsView
from views.reports_view import ReportsView
from config.settings import WINDOW_SIZE, THEME, APPEARANCE_MODE

class MainView:
    def __init__(self, controller):
        self.controller = controller
        self.root = None
        self.current_view = None
        self.nav_buttons = {}
        self.dashboard_view = None
        
        # Configuration de CustomTkinter
        ctk.set_appearance_mode(APPEARANCE_MODE)
        ctk.set_default_color_theme(THEME)
        
    def setup_main_window(self):
        """Configure la fenêtre principale"""
        self.root = ctk.CTk()
        self.root.title("Gestionnaire de Tontine - Version Optimisée")
        self.root.geometry(WINDOW_SIZE)
        
        # Vérifier l'authentification
        if not self.controller.is_authenticated():
            self.root.withdraw()  # Cacher la fenêtre principale
            self.show_login()
        else:
            self.create_main_interface()
    
    def show_login(self):
        """Affiche la fenêtre de connexion"""
        login_view = LoginView(self.root, self.controller, self.on_login_success)
        login_view.show()
    
    def on_login_success(self):
        """Callback après connexion réussie"""
        self.root.deiconify()  # Afficher la fenêtre principale
        self.create_main_interface()
    
    def create_main_interface(self):
        """Crée l'interface principale"""
        # Nettoyer la fenêtre
        for widget in self.root.winfo_children():
            try:
                if widget.winfo_exists():
                    widget.destroy()
            except Exception:
                pass

        # Container principal
        self.main_container = ctk.CTkFrame(self.root, fg_color="transparent")
        self.main_container.pack(fill="both", expand=True)

        # Créer la sidebar et la zone de contenu
        self.create_sidebar()
        self.create_content_area()

        # Afficher le tableau de bord par défaut
        self.show_dashboard()
    
    def create_sidebar(self):
        """Crée la barre latérale de navigation"""
        sidebar = ctk.CTkFrame(
            self.main_container, 
            width=250, 
            fg_color="#1A2B5B", 
            corner_radius=0
        )
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        
        # Titre et utilisateur
        title = ctk.CTkLabel(
            sidebar, 
            text="Gestionnaire de Tontine", 
            font=ctk.CTkFont(size=18, weight="bold"), 
            text_color="white"
        )
        title.pack(pady=(20, 10))
        
        # Informations utilisateur
        current_user = self.controller.get_current_user()
        user_role = current_user.get('role', 'user')
        
        user_info = ctk.CTkLabel(
            sidebar,
            text=f"Connecté: {current_user['username']}\n({user_role})",
            font=ctk.CTkFont(size=11),
            text_color="lightgray",
            justify="center"
        )
        user_info.pack(pady=(0, 20))
        
        # Navigation selon le rôle
        if user_role == 'admin':
            nav_items = [
                ("📊 Tableau de Bord", "dashboard"),
                ("👥 Membres", "members"),
                ("🏦 Tontines", "tontines"),
                ("💰 Cotisations", "cotisations"),
                ("📈 Distributions", "distributions"),
                ("⚠️ Sanctions", "sanctions"),
                ("💳 Prêts", "loans"),
                ("🔍 Validation Paiements", "validation"),
                ("📋 Rapports", "reports"),
            ]
        else:  # user
            nav_items = [
                ("📊 Mon Tableau de Bord", "dashboard"),
                ("💰 Mes Cotisations", "my_cotisations"),
                ("📈 Mes Distributions", "my_distributions"),
                ("💳 Mes Prêts", "my_loans"),
            ]
        
        for text, key in nav_items:
            btn = ctk.CTkButton(
                sidebar, 
                text=text, 
                font=ctk.CTkFont(size=14),
                fg_color="transparent",
                hover_color="#2C5090",
                text_color="white",
                height=40,
                anchor="w",
                command=lambda k=key: self.show_content(k)
            )
            btn.pack(pady=2, padx=10, fill="x")
            self.nav_buttons[key] = btn
        
        # Bouton de déconnexion
        logout_btn = ctk.CTkButton(
            sidebar, 
            text="🚪 Déconnexion", 
            font=ctk.CTkFont(size=14),
            fg_color="#DC3545",
            hover_color="#C82333",
            text_color="white",
            height=40,
            command=self.logout
        )
        logout_btn.pack(side="bottom", pady=10, padx=10, fill="x")
    
    def create_content_area(self):
        """Crée la zone de contenu principal"""
        self.content_area = ctk.CTkFrame(self.main_container, fg_color="white")
        self.content_area.pack(side="right", fill="both", expand=True)
    
    def highlight_nav_button(self, key):
        """Met en surbrillance le bouton de navigation actif"""
        for k, btn in self.nav_buttons.items():
            if k == key:
                btn.configure(fg_color="#2C5090", text_color="white")
            else:
                btn.configure(fg_color="transparent", text_color="white")
    
    def clear_content(self):
        """Vide la zone de contenu immédiatement"""
        for widget in self.content_area.winfo_children():
            widget.destroy()
        
        # Forcer la mise à jour immédiate
        self.content_area.update_idletasks()
    
    def show_content(self, content_type):
        """Affiche le contenu avec transition fluide et nettoyage complet"""
        # Éviter les transitions inutiles
        if hasattr(self, 'current_content_type') and self.current_content_type == content_type:
            return
        
        self.current_content_type = content_type
        self.highlight_nav_button(content_type)
        
        # Nettoyage complet et immédiat
        self.clear_content()
        
        # Charger le nouveau contenu immédiatement
        content_methods = {
            "dashboard": self.show_dashboard,
            "members": self.show_members,
            "tontines": self.show_tontines,
            "cotisations": self.show_cotisations,
            "distributions": self.show_distributions,
            "sanctions": self.show_sanctions,
            "loans": self.show_loans,
            "validation": self.show_validation_paiements,
            "reports": self.show_reports,
            "my_cotisations": self.show_my_cotisations,
            "my_distributions": self.show_my_distributions,
            "my_loans": self.show_my_loans,
        }
        
        method = content_methods.get(content_type)
        if method:
            try:
                method()
            except Exception as e:
                # Afficher l'erreur
                error_frame = ctk.CTkFrame(self.content_area)
                error_frame.pack(fill="both", expand=True)
                
                ctk.CTkLabel(
                    error_frame,
                    text=f"❌ Erreur: {e}",
                    font=ctk.CTkFont(size=16),
                    text_color="red"
                ).pack(expand=True)
    
    def show_dashboard(self):
        """Affiche le tableau de bord approprié selon le rôle"""
        self.highlight_nav_button("dashboard")
        
        current_user = self.controller.get_current_user()
        user_role = current_user.get('role', 'user')
        
        if user_role == 'admin':
            self.dashboard_view = DashboardView(self.content_area, self.controller)
        else:
            self.dashboard_view = PersonalDashboardView(self.content_area, self.controller)
        
        self.dashboard_view.render()
    
    def show_members(self):
        """Affiche la gestion des membres"""
        self.highlight_nav_button("members")
        members_view = MembersView(self.content_area, self.controller)
        members_view.on_data_change = self.refresh_dashboard
        members_view.render()
    
    def show_tontines(self):
        """Affiche la gestion des tontines"""
        self.highlight_nav_button("tontines")
        tontines_view = TontinesView(self.content_area, self.controller)
        tontines_view.on_data_change = self.refresh_dashboard
        tontines_view.render()
    
    def show_cotisations(self):
        """Affiche la gestion des cotisations"""
        self.highlight_nav_button("cotisations")
        cotisations_view = CotisationsView(self.content_area, self.controller)
        cotisations_view.on_data_change = self.refresh_dashboard
        cotisations_view.render()
    
    def show_distributions(self):
        """Affiche la gestion des distributions"""
        self.highlight_nav_button("distributions")
        distributions_view = DistributionsView(self.content_area, self.controller)
        distributions_view.on_data_change = self.refresh_dashboard
        distributions_view.render()
    
    def show_sanctions(self):
        """Affiche la gestion des sanctions"""
        self.highlight_nav_button("sanctions")
        sanctions_view = SanctionsView(self.content_area, self.controller)
        sanctions_view.on_data_change = self.refresh_dashboard
        sanctions_view.render()
    
    def show_loans(self):
        """Affiche la gestion des prêts"""
        self.highlight_nav_button("loans")
        prets_view = PretsView(self.content_area, self.controller)
        prets_view.on_data_change = self.refresh_dashboard
        prets_view.render()
    
    def show_validation_paiements(self):
        """Affiche la validation des paiements"""
        self.highlight_nav_button("validation")
        from .validation_paiements_view import ValidationPaiementsView
        validation_view = ValidationPaiementsView(self.content_area, self.controller)
        validation_view.render()
    

    
    def show_reports(self):
        """Affiche la gestion des rapports"""
        self.highlight_nav_button("reports")
        reports_view = ReportsView(self.content_area, self.controller)
        reports_view.render()
    
    def show_my_cotisations(self):
        """Affiche mes cotisations personnelles"""
        self.highlight_nav_button("my_cotisations")
        
        # Récupérer le membre actuel
        current_user = self.controller.get_current_user()
        member = self.controller.get_member_by_username(current_user['username'])
        
        if not member:
            # Afficher une erreur
            error_frame = ctk.CTkFrame(self.content_area)
            error_frame.pack(fill="both", expand=True)
            
            ctk.CTkLabel(
                error_frame,
                text="❌ Impossible de récupérer vos informations",
                font=ctk.CTkFont(size=16),
                text_color="red"
            ).pack(expand=True)
            return
        
        from .cotisations_view import CotisationsView
        from utils.ui_helpers import UIHelpers
        
        member_id = member[0]
        
        # Créer un titre
        title = ctk.CTkLabel(
            self.content_area,
            text="Mes Cotisations",
            font=ctk.CTkFont(size=32, weight="bold"),
            anchor="w"
        )
        title.pack(anchor="nw", padx=30, pady=(20, 0))
        
        # Afficher les cotisations
        cotisations = self.controller.get_cotisations_by_member(member_id)
        
        if not cotisations:
            ctk.CTkLabel(
                self.content_area,
                text="Aucune cotisation enregistrée",
                font=ctk.CTkFont(size=14),
                text_color="gray"
            ).pack(pady=20)
            return
        
        # Tableau des cotisations
        table_frame = ctk.CTkFrame(self.content_area)
        table_frame.pack(fill="both", expand=True, padx=30, pady=20)
        
        # En-têtes
        header_frame = ctk.CTkFrame(table_frame, height=40, fg_color="#1A2B5B")
        header_frame.pack(fill="x", pady=(0, 10))
        
        headers = ["ID", "MONTANT", "DATE", "TONTINE"]
        for header in headers:
            label = ctk.CTkLabel(
                header_frame,
                text=header,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="white"
            )
            label.pack(side="left", padx=15, pady=10)
        
        # Lignes de données
        for cot in cotisations:
            row_frame = ctk.CTkFrame(table_frame)
            row_frame.pack(fill="x", pady=5)
            
            data = [
                str(cot[0]),
                f"{cot[1]:,} FCFA",
                str(cot[2]),
                str(cot[3]) if len(cot) > 3 else "N/A"
            ]
            
            for data_item in data:
                label = ctk.CTkLabel(row_frame, text=data_item, font=ctk.CTkFont(size=11))
                label.pack(side="left", padx=15, pady=5)
    
    def show_my_distributions(self):
        """Affiche mes distributions personnelles"""
        self.highlight_nav_button("my_distributions")
        
        # Récupérer le membre actuel
        current_user = self.controller.get_current_user()
        member = self.controller.get_member_by_username(current_user['username'])
        
        if not member:
            error_frame = ctk.CTkFrame(self.content_area)
            error_frame.pack(fill="both", expand=True)
            
            ctk.CTkLabel(
                error_frame,
                text="❌ Impossible de récupérer vos informations",
                font=ctk.CTkFont(size=16),
                text_color="red"
            ).pack(expand=True)
            return
        
        member_id = member[0]
        
        # Créer un titre
        title = ctk.CTkLabel(
            self.content_area,
            text="Mes Distributions",
            font=ctk.CTkFont(size=32, weight="bold"),
            anchor="w"
        )
        title.pack(anchor="nw", padx=30, pady=(20, 0))
        
        # Afficher les distributions
        all_distributions = self.controller.get_distributions()
        my_distributions = [d for d in all_distributions if d[1] == member_id] if all_distributions else []
        
        if not my_distributions:
            ctk.CTkLabel(
                self.content_area,
                text="Aucune distribution enregistrée",
                font=ctk.CTkFont(size=14),
                text_color="gray"
            ).pack(pady=20)
            return
        
        # Tableau des distributions
        table_frame = ctk.CTkFrame(self.content_area)
        table_frame.pack(fill="both", expand=True, padx=30, pady=20)
        
        # En-têtes
        header_frame = ctk.CTkFrame(table_frame, height=40, fg_color="#1A2B5B")
        header_frame.pack(fill="x", pady=(0, 10))
        
        headers = ["ID", "MONTANT", "DATE", "STATUT", "TONTINE"]
        for header in headers:
            label = ctk.CTkLabel(
                header_frame,
                text=header,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="white"
            )
            label.pack(side="left", padx=15, pady=10)
        
        # Lignes de données
        for dist in my_distributions:
            row_frame = ctk.CTkFrame(table_frame)
            row_frame.pack(fill="x", pady=5)
            
            data = [
                str(dist[0]),
                f"{dist[2]:,} FCFA",
                str(dist[3]),
                str(dist[4]),
                str(dist[5]) if len(dist) > 5 else "N/A"
            ]
            
            for data_item in data:
                label = ctk.CTkLabel(row_frame, text=data_item, font=ctk.CTkFont(size=11))
                label.pack(side="left", padx=15, pady=5)
    
    def show_my_loans(self):
        """Affiche mes prêts personnels"""
        self.highlight_nav_button("my_loans")
        
        # Récupérer le membre actuel
        current_user = self.controller.get_current_user()
        member = self.controller.get_member_by_username(current_user['username'])
        
        if not member:
            error_frame = ctk.CTkFrame(self.content_area)
            error_frame.pack(fill="both", expand=True)
            
            ctk.CTkLabel(
                error_frame,
                text="❌ Impossible de récupérer vos informations",
                font=ctk.CTkFont(size=16),
                text_color="red"
            ).pack(expand=True)
            return
        
        member_id = member[0]
        
        # Créer un titre
        title = ctk.CTkLabel(
            self.content_area,
            text="Mes Prêts",
            font=ctk.CTkFont(size=32, weight="bold"),
            anchor="w"
        )
        title.pack(anchor="nw", padx=30, pady=(20, 0))
        
        # Afficher les prêts
        all_prets = self.controller.get_prets()
        my_prets = [p for p in all_prets if p[1] == member_id] if all_prets else []
        
        if not my_prets:
            ctk.CTkLabel(
                self.content_area,
                text="Aucun prêt enregistré",
                font=ctk.CTkFont(size=14),
                text_color="gray"
            ).pack(pady=20)
            return
        
        # Tableau des prêts
        table_frame = ctk.CTkFrame(self.content_area)
        table_frame.pack(fill="both", expand=True, padx=30, pady=20)
        
        # En-têtes
        header_frame = ctk.CTkFrame(table_frame, height=40, fg_color="#1A2B5B")
        header_frame.pack(fill="x", pady=(0, 10))
        
        headers = ["ID", "MONTANT", "DATE", "STATUT"]
        for header in headers:
            label = ctk.CTkLabel(
                header_frame,
                text=header,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="white"
            )
            label.pack(side="left", padx=15, pady=10)
        
        # Lignes de données
        for pret in my_prets:
            row_frame = ctk.CTkFrame(table_frame)
            row_frame.pack(fill="x", pady=5)
            
            data = [
                str(pret[0]),
                f"{pret[2]:,} FCFA",
                str(pret[3]),
                str(pret[4])
            ]
            
            for data_item in data:
                label = ctk.CTkLabel(row_frame, text=data_item, font=ctk.CTkFont(size=11))
                label.pack(side="left", padx=15, pady=5)
    
    def refresh_dashboard(self):
        """Rafraîchit le tableau de bord si il est actif"""
        if self.dashboard_view and hasattr(self, 'current_content_type') and self.current_content_type == 'dashboard':
            self.dashboard_view.refresh_dashboard()
    
    def logout(self):
        """Déconnecte l'utilisateur"""
        self.controller.logout()

        # Nettoyer l'interface principale
        for widget in self.root.winfo_children():
            try:
                if widget.winfo_exists():
                    widget.destroy()
            except Exception:
                pass

        # Cacher la fenêtre principale et afficher la connexion
        self.root.withdraw()
        self.show_login()
    
    def run(self):
        """Lance l'application"""
        self.setup_main_window()
        self.root.mainloop()