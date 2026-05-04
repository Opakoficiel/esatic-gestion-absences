#!/usr/bin/env bash
# ================================================================
# ESATIC — GCP Cloud Run initial setup
# Usage: ./deploy/cloudrun/setup.sh YOUR_PROJECT_ID YOUR_REGION
# Example: ./deploy/cloudrun/setup.sh my-project europe-west1
# ================================================================
set -euo pipefail

PROJECT="${1:?Usage: $0 PROJECT_ID REGION}"
REGION="${2:-europe-west1}"
DB_INSTANCE="esatic-db"
DB_NAME="esatic_absences"
DB_USER="esatic"

RED='\033[0;31m'; GREEN='\033[0;32m'; BLUE='\033[0;34m'; NC='\033[0m'
log()  { echo -e "${BLUE}[SETUP]${NC} $1"; }
ok()   { echo -e "${GREEN}[✓]${NC} $1"; }
err()  { echo -e "${RED}[✗]${NC} $1"; exit 1; }

log "Project: $PROJECT | Region: $REGION"
gcloud config set project "$PROJECT"

# Enable APIs
log "Enabling required APIs..."
gcloud services enable \
    run.googleapis.com \
    sqladmin.googleapis.com \
    secretmanager.googleapis.com \
    cloudbuild.googleapis.com \
    containerregistry.googleapis.com
ok "APIs enabled"

# Create Cloud SQL (PostgreSQL 16)
log "Creating Cloud SQL instance (PostgreSQL 16)..."
gcloud sql instances create "$DB_INSTANCE" \
    --database-version=POSTGRES_16 \
    --tier=db-f1-micro \
    --region="$REGION" \
    --storage-type=SSD \
    --storage-size=10GB \
    --backup-start-time=03:00 \
    --availability-type=zonal 2>/dev/null || ok "Instance already exists"

# Create DB and user
DB_PASS=$(openssl rand -base64 24 | tr -dc 'a-zA-Z0-9' | head -c 20)
gcloud sql databases create "$DB_NAME" --instance="$DB_INSTANCE" 2>/dev/null || true
gcloud sql users create "$DB_USER" --instance="$DB_INSTANCE" --password="$DB_PASS" 2>/dev/null || true

CONN_NAME="$PROJECT:$REGION:$DB_INSTANCE"
DB_URL="postgresql://$DB_USER:$DB_PASS@/esatic_absences?host=/cloudsql/$CONN_NAME"

# Store secrets
log "Storing secrets in Secret Manager..."
SECRET_KEY=$(openssl rand -base64 48 | tr -dc 'a-zA-Z0-9' | head -c 48)
JWT_KEY=$(openssl rand -base64 48 | tr -dc 'a-zA-Z0-9' | head -c 48)

echo -n "$DB_URL"    | gcloud secrets create esatic-db-url    --data-file=- 2>/dev/null || \
echo -n "$DB_URL"    | gcloud secrets versions add esatic-db-url --data-file=-
echo -n "$SECRET_KEY"| gcloud secrets create esatic-secret    --data-file=- 2>/dev/null || \
echo -n "$SECRET_KEY"| gcloud secrets versions add esatic-secret --data-file=-
echo -n "$JWT_KEY"   | gcloud secrets create esatic-jwt       --data-file=- 2>/dev/null || \
echo -n "$JWT_KEY"   | gcloud secrets versions add esatic-jwt --data-file=-
ok "Secrets stored"

# Allow Cloud Run SA to access secrets and DB
SA="$PROJECT@appspot.gserviceaccount.com"
for secret in esatic-db-url esatic-secret esatic-jwt; do
    gcloud secrets add-iam-policy-binding "$secret" \
        --member="serviceAccount:$SA" --role="roles/secretmanager.secretAccessor" 2>/dev/null || true
done
gcloud projects add-iam-policy-binding "$PROJECT" \
    --member="serviceAccount:$SA" --role="roles/cloudsql.client" 2>/dev/null || true

ok "IAM configured"
log "Run initial build: gcloud builds submit --config deploy/cloudrun/cloudbuild.yaml ."
echo -e "\n${GREEN}Setup complete!${NC}"
echo "  DB Connection : $CONN_NAME"
echo "  DB URL stored in Secret Manager: esatic-db-url"
