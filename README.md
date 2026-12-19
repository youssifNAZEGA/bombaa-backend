# BOMBAA — Backend E-Commerce

API REST back-end de la plateforme e-commerce **BOMBAA**, construite avec **Django 5.2**, **Django REST Framework** et **PostgreSQL**.

Elle couvre l'ensemble du domaine d'une boutique en ligne : catalogue, panier, commandes, paiements (PayDunya), expéditions, stocks, promotions, avis, retours/remboursements, support client, notifications et audit.

---

## 📋 Sommaire

- [Présentation](#présentation)
- [Stack technique](#stack-technique)
- [Architecture par application](#architecture-par-application)
- [Prérequis](#prérequis)
- [Installation & démarrage rapide](#installation--démarrage-rapide)
- [Variables d'environnement](#variables-denvironnement)
- [Authentification & sécurité](#authentification--sécurité)
- [Endpoints API principaux](#endpoints-api-principaux)
- [Commandes utiles](#commandes-utiles)
- [Bonnes pratiques & déploiement](#bonnes-pratiques--déploiement)
- [Licence](#licence)

---

## 🛍 Présentation

**BOMBAA** est le back-end headless d'un site e-commerce. Il expose une API REST consommable par un front web/mobile et par un tableau de bord d'administration.

Fonctionnalités principales :

| Domaine | Fonctionnalités |
|---------|-----------------|
| **Comptes** | Utilisateurs authentifiés par email, rôles et permissions granulaires |
| **Adresses** | Gestion des adresses clients (défaut, livraison, facturation) |
| **Catalogue** | Produits, variantes (SKU), catégories, marques, attributs, images |
| **Géographie** | Pays, devises, taux de change, conversion multi-devises (base XOF) |
| **Stock** | Stock par variante, mouvements (entrée/sortie/ajustement), seuils |
| **Panier** | Panier utilisateur, application de coupons |
| **Wishlist** | Listes de souhaits |
| **Commandes** | Commandes, lignes, adresse figée, statuts de suivi |
| **Paiements** | Moyens de paiement, paiements, transactions, webhooks PayDunya |
| **Expédition** | Zones, méthodes, tarifs par poids, bons de livraison et suivi |
| **Promotions** | Promotions automatiques et codes de réduction (coupons) |
| **Avis** | Avis produits avec modération (en attente / approuvé / rejeté) |
| **Retours** | Demandes de retour et remboursements (moyens variés) |
| **Support** | Tickets, messages, événements, FAQ, affectation aux agents |
| **Notifications** | Notifications multi-canaux (in-app, push, email, SMS) |
| **Audit** | Journal des actions (création, modification, suppression, statut…) |
| **Dashboard** | Vues et services d'administration / statistiques |

---

## ⚙️ Stack technique

- **Langage** : Python 3
- **Framework** : Django 5.2.17
- **API** : Django REST Framework 3.18 + django-filter 26
- **Base de données** : PostgreSQL (via `psycopg` / `psycopg-binary`)
- **Authentification** : JWT (`djangorestframework_simplejwt`) avec rotation des refresh tokens et blacklist
- **CORS** : `django-cors-headers`
- **Variables d'environnement** : `python-dotenv`
- **Paiement tiers** : PayDunya (modes test / live)
- **Serveur WSGI/ASGI** : inclus avec Django

---

## 🏗 Architecture par application

Toutes les applications Django se trouvent sous `apps/` :

```
apps/
├── accounts      # Utilisateurs, rôles, permissions (User = email-based)
├── addresses     # Adresses clients
├── audit         # Journal d'audit des actions métier
├── cart          # Panier d'achat (+ coupon)
├── catalog       # Produits, variantes, catégories, marques, attributs, images
├── dashboard     # Vues et services d'administration
├── geography     # Pays, devises, taux de change
├── notifications # Notifications multi-canaux + préférences
├── orders        # Commandes, lignes, adresses figées, statuts
├── payments      # Moyens de paiement, paiements, transactions (PayDunya)
├── promotions    # Promotions automatiques + coupons de réduction
├── reviews       # Avis produits avec modération
├── returns       # Demandes de retour et remboursements
├── shipping      # Zones, méthodes, tarifs d'expédition, livraisons
├── stocks        # Stock par variante et mouvements
├── support       # Tickets, messages, événements, FAQ
└── wishlist      # Listes de souhaits
```

Le projet Django se trouve dans `config/` (`settings.py`, `urls.py`, `wsgi.py`, `asgi.py`, `pagination.py`).

---

## 📦 Prérequis

- Python 3.10+
- PostgreSQL serveur accessible
- `pip` et `venv` (ou un équivalent)

---

## 🚀 Installation & démarrage rapide

### 1. Cloner le dépôt

```bash
git clone <url-du-depot>
cd bombaa-backend
```

### 2. Créer et activer l'environnement virtuel

```bash
python -m venv venv
source venv/bin/activate      # Linux / macOS
# ou : venv\Scripts\activate  # Windows
```

### 3. Installer les dépendances

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configurer les variables d'environnement

Copiez le fichier exemple :

```bash
cp .env.example .env
```

Puis adaptez les valeurs dans `.env` (notamment la base de données et les clés PayDunya).

### 5. Appliquer les migrations

```bash
python manage.py migrate
```

### 6. Créer un super-utilisateur

```bash
python manage.py createsuperuser
```

### 7. Lancer le serveur de développement

```bash
python manage.py runserver
```

L'API est alors accessible sur `http://127.0.0.1:8000/` et l'administration Django sur `http://127.0.0.1:8000/admin/`.

---

## 🔐 Variables d'environnement

Le fichier `.env.example` fournit la liste complète. Voici les principales :

| Variable | Description | Exemple |
|----------|-------------|---------|
| `DJANGO_SECRET_KEY` | Clé secrète Django | `change-me-in-production` |
| `DJANGO_DEBUG` | Mode debug | `True` |
| `DJANGO_ALLOWED_HOSTS` | Hôtes autorisés | `localhost,127.0.0.1` |
| `DB_NAME` / `DB_USER` / `DB_PASSWORD` | Base PostgreSQL | `bombaa_dev` / `bombaa_user` / `...` |
| `DB_HOST` / `DB_PORT` | Hôte et port DB | `localhost` / `5432` |
| `CORS_ALLOWED_ORIGINS` | Origines CORS autorisées | `http://localhost:3000,http://localhost:5173` |
| `PAYDUNYA_MODE` | `test` ou `live` | `test` |
| `PAYDUNYA_*` | Clés et URLs PayDunya | voir `.env.example` |

> ⚠️ Le fichier `.env` est ignoré par Git et ne doit **jamais** être commité.

---

## 🔑 Authentification & sécurité

- Le modèle utilisateur personnalisé (`accounts.User`) s'authentifie par **email** (pas de username).
- L'API utilise l'authentification **JWT** (`Bearer <access_token>`).
- Par défaut, les endpoints requièrent un utilisateur authentifié (`IsAuthenticated`).
- Durée de vie : access token 30 min, refresh token 7 jours.
- Rotation des refresh tokens et blacklist activées (`token_blacklist`).
- CORS configuré pour les origines du front.

Exemple d'appel authentifié :

```bash
curl -H "Authorization: Bearer <ACCESS_TOKEN>" \
     http://127.0.0.1:8000/api/orders/
```

---

## 🌐 Endpoints API principaux

Toutes les routes sont préfixées par `/api/` (sauf `/api/accounts/` et `/api/support/` qui gardent leur préfixe spécifique).

| Domaine | Préfixe | Ressources principales |
|---------|---------|------------------------|
| Comptes | `/api/accounts/` | authentification, utilisateurs, rôles, permissions |
| Géographie | `/api/` | pays, devises |
| Adresses | `/api/` | adresses clients |
| Catalogue | `/api/` | catégories, marques, produits, variantes, attributs |
| Stocks | `/api/` | stocks, mouvements |
| Panier | `/api/` | panier, articles du panier |
| Wishlist | `/api/` | listes de souhaits, articles |
| Commandes | `/api/` | commandes, lignes de commande |
| Paiements | `/api/` | moyens de paiement, paiements, transactions, webhooks PayDunya |
| Expédition | `/api/` | zones, méthodes, tarifs, livraisons |
| Notifications | `/api/` | notifications, préférences |
| Dashboard | `/api/` | vues d'administration |
| Audit | `/api/` | journaux d'audit |
| Promotions | `/api/` | promotions, coupons |
| Avis | `/api/` | avis produits, images d'avis |
| Support | `/api/support/` | FAQ, tickets, messages, événements |
| Retours | `/api/` | demandes de retour, articles de retour, remboursements |

Consultez `config/urls.py` et les fichiers `urls.py` de chaque application pour la liste exacte des routes.

---

## 🛠 Commandes utiles

```bash
# Appliquer les migrations
python manage.py migrate

# Créer de nouvelles migrations après un changement de modèle
python manage.py makemigrations

# Créer un super-utilisateur
python manage.py createsuperuser

# Lancer le serveur de développement
python manage.py runserver

# Lancer les tests
python manage.py test

# Ouvrir le shell Django
python manage.py shell

# Collecter les fichiers statiques (production)
python manage.py collectstatic
```

---

## 🚀 Bonnes pratiques & déploiement

1. **Production** : définissez `DJANGO_DEBUG=False`, utilisez une `SECRET_KEY` forte et restreignez `DJANGO_ALLOWED_HOSTS`.
2. **Base de données** : utilisez PostgreSQL en production (configuré par défaut dans `settings.py`).
3. **Paiements** : commencez avec `PAYDUNYA_MODE=test` (sandbox) avant de passer en `live`.
4. **Statique/Média** : en production, servez `STATIC_ROOT` et `MEDIA_ROOT` via un serveur web ou un stockage objet (S3, etc.).
5. **HTTPS** : forcez HTTPS et utilisez des cookies sécurisés pour les tokens en production.
6. **Sauvegarde** : prévoyez des sauvegardes régulières de la base PostgreSQL.

---

## 📄 Licence

Projet interne BOMBAA. Tous droits réservés.
