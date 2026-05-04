<template>
  <div class="space-y-6">
    <div class="flex items-center gap-3 animate-fade-up"><div>
        <h2 class="font-display text-2xl font-bold" style="color:var(--c-text)">Mes Absences</h2>
        <p class="text-sm" style="color:var(--c-text-sub)">Consultez et justifiez vos absences</p>
      </div>
    </div>

    <div v-if="data" class="grid grid-cols-2 md:grid-cols-4 gap-4">
      <StatCard icon="📋" :value="data.stats.total"      label="Total"       color-class="ic-blue"  :delay="0" />
      <StatCard icon="❌" :value="data.stats.absents"    label="Absences"    color-class="ic-red"   :delay="80" />
      <StatCard icon="⏳" :value="data.stats.en_attente" label="En attente"  color-class="ic-amber" :delay="160" />
      <StatCard icon="✅" :value="data.stats.justifiees" label="Justifiées"  color-class="ic-green" :delay="240" />
    </div>

    <div v-if="data" class="card p-0 overflow-hidden animate-fade-up d-300">
      <table class="data-table">
        <thead><tr>
          <th>Date</th><th>Matière</th><th>Horaire</th>
          <th class="text-center">Statut</th><th class="text-center">Justification</th>
          <th class="text-center">Action</th>
        </tr></thead>
        <tbody>
          <tr v-if="!data?.absences?.length">
            <td colspan="6" class="text-center py-16"><p class="font-bold" style="color:var(--c-text-sub)">Aucune absence 🎉</p>
            </td>
          </tr>
          <tr v-for="(a,i) in data?.absences" :key="a.id" class="animate-fade-up" :style="{animationDelay:i*30+'ms'}">
            <td class="font-semibold text-sm" style="color:var(--c-text)">{{ fmt(a.seance?.date_seance) }}</td>
            <td>
              <p class="font-semibold text-sm" style="color:var(--c-text)">{{ a.seance?.matiere?.nom }}</p>
              <p class="text-xs" style="color:var(--c-text-sub)">{{ a.seance?.matiere?.code }}</p>
            </td>
            <td class="text-sm" style="color:var(--c-text-sub)">
              {{ a.seance?.heure_debut?.substring(0,5) }} – {{ a.seance?.heure_fin?.substring(0,5) }}
            </td>
            <td class="text-center">
              <span :class="'badge-'+a.statut.toLowerCase()">{{ a.statut }}</span>
            </td>
            <td class="text-center">
              <span v-if="a.statut_justif!=='AUCUN'"
                    :class="'badge-'+a.statut_justif.toLowerCase().replace('_','-')">
                {{ a.statut_justif.replace('_',' ') }}
              </span>
              <span v-else class="text-xs" style="color:var(--c-text-sub)">—</span>
            </td>
            <td class="text-center">
              <button v-if="a.statut==='ABSENT' && a.statut_justif==='AUCUN'"
                      @click="openJustif(a)" class="btn-primary text-xs px-3 py-1.5">
                Justifier
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <div v-else class="skeleton h-64 rounded-2xl"></div>

    <!-- Justification Modal -->
    <Modal :show="justifOpen" title="Soumettre une justification" icon="📎" @close="justifOpen=false">
      <div class="space-y-4">
        <!-- Context -->
        <div class="p-3 rounded-xl text-sm" style="background:var(--c-primary-pale)">
          <p class="font-semibold" style="color:var(--c-text)">{{ selected?.seance?.matiere?.nom }}</p>
          <p style="color:var(--c-text-sub)">{{ fmt(selected?.seance?.date_seance) }}</p>
        </div>

        <!-- Motif -->
        <div>
          <label class="field-lbl">Motif de l'absence *</label>
          <textarea v-model="jForm.motif" rows="3" class="input-field resize-none"
                    :class="{'border-red-400': jErrors.motif}"
                    placeholder="Expliquez le motif de votre absence (min. 10 caractères)..."></textarea>
          <p v-if="jErrors.motif" class="field-err">{{ jErrors.motif[0] }}</p>
        </div>

        <!-- File upload (with camera option) -->
        <div>
          <label class="field-lbl">Pièce justificative</label>
          <div class="upload-zone" @dragover.prevent @drop.prevent="onDrop">
            <div v-if="!previewUrl && !jForm.file" class="upload-empty">
              <p class="text-3xl mb-2">📎</p>
              <p class="text-sm font-semibold" style="color:var(--c-text)">Glissez un fichier ici</p>
              <p class="text-xs mb-3" style="color:var(--c-text-sub)">PDF, JPG, PNG, HEIC — max 10 MB</p>
              <div class="flex justify-center gap-2 flex-wrap">
                <label class="btn-secondary text-xs px-3 py-2 cursor-pointer">
                  📁 Parcourir
                  <input type="file" @change="onFile" accept=".pdf,.jpg,.jpeg,.png,.heic,.webp" class="hidden" />
                </label>
                <!-- Camera capture — works on mobile devices -->
                <label class="btn-primary text-xs px-3 py-2 cursor-pointer" v-if="hasCamera">
                  📷 Prendre une photo
                  <input type="file" @change="onFile" accept="image/*" capture="environment" class="hidden" />
                </label>
              </div>
            </div>
            <div v-else class="upload-preview">
              <img v-if="previewUrl" :src="previewUrl" class="preview-img" alt="Aperçu" />
              <div v-else class="pdf-icon">📄</div>
              <div class="flex-1 min-w-0">
                <p class="text-sm font-semibold truncate" style="color:var(--c-text)">{{ jForm.file?.name }}</p>
                <p class="text-xs" style="color:var(--c-text-sub)">{{ fmtSize(jForm.file?.size) }}</p>
              </div>
              <button @click="clearFile" class="text-red-500 text-lg hover:opacity-70" title="Supprimer">✕</button>
            </div>
          </div>
          <p v-if="jErrors.fichier" class="field-err">{{ jErrors.fichier[0] }}</p>
        </div>

        <p v-if="jGlobalErr" class="text-red-500 text-sm">{{ jGlobalErr }}</p>
      </div>
      <template #footer>
        <button @click="justifOpen=false" class="btn-secondary">Annuler</button>
        <button @click="submitJustif" :disabled="jSaving" class="btn-primary">
          {{ jSaving ? 'Envoi en cours...' : 'Soumettre la justification' }}
        </button>
      </template>
    </Modal>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { etudiantApi } from '@/api'
import StatCard from '@/components/StatCard.vue'
import Modal    from '@/components/Modal.vue'

const data        = ref(null)
const justifOpen  = ref(false)
const selected    = ref(null)
const jErrors     = ref({})
const jGlobalErr  = ref('')
const jSaving     = ref(false)
const previewUrl  = ref('')
const jForm       = ref({ motif: '', file: null })

// Detect camera support
const hasCamera = ref(false)
if (typeof navigator !== 'undefined') {
  navigator.mediaDevices?.enumerateDevices().then(devices => {
    hasCamera.value = devices.some(d => d.kind === 'videoinput')
  }).catch(() => { hasCamera.value = true }) // assume true on mobile
}

const fmt     = (d) => d ? new Date(d).toLocaleDateString('fr-FR', { day:'numeric', month:'long', year:'numeric' }) : '—'
const fmtSize = (b) => !b ? '' : b < 1024*1024 ? `${(b/1024).toFixed(1)} KB` : `${(b/1024/1024).toFixed(1)} MB`

const load      = async () => { data.value = (await etudiantApi.getAbsences()).data }
const openJustif = (a) => {
  selected.value = a; jForm.value = { motif:'', file:null }
  jErrors.value = {}; jGlobalErr.value = ''; previewUrl.value = ''
  justifOpen.value = true
}
const clearFile  = () => { jForm.value.file = null; previewUrl.value = '' }
const processFile = (f) => {
  if (!f) return
  jForm.value.file = f
  if (f.type.startsWith('image/')) {
    const reader = new FileReader()
    reader.onload = e => { previewUrl.value = e.target.result }
    reader.readAsDataURL(f)
  } else { previewUrl.value = '' }
}
const onFile = (e) => processFile(e.target.files[0])
const onDrop = (e) => processFile(e.dataTransfer.files[0])

const submitJustif = async () => {
  jErrors.value = {}; jGlobalErr.value = ''
  if (!jForm.value.motif.trim()) {
    jErrors.value = { motif: ['Le motif est obligatoire.'] }; return
  }
  jSaving.value = true
  try {
    const fd = new FormData()
    fd.append('motif', jForm.value.motif)
    if (jForm.value.file) fd.append('fichier', jForm.value.file)
    await etudiantApi.justifier(selected.value.id, fd)
    justifOpen.value = false; await load()
  } catch (e) {
    const d = e.response?.data
    if (d?.errors) jErrors.value = d.errors
    else jGlobalErr.value = d?.message || 'Erreur lors de la soumission.'
  } finally { jSaving.value = false }
}
onMounted(load)
</script>

<style scoped>
.field-lbl { display:block; font-size:11px; font-weight:700; color:var(--c-text-sub); text-transform:uppercase; letter-spacing:.07em; margin-bottom:5px; }
.field-err { color:#ef4444; font-size:11.5px; margin-top:3px; font-weight:500; }
.upload-zone {
  border:2px dashed var(--c-border); border-radius:14px; overflow:hidden;
  transition:border-color .2s, background .2s;
}
.upload-zone:hover { border-color:var(--c-primary); }
.upload-empty { padding:24px 16px; text-align:center; }
.upload-preview {
  display:flex; align-items:center; gap:12px; padding:12px 16px;
  background:var(--c-primary-pale);
}
.preview-img { width:56px; height:56px; object-fit:cover; border-radius:8px; flex-shrink:0; border:1px solid var(--c-border); }
.pdf-icon    { width:56px; height:56px; border-radius:8px; background:rgba(239,68,68,.1); display:flex; align-items:center; justify-content:center; font-size:28px; flex-shrink:0; }
</style>
