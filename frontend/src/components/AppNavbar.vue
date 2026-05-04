<template>
  <header class="app-navbar">
    <!-- Left: title + date -->
    <div class="flex items-center gap-3 min-w-0">
      <h2 class="font-display font-bold text-base sm:text-lg leading-tight truncate" style="color:var(--c-text)">
        {{ pageTitle }}
      </h2>
      <span class="date-pill hidden sm:inline-flex">{{ today }}</span>
    </div>

    <!-- Right: logo + theme + user -->
    <div class="flex items-center gap-2 flex-shrink-0">

      <!-- LOGO — top-right, natural colours, visible in both modes -->
      <div class="navbar-logo-wrap">
        <img src="/esatic-logo.jpg"
             alt="ESATIC"
             class="navbar-logo" />
      </div>

      <!-- Theme toggle -->
      <button @click="themeStore.toggle()" class="icon-btn" :title="isDark ? 'Mode clair' : 'Mode sombre'">
        {{ isDark ? '☀️' : '🌙' }}
      </button>

      <!-- User chip -->
      <div class="user-chip">
        <div class="uc-ava">{{ initials }}</div>
        <div class="hidden sm:block">
          <p class="text-xs font-semibold leading-tight truncate max-w-[120px]" style="color:var(--c-text)">
            {{ auth.displayName }}
          </p>
          <span class="role-tag" :class="roleClass">{{ auth.role }}</span>
        </div>
      </div>
    </div>
  </header>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useThemeStore } from '@/stores/theme'

const auth = useAuthStore(), themeStore = useThemeStore()
const isDark = computed(() => themeStore.isDark)
const route  = useRoute()

const titleMap = {
  '/admin/dashboard':      'Tableau de bord',
  '/admin/filieres':       'Gestion des Filières',
  '/admin/matieres':       'Gestion des Matières',
  '/admin/enseignants':    'Gestion des Enseignants',
  '/admin/etudiants':      'Gestion des Étudiants',
  '/admin/seances':        'Gestion des Séances',
  '/admin/absences':       'Rapport des Absences',
  '/admin/justifications': 'Validation des Justifications',
  '/enseignant/dashboard': 'Mes Séances',
  '/etudiant/dashboard':   'Tableau de bord',
  '/etudiant/absences':    'Mes Absences',
}
const pageTitle = computed(() => {
  if (route.path.startsWith('/enseignant/appel')) return 'Appel en ligne'
  return titleMap[route.path] || 'ESATIC'
})
const today = computed(() =>
  new Date().toLocaleDateString('fr-FR', { weekday:'long', day:'numeric', month:'long', year:'numeric' })
)
const initials  = computed(() => (auth.displayName || 'U').charAt(0).toUpperCase())
const roleClass = computed(() => ({
  'r-admin': auth.isAdmin, 'r-ens': auth.isEnseignant, 'r-etud': auth.isEtudiant
}))
</script>

<style scoped>
.app-navbar {
  height: 62px; padding: 0 16px 0 22px;
  display: flex; align-items: center; justify-content: space-between; gap: 12px;
  background: var(--c-surface);
  border-bottom: 1px solid var(--c-border);
  box-shadow: 0 1px 0 var(--c-border-soft), 0 2px 16px rgba(0,100,160,.06);
  position: sticky; top: 0; z-index: 40;
  transition: background .3s, border-color .3s;
}

/* ── Logo wrapper — white card so logo is always visible in both modes ── */
.navbar-logo-wrap {
  background: #ffffff;
  border-radius: 8px;
  padding: 4px 10px;
  border: 1px solid rgba(0,123,189,.15);
  box-shadow: 0 1px 6px rgba(0,0,0,.08);
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
  transition: box-shadow .2s;
}
.navbar-logo-wrap:hover { box-shadow: 0 2px 12px rgba(0,123,189,.2); }

.navbar-logo {
  height: 28px;
  width: auto;
  max-width: 120px;
  object-fit: contain;
  display: block;
}

.date-pill {
  font-size: 11px; font-weight: 500; color: var(--c-text-muted);
  background: var(--c-primary-pale); padding: 3px 10px;
  border-radius: 99px; border: 1px solid var(--c-border);
  white-space: nowrap;
}
.icon-btn {
  width: 36px; height: 36px; border-radius: 10px; border: none; cursor: pointer;
  background: var(--c-primary-pale); font-size: 16px;
  display: flex; align-items: center; justify-content: center;
  transition: all .2s; flex-shrink: 0;
}
.icon-btn:hover { background: var(--c-primary-soft); transform: scale(1.08); }

.user-chip {
  display: flex; align-items: center; gap: 8px;
  padding: 4px 10px 4px 5px;
  background: var(--c-primary-pale);
  border: 1.5px solid var(--c-border); border-radius: 12px;
  flex-shrink: 0;
}
.uc-ava {
  width: 28px; height: 28px; border-radius: 8px;
  background: linear-gradient(135deg, #007bbd, #00c2e0);
  display: flex; align-items: center; justify-content: center;
  color: white; font-size: 11px; font-weight: 800;
  box-shadow: 0 2px 8px rgba(0,123,189,.38); flex-shrink: 0;
}
.role-tag {
  font-size: 9.5px; font-weight: 800; padding: 1px 7px;
  border-radius: 99px; text-transform: uppercase; letter-spacing: .06em;
}
.r-admin { background: #ede9fe; color: #7c3aed; }
.r-ens   { background: #e0f2fe; color: #0369a1; }
.r-etud  { background: #dcfce7; color: #15803d; }

@media (max-width: 640px) {
  .navbar-logo { max-width: 80px; height: 22px; }
  .app-navbar  { padding: 0 10px 0 14px; gap: 8px; }
}
</style>
