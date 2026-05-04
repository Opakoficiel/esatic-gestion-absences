"""
Centralised validation helpers — used in all API resources.
"""
import re

EMAIL_RE     = re.compile(r'^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$')
PHONE_RE     = re.compile(r'^\+?[\d\s\-\(\)]{7,20}$')
NAME_RE      = re.compile(r"^[a-zA-ZÀ-ÿ\s'\-]{2,100}$")
MATRICULE_RE = re.compile(r'^[A-Z0-9\-]{4,20}$')
CODE_RE      = re.compile(r'^[A-Z0-9\-_]{2,20}$')


def _e(field, msg):
    return {field: [msg]}


def validate_email(value, field="email"):
    if not value or not value.strip():
        return _e(field, "L'adresse e-mail est obligatoire.")
    if not EMAIL_RE.match(value.strip()):
        return _e(field, "Format d'e-mail invalide (ex: user@domaine.ci).")
    return None


def validate_name(value, field, label="Ce champ"):
    if not value or not str(value).strip():
        return _e(field, f"{label} est obligatoire.")
    if len(str(value).strip()) < 2:
        return _e(field, f"{label} doit contenir au moins 2 caractères.")
    if not NAME_RE.match(str(value).strip()):
        return _e(field, f"{label} ne doit contenir que des lettres, espaces, tirets ou apostrophes.")
    return None


def validate_phone(value, field="telephone", required=False):
    if not value or not str(value).strip():
        if required:
            return _e(field, "Le numéro de téléphone est obligatoire.")
        return None
    if not PHONE_RE.match(str(value).strip()):
        return _e(field, "Format de téléphone invalide (ex: +225 07 00 00 00 00).")
    return None


def validate_matricule(value, field="matricule"):
    if not value or not str(value).strip():
        return _e(field, "Le matricule est obligatoire.")
    v = str(value).strip().upper()
    if len(v) < 4 or len(v) > 20:
        return _e(field, "Le matricule doit contenir entre 4 et 20 caractères.")
    return None


def validate_code(value, field, label="Le code"):
    if not value or not str(value).strip():
        return _e(field, f"{label} est obligatoire.")
    v = str(value).strip().upper()
    if not CODE_RE.match(v):
        return _e(field, f"{label} doit contenir uniquement des lettres majuscules, chiffres, tirets (2-20 car.).")
    return None


def validate_required(value, field, label="Ce champ"):
    if value is None or str(value).strip() == '':
        return _e(field, f"{label} est obligatoire.")
    return None


def collect_errors(*results):
    """Merge multiple validation results into one dict."""
    errors = {}
    for r in results:
        if r:
            errors.update(r)
    return errors if errors else None
