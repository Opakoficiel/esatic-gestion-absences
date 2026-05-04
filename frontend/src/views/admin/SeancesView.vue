<template>
  <div class="space-y-6">
    <div class="page-header">
      <div class="flex items-center gap-3"><div>
          <h2 class="font-display text-xl font-bold" style="color:var(--c-text)">Séances de cours</h2>
          <p class="text-xs" style="color:var(--c-text-sub)">Planification et suivi des séances</p>
        </div>
      </div>
      <button @click="openModal()" class="btn-primary">＋ Nouvelle séance</button>
    </div>

    <!-- Filters -->
    <div class="flex flex-wrap gap-3 animate-fade-up">
      <input v-model="filterDate" type="date" class="input-field w-auto" @change="load" />
      <select v-model="filterFiliere" @change="load" class="input-field max-w-[220px]">
        <option value="">Toutes les filières</option>
        <option v-for="f in filieres" :key="f.id" :value="f.id">{{ f.nom }}</option>
      </select>
      <button @click="filterDate=''; filterFiliere=''; load()" class="btn-secondary text-sm">Réinitialiser</button>
    </div>

    <div class="card p-0 overflow-hidden animate-fade-up d-100">
      <table class="data-table">
        <thead><tr>
          <th>Date</th><th>Horaire</th><th>Matière</th>
          <th>Enseignant</th><th>Filière</th><th>Salle</th>
          <th class="text-center">Appel</th><th class="text-right">Actions</th>
        </tr></thead>
        <tbody>
          <tr v-if="!seances.length">
            <td colspan="8" class="text-center py-10" style="color:var(--c-text-sub)">Aucune séance.</td>
          </tr>
          <tr v-for="s in seances" :key="s.id">
            <td class="font-semibold text-sm" style="color:var(--c-text)">{{ fmtDate(s.date_seance) }}</td>
            <td class="text-sm" style="color:var(--c-text-sub)">{{ s.heure_debut?.substring(0,5) }} – {{ s.heure_fin?.substring(0,5) }}</td>
            <td class="text-sm font-medium" style="color:var(--c-text)">{{ s.matiere?.nom }}</td>
            <td class="text-sm" style="color:var(--c-text-sub)">{{ s.enseignant?.nom }}</td>
            <td class="text-xs" style="color:var(--c-text-sub)">{{ s.filiere?.nom }}</td>
            <td class="text-sm" style="color:var(--c-text-sub)">{{ s.salle || '—' }}</td>
            <td class="text-center">
              <span v-if="s.appel_verrouille" class="badge-valide">✅ Fait</span>
              <span v-else-if="s.appel_soumis_le" class="badge-attente">🔓 En cours</span>
              <span v-else class="badge-absent">⏳ En attente</span>
            </td>
            <td class="text-right">
              <button @click="openModal(s)" class="action-btn" style="color:var(--c-primary)">Modifier</button>
              <button @click="del(s)"       class="action-btn text-red-500 ml-2">Supprimer</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <Modal :show="modalOpen" :title="editing ? 'Modifier la séance' : 'Nouvelle séance'" icon="📅" @close="closeModal">
      <form @submit.prevent="save" class="space-y-4">
        <div class="grid grid-cols-3 gap-3">
          <div>
            <label class="field-lbl">Date *</label>
            <input v-model="form.date_seance" type="date" class="input-field" :class="{'border-red-400':errors.date_seance}" />
            <p v-if="errors.date_seance" class="field-err">{{ errors.date_seance[0] }}</p>
          </div>
          <div>
            <label class="field-lbl">Début *</label>
            <input v-model="form.heure_debut" type="time" class="input-field" :class="{'border-red-400':errors.heure_debut}" />
            <p v-if="errors.heure_debut" class="field-err">{{ errors.heure_debut[0] }}</p>
          </div>
          <div>
            <label class="field-lbl">Fin *</label>
            <input v-model="form.heure_fin" type="time" class="input-field" :class="{'border-red-400':errors.heure_fin}" />
            <p v-if="errors.heure_fin" class="field-err">{{ errors.heure_fin[0] }}</p>
          </div>
        </div>
        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="field-lbl">Matière *</label>
            <select v-model.number="form.fk_matiere" class="input-field" :class="{'border-red-400':errors.fk_matiere}">
              <option value="">Choisir...</option>
              <option v-for="m in matieres" :key="m.id" :value="m.id">{{ m.nom }}</option>
            </select>
            <p v-if="errors.fk_matiere" class="field-err">{{ errors.fk_matiere[0] }}</p>
          </div>
          <div>
            <label class="field-lbl">Enseignant *</label>
            <select v-model.number="form.fk_enseignant" class="input-field" :class="{'border-red-400':errors.fk_enseignant}">
              <option value="">Choisir...</option>
              <option v-for="e in enseignants" :key="e.id" :value="e.id">{{ e.nom }} {{ e.prenoms }}</option>
            </select>
            <p v-if="errors.fk_enseignant" class="field-err">{{ errors.fk_enseignant[0] }}</p>
          </div>
        </div>
        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="field-lbl">Filière *</label>
            <select v-model.number="form.fk_filiere" class="input-field" :class="{'border-red-400':errors.fk_filiere}">
              <option value="">Choisir...</option>
              <option v-for="f in filieres" :key="f.id" :value="f.id">{{ f.nom }}</option>
            </select>
            <p v-if="errors.fk_filiere" class="field-err">{{ errors.fk_filiere[0] }}</p>
          </div>
          <div>
            <label class="field-lbl">Salle</label>
            <input v-model="form.salle" class="input-field" placeholder="Ex : Amphi A" />
          </div>
        </div>
        <p v-if="globalErr" class="text-red-500 text-sm text-center">{{ globalErr }}</p>
      </form>
      <template #footer>
        <button @click="closeModal" class="btn-secondary">Annuler</button>
        <button @click="save" :disabled="saving" class="btn-primary">
          {{ saving ? 'Enregistrement...' : (editing ? 'Modifier' : 'Créer') }}
        </button>
      </template>
    </Modal>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { adminApi } from '@/api'
import Modal from '@/components/Modal.vue'

const seances     = ref([]), filieres = ref([])
const matieres    = ref([]), enseignants = ref([])
const modalOpen   = ref(false), editing = ref(null)
const filterDate  = ref(''), filterFiliere = ref('')
const errors      = ref({}), globalErr = ref(''), saving = ref(false)
const emptyForm   = () => ({ date_seance:'', heure_debut:'', heure_fin:'', salle:'', fk_matiere:'', fk_enseignant:'', fk_filiere:'' })
const form        = ref(emptyForm())
const fmtDate     = (d) => d ? new Date(d).toLocaleDateString('fr-FR', { weekday:'short', day:'numeric', month:'short', year:'numeric' }) : '—'

const load = async () => {
  const p = {}
  if (filterDate.value)    p.date        = filterDate.value
  if (filterFiliere.value) p.filiere_id  = filterFiliere.value
  seances.value = (await adminApi.getSeances(p)).data
}
const openModal = (s=null) => {
  editing.value = s; errors.value = {}; globalErr.value = ''
  form.value = s
    ? { date_seance:s.date_seance, heure_debut:s.heure_debut?.substring(0,5),
        heure_fin:s.heure_fin?.substring(0,5), salle:s.salle||'',
        fk_matiere:s.fk_matiere, fk_enseignant:s.fk_enseignant, fk_filiere:s.fk_filiere }
    : emptyForm()
  modalOpen.value = true
}
const closeModal = () => { modalOpen.value = false }
const save = async () => {
  saving.value = true; errors.value = {}; globalErr.value = ''
  try {
    if (editing.value) await adminApi.updateSeance(editing.value.id, form.value)
    else               await adminApi.createSeance(form.value)
    closeModal(); await load()
  } catch(e) {
    const d = e.response?.data
    if (d?.errors) errors.value = d.errors
    else globalErr.value = d?.message || 'Erreur lors de l\'enregistrement.'
  } finally { saving.value = false }
}
const del = async (s) => {
  if (!confirm('Supprimer cette séance ?')) return
  try { await adminApi.deleteSeance(s.id); await load() }
  catch(err) { alert(err.response?.data?.message || 'Erreur') }
}
onMounted(async () => {
  const [f, m, e] = await Promise.all([adminApi.getFilieres(), adminApi.getMatieres(), adminApi.getEnseignants()])
  filieres.value = f.data; matieres.value = m.data; enseignants.value = e.data
  await load()
})
</script>
<style scoped>
.field-lbl  { display:block; font-size:11px; font-weight:700; color:var(--c-text-sub); text-transform:uppercase; letter-spacing:.07em; margin-bottom:5px; }
.field-err  { color:#ef4444; font-size:11.5px; margin-top:3px; font-weight:500; }
.action-btn { font-size:12px; font-weight:600; background:none; border:none; cursor:pointer; }
.action-btn:hover { opacity:.7; }
</style>
