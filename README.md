# ESATIC – Système de Gestion des Absences

> Application web fullstack pour la gestion automatisée des présences, absences
> et justificatifs à l'**École Supérieure Africaine des TIC (ESATIC)**.

---

## 🏗 Stack Technique

| Couche       | Technologie                                |
|--------------|--------------------------------------------|
| Backend      | Python 3.12 · Flask 3 · Flask-RESTful · SQLAlchemy · JWT |
| Frontend     | Vue.js 3 (Composition API) · Vite · Tailwind CSS |
| Base de données | PostgreSQL 16                           |
| Infrastructure | Docker · Docker Compose · Nginx         |
| Notifications | Flask-Mail (SMTP)                         |

---

## 📋 Prérequis

- Docker ≥ 24.0 et Docker Compose v2
- Git

---

## 🚀 Démarrage rapide

```bash
# 1. Cloner le projet
git clone <repo> && cd Projet_Absences_ESATIC

# 2. Configurer l'environnement
cp .env.example .env
# → Éditer .env avec vos valeurs (SMTP, secrets…)

# 3. Démarrer
./manage.sh start

# 4. Accéder à l'application
open http://localhost:8080
```

### Comptes de démonstration

| Rôle        | Email                  | Mot de passe     |
|-------------|------------------------|------------------|
| Admin       | admin@esatic.ci        | Admin@Esatic2024 |
| Enseignant  | prof1@esatic.ci        | Prof@Esatic2024  |
| Étudiant    | etud1@esatic.ci        | Etud@Esatic2024  |

---

## 📁 Arborescence du projet

```
Projet_Absences_ESATIC/
├── backend/               # API Flask
│   ├── app/
│   │   ├── api/v1/        # Ressources RESTful (auth, admin, enseignant, etudiant)
│   │   ├── models/        # Modèles SQLAlchemy
│   │   ├── schemas/       # Schémas Marshmallow
│   │   └── utils/         # Notifications email
│   ├── config.py
│   ├── seed.py            # Données initiales
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/              # Application Vue 3
│   ├── src/
│   │   ├── views/         # Vues par rôle (admin, enseignant, etudiant)
│   │   ├── components/    # Composants réutilisables
│   │   ├── stores/        # Pinia (auth)
│   │   ├── router/        # Vue Router
│   │   └── api/           # Client Axios
│   └── Dockerfile
├── nginx/                 # Reverse proxy
│   └── nginx.conf
├── docker-compose.yml
├── manage.sh              # Script de gestion
├── .env.example
└── docs/                  # Documentation complète
```

---

## 🛠 Gestion avec manage.sh

```bash
./manage.sh start         # Démarrer les services
./manage.sh stop          # Arrêter
./manage.sh restart       # Redémarrer
./manage.sh rebuild       # Reconstruire les images
./manage.sh logs          # Logs temps réel
./manage.sh status        # Statut des conteneurs
./manage.sh backup        # Sauvegarder la BDD
./manage.sh restore f.sql # Restaurer
./manage.sh reset         # ⚠️ Tout supprimer
./manage.sh health        # Vérifier la santé
./manage.sh seed          # Réinitialiser les données
```

---

## 🔑 Rôles et Permissions

| Rôle       | Capacités                                                                 |
|------------|---------------------------------------------------------------------------|
| ADMIN      | CRUD complet, inscriptions, validation justifications, dashboard stats    |
| ENSEIGNANT | Consulter ses séances, effectuer l'appel (toggle P/A/R), verrouiller      |
| ETUDIANT   | Voir ses absences, soumettre justificatifs, suivre statut                  |
| Parent     | Passif – reçoit des alertes email automatiques                            |

---

## ⚙️ Variables d'environnement

Voir `.env.example` pour la liste complète.  
Les variables critiques en production :

```env
SECRET_KEY=<32+ caractères aléatoires>
JWT_SECRET_KEY=<32+ caractères aléatoires>
MAIL_USERNAME=votre-smtp@exemple.com
MAIL_PASSWORD=votre-mot-de-passe-smtp
```
