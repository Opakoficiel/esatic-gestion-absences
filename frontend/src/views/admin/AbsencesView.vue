<template>
  <div class="space-y-6">
    <div class="page-header">
      <div class="flex items-center gap-3"><div>
          <h2 class="font-display text-xl font-bold" style="color:var(--c-text)">Rapport des Absences</h2>
          <p class="text-xs" style="color:var(--c-text-sub)">Synthèse des présences et absences</p>
        </div>
      </div>
            <button @click="exportCSV" class="btn-secondary text-sm gap-2">⬇ CSV</button>
      <button @click="exportPDF" class="btn-secondary text-sm gap-2">📄 PDF</button>
    </div>

    <div class="flex flex-wrap gap-3 animate-fade-up">
      <select v-model="filters.filiere_id" @change="load" class="input-field max-w-[200px]">
        <option value="">Toutes les filières</option>
        <option v-for="f in filieres" :key="f.id" :value="f.id">{{ f.nom }}</option>
      </select>
      <select v-model="filters.statut" @change="load" class="input-field max-w-[160px]">
        <option value="">Tous statuts</option>
        <option value="ABSENT">Absent</option>
        <option value="RETARD">Retard</option>
        <option value="PRESENT">Présent</option>
      </select>
      <select v-model="filters.statut_justif" @change="load" class="input-field max-w-[180px]">
        <option value="">Toutes justifications</option>
        <option value="AUCUN">Aucune</option>
        <option value="EN_ATTENTE">En attente</option>
        <option value="VALIDE">Validée</option>
        <option value="REFUSE">Refusée</option>
      </select>
    </div>

    <div class="card p-0 overflow-hidden animate-fade-up d-100">
      <div class="px-5 py-3 flex items-center justify-between" style="background:var(--c-primary-pale); border-bottom:1px solid var(--c-border)">
        <span class="text-sm font-semibold" style="color:var(--c-text)">{{ absences.length }} enregistrement(s)</span>
      </div>
      <table class="data-table">
        <thead><tr>
          <th>Étudiant</th><th>Date séance</th><th>Matière</th>
          <th class="text-center">Statut</th><th class="text-center">Justification</th>
        </tr></thead>
        <tbody>
          <tr v-if="!absences.length"><td colspan="5" class="text-center py-12" style="color:var(--c-text-sub)">Aucun enregistrement.</td></tr>
          <tr v-for="a in absences" :key="a.id">
            <td>
              <p class="font-semibold text-sm" style="color:var(--c-text)">{{ a.etudiant?.nom }} {{ a.etudiant?.prenoms }}</p>
              <p class="text-xs" style="color:var(--c-text-sub)">{{ a.etudiant?.matricule }}</p>
            </td>
            <td class="text-sm" style="color:var(--c-text-sub)">{{ fmt(a.seance?.date_seance) }}</td>
            <td class="text-sm" style="color:var(--c-text)">{{ a.seance?.matiere?.nom }}</td>
            <td class="text-center"><span :class="'badge-'+a.statut.toLowerCase()">{{ a.statut }}</span></td>
            <td class="text-center">
              <span v-if="a.statut_justif!=='AUCUN'" :class="'badge-'+a.statut_justif.toLowerCase().replace('_','-')">{{ a.statut_justif.replace('_',' ') }}</span>
              <span v-else style="color:var(--c-text-sub)" class="text-xs">—</span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { adminApi } from '@/api'

const absences = ref([]), filieres = ref([])
const filters = ref({ filiere_id:'', statut:'', statut_justif:'' })
const fmt = (d) => d ? new Date(d).toLocaleDateString('fr-FR') : '—'
const load = async () => {
  const p = {}; Object.entries(filters.value).forEach(([k,v]) => { if(v) p[k]=v })
  absences.value = (await adminApi.getAbsences(p)).data
}

const exportPDF = async () => {
  try {
    const p = {}; Object.entries(filters.value).forEach(([k,v]) => { if(v) p[k]=v })
    const r = await adminApi.exportAbsencesPDF(p)
    const url = URL.createObjectURL(new Blob([r.data], { type: 'application/pdf' }))
    const a   = document.createElement('a')
    a.href = url; a.download = `absences_esatic_${new Date().toISOString().split('T')[0]}.pdf`
    a.click(); URL.revokeObjectURL(url)
  } catch { alert('Erreur lors de l\'export PDF') }
}
const exportCSV = async () => {
  try {
    const p = {}; Object.entries(filters.value).forEach(([k,v]) => { if(v) p[k]=v })
    const r = await adminApi.exportAbsencesCSV(p)
    const url = URL.createObjectURL(new Blob([r.data], { type: 'text/csv' }))
    const a   = document.createElement('a')
    a.href = url; a.download = `absences_esatic_${new Date().toISOString().split('T')[0]}.csv`
    a.click(); URL.revokeObjectURL(url)
  } catch { alert('Erreur lors de l\'export') }
}
onMounted(async () => { filieres.value=(await adminApi.getFilieres()).data; await load() })
</script>
