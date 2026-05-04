<template>
  <div class="space-y-6">
    <!-- Header -->
    <div class="flex flex-wrap items-center gap-4 animate-fade-up">
      <router-link to="/enseignant/dashboard" class="btn-secondary text-sm px-3 py-2">← Retour</router-link>
      <div v-if="seance" class="flex items-center gap-3 flex-1"><div>
          <h2 class="font-display font-bold text-xl" style="color:var(--c-text)">{{ seance.matiere?.nom }}</h2>
          <p class="text-sm" style="color:var(--c-text-sub)">
            {{ fmtDate(seance.date_seance) }} · {{ seance.heure_debut?.substring(0,5) }} – {{ seance.heure_fin?.substring(0,5) }}
            <span v-if="seance.salle"> · Salle {{ seance.salle }}</span>
          </p>
        </div>
      </div>
      <!-- Export button -->
      <button @click="exportCSV" class="btn-secondary text-sm gap-2">⬇ CSV</button>
      <button @click="exportPDF" class="btn-secondary text-sm gap-2">📄 PDF</button>
    </div>

    <!-- Timer banner -->
    <div v-if="seance?.appel_soumis_le && !seance?.appel_verrouille">
      <div v-if="canEdit" class="timer-banner timer-ok animate-fade-up">
        <div class="timer-ring">
          <svg viewBox="0 0 36 36" class="timer-svg">
            <path class="timer-track" d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" />
            <path class="timer-fill" :stroke-dasharray="`${timerPct}, 100`"
                  d="M18 2.0845 a 15.9155 15.9155 0 0 1 0 31.831 a 15.9155 15.9155 0 0 1 0 -31.831" />
          </svg>
          <span class="timer-val">{{ minutesLeft }}'</span>
        </div>
        <div class="flex-1">
          <p class="font-semibold" style="color:#16a34a">Fenêtre de modification ouverte</p>
          <p class="text-sm opacity-75">Il vous reste <strong>{{ minutesLeft }} min {{ secondsLeft }}s</strong> pour corriger l'appel avant verrouillage automatique.</p>
        </div>
        <button @click="lockNow" class="btn-danger text-sm">🔒 Verrouiller maintenant</button>
      </div>
      <div v-else class="timer-banner timer-expired animate-fade-up">
        <span class="text-2xl">⏱</span>
        <div>
          <p class="font-semibold">Fenêtre de modification expirée</p>
          <p class="text-sm opacity-75">Les 30 minutes sont écoulées. L'appel est verrouillé.</p>
        </div>
      </div>
    </div>

    <!-- Hard locked -->
    <div v-if="seance?.appel_verrouille" class="locked-banner animate-scale-in">
      <span class="text-2xl">🔒</span>
      <div>
        <p class="font-semibold">Appel définitivement verrouillé</p>
        <p class="text-sm opacity-75">Aucune modification n'est possible. Exportez la liste ci-dessus.</p>
      </div>
    </div>

    <!-- Summary -->
    <div v-if="etudiants.length" class="grid grid-cols-2 gap-4 animate-fade-up d-100">
      <div class="summ-card s-green">
        <span class="summ-val">{{ countStatut('PRESENT') }}</span>
        <span class="summ-lbl">✅ Présents</span>
      </div>
      <div class="summ-card s-red">
        <span class="summ-val">{{ countStatut('ABSENT') }}</span>
        <span class="summ-lbl">❌ Absents</span>
      </div>
    </div>

    <!-- Student list -->
    <div class="card p-0 overflow-hidden animate-fade-up d-150">
      <div class="list-header">
        <p class="text-sm font-semibold" style="color:var(--c-text)">{{ etudiants.length }} étudiant(s)</p>
        <div v-if="!isLocked" class="flex gap-2">
          <button @click="setAll('PRESENT')" class="quick-btn qb-green">✅ Tous présents</button>
          <button @click="setAll('ABSENT')"  class="quick-btn qb-red">❌ Tous absents</button>
        </div>
      </div>
      <div class="divide-y" style="border-color:var(--c-border)">
        <div v-for="(e, i) in etudiants" :key="e.etudiant_id"
             class="etud-row animate-fade-up" :style="{animationDelay: i*25+'ms'}">
          <div class="etud-ava">{{ (e.nom||'?').charAt(0) }}</div>
          <div class="flex-1 min-w-0">
            <p class="text-sm font-semibold" style="color:var(--c-text)">{{ e.nom }} {{ e.prenoms }}</p>
            <p class="text-xs" style="color:var(--c-text-sub)">{{ e.matricule }}</p>
          </div>
          <!-- Toggle: only PRESENT / ABSENT -->
          <div class="flex gap-2">
            <button @click="setOne(e, 'PRESENT')"
                    :disabled="isLocked"
                    class="tog-btn"
                    :class="statuts[e.etudiant_id]==='PRESENT' ? 'tog-green' : 'tog-off'">
              ✅ <span class="hidden sm:inline text-xs font-semibold">Présent</span>
            </button>
            <button @click="setOne(e, 'ABSENT')"
                    :disabled="isLocked"
                    class="tog-btn"
                    :class="statuts[e.etudiant_id]==='ABSENT' ? 'tog-red' : 'tog-off'">
              ❌ <span class="hidden sm:inline text-xs font-semibold">Absent</span>
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Submit -->
    <div v-if="!seance?.appel_soumis_le && !isLocked" class="flex justify-end animate-fade-up d-300">
      <button @click="submit" :disabled="saving" class="btn-primary px-8 py-3 text-base">
        <span v-if="saving" class="dot-loader"><span></span><span></span><span></span></span>
        <span v-else>📋 Soumettre l'appel (30 min pour corriger)</span>
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue'
import { useRoute } from 'vue-router'
import { enseignantApi } from '@/api'

const route = useRoute()
const sid   = parseInt(route.params.id)

const seance    = ref(null)
const etudiants = ref([])
const statuts   = reactive({})
const saving    = ref(false)
const canEdit   = ref(false)
const minutesLeft = ref(30)
const secondsLeft = ref(0)

let timerInterval = null

const isLocked = computed(() =>
  seance.value?.appel_verrouille || (!canEdit.value && !!seance.value?.appel_soumis_le)
)
const countStatut = (s) => Object.values(statuts).filter(v => v === s).length
const timerPct    = computed(() => (minutesLeft.value / 30) * 100)

const fmtDate = (d) => d ? new Date(d).toLocaleDateString('fr-FR', {
  weekday:'long', day:'numeric', month:'long', year:'numeric'
}) : '—'

const setOne = async (e, s) => {
  if (isLocked.value) return
  statuts[e.etudiant_id] = s
  // If appel already submitted, save immediately
  if (seance.value?.appel_soumis_le) {
    try {
      await enseignantApi.updateStatut(sid, e.etudiant_id, { statut: s })
    } catch (err) {
      alert(err.response?.data?.message || 'Erreur de mise à jour')
    }
  }
}
const setAll = (s) => etudiants.value.forEach(e => setOne(e, s))

const submit = async () => {
  if (!confirm('Soumettre cet appel ? Vous aurez 30 minutes pour le corriger.')) return
  saving.value = true
  try {
    const payload = etudiants.value.map(e => ({
      etudiant_id: e.etudiant_id,
      statut:      statuts[e.etudiant_id] || 'PRESENT',
    }))
    const r = await enseignantApi.soumettreAppel(sid, payload)
    canEdit.value     = true
    minutesLeft.value = 30
    secondsLeft.value = 0
    seance.value.appel_soumis_le = new Date().toISOString()
    startTimer()
  } catch (err) {
    alert(err.response?.data?.message || 'Erreur')
  } finally { saving.value = false }
}

const lockNow = async () => {
  if (!confirm('Verrouiller définitivement cet appel ?')) return
  await enseignantApi.lockAppel(sid)
  seance.value.appel_verrouille = true
  canEdit.value = false
  clearInterval(timerInterval)
}

const exportPDF = async () => {
  try {
    const r = await enseignantApi.exportAppelPDF(sid)
    const url = URL.createObjectURL(new Blob([r.data], { type: 'application/pdf' }))
    const a   = document.createElement('a')
    a.href = url; a.download = `appel_seance_${sid}.pdf`; a.click()
    URL.revokeObjectURL(url)
  } catch { alert('Erreur export PDF') }
}
const exportCSV = async () => {
  try {
    const r = await enseignantApi.exportAppelCSV(sid)
    const url = URL.createObjectURL(new Blob([r.data], { type: 'text/csv' }))
    const a   = document.createElement('a')
    a.href = url; a.download = `appel_seance_${sid}.csv`; a.click()
    URL.revokeObjectURL(url)
  } catch { alert('Erreur export') }
}

const startTimer = () => {
  clearInterval(timerInterval)
  timerInterval = setInterval(() => {
    if (!seance.value?.appel_soumis_le) return
    const elapsed = (Date.now() - new Date(seance.value.appel_soumis_le).getTime()) / 1000
    const total   = 30 * 60
    const remain  = Math.max(0, total - elapsed)
    minutesLeft.value = Math.floor(remain / 60)
    secondsLeft.value = Math.floor(remain % 60)
    if (remain <= 0) {
      canEdit.value = false
      clearInterval(timerInterval)
    }
  }, 1000)
}

onMounted(async () => {
  const r        = await enseignantApi.getAppel(sid)
  seance.value   = r.data.seance
  etudiants.value = r.data.etudiants
  canEdit.value   = r.data.can_edit
  minutesLeft.value = r.data.minutes_remaining || 0
  etudiants.value.forEach(e => {
    statuts[e.etudiant_id] = e.statut || 'PRESENT'
  })
  if (canEdit.value) startTimer()
})
onUnmounted(() => clearInterval(timerInterval))
</script>

<style scoped>
.timer-banner {
  display:flex; align-items:center; gap:16px;
  padding:16px 20px; border-radius:16px; border:1.5px solid;
}
.timer-ok      { background:rgba(34,197,94,.07);  border-color:rgba(34,197,94,.3);  color:#166534; }
.timer-expired { background:rgba(239,68,68,.07);  border-color:rgba(239,68,68,.3);  color:#991b1b; }
.locked-banner { display:flex; align-items:center; gap:14px; padding:16px 20px; border-radius:14px; background:rgba(100,116,139,.08); border:1.5px solid rgba(100,116,139,.2); color:var(--c-text-sub); }
.timer-ring { width:52px; height:52px; position:relative; flex-shrink:0; }
.timer-svg  { width:100%; height:100%; transform:rotate(-90deg); }
.timer-track { fill:none; stroke:rgba(34,197,94,.2); stroke-width:3.5; }
.timer-fill  { fill:none; stroke:#22c55e; stroke-width:3.5; stroke-linecap:round; transition:stroke-dasharray .9s ease; }
.timer-val   { position:absolute; inset:0; display:flex; align-items:center; justify-content:center; font-family:'Syne',sans-serif; font-size:13px; font-weight:800; color:#16a34a; }
.summ-card   { background:var(--c-surface); border-radius:14px; padding:16px; text-align:center; border:1.5px solid; box-shadow:var(--shadow-sm); }
.s-green { border-color:rgba(34,197,94,.25); } .s-red { border-color:rgba(239,68,68,.25); }
.summ-val { display:block; font-family:'Syne',sans-serif; font-size:32px; font-weight:800; color:var(--c-text); }
.summ-lbl { display:block; font-size:12px; font-weight:600; color:var(--c-text-sub); margin-top:3px; }
.list-header { display:flex; align-items:center; justify-content:space-between; padding:12px 20px; background:var(--c-primary-pale); border-bottom:1px solid var(--c-border); }
.quick-btn { padding:5px 12px; border-radius:8px; border:none; cursor:pointer; font-size:12px; font-weight:600; transition:all .2s; }
.qb-green { background:rgba(34,197,94,.15); color:#16a34a; } .qb-green:hover { background:rgba(34,197,94,.28); }
.qb-red   { background:rgba(239,68,68,.12); color:#dc2626; } .qb-red:hover   { background:rgba(239,68,68,.22); }
.etud-row { display:flex; align-items:center; gap:13px; padding:11px 20px; transition:background .15s; }
.etud-row:hover { background:var(--c-primary-pale); }
.etud-ava { width:34px; height:34px; border-radius:9px; background:linear-gradient(135deg,var(--c-primary),var(--c-primary-l)); color:white; font-size:13px; font-weight:800; display:flex; align-items:center; justify-content:center; flex-shrink:0; }
.tog-btn  { display:flex; align-items:center; gap:5px; padding:7px 12px; border-radius:9px; border:1.5px solid var(--c-border); background:var(--c-surface); cursor:pointer; transition:all .18s; font-size:14px; }
.tog-off  { opacity:.45; } .tog-off:hover:not(:disabled) { opacity:.85; }
.tog-green { border-color:#22c55e; background:rgba(34,197,94,.12); opacity:1!important; }
.tog-red   { border-color:#ef4444; background:rgba(239,68,68,.12);  opacity:1!important; }
.dot-loader { display:inline-flex; gap:4px; align-items:center; }
.dot-loader span { width:6px; height:6px; border-radius:50%; background:white; animation:dotB .6s ease-in-out infinite; }
.dot-loader span:nth-child(2){animation-delay:.13s} .dot-loader span:nth-child(3){animation-delay:.26s}
@keyframes dotB{0%,60%,100%{transform:translateY(0)}30%{transform:translateY(-6px)}}
</style>
