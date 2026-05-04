# Manuel de Déploiement
## ESATIC — Système de Gestion des Absences

> **Infrastructure** : Machine Virtuelle Ubuntu 22.04 LTS sur Google Cloud Platform  
> **Stack** : Docker Compose · Nginx · Let's Encrypt (HTTPS)  
> **Domaine** : `esatic-gestion-absences.opak.engineer`  
> **Coût estimé** : ~15 €/mois — couvert par le crédit d'essai gratuit GCP (300 $)

---

## Table des matières

1. [Prérequis](#1-prérequis)
2. [Création du projet Google Cloud](#2-création-du-projet-google-cloud)
3. [Adresse IP statique et pare-feu](#3-adresse-ip-statique-et-pare-feu)
4. [Création de la machine virtuelle](#4-création-de-la-machine-virtuelle)
5. [Connexion SSH et installation de Docker](#5-connexion-ssh-et-installation-de-docker)
6. [Transfert du code source](#6-transfert-du-code-source)
7. [Configuration de l'application](#7-configuration-de-lapplication)
8. [Démarrage et vérification locale](#8-démarrage-et-vérification-locale)
9. [Nginx — Reverse Proxy](#9-nginx--reverse-proxy)
10. [Liaison du domaine (DNS)](#10-liaison-du-domaine-dns)
11. [Certificat HTTPS — Let's Encrypt](#11-certificat-https--lets-encrypt)
12. [Démarrage automatique avec systemd](#12-démarrage-automatique-avec-systemd)
13. [Mises à jour de l'application](#13-mises-à-jour-de-lapplication)
14. [Dépannage](#14-dépannage)
15. [Références](#15-références)

---

## 1. Prérequis

Avant de commencer, assurez-vous de disposer des éléments suivants sur votre poste local :

| Élément | Détail |
|---|---|
| Compte Google Cloud | Avec un moyen de paiement valide (essai gratuit 300 $ disponible) |
| Google Cloud SDK | [Instructions d'installation](https://cloud.google.com/sdk/docs/install) |
| Code source du projet | `Projet_Absences_ESATIC_FINAL/Projet_Absences_ESATIC` accessible localement |
| Nom de domaine | Obtenu via [name.com](https://www.name.com) ou tout autre registrar, avec accès DNS |

---

## 2. Création du projet Google Cloud

### Via la console web

1. Ouvrez la [console Google Cloud](https://console.cloud.google.com) et connectez-vous.
2. Créez un **nouveau projet** (menu en haut à gauche → *Nouveau projet*) :
   - **Nom** : `esatic-gestion-absences`
3. Activez la **facturation** : menu gauche → **Facturation** → associez un compte de facturation.

### Via la ligne de commande

```bash
# Créer le projet
gcloud projects create esatic-gestion-absences --name="ESATIC Absences"

# Lister les comptes de facturation disponibles
gcloud billing accounts list

# Associer la facturation au projet (remplacez XXXXXX par votre ACCOUNT_ID)
gcloud billing projects link esatic-gestion-absences \
    --billing-account=XXXXXX-XXXXXX-XXXXXX

# Définir le projet courant
gcloud config set project esatic-gestion-absences
```

---

## 3. Adresse IP statique et pare-feu

On réserve une adresse IP externe fixe et on ouvre les ports HTTP (80) et HTTPS (443).

```bash
# Réserver une IP statique dans la région europe-west1
gcloud compute addresses create esatic-server-ip --region=europe-west1

# Récupérer et noter l'IP attribuée
gcloud compute addresses describe esatic-server-ip \
    --region=europe-west1 \
    --format='get(address)'

# Créer les règles de pare-feu
gcloud compute firewall-rules create allow-http \
    --allow tcp:80 \
    --target-tags=http-server

gcloud compute firewall-rules create allow-https \
    --allow tcp:443 \
    --target-tags=https-server
```

> **Important** : Notez l'adresse IP retournée. Elle sera utilisée à l'étape DNS (section 10).

---

## 4. Création de la machine virtuelle

Provisionnement d'une instance **e2-small** (2 vCPU, 2 Go RAM, 30 Go disque) sous Ubuntu 22.04 LTS.

```bash
gcloud compute instances create esatic-server \
    --image-family=ubuntu-2204-lts \
    --image-project=ubuntu-os-cloud \
    --machine-type=e2-small \
    --address=esatic-server-ip \
    --tags=http-server,https-server \
    --boot-disk-size=30GB \
    --zone=europe-west1-b
```

> **Note** : La zone (`europe-west1-b`) doit appartenir à la même région que l'IP réservée (`europe-west1`).

---

## 5. Connexion SSH et installation de Docker

### Connexion à la VM

```bash
gcloud compute ssh esatic-server
```

Lors de la **première connexion**, laissez le mot de passe de la clé SSH vide (appuyez deux fois sur Entrée).

### Installation de Docker et Docker Compose

```bash
# Mise à jour du système
sudo apt update && sudo apt upgrade -y

# Installation de Docker
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker $USER

# Installation du plugin Docker Compose (v2)
sudo apt install docker-compose-plugin -y
```

### Prise en compte des permissions

```bash
# Se déconnecter puis se reconnecter pour activer le groupe docker
exit
gcloud compute ssh esatic-server
```

### Vérification

```bash
docker --version
docker compose version
```

---

## 6. Transfert du code source

### Sur votre poste local

```bash
# Se placer dans le dossier parent du projet
cd ~/myProjects/Projet_Absences_ESATIC_FINAL

# Créer une archive du projet
tar -czf esatic-app.tar.gz Projet_Absences_ESATIC

# Transférer l'archive vers la VM
gcloud compute scp esatic-app.tar.gz esatic-server:~/

# Nettoyage local (optionnel)
rm esatic-app.tar.gz
```

### Sur la VM

```bash
# Extraire l'archive
tar -xzf esatic-app.tar.gz

# Se placer dans le répertoire du projet
cd Projet_Absences_ESATIC
```

---

## 7. Configuration de l'application

### 7.1 Variables d'environnement

```bash
cp .env.example .env
nano .env
```

Renseignez les variables suivantes :

```ini
# Clés de sécurité — générer avec : openssl rand -hex 32
SECRET_KEY=<valeur_générée>
JWT_SECRET_KEY=<valeur_générée>

# Base de données
DATABASE_URL=postgresql://esatic:esatic_pass@db:5432/esatic_absences

# Port applicatif
APP_PORT=8080

# Configuration email (Gmail)
MAIL_SERVER=smtp.gmail.com
MAIL_PORT=587
MAIL_USE_TLS=true
MAIL_USERNAME=adresse@gmail.com
MAIL_PASSWORD=<mot_de_passe_application_gmail>
```

> **Mot de passe Gmail** : activez la validation en deux étapes sur votre compte, puis générez un mot de passe d'application depuis [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords).

### 7.2 Isolation du port applicatif

Pour que l'application ne soit accessible qu'en local (via Nginx), modifiez `docker-compose.yml`.

Localisez la ligne `ports:` sous le service `nginx` et remplacez :

```yaml
# Avant
- "${APP_PORT:-8080}:80"

# Après
- "127.0.0.1:${APP_PORT:-8080}:80"
```

Cela restreint l'écoute à l'interface locale uniquement.

---

## 8. Démarrage et vérification locale

### Lancer les conteneurs

```bash
./manage.sh start
```

Cette commande exécute dans l'ordre :

1. Construction des images Docker (backend + frontend)
2. Démarrage du service PostgreSQL
3. Application des migrations de base de données
4. Insertion des données de test (seed)

### Vérifier la réponse locale

```bash
curl -I http://localhost:8080
```

Une réponse `HTTP/1.1 200 OK` confirme que l'application fonctionne correctement.

> À cette étape, l'application n'est **pas encore accessible depuis l'extérieur** — le port 8080 n'est pas ouvert publiquement.

---

## 9. Nginx — Reverse Proxy

Nginx servira de point d'entrée public et acheminera les requêtes HTTPS vers `localhost:8080`.

### 9.1 Installation

```bash
sudo apt update
sudo apt install nginx certbot python3-certbot-nginx -y
```

### 9.2 Configuration du site

Créez le fichier de configuration :

```bash
sudo nano /etc/nginx/sites-available/esatic-app
```

Collez le contenu suivant (adaptez le `server_name` à votre domaine) :

```nginx
server {
    listen 80;
    server_name esatic-gestion-absences.opak.engineer;

    location / {
        proxy_pass         http://127.0.0.1:8080;
        proxy_set_header   Host              $host;
        proxy_set_header   X-Real-IP         $remote_addr;
        proxy_set_header   X-Forwarded-For   $proxy_add_x_forwarded_for;
        proxy_set_header   X-Forwarded-Proto $scheme;
    }
}
```

### 9.3 Activation du site

```bash
# Activer le site
sudo ln -s /etc/nginx/sites-available/esatic-app /etc/nginx/sites-enabled/

# Désactiver le site par défaut
sudo rm -f /etc/nginx/sites-enabled/default

# Tester la configuration
sudo nginx -t

# Recharger Nginx
sudo systemctl reload nginx
```

---

## 10. Liaison du domaine (DNS)

### Récupérer l'IP publique de la VM

```bash
gcloud compute addresses describe esatic-server-ip \
    --region=europe-west1 \
    --format='get(address)'
```

### Créer l'enregistrement DNS

Connectez-vous à l'interface de gestion DNS de votre registrar et ajoutez un **enregistrement A** :

| Champ | Valeur |
|---|---|
| Hôte | `@` (domaine nu) ou un sous-domaine (ex. `absences`) |
| Valeur | Adresse IP récupérée ci-dessus |
| TTL | `300` (ou valeur par défaut) |

### Vérifier la propagation

```bash
# Depuis votre poste local
ping votre-domaine.com
```

> La propagation DNS peut prendre quelques minutes à quelques heures selon le registrar.

---

## 11. Certificat HTTPS — Let's Encrypt

Certbot configure automatiquement Nginx pour activer HTTPS.

```bash
sudo certbot --nginx -d esatic-gestion-absences.opak.engineer
```

Suivez les étapes interactives :

1. Entrez une adresse email valide (pour les alertes de renouvellement).
2. Acceptez les conditions d'utilisation.
3. Choisissez la **redirection automatique HTTP → HTTPS** (recommandé).

### En cas d'erreur

Si Certbot ne trouve pas le bloc `server` correspondant :

```bash
# Option 1 : installation manuelle du certificat
sudo certbot install --cert-name esatic-gestion-absences.opak.engineer

# Option 2 : relancer la configuration complète
sudo certbot --nginx -d esatic-gestion-absences.opak.engineer
```

Le certificat est **renouvelé automatiquement**. Testez l'accès HTTPS dans votre navigateur : `https://esatic-gestion-absences.opak.engineer`

---

## 12. Démarrage automatique avec systemd

Créez un service systemd pour que les conteneurs redémarrent automatiquement avec la VM.

```bash
sudo nano /etc/systemd/system/esatic-app.service
```

Contenu du fichier (adaptez `User` et `WorkingDirectory` à votre environnement) :

```ini
[Unit]
Description=ESATIC Absences — Docker Compose
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/home/opak/Projet_Absences_ESATIC
ExecStart=/usr/bin/docker compose up -d
ExecStop=/usr/bin/docker compose down
User=opak
Group=docker

[Install]
WantedBy=multi-user.target
```

### Activer et démarrer le service

```bash
sudo systemctl enable esatic-app.service
sudo systemctl start esatic-app.service
```

### Vérifier l'état

```bash
sudo systemctl status esatic-app
```

---

## 13. Mises à jour de l'application

### Étape 1 — Préparer et transférer le nouveau code (poste local)

```bash
cd ~/myProjects/Projet_Absences_ESATIC_FINAL
tar -czf esatic-app.tar.gz Projet_Absences_ESATIC
gcloud compute scp esatic-app.tar.gz esatic-server:~/
```

### Étape 2 — Déployer sur la VM

```bash
cd ~/Projet_Absences_ESATIC
docker compose down
tar -xzf ~/esatic-app.tar.gz
docker compose up -d --build
```

Cette séquence arrête les conteneurs, remplace les fichiers source, reconstruit les images si nécessaire, puis redémarre l'ensemble.

> **Bonne pratique** : avant tout déploiement en production, validez toujours vos modifications en local avec `./manage.sh start`.

---

## 14. Dépannage

| Problème | Diagnostic et solution |
|---|---|
| `gcloud` non reconnu | Installez le [Google Cloud SDK](https://cloud.google.com/sdk/docs/install) et vérifiez que le dossier `bin` est dans votre `PATH`. |
| Permission denied sur `gcloud` | Vérifiez vos droits dans la [console IAM](https://console.cloud.google.com/iam-admin/iam). Le compte doit avoir le rôle **Propriétaire** ou **Éditeur**. |
| Impossible de créer la VM | Vérifiez que la zone correspond à la région de l'IP réservée (ex. `europe-west1-b` pour `europe-west1`). |
| Site inaccessible après Nginx | Vérifiez : (1) les règles de pare-feu `allow-http` et `allow-https` ; (2) `sudo systemctl status nginx` ; (3) les liens symboliques dans `/etc/nginx/sites-enabled/`. |
| **502 Bad Gateway** | Les conteneurs Docker ne tournent pas. Vérifiez avec `docker compose ps` et `docker compose logs`. |
| Erreur de base de données | Contrôlez la variable `DATABASE_URL` dans `.env`. Le nom d'hôte doit être `db` (nom du service Docker Compose). |
| Problème d'envoi d'email | Utilisez un **mot de passe d'application** Gmail (pas le mot de passe du compte). La validation en deux étapes doit être active. |
| HTTPS ne fonctionne pas | Relancez `sudo certbot --nginx -d votre-domaine.com`. Vérifiez la résolution DNS avec `ping votre-domaine.com`. |

---

## 15. Références

- [Google Cloud SDK — Documentation officielle](https://cloud.google.com/sdk/docs)
- [Docker Engine — Guide d'installation](https://docs.docker.com/engine/install/)
- [Certbot + Nginx — Documentation](https://certbot.eff.org/instructions?sysconfig=nginx)
- [name.com — Gestion DNS](https://www.name.com)
- **Documentation interne ESATIC** : dossier `docs/` du projet (API, Manuel Utilisateur, etc.)

---

*Document généré pour le projet ESATIC — Gestion des Absences*  
*Infrastructure : Google Cloud Platform · VM Ubuntu 22.04 LTS*
