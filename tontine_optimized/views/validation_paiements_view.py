"""Vue pour la validation des paiements par l'administrateur"""
import customtkinter as ctk
from utils.ui_helpers import UIHelpers
from utils.logger import logger

class ValidationPaiementsView:
    """Interface de validation des paiements avec preuves"""
    
    def __init__(self, parent, controller):
        self.parent = parent
        self.controller = controller
        self.paiements_en_attente = []
        self.current_paiement_index = 0
    
    def render(self):
        """Affiche l'interface de validation"""
        # Titre
        header = ctk.CTkLabel(
            self.parent,
            text="🔍 Validation des Paiements",
            font=ctk.CTkFont(size=32, weight="bold"),
            anchor="w"
        )
        header.pack(anchor="nw", padx=30, pady=(20, 0))
        
        # Frame principal
        main_frame = ctk.CTkFrame(self.parent, fg_color="transparent")
        main_frame.pack(fill="both", expand=True, padx=30, pady=20)
        
        # Charger les paiements en attente
        self.load_paiements_en_attente()
        
        if not self.paiements_en_attente:
            self.show_no_payments(main_frame)
            return
        
        # Interface de validation
        self.create_validation_interface(main_frame)
    
    def load_paiements_en_attente(self):
        """Charge les paiements en attente de validation"""
        try:
            # Simuler des paiements en attente pour l'interface
            self.paiements_en_attente = []
        except Exception as e:
            logger.error(f"Erreur lors du chargement des paiements: {e}")
            self.paiements_en_attente = []
    
    def show_no_payments(self, parent):
        """Affiche un message quand il n'y a pas de paiements à valider"""
        no_payments_frame = ctk.CTkFrame(parent)
        no_payments_frame.pack(fill="both", expand=True)
        
        ctk.CTkLabel(
            no_payments_frame,
            text="✅ Aucun paiement en attente de validation",
            font=ctk.CTkFont(size=24),
            text_color="green"
        ).pack(expand=True)
        
        refresh_btn = ctk.CTkButton(
            no_payments_frame,
            text="🔄 Actualiser",
            command=self.refresh_view,
            width=200,
            height=40
        )
        refresh_btn.pack(pady=20)
    
    def create_validation_interface(self, parent):
        """Crée l'interface de validation des paiements"""
        # Compteur de paiements
        counter_frame = ctk.CTkFrame(parent, fg_color="transparent")
        counter_frame.pack(fill="x", pady=(0, 10))
        
        self.counter_label = ctk.CTkLabel(
            counter_frame,
            text=f"Paiement {self.current_paiement_index + 1} sur {len(self.paiements_en_attente)}",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.counter_label.pack(side="left")
        
        # Boutons de navigation
        nav_frame = ctk.CTkFrame(counter_frame, fg_color="transparent")
        nav_frame.pack(side="right")
        
        prev_btn = ctk.CTkButton(
            nav_frame, text="◀ Précédent", command=self.previous_payment,
            width=100, height=30
        )
        prev_btn.pack(side="left", padx=5)
        
        next_btn = ctk.CTkButton(
            nav_frame, text="Suivant ▶", command=self.next_payment,
            width=100, height=30
        )
        next_btn.pack(side="left", padx=5)
        
        # Frame principal de validation
        self.validation_frame = ctk.CTkFrame(parent)
        self.validation_frame.pack(fill="both", expand=True)
        
        # Afficher le paiement actuel
        self.display_current_payment()
    
    def display_current_payment(self):
        """Affiche le paiement actuel à valider"""
        # Vider le frame
        for widget in self.validation_frame.winfo_children():
            widget.destroy()
        
        if not self.paiements_en_attente:
            return
        
        paiement = self.paiements_en_attente[self.current_paiement_index]
        
        # Frame gauche - Informations
        left_frame = ctk.CTkFrame(self.validation_frame)
        left_frame.pack(side="left", fill="both", expand=True, padx=(20, 10), pady=20)
        
        # Informations du paiement
        info_title = ctk.CTkLabel(
            left_frame,
            text="📋 Informations du Paiement",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        info_title.pack(pady=(20, 10))
        
        info_data = [
            ("Membre", f"{paiement['nom']} {paiement['prenom']}"),
            ("Tour N°", str(paiement['numero_tour'])),
            ("Montant attendu", f"{paiement['montant_attendu']:,} FCFA"),
            ("Montant payé", f"{paiement['montant_paye']:,} FCFA"),
            ("Date paiement", paiement['date_paiement']),
        ]
        
        for label, value in info_data:
            row_frame = ctk.CTkFrame(left_frame, fg_color="transparent")
            row_frame.pack(fill="x", padx=20, pady=5)
            
            ctk.CTkLabel(
                row_frame, text=f"{label}:", 
                font=ctk.CTkFont(weight="bold"), anchor="w"
            ).pack(side="left")
            
            ctk.CTkLabel(
                row_frame, text=value, anchor="w"
            ).pack(side="right")
        
        # Vérification du montant
        montant_correct = paiement['montant_paye'] == paiement['montant_attendu']
        status_color = "green" if montant_correct else "red"
        status_text = "✅ Montant correct" if montant_correct else "❌ Montant incorrect"
        
        ctk.CTkLabel(
            left_frame,
            text=status_text,
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=status_color
        ).pack(pady=10)
        
        # Zone de commentaire
        comment_label = ctk.CTkLabel(
            left_frame,
            text="💬 Commentaire (optionnel):",
            font=ctk.CTkFont(weight="bold")
        )
        comment_label.pack(anchor="w", padx=20, pady=(20, 5))
        
        self.comment_entry = ctk.CTkTextbox(left_frame, height=80)
        self.comment_entry.pack(fill="x", padx=20, pady=(0, 20))
        
        # Boutons de validation
        buttons_frame = ctk.CTkFrame(left_frame, fg_color="transparent")
        buttons_frame.pack(fill="x", padx=20, pady=20)
        
        validate_btn = ctk.CTkButton(
            buttons_frame,
            text="✅ Valider",
            command=lambda: self.validate_payment(True),
            fg_color="green",
            hover_color="darkgreen",
            width=120,
            height=40
        )
        validate_btn.pack(side="left", padx=10)
        
        reject_btn = ctk.CTkButton(
            buttons_frame,
            text="❌ Rejeter",
            command=lambda: self.validate_payment(False),
            fg_color="red",
            hover_color="darkred",
            width=120,
            height=40
        )
        reject_btn.pack(side="left", padx=10)
        
        # Frame droite - Preuve de paiement
        right_frame = ctk.CTkFrame(self.validation_frame)
        right_frame.pack(side="right", fill="both", expand=True, padx=(10, 20), pady=20)
        
        proof_title = ctk.CTkLabel(
            right_frame,
            text="🖼️ Preuve de Paiement",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        proof_title.pack(pady=(20, 10))
        
        # Afficher l'image de preuve
        self.display_payment_proof(right_frame, paiement.get('preuve_paiement_path'))
    
    def display_payment_proof(self, parent, image_path):
        """Affiche la preuve de paiement"""
        ctk.CTkLabel(
            parent,
            text="❌ Aucune preuve fournie",
            font=ctk.CTkFont(size=16),
            text_color="red"
        ).pack(expand=True)
    

    
    def validate_payment(self, is_valid):
        """Valide ou rejette un paiement"""
        if not self.paiements_en_attente:
            return
        
        paiement = self.paiements_en_attente[self.current_paiement_index]
        commentaire = self.comment_entry.get("1.0", "end-1c").strip()
        
        try:
            # Simuler la validation pour l'interface
            success = True
            
            if success:
                action = "validé" if is_valid else "rejeté"
                UIHelpers.show_success(self.parent, f"Paiement {action} avec succès!")
                
                # Supprimer le paiement de la liste
                self.paiements_en_attente.pop(self.current_paiement_index)
                
                # Ajuster l'index si nécessaire
                if self.current_paiement_index >= len(self.paiements_en_attente):
                    self.current_paiement_index = max(0, len(self.paiements_en_attente) - 1)
                
                # Actualiser l'affichage
                if self.paiements_en_attente:
                    self.display_current_payment()
                    self.update_counter()
                else:
                    self.refresh_view()
            else:
                UIHelpers.show_error(self.parent, "Erreur lors de la validation")
                
        except Exception as e:
            logger.error(f"Erreur lors de la validation: {e}")
            UIHelpers.show_error(self.parent, f"Erreur: {e}")
    
    def previous_payment(self):
        """Passe au paiement précédent"""
        if self.current_paiement_index > 0:
            self.current_paiement_index -= 1
            self.display_current_payment()
            self.update_counter()
    
    def next_payment(self):
        """Passe au paiement suivant"""
        if self.current_paiement_index < len(self.paiements_en_attente) - 1:
            self.current_paiement_index += 1
            self.display_current_payment()
            self.update_counter()
    
    def update_counter(self):
        """Met à jour le compteur de paiements"""
        if hasattr(self, 'counter_label'):
            self.counter_label.configure(
                text=f"Paiement {self.current_paiement_index + 1} sur {len(self.paiements_en_attente)}"
            )
    
    def refresh_view(self):
        """Actualise la vue"""
        # Vider le parent
        for widget in self.parent.winfo_children():
            widget.destroy()
        
        # Re-rendre
        self.render()