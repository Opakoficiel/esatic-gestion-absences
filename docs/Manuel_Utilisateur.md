# Manuel Utilisateur — ESATIC Gestion des Absences

## Accès à l'application
URL locale : **http://localhost:8080**  
URL Cloud  : fournie après déploiement GCP

---

## 🌙 Mode sombre / Mode clair
Un bouton ☀️/🌙 est disponible :
- En haut à droite de la **page de connexion**
- Dans la **barre de navigation** en haut (toutes les vues)
- En bas de la **barre latérale** (sidebar)

---

## 👑 ADMINISTRATEUR

### Connexion
Utilisez les identifiants fournis par votre DSI.  
Comptes de démonstration : `admin1@esatic.ci` / `Admin@Esatic2024`

### Tableau de bord
- **Statistiques clés** : étudiants, enseignants, séances, absences, justifications en attente
- **Taux d'absentéisme par filière** : barres de progression animées
- **Accès rapide** : inscrire étudiant, nouvelle séance, voir absences, traiter justifications

### Paramétrage

#### Filières
Menu → Filières → "＋ Nouvelle filière"  
Champs : Code (ex: M1-MBDS), Nom, Niveau  
Les codes doivent être **uniques** et en **majuscules**.

#### Matières
Menu → Matières → "＋ Nouvelle matière"  
Champs : Code, Nom, Crédits, Volume horaire

#### Enseignants
Menu → Enseignants → "＋ Ajouter"  
Un compte utilisateur (email + mot de passe) est créé automatiquement.  
Le mot de passe par défaut est `Esatic@2024` (à changer à la première connexion).

### Inscription des Étudiants
Menu → Étudiants → "＋ Inscrire un étudiant"

**Champs obligatoires :**
- Matricule, Nom, Prénoms, E-mail, Filière
- **Parent/Tuteur** (Nom + Téléphone) — requis pour les alertes SMS/email

**Validation :**
- E-mail : format conventionnel (user@domaine.ci)
- Nom/Prénoms : lettres, accents, tirets uniquement
- Téléphone : format international (+225 07 00 00 00 00)

### Planification des Séances
Menu → Séances → "＋ Nouvelle séance"  
Sélectionnez : Date, Horaire début/fin, Matière, Enseignant, Filière, Salle

### Rapport des Absences
Menu → Absences  
Filtrez par filière, statut, justification.  
**Exportez** en **CSV** ou **PDF** via les boutons en haut à droite.

### Traitement des Justifications
Menu → Justifications  
Chaque demande affiche : nom étudiant, séance, motif, pièce jointe (si fournie).  
- **✅ Valider** : l'absence devient "PRÉSENT", l'étudiant reçoit un email de confirmation
- **❌ Refuser** : l'absence reste "ABSENT", l'étudiant est notifié

---

## 👨‍🏫 ENSEIGNANT

### Connexion
Identifiant email fourni par l'administration. Mot de passe initial : `Esatic@2024`

### Mes Séances
- Liste de vos séances, filtrée par date (aujourd'hui par défaut)
- Indicateur : **⏳ En attente** / **✅ Appel effectué**
- Bouton **"Faire appel"** pour ouvrir la feuille d'appel

### Effectuer un Appel
1. Cliquez **"Faire appel"** sur une séance
2. Pour chaque étudiant, cliquez **✅ Présent** ou **❌ Absent**
3. Utilisez **"Tous présents"** ou **"Tous absents"** pour un marquage rapide
4. Cliquez **"📋 Soumettre l'appel"**

**⏱ Fenêtre de 30 minutes :**
Après soumission, vous avez **30 minutes** pour corriger.  
Un compte à rebours circulaire est affiché.  
À expiration, l'appel est automatiquement verrouillé.  
Le bouton **"🔒 Verrouiller maintenant"** ferme la fenêtre immédiatement.

**📧 Notifications automatiques :** les parents des absents reçoivent un email d'alerte.

### Exporter la Feuille d'Appel
Boutons **⬇ CSV** et **📄 PDF** en haut de la page d'appel.

---

## 📚 ÉTUDIANT

### Connexion
Identifiant fourni par l'administration. Mot de passe initial : `Etud@Esatic2024`

### Tableau de bord
- Résumé : absences, justifications en attente, justifications validées
- Liste des dernières absences avec statut

### Mes Absences
Menu → Mes Absences  
Tableau complet avec date, matière, horaire, statut, état de justification.

### Soumettre une Justification
Pour une absence marquée sans justification :

1. Cliquez **"Justifier"** en face de l'absence
2. Saisissez le **motif** (minimum 10 caractères, obligatoire)
3. Joignez une **pièce justificative** (optionnel mais recommandé) :
   - **📁 Parcourir** : choisir un fichier existant (PDF, JPG, PNG, HEIC)
   - **📷 Prendre une photo** : active la caméra sur mobile/tablette
   - **Glisser-déposer** : déposez le fichier directement dans la zone
   - Taille maximale : 10 MB
4. Cliquez **"Soumettre la justification"**

**Statuts de justification :**
- 🔵 **EN ATTENTE** : soumise, en attente de validation
- ✅ **VALIDÉE** : l'absence est effacée (présent)
- ❌ **REFUSÉE** : l'absence reste, avec commentaire de l'admin

---

## ❓ Questions fréquentes

**Q : Je ne reçois pas les emails de notification ?**  
R : Vérifiez la configuration SMTP dans le fichier `.env` (voir Manuel Déploiement).

**Q : Je ne peux plus modifier un appel ?**  
R : La fenêtre de 30 minutes est expirée ou l'appel a été verrouillé manuellement.

**Q : Le téléchargement PDF ne fonctionne pas ?**  
R : Vérifiez que `fpdf2` est installé (`docker compose exec backend pip show fpdf2`).

**Q : Mot de passe oublié ?**  
R : Contactez l'administrateur pour une réinitialisation.
