<template>
  <div class="space-y-6">
    <!-- Welcome banner -->
    <div class="welcome-card animate-scale-in">
      <div class="flex-1 min-w-0">
        <p class="text-white/60 text-xs font-semibold uppercase tracking-widest mb-1">Bienvenue</p>
        <h2 class="font-display text-2xl font-bold text-white truncate">{{ auth.displayName }}</h2>
        <p class="text-white/55 text-sm mt-1">{{ filiereNom }}</p>
      </div>
      <div class="wc-stats">
        <div class="wc-stat">
          <span class="text-3xl font-display font-bold text-white">{{ data?.stats?.absents || 0 }}</span>
          <span class="text-white/55 text-xs">Absences</span>
        </div>
        <div class="wc-divider"></div>
        <div class="wc-stat">
          <span class="text-3xl font-display font-bold text-white">{{ data?.stats?.justifiees || 0 }}</span>
          <span class="text-white/55 text-xs">Justifiées</span>
        </div>
      </div>
    </div>

    <!-- Stat grid -->
    <div class="grid grid-cols-2 md:grid-cols-4 gap-4" v-if="data">
      <StatCard icon="❌" :value="data.stats.absents"    label="Absences"         color-class="ic-red"   :delay="0" />
      <StatCard icon="⏰" :value="data.stats.retards"    label="Retards"          color-class="ic-amber" :delay="80" />
      <StatCard icon="✅" :value="data.stats.justifiees" label="Justifiées"       color-class="ic-green" :delay="160" />
      <StatCard icon="⏳" :value="data.stats.en_attente" label="En attente"       color-class="ic-blue"  :delay="240" />
    </div>
    <div v-else class="grid grid-cols-4 gap-4">
      <div v-for="i in 4" :key="i" class="skeleton h-28 rounded-2xl"></div>
    </div>

    <!-- Recent absences -->
    <div class="card animate-fade-up d-300">
      <div class="flex items-center justify-between mb-5">
        <div class="flex items-center gap-3"><h3 class="font-display font-bold" style="color:var(--c-text)">Dernières absences</h3>
        </div>
        <router-link to="/etudiant/absences" class="text-sm font-semibold" style="color:var(--c-primary)">Tout voir →</router-link>
      </div>
      <div v-if="!data?.absences?.length" class="empty-state"><p class="font-display font-bold" style="color:var(--c-text-sub)">Aucune absence 🎉</p>
        <p class="text-sm mt-1" style="color:var(--c-text-sub)">Félicitations pour votre assiduité !</p>
      </div>
      <div v-else class="space-y-1.5">
        <div v-for="(a, i) in data.absences.slice(0,6)" :key="a.id"
             class="ab-row animate-fade-up" :style="{animationDelay: i*50+'ms'}">
          <div class="ab-dot" :class="a.statut === 'ABSENT' ? 'dot-r' : 'dot-a'"></div>
          <div class="flex-1 min-w-0">
            <p class="text-sm font-semibold truncate" style="color:var(--c-text)">{{ a.seance?.matiere?.nom }}</p>
            <p class="text-xs" style="color:var(--c-text-sub)">{{ fmt(a.seance?.date_seance) }} · {{ a.seance?.heure_debut?.substring(0,5) }}</p>
          </div>
          <div class="flex gap-1.5 flex-shrink-0">
            <span :class="'badge-' + a.statut.toLowerCase()">{{ a.statut }}</span>
            <span v-if="a.statut_justif !== 'AUCUN'" :class="'badge-' + a.statut_justif.toLowerCase().replace('_','-')">
              {{ a.statut_justif.replace('_',' ') }}
            </span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { etudiantApi } from '@/api'
import StatCard from '@/components/StatCard.vue'

const auth = useAuthStore()
const data = ref(null)
const filiereNom = computed(() => auth.user?.etudiant?.filiere?.nom || '')
const fmt = (d) => d ? new Date(d).toLocaleDateString('fr-FR', { day: 'numeric', month: 'long' }) : '—'
onMounted(async () => { data.value = (await etudiantApi.getAbsences()).data })
</script>

<style scoped>
.welcome-card {
  position: relative; overflow: hidden;
  background: linear-gradient(135deg, #001e33 0%, #004d75 45%, #007bbd 100%);
  border-radius: 22px; padding: 28px;
  display: flex; align-items: center; gap: 20px; flex-wrap: wrap;
  box-shadow: 0 12px 40px rgba(0,123,189,.3);
}


.wc-stats {
  display: flex; align-items: center; gap: 20px; flex-shrink: 0;
  background: rgba(255,255,255,.1); border-radius: 14px; padding: 14px 20px;
  border: 1px solid rgba(255,255,255,.15);
}
.wc-stat { display: flex; flex-direction: column; align-items: center; gap: 2px; }
.wc-divider { width: 1px; height: 36px; background: rgba(255,255,255,.2); }
.empty-state { text-align: center; padding: 40px 20px; }
.ab-row {
  display: flex; align-items: center; gap: 12px;
  padding: 10px 12px; border-radius: 12px; transition: background .15s;
}
.ab-row:hover { background: var(--c-primary-pale); }
.ab-dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }
.dot-r { background: #ef4444; box-shadow: 0 0 0 3px rgba(239,68,68,.15); }
.dot-a { background: #f59e0b; box-shadow: 0 0 0 3px rgba(245,158,11,.15); }
</style>
