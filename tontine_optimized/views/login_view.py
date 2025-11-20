import customtkinter as ctk
from utils.auth import AuthenticationError

class LoginView:
    def __init__(self, root, controller, on_login_success):
        self.root = root
        self.controller = controller
        self.on_login_success = on_login_success
        self.window = None
        
    def show(self):
        """Affiche la fenêtre de connexion avec un meilleur design"""
        self.window = ctk.CTkToplevel(self.root)
        self.window.title("Connexion - Gestionnaire de Tontine")
        self.window.geometry("550x550") 
        self.window.transient(self.root)
        self.window.grab_set()
        
        # Centrer la fenêtre
        self.window.update_idletasks()
        x = (self.window.winfo_screenwidth() // 2) - (550 // 2)
        y = (self.window.winfo_screenheight() // 2) - (550 // 2)
        self.window.geometry(f"550x550+{x}+{y}")
        
        self.create_widgets()
    
    def create_widgets(self):
        """Crée les widgets de la fenêtre de connexion avec un design attrayant"""
        
        # --- NOUVEAU FOND (BACKBRAND) ---
        # Gris très clair en light mode, Bleu-gris foncé en dark mode
        BG_COLOR = ("#F4F6F7", "#2C3E50") 
        self.background_frame = ctk.CTkFrame(self.window, fg_color=BG_COLOR, corner_radius=0)
        self.background_frame.pack(fill="both", expand=True)

        # Titre - Parent: background_frame
        title = ctk.CTkLabel(
            self.background_frame, # Nouveau parent
            text="🏦 Tontine Manager",
            font=ctk.CTkFont(family="Arial", size=30, weight="bold")
        )
        title.pack(pady=(40, 20))
        
        # --- Formulaire dans une "Card" Élevée ---
        # Card pour un effet visuel de profondeur, couleur plus claire pour contraster avec le fond.
        FORM_CARD_COLOR = ("white", "#34495E") # Blanc / Bleu-gris plus clair
        form_card = ctk.CTkFrame(
            self.background_frame, # Nouveau parent
            corner_radius=15, 
            width=450, 
            fg_color=FORM_CARD_COLOR
        ) 
        form_card.pack(pady=20, padx=50, fill="x")
        
        # Frame interne pour la gestion du padding
        form_frame = ctk.CTkFrame(form_card, fg_color="transparent")
        form_frame.pack(pady=30, padx=30, fill="both", expand=True)

        # Nom d'utilisateur
        ctk.CTkLabel(
            form_frame, 
            text="Nom d'utilisateur", 
            anchor="w", 
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", fill="x", pady=(10, 5))
        
        self.username_entry = ctk.CTkEntry(
            form_frame, 
            height=40, 
            corner_radius=8,
            placeholder_text="Votre nom d'utilisateur"
        )
        self.username_entry.pack(fill="x", pady=(0, 15))
        
        # Mot de passe
        ctk.CTkLabel(
            form_frame, 
            text="Mot de passe", 
            anchor="w", 
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", fill="x", pady=(10, 5))
        
        password_container = ctk.CTkFrame(form_frame, fg_color="transparent")
        password_container.pack(fill="x", pady=(0, 20))
        
        self.password_entry = ctk.CTkEntry(
            password_container, 
            height=40, 
            corner_radius=8, 
            show="*",
            placeholder_text="Votre mot de passe"
        )
        self.password_entry.pack(side="left", fill="x", expand=True) 
        
        self.show_password_btn = ctk.CTkButton(
            password_container,
            text="👁️",
            width=50, 
            height=40,
            fg_color="gray", 
            hover_color="darkgray",
            corner_radius=8,
            command=self.toggle_password_visibility
        )
        self.show_password_btn.pack(side="left", padx=(10, 0))
        
        self.password_visible = False
        
        # Message d'erreur
        self.error_label = ctk.CTkLabel(
            form_frame, 
            text="", 
            text_color="#E74C3C",
            font=ctk.CTkFont(size=13, weight="bold")
        )
        self.error_label.pack(pady=(0, 15))
        
        # Boutons
        button_frame = ctk.CTkFrame(form_frame, fg_color="transparent")
        button_frame.pack(fill="x")
        
        login_btn = ctk.CTkButton(
            button_frame,
            text="Se connecter",
            width=150,
            height=45, 
            corner_radius=8,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color="#1ABC9C", 
            hover_color="#149C82", 
            command=self.handle_login
        )
        login_btn.pack(side="right", padx=(10, 0))
        
        # Bouton Annuler corrigé avec texte_color pour la visibilité
        cancel_btn = ctk.CTkButton(
            button_frame,
            text="Annuler",
            width=100,
            height=45,
            corner_radius=8,
            fg_color="transparent",
            # Couleur du texte en noir/blanc selon le thème pour la visibilité
            text_color=("black", "white"), 
            hover_color=form_card.cget("fg_color"), 
            border_color="#95A5A6", 
            border_width=2,
            command=self.window.destroy
        )
        cancel_btn.pack(side="right")
        
        # Bind Enter key
        self.window.bind('<Return>', lambda e: self.handle_login())
        
        # Focus sur le champ username
        self.username_entry.focus()
    
    def handle_login(self):
        """Gère la tentative de connexion"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not username or not password:
            self.show_error("Veuillez saisir le nom d'utilisateur et le mot de passe")
            return
        
        try:
            self.controller.login(username, password) 
            self.window.destroy()
            self.on_login_success()
        except AuthenticationError as e:
            self.show_error(str(e))
        except Exception as e:
            self.show_error("Erreur de communication avec le système") 

    def toggle_password_visibility(self):
        """Bascule la visibilité du mot de passe"""
        if self.password_visible:
            self.password_entry.configure(show="*")
            self.show_password_btn.configure(text="👁️")
            self.password_visible = False
        else:
            self.password_entry.configure(show="")
            self.show_password_btn.configure(text="🙈")
            self.password_visible = True
    
    def show_error(self, message):
        """Affiche un message d'erreur"""
        self.error_label.configure(text=message)
        
        # Effacer le message après 5 secondes
        self.window.after(5000, lambda: self.error_label.configure(text=""))