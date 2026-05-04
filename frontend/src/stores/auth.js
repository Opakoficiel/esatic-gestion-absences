import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '@/api'

export const useAuthStore = defineStore('auth', () => {
  const user          = ref(null)
  const access_token  = ref(localStorage.getItem('access_token'))
  const refresh_token = ref(localStorage.getItem('refresh_token'))

  const isAuthenticated = computed(() => !!access_token.value)
  const role            = computed(() => user.value?.role)
  const isAdmin         = computed(() => role.value === 'ADMIN')
  const isEnseignant    = computed(() => role.value === 'ENSEIGNANT')
  const isEtudiant      = computed(() => role.value === 'ETUDIANT')

  // Display name — fix "Administrateur" hardcoded fallback
  const displayName = computed(() => {
    if (user.value?.etudiant)   return `${user.value.etudiant.prenoms || ''} ${user.value.etudiant.nom || ''}`.trim()
    if (user.value?.enseignant) return `${user.value.enseignant.prenoms || ''} ${user.value.enseignant.nom || ''}`.trim()
    if (user.value?.role === 'ADMIN') return user.value?.nom_complet || user.value?.email?.split('@')[0] || 'Admin'
    return user.value?.email?.split('@')[0] || 'Utilisateur'
  })

  async function login(email, password) {
    const r = await authApi.login({ email, password })
    access_token.value  = r.data.access_token
    refresh_token.value = r.data.refresh_token
    localStorage.setItem('access_token',  r.data.access_token)
    localStorage.setItem('refresh_token', r.data.refresh_token)
    user.value = r.data.user
    await fetchMe()
    return user.value
  }

  async function fetchMe() {
    if (!access_token.value) return
    try {
      const r = await authApi.me()
      user.value = r.data
    } catch { /* ignore */ }
  }

  function logout() {
    user.value = null
    access_token.value = null
    refresh_token.value = null
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
  }

  return { user, access_token, isAuthenticated, role, isAdmin, isEnseignant, isEtudiant,
           displayName, login, fetchMe, logout }
})
