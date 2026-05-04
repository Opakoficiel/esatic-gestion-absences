<template>
  <div class="space-y-6">
    <div class="page-header">
      <div class="flex items-center gap-3"><div>
          <h2 class="font-display text-xl font-bold" style="color:var(--c-text)">Étudiants</h2>
          <p class="text-xs" style="color:var(--c-text-sub)">Inscriptions et gestion — {{ total }} étudiant(s)</p>
        </div>
      </div>
      <button @click="openModal()" class="btn-primary">＋ Inscrire un étudiant</button>
    </div>

    <!-- Filters -->
    <div class="flex flex-wrap gap-3 animate-fade-up">
      <select v-model="filterFiliere" @change="load" class="input-field max-w-[220px]">
        <option value="">Toutes les filières</option>
        <option v-for="f in filieres" :key="f.id" :value="f.id">{{ f.nom }}</option>
      </select>
      <input v-model="search" placeholder="🔍 Rechercher..." class="input-field max-w-[220px]" />
    </div>

    <!-- Table -->
    <div class="card p-0 overflow-hidden animate-fade-up d-100">
      <table class="data-table">
        <thead><tr>
          <th>Matricule</th><th>Nom & Prénoms</th><th>Filière</th>
          <th class="text-center">Sexe</th><th class="text-right">Actions</th>
        </tr></thead>
        <tbody>
          <tr v-if="!filtered.length">
            <td colspan="5" class="text-center py-10" style="color:var(--c-text-sub)">Aucun étudiant trouvé.</td>
          </tr>
          <tr v-for="e in filtered" :key="e.id">
            <td><span class="font-mono text-sm font-bold" style="color:var(--c-primary)">{{ e.matricule }}</span></td>
            <td>
              <p class="font-semibold text-sm" style="color:var(--c-text)">{{ e.nom }} {{ e.prenoms }}</p>
            </td>
            <td class="text-xs" style="color:var(--c-text-sub)">{{ e.filiere?.nom || '—' }}</td>
            <td class="text-center text-sm" style="color:var(--c-text-sub)">{{ e.sexe || '—' }}</td>
            <td class="text-right">
              <button @click="openModal(e)" class="action-btn" style="color:var(--c-primary)">Modifier</button>
              <button @click="del(e)"       class="action-btn text-red-500 ml-2">Supprimer</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Modal -->
    <Modal :show="modalOpen" :title="editing ? 'Modifier étudiant' : 'Inscrire un étudiant'" icon="👩‍🎓" @close="closeModal">
      <form @submit.prevent="save" class="space-y-5">

        <!-- SECTION: Informations étudiant -->
        <div class="form-section">
          <p class="form-section-title">Informations de l'étudiant</p>
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="field-lbl">Matricule *</label>
              <input v-model="form.matricule" class="input-field" :class="{'border-red-400': errors.matricule}" placeholder="2024001" />
              <p v-if="errors.matricule" class="field-err">{{ errors.matricule[0] }}</p>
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
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="field-lbl">Nom *</label>
              <input v-model="form.nom" class="input-field" :class="{'border-red-400': errors.nom}" placeholder="KOUASSI" />
              <p v-if="errors.nom" class="field-err">{{ errors.nom[0] }}</p>
            </div>
            <div>
              <label class="field-lbl">Prénoms *</label>
              <input v-model="form.prenoms" class="input-field" :class="{'border-red-400': errors.prenoms}" placeholder="Jean-Baptiste" />
              <p v-if="errors.prenoms" class="field-err">{{ errors.prenoms[0] }}</p>
            </div>
          </div>
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="field-lbl">E-mail *</label>
              <input v-model="form.email" type="email" class="input-field" :class="{'border-red-400': errors.email}" placeholder="etudiant@esatic.ci" />
              <p v-if="errors.email" class="field-err">{{ errors.email[0] }}</p>
            </div>
            <div>
              <label class="field-lbl">Téléphone</label>
              <input v-model="form.telephone" class="input-field" :class="{'border-red-400': errors.telephone}" placeholder="+225 07 00 00 00 00" />
              <p v-if="errors.telephone" class="field-err">{{ errors.telephone[0] }}</p>
            </div>
          </div>
          <div>
            <label class="field-lbl">Filière *</label>
            <select v-model.number="form.fk_filiere" class="input-field" :class="{'border-red-400': errors.fk_filiere}">
              <option value="">Choisir une filière...</option>
              <option v-for="f in filieres" :key="f.id" :value="f.id">{{ f.nom }}</option>
            </select>
            <p v-if="errors.fk_filiere" class="field-err">{{ errors.fk_filiere[0] }}</p>
          </div>
        </div>

        <!-- SECTION: Parent/Tuteur (obligatoire à l'inscription) -->
        <div v-if="!editing" class="form-section form-section-parent">
          <p class="form-section-title">
            👨‍👩‍👦 Parent / Tuteur
            <span class="text-xs font-normal opacity-70 ml-2">(obligatoire — pour les alertes SMS/email)</span>
          </p>
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="field-lbl">Nom du parent *</label>
              <input v-model="form.parent_nom" class="input-field" :class="{'border-red-400': errors.parent_nom}" placeholder="KOUASSI" />
              <p v-if="errors.parent_nom" class="field-err">{{ errors.parent_nom[0] }}</p>
            </div>
            <div>
              <label class="field-lbl">Prénoms</label>
              <input v-model="form.parent_prenoms" class="input-field" placeholder="Paul" />
            </div>
          </div>
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label class="field-lbl">E-mail parent</label>
              <input v-model="form.parent_email" type="email" class="input-field" :class="{'border-red-400': errors.parent_email}" placeholder="parent@email.com" />
              <p v-if="errors.parent_email" class="field-err">{{ errors.parent_email[0] }}</p>
            </div>
            <div>
              <label class="field-lbl">Téléphone parent *</label>
              <input v-model="form.parent_telephone" class="input-field" :class="{'border-red-400': errors.parent_telephone}" placeholder="+225 05 00 00 00 00" />
              <p v-if="errors.parent_telephone" class="field-err">{{ errors.parent_telephone[0] }}</p>
            </div>
          </div>
          <div>
            <label class="field-lbl">Lien de parenté</label>
            <select v-model="form.parent_lien" class="input-field">
              <option value="Père">Père</option>
              <option value="Mère">Mère</option>
              <option value="Tuteur">Tuteur</option>
              <option value="Tutrice">Tutrice</option>
            </select>
          </div>
        </div>

        <p v-if="globalErr" class="text-red-500 text-sm text-center">{{ globalErr }}</p>
      </form>
      <template #footer>
        <button @click="closeModal" class="btn-secondary">Annuler</button>
        <button @click="save" :disabled="saving" class="btn-primary">
          {{ saving ? 'Enregistrement...' : (editing ? 'Modifier' : 'Inscrire') }}
        </button>
      </template>
    </Modal>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { adminApi } from '@/api'
import Modal from '@/components/Modal.vue'

const etudiants    = ref([])
const filieres     = ref([])
const filterFiliere = ref('')
const search       = ref('')
const modalOpen    = ref(false)
const editing      = ref(null)
const errors       = ref({})
const globalErr    = ref('')
const saving       = ref(false)

const emptyForm = () => ({
  matricule:'', nom:'', prenoms:'', email:'', sexe:'', fk_filiere:'', telephone:'',
  parent_nom:'', parent_prenoms:'', parent_email:'', parent_telephone:'', parent_lien:'Père',
})
const form = ref(emptyForm())
const total = computed(() => etudiants.value.length)
const filtered = computed(() => {
  let list = etudiants.value
  if (filterFiliere.value) list = list.filter(e => e.fk_filiere === filterFiliere.value)
  if (search.value) {
    const s = search.value.toLowerCase()
    list = list.filter(e =>
      e.nom?.toLowerCase().includes(s) ||
      e.prenoms?.toLowerCase().includes(s) ||
      e.matricule?.toLowerCase().includes(s)
    )
  }
  return list
})

const load = async () => {
  const p = filterFiliere.value ? { filiere_id: filterFiliere.value } : {}
  etudiants.value = (await adminApi.getEtudiants(p)).data
}
const openModal = (e = null) => {
  editing.value  = e
  errors.value   = {}
  globalErr.value = ''
  form.value     = e
    ? { ...emptyForm(), matricule:e.matricule, nom:e.nom, prenoms:e.prenoms||'',
        sexe:e.sexe||'', fk_filiere:e.fk_filiere, telephone:e.telephone||'' }
    : emptyForm()
  modalOpen.value = true
}
const closeModal = () => { modalOpen.value = false }
const save = async () => {
  saving.value = true; errors.value = {}; globalErr.value = ''
  try {
    if (editing.value) await adminApi.updateEtudiant(editing.value.id, form.value)
    else               await adminApi.createEtudiant(form.value)
    closeModal(); await load()
  } catch (e) {
    const d = e.response?.data
    if (d?.errors) errors.value = d.errors
    else globalErr.value = d?.message || 'Erreur lors de l\'enregistrement.'
  } finally { saving.value = false }
}
const del = async (e) => {
  if (!confirm(`Supprimer ${e.nom} ${e.prenoms} ?`)) return
  try { await adminApi.deleteEtudiant(e.id); await load() }
  catch (err) { alert(err.response?.data?.message || 'Erreur') }
}
onMounted(async () => {
  filieres.value = (await adminApi.getFilieres()).data
  await load()
})
</script>

<style scoped>
.field-lbl  { display:block; font-size:11px; font-weight:700; color:var(--c-text-sub); text-transform:uppercase; letter-spacing:.07em; margin-bottom:5px; }
.field-err  { color:#ef4444; font-size:11.5px; margin-top:3px; font-weight:500; }
.action-btn { font-size:12px; font-weight:600; background:none; border:none; cursor:pointer; }
.action-btn:hover { opacity:.7; }
.form-section { padding:16px; border-radius:14px; background:var(--c-primary-pale); border:1px solid var(--c-border); }
.form-section-parent { background: rgba(34,197,94,.05); border-color:rgba(34,197,94,.25); }
.form-section-title { font-size:12px; font-weight:800; color:var(--c-text-sub); text-transform:uppercase; letter-spacing:.08em; margin-bottom:12px; }
</style>
