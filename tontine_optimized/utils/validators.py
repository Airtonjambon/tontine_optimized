"""Validateurs de données"""
import re
from datetime import datetime
from config.settings import EMAIL_REGEX, PHONE_REGEX


class ValidationError(Exception):
    pass

class Validator:
    @staticmethod
    def validate_email(email):
        if not email:
            return True  # Email optionnel
        
        email = email.strip().lower()
        
        if len(email) > 254:  # Limite RFC
            raise ValidationError("Email trop long")
        
        if not re.match(EMAIL_REGEX, email):
            raise ValidationError("Format d'email invalide")
        
        # Vérifications supplémentaires
        if email.count('@') != 1:
            raise ValidationError("Email doit contenir exactement un @")
        
        local, domain = email.split('@')
        if len(local) > 64 or len(domain) > 253:
            raise ValidationError("Email invalide")
        
        return email
    
    @staticmethod
    def validate_phone(phone):
        if not phone:
            return True  # Téléphone optionnel
        
        # Nettoyer le numéro (enlever espaces, tirets)
        clean_phone = re.sub(r'[\s\-\(\)]', '', phone.strip())
        
        # Vérifier le format camerounais
        if not re.match(PHONE_REGEX, clean_phone):
            raise ValidationError("Numéro invalide. Format: +237XXXXXXXX ou 6XXXXXXXX/7XXXXXXXX")
        
        return clean_phone
    
    @staticmethod
    def validate_amount(amount):
        if not amount or str(amount).strip() == "":
            raise ValidationError("Montant requis")
        
        try:
            # Nettoyer le montant (enlever espaces, virgules)
            clean_amount = str(amount).replace(',', '').replace(' ', '').strip()
            amount_float = float(clean_amount)
            
            if amount_float <= 0:
                raise ValidationError("Le montant doit être positif")
            if amount_float > 999999999:  # Limite raisonnable
                raise ValidationError("Montant trop élevé")
                
            return int(amount_float)  # Convertir en entier pour FCFA
        except (ValueError, TypeError):
            raise ValidationError("Montant invalide. Utilisez uniquement des chiffres")
    
    @staticmethod
    def validate_required(value, field_name):
        if not value or str(value).strip() == "":
            raise ValidationError(f"{field_name} est requis")
        
        clean_value = str(value).strip()
        
        # Vérifications supplémentaires selon le champ
        if field_name.lower() in ['nom', 'prénom']:
            if len(clean_value) < 2:
                raise ValidationError(f"{field_name} doit contenir au moins 2 caractères")
            if len(clean_value) > 50:
                raise ValidationError(f"{field_name} trop long (max 50 caractères)")
            # Vérifier que ce ne sont que des lettres et espaces
            if not re.match(r'^[a-zA-ZÀ-ſ\s\-\']+$', clean_value):
                raise ValidationError(f"{field_name} ne doit contenir que des lettres")
        
        return Validator.escape_html(clean_value)
    
    @staticmethod
    def escape_html(text):
        """Échappe les caractères spéciaux HTML pour éviter les attaques XSS"""
        return str(text).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;').replace("'", '&#39;')
 
    @staticmethod
    def validate_date(date_str):
        """Valide une date et la retourne au format YYYY-MM-DD"""
        if not date_str or str(date_str).strip() == "":
            raise ValidationError("Date requise")
        
        date_str = str(date_str).strip()
        
        # Si c'est déjà un objet datetime, on le formate
        if isinstance(date_str, datetime):
            return date_str.strftime("%Y-%m-%d")

        # Essayer plusieurs formats d'entrée
        formats = ["%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d"]
        
        for fmt in formats:
            try:
                parsed_date = datetime.strptime(date_str, fmt)
                
                # Vérifications de bon sens
                if parsed_date.year > datetime.now().year + 10:
                    raise ValidationError("Année trop éloignée dans le futur")
                if parsed_date.year < 1900:
                    raise ValidationError("Année trop ancienne")
                
                # Retourner la date au format standard
                return parsed_date.strftime("%Y-%m-%d")
            except ValueError:
                continue
        
        raise ValidationError("Format de date invalide. Utilisez JJ/MM/AAAA ou YYYY-MM-DD")
    
    @staticmethod
    def validate_member_data(data):
        """Valide les données d'un membre"""
        validated = {}
        validated['nom'] = Validator.validate_required(data.get('nom'), 'Nom')
        validated['prenom'] = Validator.validate_required(data.get('prenom'), 'Prénom')
        
        if data.get('email'):
            validated['email'] = Validator.validate_email(data['email'])
        
        if data.get('telephone'):
            validated['telephone'] = Validator.validate_phone(data['telephone'])
            
        validated['statut'] = data.get('statut', 'Actif')
        return validated
