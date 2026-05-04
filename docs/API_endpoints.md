# Documentation API – ESATIC Absences
## Base URL : `/api/v1`

---

## 🔐 Authentification

| Méthode | Endpoint         | Description               | Auth |
|---------|------------------|---------------------------|------|
| POST    | /auth/login      | Connexion                 | ❌   |
| POST    | /auth/refresh    | Rafraîchir le token       | ✅ Refresh |
| GET     | /auth/me         | Profil de l'utilisateur   | ✅   |
| PUT     | /auth/me         | Changer le mot de passe   | ✅   |

### POST /auth/login
```json
{ "email": "admin@esatic.ci", "password": "Admin@Esatic2024" }
```
**Réponse 200 :**
```json
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "user": { "id": 1, "email": "admin@esatic.ci", "role": "ADMIN" }
}
```

---

## 👑 Admin – Filières `/admin/filieres`

| Méthode | Endpoint              | Description           |
|---------|-----------------------|-----------------------|
| GET     | /admin/filieres       | Liste des filières    |
| POST    | /admin/filieres       | Créer une filière     |
| GET     | /admin/filieres/:id   | Détail d'une filière  |
| PUT     | /admin/filieres/:id   | Modifier              |
| DELETE  | /admin/filieres/:id   | Supprimer             |

**Corps POST/PUT :**
```json
{ "code": "M1-MBDS", "nom": "Master 1 MBDS", "niveau": "Master 1" }
```

---

## 📚 Admin – Matières `/admin/matieres`

| Méthode | Endpoint             | Description          |
|---------|----------------------|----------------------|
| GET     | /admin/matieres      | Liste des matières   |
| POST    | /admin/matieres      | Créer                |
| PUT     | /admin/matieres/:id  | Modifier             |
| DELETE  | /admin/matieres/:id  | Supprimer            |

---

## 👨‍🏫 Admin – Enseignants `/admin/enseignants`

| Méthode | Endpoint                | Description  |
|---------|-------------------------|--------------|
| GET     | /admin/enseignants      | Liste        |
| POST    | /admin/enseignants      | Créer + User |
| PUT     | /admin/enseignants/:id  | Modifier     |
| DELETE  | /admin/enseignants/:id  | Supprimer    |

**Corps POST :**
```json
{
  "nom": "KONAN", "prenoms": "Yves", "email": "ykonan@esatic.ci",
  "specialite": "BDD", "telephone": "+225 07 00 00 00",
  "password": "MonMotDePasse@2024"
}
```

---

## 👩‍🎓 Admin – Étudiants `/admin/etudiants`

| Méthode | Endpoint                              | Description        |
|---------|---------------------------------------|--------------------|
| GET     | /admin/etudiants?filiere_id=X         | Liste (filtrable)  |
| POST    | /admin/etudiants                      | Inscrire + User    |
| PUT     | /admin/etudiants/:id                  | Modifier           |
| DELETE  | /admin/etudiants/:id                  | Supprimer          |
| GET     | /admin/etudiants/:id/parents          | Parents de l'étud. |
| POST    | /admin/etudiants/:id/parents          | Ajouter un parent  |

---

## 📅 Admin – Séances `/admin/seances`

| Méthode | Endpoint             | Description         |
|---------|----------------------|---------------------|
| GET     | /admin/seances       | Liste (filtrable)   |
| POST    | /admin/seances       | Planifier           |
| PUT     | /admin/seances/:id   | Modifier            |
| DELETE  | /admin/seances/:id   | Supprimer           |

**Paramètres GET :** `?filiere_id=1&enseignant_id=2&date=2024-09-01`

---

## 📋 Admin – Absences & Justifications

| Méthode | Endpoint                         | Description                    |
|---------|----------------------------------|--------------------------------|
| GET     | /admin/absences                  | Rapport (multi-filtres)        |
| GET     | /admin/justifications            | Justifs en attente             |
| PUT     | /admin/justifications/:id        | Valider ou refuser             |
| GET     | /admin/dashboard                 | Statistiques globales          |

**PUT /admin/justifications/:id :**
```json
{ "action": "VALIDE", "commentaire": "Justificatif conforme." }
```

---

## 🎓 Enseignant

| Méthode | Endpoint                                  | Description           |
|---------|-------------------------------------------|-----------------------|
| GET     | /enseignant/seances?date=YYYY-MM-DD       | Mes séances           |
| GET     | /enseignant/seances/:id/appel             | Feuille d'appel       |
| POST    | /enseignant/seances/:id/appel             | Soumettre l'appel     |
| PUT     | /enseignant/seances/:id/appel/:etudiant_id| Modifier un statut   |

**POST /enseignant/seances/:id/appel :**
```json
[
  { "etudiant_id": 1, "statut": "PRESENT" },
  { "etudiant_id": 2, "statut": "ABSENT"  },
  { "etudiant_id": 3, "statut": "RETARD"  }
]
```

---

## 🧑‍🎓 Étudiant

| Méthode | Endpoint                              | Description             |
|---------|---------------------------------------|-------------------------|
| GET     | /etudiant/absences                    | Mes absences + stats    |
| POST    | /etudiant/absences/:id/justifier      | Soumettre justification |

**POST /etudiant/absences/:id/justifier** (multipart/form-data) :
- `motif` : texte du motif
- `fichier` : fichier PDF/image (optionnel, max 10 MB)

---

## Codes HTTP utilisés

| Code | Signification              |
|------|----------------------------|
| 200  | OK                         |
| 201  | Créé avec succès           |
| 400  | Mauvaise requête           |
| 401  | Non authentifié            |
| 403  | Accès refusé               |
| 404  | Ressource introuvable      |
| 409  | Conflit (doublon)          |
| 500  | Erreur interne             |
