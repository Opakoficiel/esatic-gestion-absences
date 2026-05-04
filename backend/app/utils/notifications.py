"""
Email notification helpers — with graceful fallback and logging.
"""
import logging
from flask import current_app
from flask_mail import Message
from ..extensions import mail

log = logging.getLogger(__name__)


def _send_safe(msg):
    """Send email, catch all errors, log them. Never raises."""
    try:
        mail.send(msg)
        current_app.logger.info(f"Email sent → {msg.recipients}")
        return True
    except Exception as exc:
        current_app.logger.warning(
            f"Email FAILED to {msg.recipients}: {exc!r} "
            f"(configure MAIL_SERVER/MAIL_USERNAME/MAIL_PASSWORD in .env)"
        )
        return False


def send_absence_alert(etudiant, seance, parent_list):
    """Send absence alert to all registered parents/tutors."""
    if not parent_list:
        current_app.logger.info(
            f"No parents for {etudiant.matricule} — alert skipped"
        )
        return

    recipients = [p.email for p in parent_list
                  if p.email and p.email.strip() and "@" in p.email]
    if not recipients:
        current_app.logger.info(
            f"Parents of {etudiant.matricule} have no valid email — alert skipped"
        )
        return

    mat  = seance.matiere.nom  if seance.matiere  else "N/A"
    fil  = etudiant.filiere.nom if etudiant.filiere else "N/A"
    date = seance.date_seance.strftime("%A %d %B %Y")
    hd   = seance.heure_debut.strftime("%H:%M")
    hf   = seance.heure_fin.strftime("%H:%M")

    subject = (
        f"[ESATIC] Absence de {etudiant.nom} {etudiant.prenoms} "
        f"– {seance.date_seance.strftime('%d/%m/%Y')}"
    )
    body = f"""
Cher(e) parent / tuteur,

Nous vous informons que votre enfant / pupille :

  Nom & Prénoms : {etudiant.nom} {etudiant.prenoms}
  Matricule     : {etudiant.matricule}
  Filière       : {fil}

a été enregistré(e) ABSENT(E) lors de la séance suivante :

  Matière  : {mat}
  Date     : {date}
  Horaire  : {hd} – {hf}
  Salle    : {seance.salle or "N/A"}

Si cette absence est justifiée, votre enfant peut soumettre
un justificatif depuis son espace ESATIC dans les 72 heures.

Cordialement,
L'Administration – ESATIC
École Supérieure Africaine des TIC
""".strip()

    _send_safe(Message(subject=subject, recipients=recipients, body=body))


def notify_justification_result(etudiant, presence, accepted: bool):
    """Notify student of justification decision."""
    if not etudiant.user or not etudiant.user.email:
        return

    statut_txt = "ACCEPTÉE ✅" if accepted else "REFUSÉE ❌"
    mat  = presence.seance.matiere.nom if (presence.seance and presence.seance.matiere) else "N/A"
    date = presence.seance.date_seance.strftime("%d/%m/%Y") if presence.seance else "N/A"

    subject = f"[ESATIC] Justification {statut_txt} – {mat}"
    body = f"""
Bonjour {etudiant.prenoms} {etudiant.nom},

Votre demande de justification a été {statut_txt}.

  Matière : {mat}
  Date    : {date}
""".strip()

    if presence.commentaire_admin:
        body += f"\n\nCommentaire : {presence.commentaire_admin}"
    body += "\n\nCordialement,\nL'Administration – ESATIC"

    _send_safe(Message(subject=subject, recipients=[etudiant.user.email], body=body))
