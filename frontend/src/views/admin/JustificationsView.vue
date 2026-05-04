<template>
  <div class="space-y-6">
    <div class="page-header">
      <div class="flex items-center gap-3"><div>
          <h2 class="font-display text-xl font-bold" style="color:var(--c-text)">Validation des Justifications</h2>
          <p class="text-xs" style="color:var(--c-text-sub)">{{ justifs.length }} demande(s) en attente</p>
        </div>
      </div>
    </div>

    <div v-if="!justifs.length" class="card text-center py-16 animate-scale-in"><p class="text-4xl mb-3">✅</p>
      <p class="font-display font-bold" style="color:var(--c-text)">Aucune justification en attente</p>
      <p class="text-sm mt-1" style="color:var(--c-text-sub)">Toutes les demandes ont été traitées.</p>
    </div>

    <div v-for="(j, i) in justifs" :key="j.id" class="card animate-fade-up" :style="{animationDelay:i*60+'ms'}">
      <div class="flex flex-wrap gap-5">
        <div class="flex-1 min-w-0">
          <div class="flex items-center gap-3 mb-3">
            <div class="w-10 h-10 rounded-xl bg-gradient-to-br from-[#007bbd] to-[#1a9fd4] flex items-center justify-center text-white font-bold text-sm flex-shrink-0">
              {{ (j.etudiant?.nom||'?').charAt(0) }}
            </div>
            <div>
              <div class="flex items-center gap-2">
                <span class="badge-attente">EN ATTENTE</span>
                <span class="font-semibold" style="color:var(--c-text)">{{ j.etudiant?.nom }} {{ j.etudiant?.prenoms }}</span>
                <span class="text-xs" style="color:var(--c-text-sub)">{{ j.etudiant?.matricule }}</span>
              </div>
              <p class="text-xs mt-0.5" style="color:var(--c-text-sub)">
                Séance : {{ fmt(j.seance?.date_seance) }} — {{ j.seance?.matiere?.nom }}
              </p>
            </div>
          </div>
          <div class="motif-box">
            <p class="text-xs font-bold uppercase tracking-wider mb-1" style="color:var(--c-text-sub)">Motif</p>
            <p class="text-sm" style="color:var(--c-text)">{{ j.motif_justification || '(non précisé)' }}</p>
          </div>
          <div class="flex items-center gap-4 mt-3">
            <p v-if="j.fichier_justificatif">
              <a :href="'/uploads/'+j.fichier_justificatif" target="_blank"
                 class="text-sm font-semibold flex items-center gap-1.5" style="color:var(--c-primary)">
                📎 Voir le justificatif
              </a>
            </p>
            <p class="text-xs" style="color:var(--c-text-sub)">Soumis le {{ fmtDT(j.soumis_le) }}</p>
          </div>
        </div>
        <div class="flex flex-col gap-2 min-w-[180px]">
          <label class="text-xs font-bold uppercase tracking-wider" style="color:var(--c-text-sub)">Commentaire</label>
          <textarea v-model="comments[j.id]" rows="3" class="input-field text-xs resize-none" placeholder="Optionnel..."></textarea>
          <button @click="traiter(j.id,'VALIDE')"  class="btn-success text-sm">✅ Valider</button>
          <button @click="traiter(j.id,'REFUSE')"  class="btn-danger  text-sm">❌ Refuser</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { adminApi } from '@/api'

const justifs = ref([]), comments = ref({})
const fmt   = (d) => d ? new Date(d).toLocaleDateString('fr-FR') : '—'
const fmtDT = (d) => d ? new Date(d).toLocaleString('fr-FR') : '—'
const load  = async () => { justifs.value=(await adminApi.getJustifs()).data; justifs.value.forEach(j=>{if(!comments.value[j.id]) comments.value[j.id]=''})}
const traiter = async (id, action) => {
  if (!confirm('Voulez-vous '+(action==='VALIDE'?'valider':'refuser')+' cette justification ?')) return
  await adminApi.traiterJustif(id, { action, commentaire: comments.value[id] })
  await load()
}
onMounted(load)
</script>
<style scoped>
.motif-box { padding:12px; border-radius:12px; background:var(--c-primary-pale); border:1px solid var(--c-border); }
</style>
