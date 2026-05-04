<template>
  <div class="space-y-6">
    <div class="flex flex-wrap items-center justify-between gap-4 animate-fade-up">
      <div class="flex items-center gap-3"><div>
          <h2 class="font-display text-2xl font-bold" style="color:var(--c-text)">Mes séances</h2>
          <p class="text-sm" style="color:var(--c-text-sub)">Bonjour, {{ auth.displayName }}</p>
        </div>
      </div>
      <div class="flex items-center gap-2">
        <input v-model="filterDate" type="date" class="input-field w-auto text-sm" @change="load" />
        <button @click="filterDate=today; load()" class="btn-secondary text-sm">Aujourd'hui</button>
      </div>
    </div>

    <!-- Summary row -->
    <div v-if="seances.length" class="grid grid-cols-3 gap-4 animate-fade-up d-100">
      <div class="mini-stat" style="border-color: rgba(34,197,94,.3)">
        <span class="mini-stat-val" style="color:#22c55e">{{ done }}</span>
        <span class="mini-stat-lbl">Appels effectués</span>
      </div>
      <div class="mini-stat" style="border-color: rgba(0,123,189,.3)">
        <span class="mini-stat-val" style="color:var(--c-primary)">{{ seances.length }}</span>
        <span class="mini-stat-lbl">Séances totales</span>
      </div>
      <div class="mini-stat" style="border-color: rgba(245,158,11,.3)">
        <span class="mini-stat-val" style="color:#f59e0b">{{ seances.length - done }}</span>
        <span class="mini-stat-lbl">En attente</span>
      </div>
    </div>

    <div v-if="loading" class="space-y-3">
      <div v-for="i in 3" :key="i" class="skeleton h-24 rounded-2xl"></div>
    </div>

    <div v-else-if="!seances.length" class="empty-card animate-scale-in"><p class="text-4xl mb-2">📅</p>
      <p class="font-display font-bold" style="color:var(--c-text)">Aucune séance pour cette date</p>
      <p class="text-sm mt-1" style="color:var(--c-text-sub)">Sélectionnez une autre date ou contactez l'administration.</p>
    </div>

    <div v-else class="space-y-3">
      <div v-for="(s, i) in seances" :key="s.id"
           class="seance-card animate-fade-up" :style="{ animationDelay: i*70+'ms' }">
        <div class="sc-strip" :class="s.appel_verrouille ? 'strip-done' : 'strip-pending'"></div>
        <div class="sc-badge">
          <span class="text-[11px] font-display font-bold" style="color:var(--c-primary)">
            {{ s.matiere?.code?.substring(0,4) }}
          </span>
        </div>
        <div class="flex-1 min-w-0 pl-1">
          <p class="font-display font-bold truncate" style="color:var(--c-text)">{{ s.matiere?.nom }}</p>
          <p class="text-sm mt-0.5" style="color:var(--c-text-sub)">
            {{ fmtDate(s.date_seance) }}
            <span class="mx-1 opacity-40">·</span>
            {{ s.heure_debut?.substring(0,5) }} – {{ s.heure_fin?.substring(0,5) }}
            <span v-if="s.salle" class="mx-1 opacity-40">·</span>
            <span v-if="s.salle">{{ s.salle }}</span>
          </p>
          <p class="text-xs mt-0.5 opacity-60" style="color:var(--c-text-sub)">{{ s.filiere?.nom }}</p>
        </div>
        <div class="flex items-center gap-3 flex-shrink-0">
          <span v-if="s.appel_verrouille" class="badge-valide">✅ Effectué</span>
          <span v-else class="badge-attente">⏳ En attente</span>
          <router-link :to="'/enseignant/appel/' + s.id" class="btn-primary text-sm px-4 py-2">
            {{ s.appel_verrouille ? 'Consulter' : 'Faire appel' }}
          </router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { enseignantApi } from '@/api'

const auth = useAuthStore()
const seances = ref([]), loading = ref(false)
const today = new Date().toISOString().split('T')[0]
const filterDate = ref(today)
const done = computed(() => seances.value.filter(s => s.appel_verrouille).length)
const fmtDate = (d) => d ? new Date(d).toLocaleDateString('fr-FR', { weekday: 'long', day: 'numeric', month: 'long' }) : '—'
const load = async () => {
  loading.value = true
  try {
    const p = filterDate.value ? { date: filterDate.value } : {}
    seances.value = (await enseignantApi.getSeances(p)).data
  } finally { loading.value = false }
}
onMounted(load)
</script>

<style scoped>
.mini-stat {
  background: var(--c-surface); border-radius: 14px; padding: 16px;
  border: 1.5px solid; text-align: center;
  box-shadow: var(--shadow-sm);
}
.mini-stat-val  { display: block; font-family: 'Syne',sans-serif; font-size: 26px; font-weight: 800; }
.mini-stat-lbl  { display: block; font-size: 11px; font-weight: 600; margin-top: 3px; color: var(--c-text-sub); }
.empty-card {
  text-align: center; padding: 60px 24px;
  background: var(--c-surface); border-radius: 20px;
  border: 2px dashed var(--c-border);
}
.seance-card {
  display: flex; align-items: center; gap: 14px;
  background: var(--c-surface); border-radius: 18px; padding: 18px 20px;
  border: 1px solid var(--c-border); box-shadow: var(--shadow);
  transition: all .25s; position: relative; overflow: hidden;
}
.seance-card:hover { transform: translateY(-2px); box-shadow: var(--shadow-lg); }
.sc-strip { position: absolute; left: 0; top: 0; bottom: 0; width: 4px; border-radius: 4px 0 0 4px; }
.strip-done    { background: linear-gradient(180deg,#22c55e,#16a34a); }
.strip-pending { background: linear-gradient(180deg, var(--c-primary), var(--c-primary-l)); }
.sc-badge {
  width: 46px; height: 46px; border-radius: 12px;
  background: var(--c-primary-pale); display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}
</style>
