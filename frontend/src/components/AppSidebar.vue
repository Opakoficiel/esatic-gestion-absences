<template>
  <aside class="sidebar" :class="{ collapsed }">

    <!-- ══ LOGO HEADER — only logo zone ══ -->
    <div class="sidebar-header" @click="collapsed = !collapsed" title="Agrandir / Réduire">
      <transition name="logo-fade">
        <div v-if="!collapsed" key="full" class="logo-box-wrap">
          <img src="/esatic-logo.jpg" alt="ESATIC" class="logo-full" />
        </div>
        <div v-else key="mini" class="logo-mini">
          <img src="/esatic-logo.jpg" alt="E" class="logo-mini-img" />
        </div>
      </transition>
      <span class="collapse-arrow" :class="{ rotated: collapsed }">‹</span>
    </div>

    <!-- Role pill -->
    <div v-if="!collapsed" class="role-pill">
      <span class="role-pulse"></span>
      <span class="role-text">{{ auth.role }}</span>
      <span class="ml-auto text-sm">{{ roleIcon }}</span>
    </div>

    <!-- Navigation -->
    <nav class="sidebar-nav">
      <p v-if="!collapsed" class="nav-section-lbl">Navigation</p>
      <router-link
        v-for="item in navItems" :key="item.to"
        :to="item.to"
        class="nav-item"
        :class="{ active: isActive(item.to) }"
        :title="collapsed ? item.label : undefined">
        <span class="nav-ico">{{ item.icon }}</span>
        <span v-if="!collapsed" class="flex-1">{{ item.label }}</span>
      </router-link>
    </nav>

    <!-- Footer -->
    <div class="sidebar-footer">
      <!-- Theme toggle -->
      <button @click="themeStore.toggle()" class="theme-row" :title="isDark ? 'Mode clair' : 'Mode sombre'">
        <span class="text-base">{{ isDark ? '☀️' : '🌙' }}</span>
        <span v-if="!collapsed" class="text-xs font-medium opacity-70">
          {{ isDark ? 'Mode clair' : 'Mode sombre' }}
        </span>
      </button>

      <!-- User row -->
      <div class="user-row">
        <div class="user-ava">{{ initials }}</div>
        <div v-if="!collapsed" class="flex-1 min-w-0">
          <p class="text-xs font-semibold text-white truncate">{{ auth.displayName }}</p>
          <p class="text-[10px] truncate opacity-50 text-white">{{ auth.user?.email }}</p>
        </div>
        <button v-if="!collapsed" @click="handleLogout" class="logout-btn" title="Déconnexion">🚪</button>
      </div>
      <button v-if="collapsed" @click="handleLogout" class="logout-btn w-full justify-center" title="Déconnexion">🚪</button>
    </div>
  </aside>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useThemeStore } from '@/stores/theme'

const auth = useAuthStore(), themeStore = useThemeStore()
const isDark = computed(() => themeStore.isDark)
const route = useRoute(), router = useRouter()
const collapsed = ref(false)

const adminNav = [
  { to:'/admin/dashboard',      icon:'📊', label:'Tableau de bord' },
  { to:'/admin/filieres',       icon:'🎓', label:'Filières' },
  { to:'/admin/matieres',       icon:'📚', label:'Matières' },
  { to:'/admin/enseignants',    icon:'👨‍🏫', label:'Enseignants' },
  { to:'/admin/etudiants',      icon:'👩‍🎓', label:'Étudiants' },
  { to:'/admin/seances',        icon:'📅', label:'Séances' },
  { to:'/admin/absences',       icon:'📋', label:'Absences' },
  { to:'/admin/justifications', icon:'✅', label:'Justifications' },
]
const ensNav  = [{ to:'/enseignant/dashboard', icon:'📅', label:'Mes Séances' }]
const etudNav = [
  { to:'/etudiant/dashboard', icon:'🏠', label:'Accueil' },
  { to:'/etudiant/absences',  icon:'📋', label:'Mes Absences' },
]

const navItems = computed(() => auth.isAdmin ? adminNav : auth.isEnseignant ? ensNav : etudNav)
const isActive  = (p) => route.path.startsWith(p)
const roleIcon  = computed(() => ({ ADMIN:'👑', ENSEIGNANT:'🎓', ETUDIANT:'📚' }[auth.role] || '👤'))
const initials  = computed(() => (auth.displayName || 'U').charAt(0).toUpperCase())
const handleLogout = () => { auth.logout(); router.push('/login') }
</script>

<style scoped>
/* ── Sidebar shell ── */
.sidebar {
  width: 240px; min-height: 100vh;
  display: flex; flex-direction: column; flex-shrink: 0;
  /* Light mode: deep navy-to-blue gradient */
  background: linear-gradient(180deg, #001e33 0%, #003a60 50%, #0068a8 100%);
  border-right: 1px solid rgba(255,255,255,.07);
  box-shadow: 4px 0 30px rgba(0,0,0,.25);
  transition: width .32s cubic-bezier(.16,1,.3,1);
  position: relative;
}
.sidebar::after {
  content:''; position:absolute; right:0; top:8%; bottom:8%; width:1px;
  background: linear-gradient(180deg, transparent, rgba(0,192,224,.35), transparent);
}
.sidebar.collapsed { width: 68px; }

/* ── Logo header ── */
.logo-box-wrap {
  background: #ffffff;
  border-radius: 8px;
  padding: 4px 10px;
  box-shadow: 0 2px 10px rgba(0,0,0,.25);
  display: inline-flex;
  align-items: center;
  flex-shrink: 1; min-width: 0;
}
.sidebar-header {
  padding: 18px 14px 14px;
  display: flex; align-items: center; justify-content: space-between;
  border-bottom: 1px solid rgba(255,255,255,.08);
  cursor: pointer; min-height: 70px;
}
/* Full logo — white, clearly visible */
.logo-full {
  height: 30px; width: auto; max-width: 150px;
  object-fit: contain;
  display: block;
  transition: all .3s;
}
/* Mini logo (collapsed) */
.logo-mini {
  width: 36px; height: 36px; border-radius: 10px; overflow: hidden;
  background: rgba(0,192,224,.2); flex-shrink: 0;
}
.logo-mini-img {
  width: 100%; height: 100%; object-fit: cover; object-position: left center;
  filter: brightness(0) invert(1);
}
/* Collapse arrow */
.collapse-arrow {
  color: rgba(255,255,255,.55); font-size: 18px; font-weight: 700;
  transition: transform .32s; line-height: 1; flex-shrink: 0;
}
.collapse-arrow.rotated { transform: rotate(180deg); }

/* Logo fade transition */
.logo-fade-enter-active, .logo-fade-leave-active { transition: opacity .2s ease; }
.logo-fade-enter-from, .logo-fade-leave-to { opacity: 0; }

/* ── Role pill ── */
.role-pill {
  display:flex; align-items:center; gap:8px;
  margin: 8px 12px 4px; padding: 7px 10px;
  background: rgba(0,192,224,.12); border: 1px solid rgba(0,192,224,.22);
  border-radius: 9px;
}
.role-pulse {
  width:7px; height:7px; border-radius:50%;
  background: #00c2e0;
  box-shadow: 0 0 0 3px rgba(0,194,224,.25);
  animation: pulseDot 1.5s ease-in-out infinite;
  flex-shrink:0;
}
.role-text { font-size:10.5px; font-weight:800; color:rgba(255,255,255,.65); text-transform:uppercase; letter-spacing:.07em; }

/* ── Nav ── */
.sidebar-nav { flex:1; padding:8px 10px; overflow-y:auto; }
.nav-section-lbl {
  font-size:9.5px; font-weight:800; color:rgba(255,255,255,.22);
  text-transform:uppercase; letter-spacing:.12em; padding:8px 10px 4px;
}
.nav-item {
  display:flex; align-items:center; gap:11px;
  padding:9px 12px; border-radius:11px; text-decoration:none;
  color:rgba(255,255,255,.55); font-size:13.5px; font-weight:500;
  transition:all .2s; position:relative; margin-bottom:1px;
}
.nav-item::before {
  content:''; position:absolute; left:0; top:25%; bottom:25%;
  width:3px; border-radius:0 3px 3px 0; background:#00c2e0; opacity:0; transition:opacity .2s;
}
.nav-item.active { background:rgba(0,192,224,.2); color:white; }
.nav-item.active::before { opacity:1; }
.nav-item:not(.active):hover { background:rgba(255,255,255,.09); color:rgba(255,255,255,.9); }
.nav-ico { font-size:17px; flex-shrink:0; }

/* ── Footer ── */
.sidebar-footer { padding:10px 10px 14px; border-top:1px solid rgba(255,255,255,.07); display:flex; flex-direction:column; gap:6px; }
.theme-row {
  display:flex; align-items:center; gap:9px; width:100%;
  padding:8px 12px; border-radius:10px; border:none; cursor:pointer;
  background:rgba(255,255,255,.07); transition:background .2s; color:white;
}
.theme-row:hover { background:rgba(255,255,255,.14); }
.user-row {
  display:flex; align-items:center; gap:9px;
  padding:8px 10px; border-radius:11px; background:rgba(255,255,255,.07);
}
.user-ava {
  width:30px; height:30px; border-radius:9px; flex-shrink:0;
  background:linear-gradient(135deg,#007bbd,#00c2e0);
  display:flex; align-items:center; justify-content:center;
  color:white; font-size:12px; font-weight:800;
  box-shadow:0 2px 8px rgba(0,123,189,.45);
}
.logout-btn {
  display:flex; align-items:center; justify-content:center;
  padding:5px; border-radius:7px; border:none; cursor:pointer; font-size:15px;
  background:rgba(239,68,68,.12); transition:all .2s;
}
.logout-btn:hover { background:rgba(239,68,68,.28); }
</style>
