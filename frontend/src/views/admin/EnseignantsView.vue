<template>
  <div class="space-y-6">
    <div class="page-header">
      <div class="flex items-center gap-3"><div>
          <h2 class="font-display text-xl font-bold" style="color:var(--c-text)">Enseignants</h2>
          <p class="text-xs" style="color:var(--c-text-sub)">Corps enseignant — {{ items.length }} enseignant(s)</p>
        </div>
      </div>
      <button @click="openModal()" class="btn-primary">＋ Ajouter</button>
    </div>

    <div class="card p-0 overflow-hidden animate-fade-up">
      <table class="data-table">
        <thead><tr>
          <th>Nom & Prénoms</th><th>Spécialité</th><th>Téléphone</th>
          <th class="text-center">Sexe</th><th class="text-right">Actions</th>
        </tr></thead>
        <tbody>
          <tr v-if="loading"><td colspan="5" class="py-10 text-center skeleton h-4 mx-auto"></td></tr>
          <tr v-else-if="!items.length">
            <td colspan="5" class="text-center py-10" style="color:var(--c-text-sub)">Aucun enseignant.</td>
          </tr>
          <tr v-for="e in items" :key="e.id">
            <td>
              <p class="font-semibold text-sm" style="color:var(--c-text)">{{ e.nom }} {{ e.prenoms }}</p>
              <p class="text-xs" style="color:var(--c-text-sub)">{{ e.diplome || '' }}</p>
            </td>
            <td class="text-sm" style="color:var(--c-text-sub)">{{ e.specialite || '—' }}</td>
            <td class="text-sm" style="color:var(--c-text-sub)">{{ e.telephone || '—' }}</td>
            <td class="text-center text-sm" style="color:var(--c-text-sub)">{{ e.sexe || '—' }}</td>
            <td class="text-right">
              <button @click="openModal(e)" class="action-btn" style="color:var(--c-primary)">Modifier</button>
              <button @click="del(e)"       class="action-btn text-red-500 ml-2">Supprimer</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <Modal :show="modalOpen" :title="editing ? 'Modifier enseignant' : 'Nouvel enseignant'" icon="👨‍🏫" @close="closeModal">
      <form @submit.prevent="save" class="space-y-4">
        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="field-lbl">Nom *</label>
            <input v-model="form.nom" class="input-field" :class="{'border-red-400':errors.nom}" placeholder="KONAN" />
            <p v-if="errors.nom" class="field-err">{{ errors.nom[0] }}</p>
          </div>
          <div>
            <label class="field-lbl">Prénoms</label>
            <input v-model="form.prenoms" class="input-field" :class="{'border-red-400':errors.prenoms}" placeholder="Yves-Arnaud" />
            <p v-if="errors.prenoms" class="field-err">{{ errors.prenoms[0] }}</p>
          </div>
        </div>
        <div>
          <label class="field-lbl">E-mail *</label>
          <input v-model="form.email" type="email" class="input-field" :class="{'border-red-400':errors.email}" placeholder="enseignant@esatic.ci" />
          <p v-if="errors.email" class="field-err">{{ errors.email[0] }}</p>
        </div>
        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="field-lbl">Téléphone</label>
            <input v-model="form.telephone" class="input-field" :class="{'border-red-400':errors.telephone}" placeholder="+225 07 00 00 00 00" />
            <p v-if="errors.telephone" class="field-err">{{ errors.telephone[0] }}</p>
          </div>
          <div>
            <label class="field-lbl">Sexe</label>
            <select v-model="form.sexe" class="input-field">
              <option value="">—</option>
              <option value="M">Masculin</option>
              <option value="F">Féminin</option>
            </select>
          </div>
        </div>
        <div>
          <label class="field-lbl">Spécialité</label>
          <input v-model="form.specialite" class="input-field" placeholder="Ex : Bases de Données & Big Data" />
        </div>
        <div>
          <label class="field-lbl">Diplôme</label>
          <input v-model="form.diplome" class="input-field" placeholder="Ex : Doctorat Informatique" />
        </div>
        <div v-if="!editing">
          <label class="field-lbl">Mot de passe par défaut</label>
          <input v-model="form.password" type="password" class="input-field" placeholder="Esatic@2024" />
          <p class="text-xs mt-1" style="color:var(--c-text-sub)">Laissez vide pour utiliser le mot de passe par défaut.</p>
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

const items    = ref([]), loading = ref(false)
const modalOpen = ref(false), editing = ref(null)
const errors   = ref({}), globalErr = ref(''), saving = ref(false)
const emptyForm = () => ({ nom:'', prenoms:'', email:'', telephone:'', sexe:'', specialite:'', diplome:'', password:'' })
const form = ref(emptyForm())

const load = async () => {
  loading.value = true
  items.value = (await adminApi.getEnseignants()).data
  loading.value = false
}
const openModal = (e=null) => {
  editing.value = e; errors.value = {}; globalErr.value = ''
  form.value = e
    ? { nom:e.nom||'', prenoms:e.prenoms||'', email:e.user?.email||'',
        telephone:e.telephone||'', sexe:e.sexe||'', specialite:e.specialite||'',
        diplome:e.diplome||'', password:'' }
    : emptyForm()
  modalOpen.value = true
}
const closeModal = () => { modalOpen.value = false }
const save = async () => {
  saving.value = true; errors.value = {}; globalErr.value = ''
  try {
    if (editing.value) await adminApi.updateEnseignant(editing.value.id, form.value)
    else               await adminApi.createEnseignant(form.value)
    closeModal(); await load()
  } catch(e) {
    const d = e.response?.data
    if (d?.errors) errors.value = d.errors
    else globalErr.value = d?.message || 'Erreur lors de l\'enregistrement.'
  } finally { saving.value = false }
}
const del = async (e) => {
  if (!confirm(`Supprimer ${e.nom} ${e.prenoms||''} ?`)) return
  try { await adminApi.deleteEnseignant(e.id); await load() }
  catch(err) { alert(err.response?.data?.message || 'Erreur') }
}
onMounted(load)
</script>
<style scoped>
.field-lbl  { display:block; font-size:11px; font-weight:700; color:var(--c-text-sub); text-transform:uppercase; letter-spacing:.07em; margin-bottom:5px; }
.field-err  { color:#ef4444; font-size:11.5px; margin-top:3px; font-weight:500; }
.action-btn { font-size:12px; font-weight:600; background:none; border:none; cursor:pointer; }
.action-btn:hover { opacity:.7; }
</style>
