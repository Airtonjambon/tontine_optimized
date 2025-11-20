import customtkinter as ctk

from utils.ui_helpers import UIHelpers
from utils.logger import logger

class DashboardView:
    def __init__(self, parent, controller):
        self.parent = parent
        self.controller = controller
        self.stats_cards_frame = None
        self.activities_frame = None
    
    def render(self):
        """Affiche le tableau de bord"""
        # Titre
        header = ctk.CTkLabel(
            self.parent, 
            text="Tableau de Bord", 
            font=ctk.CTkFont(size=32, weight="bold"), 
            anchor="w"
        )
        header.pack(anchor="nw", padx=30, pady=(20, 0))
        
        # Récupérer les statistiques avec indicateur de chargement
        loading = UIHelpers.show_loading(self.parent, "Chargement du tableau de bord...")
        
        def load_dashboard():
            try:
                stats = self.controller.get_dashboard_stats()
                UIHelpers.hide_loading(loading)
                self.create_stats_cards(stats)
                self.create_notifications_section(stats.get('notifications', []))
                self.create_alerts_section(stats.get('alerts', []))
                self.create_quick_actions()
            except Exception as e:
                UIHelpers.hide_loading(loading)
                logger.error(f"Erreur lors du chargement du tableau de bord: {e}")
                UIHelpers.show_error(self.parent, f"Erreur: {e}")
        
        # Charger de manière asynchrone
        UIHelpers.async_operation(load_dashboard)
    
    def create_stats_cards(self, stats):
        """Crée les cartes de statistiques"""
        # Supprimer l'ancien frame s'il existe
        if self.stats_cards_frame:
            try:
                if self.stats_cards_frame.winfo_exists():
                    self.stats_cards_frame.destroy()
            except Exception as e:
                logger.error(f"Erreur lors de la destruction du frame de statistiques: {e}")

        self.stats_cards_frame = ctk.CTkFrame(self.parent, fg_color="transparent")
        # Insérer après le titre (deuxième widget)
        self.stats_cards_frame.pack(fill="x", padx=30, pady=(30, 20), after=self.parent.winfo_children()[0])
        cards_frame = self.stats_cards_frame

        stats_config = [
            {
                "label": "Membres Actifs",
                "count": str(stats.get('membres_actifs', 0)),
                "color": "#2563eb",
                "icon": "👥"
            },
            {
                "label": "Total Cotisations",
                "count": f"{stats.get('total_cotisations', 0):,} FCFA",
                "color": "#16a34a",
                "icon": "💰"
            },
            {
                "label": "Total Distributions",
                "count": f"{stats.get('total_distributions', 0):,} FCFA",
                "color": "#8b5cf6",
                "icon": "📈"
            },
            {
                "label": "Sanctions En Attente",
                "count": f"{stats.get('total_sanctions', 0):,} FCFA",
                "color": "#dc2626",
                "icon": "⚠️"
            },
            {
                "label": "Prêts En Cours",
                "count": f"{stats.get('prets_en_cours', 0):,} FCFA",
                "color": "#f59e0b",
                "icon": "💳"
            }
        ]

        for i, item in enumerate(stats_config):
            card = ctk.CTkFrame(
                cards_frame,
                width=250,
                height=120,
                fg_color=item["color"],
                corner_radius=15
            )
            card.pack(side="left", padx=10)
            card.pack_propagate(False)

            # Icône
            icon_label = ctk.CTkLabel(
                card,
                text=item["icon"],
                font=ctk.CTkFont(size=24),
                text_color="white"
            )
            icon_label.pack(anchor="nw", padx=15, pady=(10, 0))

            # Label
            label = ctk.CTkLabel(
                card,
                text=item["label"],
                text_color="white",
                font=ctk.CTkFont(size=12, weight="bold")
            )
            label.pack(anchor="nw", padx=15, pady=(5, 0))

            # Valeur
            value = ctk.CTkLabel(
                card,
                text=item["count"],
                text_color="white",
                font=ctk.CTkFont(size=20, weight="bold")
            )
            value.pack(anchor="nw", padx=15, pady=(5, 0))
    
    def create_quick_actions(self):
        """Crée la section des actions rapides"""
        actions_frame = ctk.CTkFrame(self.parent)
        actions_frame.pack(fill="both", expand=True, padx=30, pady=20)

        # Titre de la section
        title = ctk.CTkLabel(
            actions_frame,
            text="Actions Rapides",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title.pack(pady=(20, 15))

        # Boutons d'actions - disposés à l'horizontal
        buttons_frame = ctk.CTkFrame(actions_frame, fg_color="transparent")
        buttons_frame.pack(pady=20)

        actions = [
            ("➕ Nouveau Membre", self.quick_add_member, "#2563eb"),
            ("🏦 Nouvelle Tontine", self.quick_add_tontine, "#16a34a"),
            ("💰 Enregistrer Cotisation", self.quick_add_cotisation, "#8b5cf6")
        ]

        for text, command, color in actions:
            btn = ctk.CTkButton(
                buttons_frame,
                text=text,
                width=250,
                height=50,
                font=ctk.CTkFont(size=14, weight="bold"),
                fg_color=color,
                hover_color=self.darken_color(color),
                command=command
            )
            btn.pack(side="left", padx=15, pady=10)

        # Activités récentes
        if self.activities_frame:
            try:
                self.activities_frame.destroy()
            except Exception as e:
                logger.error(f"Erreur lors de la destruction du frame d'activités: {e}")

        self.activities_frame = ctk.CTkFrame(actions_frame)
        self.activities_frame.pack(fill="x", padx=20, pady=(20, 20), side="bottom")
        recent_frame = self.activities_frame

        recent_title = ctk.CTkLabel(
            recent_frame,
            text="Activités Récentes",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        recent_title.pack(pady=15)

        # Activités récentes réelles
        try:
            recent_activities = self.get_recent_activities()
            if recent_activities:
                for activity in recent_activities[:5]:  # Limiter à 5
                    activity_label = ctk.CTkLabel(
                        recent_frame,
                        text=f"• {activity}",
                        font=ctk.CTkFont(size=11),
                        anchor="w"
                    )
                    activity_label.pack(anchor="w", padx=20, pady=2)
            else:
                placeholder = ctk.CTkLabel(
                    recent_frame,
                    text="Aucune activité récente à afficher",
                    font=ctk.CTkFont(size=12),
                    text_color="gray"
                )
                placeholder.pack(pady=10)
        except Exception as e:
            logger.error(f"Erreur lors du chargement des activités: {e}")
    
    def darken_color(self, color):
        """Assombrit une couleur pour l'effet hover"""
        color_map = {
            "#2563eb": "#1d4ed8",
            "#16a34a": "#15803d",
            "#8b5cf6": "#7c3aed",
            "#f59e0b": "#d97706"
        }
        return color_map.get(color, color)
    
    def quick_add_member(self):
        """Action rapide: ajouter un membre"""
        try:
            from .members_view import MemberDialog
            dialog = MemberDialog(self.parent, self.controller, on_success=self.refresh_dashboard)
            dialog.show()
        except Exception as e:
            logger.error(f"Erreur lors de l'ouverture du dialogue membre: {e}")
            UIHelpers.show_error(self.parent, "Erreur lors de l'ouverture du formulaire")
    
    def quick_add_tontine(self):
        """Action rapide: ajouter une tontine"""
        try:
            from views.tontines_view import TontineDialog
            dialog = TontineDialog(self.parent, self.controller, on_success=self.refresh_dashboard)
            dialog.show()
        except Exception as e:
            logger.error(f"Erreur lors de l'ouverture du dialogue tontine: {e}")
            UIHelpers.show_error(self.parent, "Erreur lors de l'ouverture du formulaire")
    
    def quick_add_cotisation(self):
        """Action rapide: ajouter une cotisation"""
        try:
            from .cotisations_view import CotisationDialog
            dialog = CotisationDialog(self.parent, self.controller, on_success=self.refresh_dashboard)
            dialog.show()
        except Exception as e:
            logger.error(f"Erreur lors de l'ouverture du dialogue cotisation: {e}")
            UIHelpers.show_error(self.parent, "Erreur lors de l'ouverture du formulaire")
    
    def create_notifications_section(self, notifications):
        """Crée la section des notifications"""
        # Section simplifiée
        pass
    
    def create_alerts_section(self, alerts):
        """Crée la section des alertes"""
        if not alerts:
            return
        
        alerts_frame = ctk.CTkFrame(self.parent)
        alerts_frame.pack(fill="x", padx=30, pady=(0, 10))
        
        title = ctk.CTkLabel(
            alerts_frame,
            text="⚠️ Alertes",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        title.pack(pady=(10, 5), padx=10, anchor="w")
        
        for alert in alerts:
            alert_frame = ctk.CTkFrame(alerts_frame)
            alert_frame.pack(fill="x", padx=10, pady=2)
            
            # Couleur selon le type
            colors = {
                'warning': '#ffa726',
                'error': '#ff6b6b',
                'info': '#42a5f5'
            }
            
            color = colors.get(alert.get('type', 'info'), '#42a5f5')
            
            alert_label = ctk.CTkLabel(
                alert_frame,
                text=alert.get('message', ''),
                font=ctk.CTkFont(size=12),
                text_color=color
            )
            alert_label.pack(side="left", padx=10, pady=5)
    
    def get_recent_activities(self):
        """Récupère les activités récentes"""
        try:
            activities = []

            # Dernières cotisations
            recent_cotisations = self.controller.get_cotisations(page=1, per_page=3)
            for cotisation in recent_cotisations:
                # cotisation is a tuple: (id, membre_nom_prenom, montant, date, tontine_nom)
                membre_nom = cotisation[1] if len(cotisation) > 1 else 'N/A'
                montant = cotisation[2] if len(cotisation) > 2 else 0
                activities.append(f"Cotisation de {membre_nom} - {montant:,} FCFA")

            # Dernières distributions
            recent_distributions = self.controller.get_distributions(page=1, per_page=2)
            for distribution in recent_distributions:
                # distribution is a tuple: (id, tontine_nom, beneficiaire_nom_prenom, montant, date, statut)
                beneficiaire_nom = distribution[2] if len(distribution) > 2 else 'N/A'
                montant = distribution[3] if len(distribution) > 3 else 0
                activities.append(f"Distribution à {beneficiaire_nom} - {montant:,} FCFA")

            return activities

        except Exception as e:
            logger.error(f"Erreur lors de la récupération des activités: {e}")
            return []
    
    def go_to_reports(self):
        """Navigue vers la section rapports"""
        try:
            # Trouver la fenêtre principale et naviguer vers les rapports
            main_window = self.parent
            while main_window.master:
                main_window = main_window.master
            
            # Si on peut accéder à la vue principale
            if hasattr(main_window, 'show_content'):
                main_window.show_content('reports')
            else:
                UIHelpers.show_info(self.parent, "Utilisez le menu pour accéder aux rapports complets")
                
        except Exception as e:
            logger.error(f"Erreur lors de la navigation vers les rapports: {e}")
    
    def refresh_dashboard(self):
        """Actualise le tableau de bord"""
        try:
            # Actualiser seulement les données sans recréer l'interface
            stats = self.controller.get_dashboard_stats()
            
            # Mettre à jour les cartes existantes
            self.update_stats_cards(stats)
            
            # Actualiser les activités récentes
            self.update_recent_activities()
            
        except Exception as e:
            logger.error(f"Erreur lors de l'actualisation du tableau de bord: {e}")
    
    def update_stats_cards(self, stats):
        """Met à jour les cartes de statistiques sans les recréer"""
        try:
            if not self.stats_cards_frame or not self.stats_cards_frame.winfo_exists():
                # Si les cartes n'existent pas, les créer
                self.create_stats_cards(stats)
                return
            
            # Mettre à jour les valeurs dans les cartes existantes
            stats_values = [
                str(stats.get('membres_actifs', 0)),
                f"{stats.get('total_cotisations', 0):,} FCFA",
                f"{stats.get('total_distributions', 0):,} FCFA",
                f"{stats.get('total_sanctions', 0):,} FCFA",
                f"{stats.get('prets_en_cours', 0):,} FCFA"
            ]
            
            # Parcourir les cartes et mettre à jour les valeurs
            cards = [widget for widget in self.stats_cards_frame.winfo_children() if isinstance(widget, ctk.CTkFrame)]
            
            for i, (card, new_value) in enumerate(zip(cards, stats_values)):
                # Trouver le label de valeur (dernier label dans la carte)
                labels = [w for w in card.winfo_children() if isinstance(w, ctk.CTkLabel)]
                if len(labels) >= 3:  # Icône, label, valeur
                    value_label = labels[-1]  # Dernier label = valeur
                    value_label.configure(text=new_value)
                    
        except Exception as e:
            logger.error(f"Erreur lors de la mise à jour des cartes: {e}")
            # En cas d'erreur, recréer les cartes
            self.create_stats_cards(stats)
    
    def update_recent_activities(self):
        """Met à jour les activités récentes"""
        try:
            if not self.activities_frame or not self.activities_frame.winfo_exists():
                return

            # Vider le contenu actuel
            for widget in self.activities_frame.winfo_children():
                try:
                    widget.destroy()
                except Exception:
                    pass  # Ignore errors when destroying widgets
            
            # Titre
            recent_title = ctk.CTkLabel(
                self.activities_frame,
                text="Activités Récentes",
                font=ctk.CTkFont(size=16, weight="bold")
            )
            recent_title.pack(pady=15)
            
            # Activités récentes
            recent_activities = self.get_recent_activities()
            if recent_activities:
                for activity in recent_activities[:5]:  # Limiter à 5
                    activity_label = ctk.CTkLabel(
                        self.activities_frame,
                        text=f"• {activity}",
                        font=ctk.CTkFont(size=11),
                        anchor="w"
                    )
                    activity_label.pack(anchor="w", padx=20, pady=2)
            else:
                placeholder = ctk.CTkLabel(
                    self.activities_frame,
                    text="Aucune activité récente à afficher",
                    font=ctk.CTkFont(size=12),
                    text_color="gray"
                )
                placeholder.pack(pady=10)
                
        except Exception as e:
            logger.error(f"Erreur lors de la mise à jour des activités: {e}")