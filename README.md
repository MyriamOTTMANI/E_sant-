# Projet E-Santé — Démonstration CSRF

> **Contexte académique** : Analyse de vulnérabilité Cross-Site Request Forgery (CSRF) sur une application de santé.

## 🏗️ Architecture

| Service | Port | Rôle |
|---------|------|------|
| Streamlit | `8501` | Dashboard principal |
| API Vulnérable | `5000` | Endpoints SANS protection CSRF |
| API Sécurisée | `5001` | Endpoints AVEC jetons anti-CSRF |
| MySQL | `3307` | Base de données |

## 🚀 Lancement

```bash
docker-compose up --build
```

## 👤 Comptes de test

| Rôle | Identifiant | Mot de passe |
|------|-------------|--------------|
| Admin | `admin` | `admin123` |
| Docteur | `dr_salma` | `doctor123` |
| Patient | `youssef` | `password123` |

## 📁 Fichiers clés

| Fichier | Description |
|---------|-------------|
| `app/vulnerable_api.py` | API Flask vulnérable (sans anti-CSRF) |
| `app/secured_api.py` | API Flask corrigée (avec Synchronizer Token) |
| `attacker/csrf_attack_password.html` | Exploit CSRF — changement de mot de passe patient |
| `attacker/csrf_attack_doctor.html` | Exploit CSRF — annulation de RDV médecin via `<img>` |
| `ANALYSE_CSRF.md` | Document d'analyse complet |

## ⚠️ Avertissement

Ce projet est strictement pédagogique. Toute utilisation sur des systèmes sans autorisation est illégale.