<template>
  <div class="space-y-6">
    <div class="page-header">
      <div class="flex items-center gap-3"><div>
          <h2 class="font-display text-xl font-bold" style="color:var(--c-text)">Matières</h2>
          <p class="text-xs" style="color:var(--c-text-sub)">Catalogue des modules d'enseignement</p>
        </div>
      </div>
      <button @click="openModal()" class="btn-primary">＋ Nouvelle matière</button>
    </div>

    <div class="card p-0 overflow-hidden animate-fade-up">
      <table class="data-table">
        <thead><tr>
          <th>Code</th><th>Nom</th>
          <th class="text-center">Crédits</th>
          <th class="text-center">Volume (h)</th>
          <th class="text-right">Actions</th>
        </tr></thead>
        <tbody>
          <tr v-if="!items.length">
            <td colspan="5" class="text-center py-10" style="color:var(--c-text-sub)">Aucune matière.</td>
          </tr>
          <tr v-for="m in items" :key="m.id">
            <td><span class="font-mono font-bold text-sm" style="color:var(--c-primary)">{{ m.code }}</span></td>
            <td class="font-medium text-sm" style="color:var(--c-text)">{{ m.nom }}</td>
            <td class="text-center text-sm" style="color:var(--c-text-sub)">{{ m.credits }}</td>
            <td class="text-center text-sm" style="color:var(--c-text-sub)">{{ m.volume_horaire }}</td>
            <td class="text-right">
              <button @click="openModal(m)" class="action-btn" style="color:var(--c-primary)">Modifier</button>
              <button @click="del(m)"       class="action-btn text-red-500 ml-2">Supprimer</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <Modal :show="modalOpen" :title="editing ? 'Modifier la matière' : 'Nouvelle matière'" icon="📚" @close="closeModal">
      <form @submit.prevent="save" class="space-y-4">
        <div class="grid grid-cols-2 gap-3">
          <div>
            <label class="field-lbl">Code * (ex: INF301)</label>
            <input v-model="form.code" class="input-field" :class="{'border-red-400':errors.code}"
                   placeholder="INF301" style="text-transform:uppercase" />
            <p v-if="errors.code" class="field-err">{{ errors.code[0] }}</p>
          </div>
          <div>
            <label class="field-lbl">Crédits</label>
            <input v-model.number="form.credits" type="number" min="0" max="10" class="input-field" />
          </div>
        </div>
        <div>
          <label class="field-lbl">Nom de la matière *</label>
          <input v-model="form.nom" class="input-field" :class="{'border-red-400':errors.nom}"
                 placeholder="Ex : Algorithmique Avancée" />
          <p v-if="errors.nom" class="field-err">{{ errors.nom[0] }}</p>
        </div>
        <div>
          <label class="field-lbl">Volume horaire (heures)</label>
          <input v-model.number="form.volume_horaire" type="number" min="0" class="input-field" />
        </div>
        <p v-if="globalErr" class="text-red-500 text-sm">{{ globalErr }}</p>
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

const items    = ref([])
const modalOpen = ref(false), editing = ref(null)
const errors   = ref({}), globalErr = ref(''), saving = ref(false)
const emptyForm = () => ({ code:'', nom:'', credits:0, volume_horaire:0 })
const form = ref(emptyForm())

const load = async () => { items.value = (await adminApi.getMatieres()).data }
const openModal = (m=null) => {
  editing.value = m; errors.value = {}; globalErr.value = ''
  form.value = m ? { code:m.code, nom:m.nom, credits:m.credits||0, volume_horaire:m.volume_horaire||0 } : emptyForm()
  modalOpen.value = true
}
const closeModal = () => { modalOpen.value = false }
const save = async () => {
  saving.value = true; errors.value = {}; globalErr.value = ''
  try {
    if (editing.value) await adminApi.updateMatiere(editing.value.id, form.value)
    else               await adminApi.createMatiere(form.value)
    closeModal(); await load()
  } catch(e) {
    const d = e.response?.data
    if (d?.errors) errors.value = d.errors
    else globalErr.value = d?.message || 'Erreur lors de l\'enregistrement.'
  } finally { saving.value = false }
}
const del = async (m) => {
  if (!confirm(`Supprimer "${m.nom}" ?`)) return
  try { await adminApi.deleteMatiere(m.id); await load() }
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
