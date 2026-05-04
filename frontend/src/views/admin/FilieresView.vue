<template>
  <div class="space-y-6">
    <div class="page-header">
      <div class="flex items-center gap-3"><div>
          <h2 class="font-display text-xl font-bold" style="color:var(--c-text)">Filières</h2>
          <p class="text-xs" style="color:var(--c-text-sub)">Gestion des filières et niveaux</p>
        </div>
      </div>
      <button @click="open()" class="btn-primary gap-2">＋ Nouvelle filière</button>
    </div>

    <div class="card p-0 overflow-hidden animate-fade-up">
      <table class="data-table">
        <thead><tr>
          <th>Code</th><th>Nom</th><th>Niveau</th><th class="text-right">Actions</th>
        </tr></thead>
        <tbody>
          <tr v-if="loading"><td colspan="4" class="text-center py-10"><div class="skeleton h-4 w-32 mx-auto rounded"></div></td></tr>
          <tr v-else-if="!items.length"><td colspan="4" class="text-center py-10" style="color:var(--c-text-sub)">Aucune filière.</td></tr>
          <tr v-for="f in items" :key="f.id">
            <td><span class="font-mono font-bold text-sm" style="color:var(--c-primary)">{{ f.code }}</span></td>
            <td class="font-medium" style="color:var(--c-text)">{{ f.nom }}</td>
            <td style="color:var(--c-text-sub)">{{ f.niveau || '—' }}</td>
            <td class="text-right">
              <button @click="open(f)" class="action-btn" style="color:var(--c-primary)">Modifier</button>
              <button @click="del(f)"  class="action-btn text-red-500 ml-2">Supprimer</button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <Modal :show="modalOpen" :title="editing ? 'Modifier la filière' : 'Nouvelle filière'" icon="🎓" @close="modalOpen=false">
      <form @submit.prevent="save" class="space-y-4">
        <div class="grid grid-cols-2 gap-3">
          <div><label class="field-lbl">Code *</label><input v-model="form.code" required class="input-field" placeholder="M1-MBDS" /></div>
          <div><label class="field-lbl">Niveau</label><input v-model="form.niveau" class="input-field" placeholder="Master 1" /></div>
        </div>
        <div><label class="field-lbl">Nom *</label><input v-model="form.nom" required class="input-field" /></div>
        <p v-if="err" class="text-red-500 text-sm">{{ err }}</p>
      </form>
      <template #footer>
        <button @click="modalOpen=false" class="btn-secondary">Annuler</button>
        <button @click="save" :disabled="saving" class="btn-primary">{{ saving ? 'Enregistrement...' : (editing ? 'Modifier' : 'Créer') }}</button>
      </template>
    </Modal>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { adminApi } from '@/api'
import Modal from '@/components/Modal.vue'

const items = ref([]), loading = ref(false)
const modalOpen = ref(false), editing = ref(null), err = ref(''), saving = ref(false)
const form = ref({ code:'', nom:'', niveau:'' })

const load = async () => { loading.value=true; items.value=(await adminApi.getFilieres()).data; loading.value=false }
const open = (f=null) => { editing.value=f; form.value=f?{code:f.code,nom:f.nom,niveau:f.niveau||''}:{code:'',nom:'',niveau:''}; err.value=''; modalOpen.value=true }
const save = async () => {
  saving.value=true; err.value=''
  try {
    if (editing.value) await adminApi.updateFiliere(editing.value.id, form.value)
    else               await adminApi.createFiliere(form.value)
    modalOpen.value=false; await load()
  } catch(e) { err.value=e.response?.data?.message||'Erreur' } finally { saving.value=false }
}
const del = async (f) => {
  if (!confirm('Supprimer "'+f.nom+'" ?')) return
  try { await adminApi.deleteFiliere(f.id); await load() } catch(e) { alert(e.response?.data?.message||'Erreur') }
}
onMounted(load)
</script>
<style scoped>
.field-lbl { display:block; font-size:11px; font-weight:700; color:var(--c-text-sub); text-transform:uppercase; letter-spacing:.07em; margin-bottom:5px; }
.action-btn { font-size:12px; font-weight:600; background:none; border:none; cursor:pointer; transition:opacity .15s; }
.action-btn:hover { opacity:.7; }
</style>
