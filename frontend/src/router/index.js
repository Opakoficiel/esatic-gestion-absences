import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/LoginView.vue'),
    meta: { public: true }
  },
  // ── Admin ──────────────────────────────────────────────────
  {
    path: '/admin',
    component: () => import('@/components/AppLayout.vue'),
    meta: { role: 'ADMIN' },
    children: [
      { path: '',             redirect: '/admin/dashboard' },
      { path: 'dashboard',   name: 'AdminDashboard',   component: () => import('@/views/admin/DashboardView.vue') },
      { path: 'filieres',    name: 'AdminFilieres',    component: () => import('@/views/admin/FilieresView.vue') },
      { path: 'matieres',    name: 'AdminMatieres',    component: () => import('@/views/admin/MatieresView.vue') },
      { path: 'enseignants', name: 'AdminEnseignants', component: () => import('@/views/admin/EnseignantsView.vue') },
      { path: 'etudiants',   name: 'AdminEtudiants',   component: () => import('@/views/admin/EtudiantsView.vue') },
      { path: 'seances',     name: 'AdminSeances',     component: () => import('@/views/admin/SeancesView.vue') },
      { path: 'absences',    name: 'AdminAbsences',    component: () => import('@/views/admin/AbsencesView.vue') },
      { path: 'justifications', name: 'AdminJustifications', component: () => import('@/views/admin/JustificationsView.vue') },
    ]
  },
  // ── Enseignant ──────────────────────────────────────────────
  {
    path: '/enseignant',
    component: () => import('@/components/AppLayout.vue'),
    meta: { role: 'ENSEIGNANT' },
    children: [
      { path: '',          redirect: '/enseignant/dashboard' },
      { path: 'dashboard', name: 'EnseignantDashboard', component: () => import('@/views/enseignant/DashboardView.vue') },
      { path: 'appel/:id', name: 'EnseignantAppel',     component: () => import('@/views/enseignant/AppelView.vue') },
    ]
  },
  // ── Étudiant ───────────────────────────────────────────────
  {
    path: '/etudiant',
    component: () => import('@/components/AppLayout.vue'),
    meta: { role: 'ETUDIANT' },
    children: [
      { path: '',          redirect: '/etudiant/dashboard' },
      { path: 'dashboard', name: 'EtudiantDashboard', component: () => import('@/views/etudiant/DashboardView.vue') },
      { path: 'absences',  name: 'EtudiantAbsences',  component: () => import('@/views/etudiant/MesAbsencesView.vue') },
    ]
  },
  { path: '/', redirect: '/login' },
  { path: '/:pathMatch(.*)*', redirect: '/login' }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach(async (to, from, next) => {
  const auth = useAuthStore()
  if (to.meta.public) return next()

  if (!auth.isAuthenticated) return next('/login')

  if (!auth.user) {
    try { await auth.fetchMe() } catch { return next('/login') }
  }

  if (to.meta.role && auth.role !== to.meta.role) {
    const roleMap = { ADMIN: '/admin', ENSEIGNANT: '/enseignant', ETUDIANT: '/etudiant' }
    return next(roleMap[auth.role] || '/login')
  }

  next()
})

export default router
