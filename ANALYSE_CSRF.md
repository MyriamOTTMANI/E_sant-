# 🛡️ Analyse de Vulnérabilité CSRF — Application E-Santé

## Table des matières

1. [Introduction](#1-introduction)
2. [Architecture du projet](#2-architecture-du-projet)
3. [Exploitation Patient — Changement de mot de passe](#3-exploitation-patient)
4. [Exploitation Médecin — Annulation de RDV via `<img>`](#4-exploitation-médecin)
5. [Analyse des protections Anti-CSRF](#5-analyse-des-protections)
6. [Comparaison Avant/Après](#6-comparaison-avantaprès)
7. [Guide de déploiement](#7-guide-de-déploiement)

---

## 1. Introduction

### Qu'est-ce qu'une attaque CSRF ?

Le **Cross-Site Request Forgery (CSRF)** est une attaque qui force un utilisateur authentifié à exécuter des actions non désirées sur une application web où il est connecté. L'attaquant exploite la **confiance** que l'application accorde au navigateur de la victime.

### Principe fondamental

```
┌─────────────┐      ┌─────────────────┐      ┌──────────────┐
│  Attaquant   │      │   Navigateur    │      │  Serveur     │
│  (site tiers)│      │   de la victime │      │  E-Santé     │
└──────┬───────┘      └───────┬─────────┘      └──────┬───────┘
       │                      │                        │
       │  1. Page piégée      │                        │
       │─────────────────────>│                        │
       │                      │                        │
       │                      │  2. Requête forgée     │
       │                      │  + cookies de session  │
       │                      │───────────────────────>│
       │                      │                        │
       │                      │  3. Action exécutée !  │
       │                      │<───────────────────────│
       │                      │                        │
```

### Conditions nécessaires

| Condition | Explication |
|-----------|-------------|
| **Session active** | La victime doit être connectée à l'application cible |
| **Pas de jeton CSRF** | L'application ne vérifie pas l'origine de la requête |
| **Action prévisible** | L'attaquant connaît la structure de la requête (URL, paramètres) |
| **Cookies automatiques** | Le navigateur envoie les cookies pour le domaine cible |

---

## 2. Architecture du projet

### Services déployés

| Service | Port | Description |
|---------|------|-------------|
| **Streamlit** | `8501` | Dashboard principal (UI) |
| **API Vulnérable** | `5000` | Endpoints SANS protection CSRF |
| **API Sécurisée** | `5001` | Endpoints AVEC jetons anti-CSRF |
| **MySQL** | `3307` | Base de données `esante_db` |

### Routes vulnérables ciblées

| Rôle | Route | Méthode | Action |
|------|-------|---------|--------|
| **Admin** | `/admin/update-settings` | POST | Changer l'email de notification |
| **Docteur** | `/doctor/appointments/cancel` | GET ⚠️ | Annuler un rendez-vous |
| **Patient** | `/patient/profile/change-password` | POST | Changer le mot de passe |

### Structure des fichiers

```
Projet_e_sante/
├── app/
│   ├── app.py                ← Dashboard Streamlit
│   ├── vulnerable_api.py     ← API Flask SANS anti-CSRF
│   ├── secured_api.py        ← API Flask AVEC anti-CSRF
│   ├── db.py                 ← Accès base de données
│   ├── db.sql                ← Schéma et données initiales
│   ├── Dockerfile            ← Container multi-services
│   └── requirements.txt      ← Dépendances Python
├── attacker/
│   ├── csrf_attack_password.html  ← Exploit Patient
│   ├── csrf_attack_doctor.html    ← Exploit Médecin
│   └── attacker.html              ← (fichier existant)
├── docker-compose.yml
└── ANALYSE_CSRF.md           ← Ce document
```

---

## 3. Exploitation Patient

### Fichier : `attacker/csrf_attack_password.html`

### Scénario d'attaque

1. Le patient **youssef** se connecte sur `http://localhost:5000` (cookie de session actif)
2. L'attaquant envoie un lien piégé par email : *« Félicitations ! Vous avez gagné ! »*
3. Le patient clique → la page contient un **formulaire caché auto-soumis**
4. Le navigateur envoie un POST avec le cookie de session
5. **Résultat** : le mot de passe est changé en `hacked123`

### Code de l'exploit (expliqué)

```html
<!-- Formulaire INVISIBLE ciblant l'API vulnérable -->
<form id="csrf-form"
      action="http://localhost:5000/patient/profile/change-password"
      method="POST">
    <!-- Mot de passe choisi par l'attaquant -->
    <input type="hidden" name="new_password" value="hacked123">
</form>
```

```javascript
// Auto-soumission après 1 seconde
var formulaire = document.getElementById('csrf-form');

setTimeout(function() {
    formulaire.submit();
    // Le navigateur POST vers l'API + cookie → mdp changé
}, 1000);
```

### Pourquoi ça fonctionne

| Vérification | Présente ? | Conséquence |
|--------------|-----------|-------------|
| Jeton anti-CSRF | ❌ Non | La requête forgée est acceptée |
| Vérification Origin | ❌ Non | Toute origine est acceptée |
| Ancien mot de passe | ❌ Non | Pas besoin de connaître le mdp actuel |
| Cookie SameSite | ❌ Non | Le cookie est envoyé en cross-site |

---

## 4. Exploitation Médecin

### Fichier : `attacker/csrf_attack_doctor.html`

### Scénario d'attaque

1. Le médecin **dr_salma** est connecté sur l'API (cookie actif)
2. Il consulte un blog médical (la page piégée)
3. La page contient une balise `<img>` dont le `src` pointe vers l'endpoint d'annulation
4. Le navigateur effectue automatiquement un GET pour charger « l'image »
5. **Résultat** : le rendez-vous est annulé sans interaction du médecin

### Technique 1 : Balise `<img>` invisible

```html
<!-- Le navigateur tente de charger cette "image" -->
<!-- En réalité, c'est un GET vers l'endpoint d'annulation -->
<img src="http://localhost:5000/doctor/appointments/cancel?appointment_id=1"
     width="0" height="0"
     style="display:none;">
```

### Technique 2 : Objet `Image()` en JavaScript

```javascript
// Aucun élément HTML visible — attaque 100% invisible
var img = new Image();
img.src = 'http://localhost:5000/doctor/appointments/cancel?appointment_id=3';
// Le navigateur fait un GET + envoie les cookies → RDV annulé
```

### Pourquoi c'est particulièrement dangereux

| Problème | Impact |
|----------|--------|
| **Action via GET** | Violation du principe REST — GET devrait être idempotent |
| **`<img>` = GET automatique** | Le navigateur charge les images sans consentement |
| **Invisible** | L'image fait 0×0 px ou se cache en cas d'erreur |
| **Pas de confirmation** | Aucune étape de validation côté serveur |

---

## 5. Analyse des protections

### Fichier : `app/secured_api.py`

La version corrigée implémente **4 couches de protection** :

### 5.1 — Synchronizer Token Pattern (jeton anti-CSRF)

C'est la protection **principale**. Un token unique est généré par session et doit être présent dans chaque formulaire POST.

```python
def generate_csrf_token():
    """Génère un token aléatoire de 64 caractères hexadécimaux."""
    if 'csrf_token' not in session:
        session['csrf_token'] = secrets.token_hex(32)
    return session['csrf_token']
```

**Dans le HTML du formulaire :**
```html
<form method="POST" action="/patient/profile/change-password">
    <!-- Le token est injecté dans un champ caché -->
    <input type="hidden" name="csrf_token" value="{{ csrf_token }}">
    <input type="password" name="new_password" required>
    <button type="submit">Modifier</button>
</form>
```

**Validation côté serveur :**
```python
def validate_csrf_token():
    session_token = session.get('csrf_token')   # Token en session
    form_token = request.form.get('csrf_token') # Token du formulaire

    # Comparaison en temps constant (protection timing attack)
    if not secrets.compare_digest(session_token, form_token):
        return False, "Jeton CSRF invalide"

    return True, "Token valide"
```

### Comment ça bloque l'attaque

```
┌──────────────┐         ┌───────────────┐         ┌──────────────┐
│ Site attaquant│         │  Navigateur   │         │  Serveur     │
│              │         │  victime      │         │  E-Santé     │
└──────┬───────┘         └───────┬───────┘         └──────┬───────┘
       │                         │                        │
       │  Formulaire forgé       │                        │
       │  (SANS csrf_token)      │                        │
       │────────────────────────>│                        │
       │                         │  POST + cookie         │
       │                         │  csrf_token = ???      │
       │                         │───────────────────────>│
       │                         │                        │
       │                         │  ❌ 403 FORBIDDEN      │
       │                         │  "Jeton CSRF manquant" │
       │                         │<───────────────────────│
```

**L'attaquant ne peut pas connaître le token** car :
- Le token est dans le HTML d'une page **d'un autre domaine**
- La **Same-Origin Policy** du navigateur empêche le JS d'un site tiers de lire le contenu d'un autre domaine
- Le token est aléatoire (imprévisible) et change à chaque session

### 5.2 — Vérification Origin / Referer

```python
origin = request.headers.get('Origin', '')
referer = request.headers.get('Referer', '')
allowed = 'http://localhost:5001'

if origin and not origin.startswith(allowed):
    return False, f"Origin non autorisée : {origin}"
```

### 5.3 — Méthode HTTP correcte (POST, pas GET)

```python
# AVANT (vulnérable) : action sensible via GET
@app.route("/doctor/appointments/cancel", methods=["GET"])  # ❌

# APRÈS (corrigé) : action sensible via POST uniquement
@app.route("/doctor/appointments/cancel", methods=["POST"]) # ✅
```

→ Les balises `<img>` ne peuvent plus déclencher l'action car elles n'envoient que des GET.

### 5.4 — Cookie SameSite=Strict

```python
app.config.update(
    SESSION_COOKIE_SAMESITE='Strict',  # Cookie non envoyé cross-site
    SESSION_COOKIE_HTTPONLY=True,       # Inaccessible via JavaScript
)
```

→ Le navigateur **refuse d'envoyer** le cookie de session lors d'une requête provenant d'un domaine tiers.

---

## 6. Comparaison Avant/Après

| Aspect | `vulnerable_api.py` (Port 5000) | `secured_api.py` (Port 5001) |
|--------|--------------------------------|------------------------------|
| Jeton CSRF | ❌ Absent | ✅ Synchronizer Token Pattern |
| Vérification Origin | ❌ Absente | ✅ Origin + Referer |
| Annulation RDV | ⚠️ Via GET | ✅ Via POST uniquement |
| Cookie SameSite | ❌ Non configuré | ✅ `Strict` |
| Cookie HttpOnly | ❌ Non configuré | ✅ Activé |
| Rotation du token | ❌ N/A | ✅ Après login et actions sensibles |
| Clé secrète | ⚠️ Codée en dur | ✅ `os.urandom(32)` |

---

## 7. Guide de déploiement

### Prérequis

- Docker & Docker Compose installés

### Lancement

```bash
cd Projet_e_sante
docker-compose up --build
```

### URLs d'accès

| Service | URL |
|---------|-----|
| Dashboard Streamlit | http://localhost:8501 |
| API Vulnérable (login) | http://localhost:5000 |
| API Sécurisée (login) | http://localhost:5001 |

### Scénario de test — Attaque Patient

1. Ouvrir http://localhost:5000 et se connecter avec `youssef / password123`
2. Dans un **nouvel onglet**, ouvrir `attacker/csrf_attack_password.html`
3. Observer : le formulaire s'auto-soumet → le mot de passe est changé en `hacked123`
4. Vérifier : se déconnecter et tenter de se reconnecter avec `youssef / password123` (échec) puis `youssef / hacked123` (succès)

### Scénario de test — Attaque Médecin

1. Ouvrir http://localhost:5000 et se connecter avec `dr_salma / doctor123`
2. Dans un **nouvel onglet**, ouvrir `attacker/csrf_attack_doctor.html`
3. Observer : les RDV #1, #2, #3 sont annulés par les balises `<img>` et `Image()`

### Scénario de test — Protection

1. Ouvrir http://localhost:5001 et se connecter avec `youssef / password123`
2. Modifier le formulaire d'attaque pour cibler le port `5001`
3. Observer : la requête est rejetée avec **403 Forbidden — Jeton CSRF manquant**

---

> **⚠️ AVERTISSEMENT** : Ce projet est strictement destiné à un usage pédagogique.
> L'utilisation de ces techniques sur des systèmes sans autorisation est illégale.
