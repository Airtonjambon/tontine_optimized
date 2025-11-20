"""Vue du tableau de bord personnel pour les membres"""
import customtkinter as ctk
from utils.logger import logger

class PersonalDashboardView:
    def __init__(self, parent, controller):
        self.parent = parent
        self.controller = controller
        self.member_data = None
    
    def render(self):
        """Affiche le tableau de bord personnel du membre"""
        # Ajouter un scrollable frame pour le contenu
        scroll_frame = ctk.CTkScrollableFrame(
            self.parent, 
            fg_color="white",
            label_text="Mon Tableau de Bord Personnel"
        )
        scroll_frame.pack(fill="both", expand=True, padx=0, pady=0)
        
        # Titre personnalisé
        username = self.controller.get_current_user()['username']
        header = ctk.CTkLabel(
            scroll_frame, 
            text=f"Bienvenue {username}", 
            font=ctk.CTkFont(size=28, weight="bold"), 
            text_color="white",
            fg_color="#1A2B5B"
        )
        header.pack(fill="x", padx=0, pady=(0, 20))
        
        try:
            # Utiliser les nouvelles APIs self-service
            profile = self.controller.get_my_profile()
            if not profile or not profile.get('member'):
                error_frame = ctk.CTkFrame(scroll_frame)
                error_frame.pack(fill="both", expand=True, padx=30, pady=20)

                error_label = ctk.CTkLabel(
                    error_frame,
                    text="❌ Profil membre non trouvé. Veuillez contacter l'administrateur.",
                    font=ctk.CTkFont(size=14),
                    text_color="red"
                )
                error_label.pack(expand=True)
                return

            self.member_data = profile.get('member')

            self.create_member_info_card(scroll_frame)
            self.create_personal_stats(scroll_frame)
            self.create_quick_actions(scroll_frame)

        except Exception as e:
            logger.error(f"Erreur lors du chargement du tableau de bord personnel: {e}")
            error_frame = ctk.CTkFrame(scroll_frame)
            error_frame.pack(fill="both", expand=True, padx=30, pady=20)

            error_label = ctk.CTkLabel(
                error_frame,
                text=f"❌ Erreur: {str(e)[:100]}",
                font=ctk.CTkFont(size=14),
                text_color="red"
            )
            error_label.pack(expand=True)
    
    def create_member_info_card(self, parent):
        """Affiche les informations du membre"""
        info_frame = ctk.CTkFrame(parent, fg_color="#f0f0f0", corner_radius=10)
        info_frame.pack(fill="x", padx=30, pady=(10, 20))
        
        if self.member_data:
            nom = self.member_data[1]
            prenom = self.member_data[2]
            telephone = self.member_data[3]
            email = self.member_data[4]
            statut = self.member_data[5]
            date_inscription = self.member_data[6]
            
            title = ctk.CTkLabel(
                info_frame,
                text="Mes Informations",
                font=ctk.CTkFont(size=18, weight="bold"),
                text_color="#1A2B5B"
            )
            title.pack(anchor="w", pady=(15, 10), padx=15)
            
            # Affichage des infos en grille
            info_text = f"Nom: {nom} {prenom}\nTéléphone: {telephone or 'Non renseigné'}\nEmail: {email or 'Non renseigné'}\nStatut: {statut}\nDate d'inscription: {date_inscription}"
            
            info_label = ctk.CTkLabel(
                info_frame,
                text=info_text,
                font=ctk.CTkFont(size=12),
                justify="left",
                anchor="nw"
            )
            info_label.pack(anchor="nw", padx=15, pady=(0, 15))
    
    def create_personal_stats(self, parent):
        """Affiche les statistiques personnelles du membre"""
        stats_frame = ctk.CTkFrame(parent, fg_color="#f0f0f0", corner_radius=10)
        stats_frame.pack(fill="x", padx=30, pady=(0, 20))
        
        title = ctk.CTkLabel(
            stats_frame,
            text="Mes Statistiques",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#1A2B5B"
        )
        title.pack(anchor="w", pady=(15, 10), padx=15)
        
        if self.member_data:
            try:
                overview = self.controller.get_my_overview()
                cotisations = self.controller.get_my_cotisations()
                nb_cotisations = len(cotisations) if cotisations else 0
                
                stats_data = [
                    ("💰 Total Cotisations", f"{(overview.get('total_cotisations') or 0):,} FCFA", "#16a34a"),
                    ("📊 Nombre de Cotisations", f"{nb_cotisations}", "#2563eb"),
                    ("💳 Prêts en Cours", f"{(overview.get('total_prets_actifs') or 0):,} FCFA", "#f59e0b"),
                    ("⚠️ Sanctions en Attente", f"{(overview.get('total_sanctions_en_attente') or 0):,} FCFA", "#dc2626"),
                ]
                
                cards_frame = ctk.CTkFrame(stats_frame, fg_color="transparent")
                cards_frame.pack(fill="x", padx=15, pady=(0, 15))
                
                for label, value, color in stats_data:
                    card = ctk.CTkFrame(cards_frame, fg_color=color, corner_radius=10)
                    card.pack(side="left", fill="both", expand=True, padx=5, pady=5)
                    
                    label_widget = ctk.CTkLabel(
                        card,
                        text=label,
                        font=ctk.CTkFont(size=11, weight="bold"),
                        text_color="white"
                    )
                    label_widget.pack(pady=(8, 3), padx=8)
                    
                    value_widget = ctk.CTkLabel(
                        card,
                        text=value,
                        font=ctk.CTkFont(size=14, weight="bold"),
                        text_color="white"
                    )
                    value_widget.pack(pady=(3, 8), padx=8)
                    
            except Exception as e:
                logger.error(f"Erreur lors de la récupération des statistiques: {e}")
                error_label = ctk.CTkLabel(
                    stats_frame,
                    text=f"Erreur: {str(e)[:100]}",
                    text_color="red"
                )
                error_label.pack(pady=10)
    
    def create_quick_actions(self, parent):
        """Affiche les actions rapides disponibles pour le membre"""
        actions_frame = ctk.CTkFrame(parent, fg_color="#f0f0f0", corner_radius=10)
        actions_frame.pack(fill="both", expand=True, padx=30, pady=(0, 20))

        title = ctk.CTkLabel(
            actions_frame,
            text="Actions Disponibles",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#1A2B5B"
        )
        title.pack(anchor="w", pady=(15, 10), padx=15)

        # Afficher les cotisations récentes
        if self.member_data:
            try:
                cotisations = self.controller.get_my_cotisations() or []

                if cotisations:
                    recent_frame = ctk.CTkFrame(actions_frame, fg_color="white", corner_radius=5)
                    recent_frame.pack(fill="x", padx=15, pady=(0, 15))

                    recent_title = ctk.CTkLabel(
                        recent_frame,
                        text="Mes Cotisations Récentes",
                        font=ctk.CTkFont(size=13, weight="bold"),
                        text_color="#1A2B5B"
                    )
                    recent_title.pack(anchor="w", pady=(8, 8), padx=10)

                    # Table des cotisations
                    header_frame = ctk.CTkFrame(recent_frame, height=30, fg_color="#1A2B5B", corner_radius=3)
                    header_frame.pack(fill="x", padx=10, pady=(0, 3))

                    for i, header in enumerate(["ID", "MONTANT", "DATE", "TONTINE"]):
                        label = ctk.CTkLabel(
                            header_frame,
                            text=header,
                            font=ctk.CTkFont(size=10, weight="bold"),
                            text_color="white"
                        )
                        label.pack(side="left", padx=8, pady=5)

                    # Limiter à 5 cotisations récentes
                    for cotisation in cotisations[-5:]:
                        row_frame = ctk.CTkFrame(recent_frame, fg_color="white")
                        row_frame.pack(fill="x", padx=10, pady=2)

                        data = [
                            str(cotisation[0]),
                            f"{cotisation[1]:,} FCFA",
                            str(cotisation[2]),
                            str(cotisation[3]) if len(cotisation) > 3 else "N/A"
                        ]

                        for data_item in data:
                            label = ctk.CTkLabel(row_frame, text=data_item, font=ctk.CTkFont(size=10))
                            label.pack(side="left", padx=8, pady=3)
                else:
                    no_data = ctk.CTkLabel(
                        actions_frame,
                        text="Aucune cotisation enregistrée",
                        font=ctk.CTkFont(size=12),
                        text_color="gray"
                    )
                    no_data.pack(pady=15, padx=15)

            except Exception as e:
                logger.error(f"Erreur lors de l'affichage des cotisations: {e}")
                error_label = ctk.CTkLabel(
                    actions_frame,
                    text="Erreur lors du chargement des cotisations",
                    text_color="red",
                    font=ctk.CTkFont(size=12)
                )
                error_label.pack(pady=15, padx=15)
