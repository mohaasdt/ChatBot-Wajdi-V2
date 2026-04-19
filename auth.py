import json
import os
import hashlib
from typing import Dict, Optional, Tuple

USERS_FILE = "users.json"

def hash_password(password: str) -> str:
    """Hash a password using SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()

def load_users() -> Dict[str, Dict]:
    """Load users from JSON file"""
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, 'r') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_users(users: Dict[str, Dict]) -> None:
    """Save users to JSON file"""
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f, indent=2, ensure_ascii=False)

def user_exists(username: str) -> bool:
    """Check if user exists"""
    users = load_users()
    return username.lower() in users

def register_user(username: str, password: str, email: str = "") -> Tuple[bool, str]:
    """Register a new user"""
    users = load_users()
    
    # Validation
    if not username or len(username) < 3:
        return False, "Le nom d'utilisateur doit avoir au moins 3 caractères"
    
    if not password or len(password) < 6:
        return False, "Le mot de passe doit avoir au moins 6 caractères"
    
    if username.lower() in users:
        return False, "Cet utilisateur existe déjà"
    
    # Create user
    users[username.lower()] = {
        "username": username,
        "password": hash_password(password),
        "email": email,
        "created_at": str(__import__('datetime').datetime.now())
    }
    
    save_users(users)
    return True, "✅ Inscription réussie! Veuillez vous connecter."

def authenticate(username: str, password: str) -> Tuple[bool, str]:
    """Authenticate a user"""
    users = load_users()
    
    if username.lower() not in users:
        return False, "❌ Utilisateur ou mot de passe incorrect"
    
    user = users[username.lower()]
    if user["password"] != hash_password(password):
        return False, "❌ Utilisateur ou mot de passe incorrect"
    
    return True, "✅ Connexion réussie!"

def get_user(username: str) -> Optional[Dict]:
    """Get user info"""
    users = load_users()
    return users.get(username.lower())

def change_password(username: str, old_password: str, new_password: str) -> Tuple[bool, str]:
    """Change user password"""
    users = load_users()
    
    if username.lower() not in users:
        return False, "Utilisateur non trouvé"
    
    user = users[username.lower()]
    
    if user["password"] != hash_password(old_password):
        return False, "Ancien mot de passe incorrect"
    
    if len(new_password) < 6:
        return False, "Le nouveau mot de passe doit avoir au moins 6 caractères"
    
    user["password"] = hash_password(new_password)
    save_users(users)
    
    return True, "✅ Mot de passe modifié avec succès"
