"""Utilitaires d'interface utilisateur"""
import customtkinter as ctk
import threading
import time

class UIHelpers:
    """Classe utilitaire pour les éléments d'interface"""
    
    @staticmethod
    def show_success(parent, message):
        """Affiche un message de succès"""
        dialog = ctk.CTkToplevel(parent)
        dialog.title("Succès")
        dialog.geometry("400x150")
        dialog.transient(parent)
        dialog.grab_set()
        
        # Centrer la fenêtre
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (400 // 2)
        y = (dialog.winfo_screenheight() // 2) - (150 // 2)
        dialog.geometry(f"400x150+{x}+{y}")
        
        # Icône et message
        icon_label = ctk.CTkLabel(dialog, text="✅", font=ctk.CTkFont(size=24))
        icon_label.pack(pady=10)
        
        message_label = ctk.CTkLabel(dialog, text=message, font=ctk.CTkFont(size=14))
        message_label.pack(pady=10)
        
        # Bouton OK
        ok_btn = ctk.CTkButton(dialog, text="OK", command=dialog.destroy, width=100)
        ok_btn.pack(pady=10)
        
        # Auto-fermeture après 3 secondes
        dialog.after(3000, dialog.destroy)
    
    @staticmethod
    def show_error(parent, message):
        """Affiche un message d'erreur"""
        dialog = ctk.CTkToplevel(parent)
        dialog.title("Erreur")
        dialog.geometry("400x150")
        dialog.transient(parent)
        dialog.grab_set()
        
        # Centrer la fenêtre
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (400 // 2)
        y = (dialog.winfo_screenheight() // 2) - (150 // 2)
        dialog.geometry(f"400x150+{x}+{y}")
        
        # Icône et message
        icon_label = ctk.CTkLabel(dialog, text="❌", font=ctk.CTkFont(size=24))
        icon_label.pack(pady=10)
        
        message_label = ctk.CTkLabel(dialog, text=message, font=ctk.CTkFont(size=14), text_color="red")
        message_label.pack(pady=10)
        
        # Bouton OK
        ok_btn = ctk.CTkButton(dialog, text="OK", command=dialog.destroy, width=100, fg_color="red")
        ok_btn.pack(pady=10)
    
    @staticmethod
    def show_warning(parent, message):
        """Affiche un message d'avertissement"""
        dialog = ctk.CTkToplevel(parent)
        dialog.title("Avertissement")
        dialog.geometry("400x150")
        dialog.transient(parent)
        dialog.grab_set()
        
        # Centrer la fenêtre
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (400 // 2)
        y = (dialog.winfo_screenheight() // 2) - (150 // 2)
        dialog.geometry(f"400x150+{x}+{y}")
        
        # Icône et message
        icon_label = ctk.CTkLabel(dialog, text="⚠️", font=ctk.CTkFont(size=24))
        icon_label.pack(pady=10)
        
        message_label = ctk.CTkLabel(dialog, text=message, font=ctk.CTkFont(size=14), text_color="orange")
        message_label.pack(pady=10)
        
        # Bouton OK
        ok_btn = ctk.CTkButton(dialog, text="OK", command=dialog.destroy, width=100, fg_color="orange")
        ok_btn.pack(pady=10)
    
    @staticmethod
    def show_info(parent, message):
        """Affiche un message d'information"""
        dialog = ctk.CTkToplevel(parent)
        dialog.title("Information")
        dialog.geometry("400x150")
        dialog.transient(parent)
        dialog.grab_set()
        
        # Centrer la fenêtre
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (400 // 2)
        y = (dialog.winfo_screenheight() // 2) - (150 // 2)
        dialog.geometry(f"400x150+{x}+{y}")
        
        # Icône et message
        icon_label = ctk.CTkLabel(dialog, text="ℹ️", font=ctk.CTkFont(size=24))
        icon_label.pack(pady=10)
        
        message_label = ctk.CTkLabel(dialog, text=message, font=ctk.CTkFont(size=14), text_color="blue")
        message_label.pack(pady=10)
        
        # Bouton OK
        ok_btn = ctk.CTkButton(dialog, text="OK", command=dialog.destroy, width=100, fg_color="blue")
        ok_btn.pack(pady=10)
    
    @staticmethod
    def show_loading(parent, message="Chargement..."):
        """Affiche un indicateur de chargement"""
        loading_dialog = ctk.CTkToplevel(parent)
        loading_dialog.title("Chargement")
        loading_dialog.geometry("300x100")
        loading_dialog.transient(parent)
        loading_dialog.grab_set()
        
        # Centrer la fenêtre
        loading_dialog.update_idletasks()
        x = (loading_dialog.winfo_screenwidth() // 2) - (300 // 2)
        y = (loading_dialog.winfo_screenheight() // 2) - (100 // 2)
        loading_dialog.geometry(f"300x100+{x}+{y}")
        
        # Message de chargement
        loading_label = ctk.CTkLabel(loading_dialog, text=message, font=ctk.CTkFont(size=14))
        loading_label.pack(pady=20)
        
        # Barre de progression indéterminée
        progress = ctk.CTkProgressBar(loading_dialog, mode="indeterminate")
        progress.pack(pady=10, padx=20, fill="x")
        progress.start()
        
        return loading_dialog
    
    @staticmethod
    def hide_loading(loading_dialog):
        """Cache l'indicateur de chargement"""
        if loading_dialog and loading_dialog.winfo_exists():
            loading_dialog.destroy()
    
    @staticmethod
    def async_operation(operation):
        """Exécute une opération de manière asynchrone"""
        def run_operation():
            try:
                operation()
            except Exception as e:
                print(f"Erreur dans l'opération asynchrone: {e}")
        
        thread = threading.Thread(target=run_operation, daemon=True)
        thread.start()
    
    @staticmethod
    def confirm_dialog(parent, title, message, callback=None):
        """Affiche une boîte de dialogue de confirmation"""
        dialog = ctk.CTkToplevel(parent)
        dialog.title(title)
        dialog.geometry("400x150")
        dialog.transient(parent)
        dialog.grab_set()
        
        # Centrer la fenêtre
        dialog.update_idletasks()
        x = (dialog.winfo_screenwidth() // 2) - (400 // 2)
        y = (dialog.winfo_screenheight() // 2) - (150 // 2)
        dialog.geometry(f"400x150+{x}+{y}")
        
        # Message
        message_label = ctk.CTkLabel(dialog, text=message, font=ctk.CTkFont(size=14))
        message_label.pack(pady=20)
        
        # Boutons
        buttons_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        buttons_frame.pack(pady=10)
        
        def on_yes():
            dialog.destroy()
            if callback:
                callback(True)
        
        def on_no():
            dialog.destroy()
            if callback:
                callback(False)
        
        yes_btn = ctk.CTkButton(buttons_frame, text="Oui", command=on_yes, width=80, fg_color="green")
        yes_btn.pack(side="left", padx=10)
        
        no_btn = ctk.CTkButton(buttons_frame, text="Non", command=on_no, width=80, fg_color="red")
        no_btn.pack(side="left", padx=10)
        
        return dialog