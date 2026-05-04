#!/usr/bin/env bash
# =============================================================================
# manage.sh — Script de gestion ESATIC Absences
# Usage : ./manage.sh [commande]
# =============================================================================
set -euo pipefail

COMPOSE="docker compose"
RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'
BLUE='\033[0;34m'; BOLD='\033[1m'; NC='\033[0m'

log()  { echo -e "${BLUE}[ESATIC]${NC} $1"; }
ok()   { echo -e "${GREEN}[✓]${NC} $1"; }
warn() { echo -e "${YELLOW}[!]${NC} $1"; }
err()  { echo -e "${RED}[✗]${NC} $1"; exit 1; }

help() {
cat <<EOF
${BOLD}ESATIC – Gestion des Absences${NC}

Commandes disponibles :
  ${GREEN}start${NC}         Démarre tous les services (build si nécessaire)
  ${GREEN}stop${NC}          Arrête tous les services
  ${GREEN}restart${NC}       Redémarre tous les services
  ${GREEN}rebuild${NC}       Reconstruit les images et redémarre
  ${GREEN}logs${NC}          Affiche les logs en temps réel
  ${GREEN}logs-back${NC}     Logs du backend uniquement
  ${GREEN}logs-front${NC}    Logs du frontend uniquement
  ${GREEN}status${NC}        Statut des conteneurs
  ${GREEN}db-shell${NC}      Ouvre un shell PostgreSQL
  ${GREEN}back-shell${NC}    Ouvre un shell dans le backend
  ${GREEN}seed${NC}          (Re)initialise les données de démonstration
  ${GREEN}backup${NC}        Sauvegarde la base de données
  ${GREEN}restore FILE${NC}  Restaure la base depuis une sauvegarde
  ${GREEN}reset${NC}         Supprime TOUT (volumes compris) et repart à zéro
  ${GREEN}health${NC}        Vérifie la santé des services
EOF
}

check_env() {
  if [ ! -f .env ]; then
    warn ".env introuvable – copie depuis .env.example…"
    cp .env.example .env
    warn "Veuillez éditer .env avec vos vraies valeurs."
  fi
}

start() {
  check_env
  log "Démarrage des services…"
  $COMPOSE up -d --build
  ok "Services démarrés. Application disponible sur http://localhost:${APP_PORT:-8080}"
}

stop() { log "Arrêt des services…"; $COMPOSE down; ok "Services arrêtés."; }

restart() { stop; start; }

rebuild() {
  log "Reconstruction des images…"
  $COMPOSE down
  $COMPOSE build --no-cache
  $COMPOSE up -d
  ok "Rebuild terminé."
}

logs()       { $COMPOSE logs -f --tail=100; }
logs_back()  { $COMPOSE logs -f --tail=100 backend; }
logs_front() { $COMPOSE logs -f --tail=100 frontend; }
status()     { $COMPOSE ps; }
db_shell()   { $COMPOSE exec db psql -U esatic -d esatic_absences; }
back_shell() { $COMPOSE exec backend bash; }

seed() {
  log "Exécution du script de seed…"
  $COMPOSE exec backend python seed.py
  ok "Seed terminé."
}

backup() {
  FILENAME="backup_esatic_$(date +%Y%m%d_%H%M%S).sql"
  log "Sauvegarde vers $FILENAME…"
  $COMPOSE exec -T db pg_dump -U esatic esatic_absences > "$FILENAME"
  ok "Sauvegarde créée : $FILENAME"
}

restore() {
  [ -z "${1:-}" ] && err "Spécifiez le fichier de sauvegarde : ./manage.sh restore backup.sql"
  log "Restauration depuis $1…"
  $COMPOSE exec -T db psql -U esatic esatic_absences < "$1"
  ok "Restauration terminée."
}

reset() {
  warn "⚠️  Cette opération supprime TOUTES les données (volumes PostgreSQL et uploads)."
  read -p "Confirmez en tapant 'CONFIRMER' : " answer
  [ "$answer" != "CONFIRMER" ] && err "Annulé."
  $COMPOSE down -v
  ok "Volumes supprimés."
  start
}

health() {
  log "Vérification de la santé des services…"
  echo ""
  for svc in db backend frontend nginx; do
    status=$($COMPOSE ps --status running -q "$svc" 2>/dev/null | head -1)
    if [ -n "$status" ]; then
      ok "$svc : ${GREEN}running${NC}"
    else
      warn "$svc : ${RED}not running${NC}"
    fi
  done
  echo ""
  log "Test de l'API backend…"
  if curl -sf http://localhost/api/v1/auth/me -H "Authorization: Bearer test" > /dev/null 2>&1; then
    ok "API accessible"
  elif curl -sf http://localhost > /dev/null 2>&1; then
    ok "Frontend accessible"
  else
    warn "Service non accessible sur http://localhost:${APP_PORT:-8080}"
  fi
}

case "${1:-help}" in
  start)        start           ;;
  stop)         stop            ;;
  restart)      restart         ;;
  rebuild)      rebuild         ;;
  logs)         logs            ;;
  logs-back)    logs_back       ;;
  logs-front)   logs_front      ;;
  status)       status          ;;
  db-shell)     db_shell        ;;
  back-shell)   back_shell      ;;
  seed)         seed            ;;
  backup)       backup          ;;
  restore)      restore "${2:-}";;
  reset)        reset           ;;
  health)       health          ;;
  help|--help|-h) help          ;;
  *) err "Commande inconnue : $1. Utilisez './manage.sh help'" ;;
esac
