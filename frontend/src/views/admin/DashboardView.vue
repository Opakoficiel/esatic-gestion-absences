<template>
  <div class="space-y-6">
    <!-- Header with logo -->
    <div class="dash-header animate-fade-up">
      <div>
        <h2 class="font-display text-2xl font-bold" style="color:var(--c-text)">Tableau de bord</h2>
        <p class="text-sm mt-1" style="color:var(--c-text-sub)">Vue d'ensemble du système ESATIC</p>
      </div></div>

    <!-- Stat cards -->
    <div class="grid grid-cols-2 xl:grid-cols-5 gap-4">
      <template v-if="stats">
        <StatCard icon="👩‍🎓" :value="stats.total_etudiants"   label="Étudiants"          color-class="ic-blue"   :delay="0" />
        <StatCard icon="👨‍🏫" :value="stats.total_enseignants" label="Enseignants"         color-class="ic-purple" :delay="80" />
        <StatCard icon="📅" :value="stats.total_seances"     label="Séances"             color-class="ic-teal"   :delay="160" />
        <StatCard icon="❌" :value="stats.total_absences"    label="Absences"            color-class="ic-red"    :delay="240" />
        <StatCard icon="⏳" :value="stats.justif_en_attente" label="Justif. en attente"  color-class="ic-amber"  :delay="320" />
      </template>
      <template v-else>
        <div v-for="i in 5" :key="i" class="skeleton h-32 rounded-2xl"></div>
      </template>
    </div>

    <!-- Charts + Quick access -->
    <div class="grid grid-cols-1 lg:grid-cols-3 gap-5">

      <!-- Absenteeism bars -->
      <div class="lg:col-span-2 card animate-fade-up d-300">
        <div class="flex items-center justify-between mb-5">
          <h3 class="font-display font-bold" style="color:var(--c-text)">Taux d'absentéisme par filière</h3></div>
        <div v-if="stats" class="space-y-5">
          <div v-for="(f, i) in stats.taux_par_filiere" :key="f.filiere" class="animate-fade-up" :style="{animationDelay: (i*60)+'ms'}">
            <div class="flex justify-between items-end mb-1.5">
              <span class="text-sm font-medium truncate flex-1 pr-4" style="color:var(--c-text)">{{ f.filiere }}</span>
              <span class="text-sm font-bold tabular-nums" style="color:var(--c-primary)">{{ f.taux }}%</span>
            </div>
            <div class="prog-track">
              <div class="prog-fill" :style="{ width: f.taux + '%', animationDelay: (i*80+300)+'ms' }"></div>
            </div>
            <div class="flex justify-between text-xs mt-1" style="color:var(--c-text-sub)">
              <span>{{ f.absences }} absences</span><span>sur {{ f.total }} présences</span>
            </div>
          </div>
        </div>
        <div v-else class="space-y-4">
          <div v-for="i in 4" :key="i" class="skeleton h-10 rounded-lg"></div>
        </div>
      </div>

      <!-- Quick links -->
      <div class="card animate-fade-up d-400">
        <div class="flex items-center gap-2 mb-5"><h3 class="font-display font-bold" style="color:var(--c-text)">Accès rapide</h3>
        </div>
        <div class="grid grid-cols-2 gap-2.5">
          <router-link v-for="(lnk, i) in quickLinks" :key="lnk.to" :to="lnk.to"
                       class="ql animate-fade-up" :style="{animationDelay:(i*60+400)+'ms'}">
            <span class="text-2xl">{{ lnk.icon }}</span>
            <span class="text-xs font-semibold text-center leading-snug" style="color:var(--c-text)">{{ lnk.label }}</span>
          </router-link>
        </div>
        <div class="mt-5 pt-4 text-center" style="border-top: 1px solid var(--c-border)"><p class="text-[10px] uppercase tracking-widest font-semibold" style="color:var(--c-text-sub)">École Sup. Africaine des TIC</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { adminApi } from '@/api'
import StatCard from '@/components/StatCard.vue'

const stats = ref(null)
const quickLinks = [
  { to: '/admin/etudiants',      icon: '👩‍🎓', label: 'Inscrire étudiant' },
  { to: '/admin/seances',        icon: '📅', label: 'Nouvelle séance' },
  { to: '/admin/absences',       icon: '📋', label: 'Voir absences' },
  { to: '/admin/justifications', icon: '✅', label: 'Justifications' },
]
onMounted(async () => {
  try { stats.value = (await adminApi.dashboard()).data } catch {}
})
</script>

<style scoped>
.dash-header { display: flex; align-items: center; justify-content: space-between; }

.prog-track  { height: 8px; border-radius: 99px; background: var(--c-primary-pale); overflow: hidden; }
.prog-fill {
  height: 100%; border-radius: 99px;
  background: linear-gradient(90deg, var(--c-primary), var(--c-primary-l));
  animation: progGrow .9s cubic-bezier(.16,1,.3,1) both;
}
@keyframes progGrow { from { width: 0 !important; } }
.ql {
  display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 7px;
  padding: 14px 8px; border-radius: 14px; text-decoration: none;
  border: 1.5px solid var(--c-border); background: var(--c-primary-pale);
  transition: all .25s;
}
.ql:hover {
  background: rgba(0,123,189,.12); border-color: var(--c-primary);
  transform: translateY(-3px); box-shadow: 0 8px 20px rgba(0,123,189,.18);
}
</style>
