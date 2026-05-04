<template>
  <div :class="{ dark: isDark }" class="login-root">
    <div class="login-bg">
      <div class="orb orb-1"></div>
      <div class="orb orb-2"></div>
      <div class="grid-lines"></div>

      <button @click="themeStore.toggle()" class="theme-fab">
        {{ isDark ? '☀️' : '🌙' }}
      </button>

      <div class="login-card animate-scale-in">

        <!-- BANNER: white logo area + blue subtitle strip -->
        <div class="banner">
          <div class="banner-glow"></div>
          <!-- White box containing the logo at natural colors -->
          <div class="logo-box">
            <img src="/esatic-logo.jpg"
                 alt="ESATIC – École Supérieure Africaine des TIC"
                 class="logo-img animate-float" />
          </div>
          <p class="banner-sub">SYSTÈME DE GESTION DES ABSENCES</p>
          <div class="banner-wave"></div>
        </div>

        <!-- FORM -->
        <div class="form-area">
          <h2 class="form-title animate-fade-up">Connexion</h2>
          <p class="form-sub animate-fade-up d-100">Accédez à votre espace personnel</p>

          <form @submit.prevent="handleLogin" class="mt-6 space-y-5">
            <div class="animate-fade-up d-150">
              <label class="f-label">Adresse e-mail</label>
              <div class="f-wrap">
                <span class="f-ico">✉</span>
                <input v-model="form.email" type="email" required
                       placeholder="vous@esatic.ci" class="input-field pl-10" />
              </div>
            </div>

            <div class="animate-fade-up d-200">
              <label class="f-label">Mot de passe</label>
              <div class="f-wrap">
                <span class="f-ico">🔒</span>
                <input v-model="form.password" :type="showPwd ? 'text' : 'password'"
                       required placeholder="••••••••" class="input-field pl-10 pr-11" />
                <button type="button" @click="showPwd = !showPwd" class="f-eye">
                  {{ showPwd ? '🙈' : '👁' }}
                </button>
              </div>
            </div>

            <Transition name="err">
              <div v-if="error" class="err-box">⚠ {{ error }}</div>
            </Transition>

            <div class="animate-fade-up d-250 pt-1">
              <button type="submit" :disabled="loading" class="btn-primary w-full py-3.5 text-base">
                <template v-if="loading">
                  <span class="dots"><span></span><span></span><span></span></span>
                </template>
                <template v-else>Se connecter →</template>
              </button>
            </div>
          </form>

          <div class="demo-section animate-fade-up d-300">
            <p class="demo-label">Accès rapide démo</p>
            <div class="grid grid-cols-3 gap-2">
              <button v-for="h in hints" :key="h.email" @click="fill(h)" class="demo-chip">
                <span class="text-xl">{{ h.icon }}</span>
                <span class="demo-chip-label">{{ h.label }}</span>
              </button>
            </div>
          </div>
        </div>
      </div>

      <p class="copyright">© 2025 ESATIC – École Supérieure Africaine des TIC</p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useThemeStore } from '@/stores/theme'

const router = useRouter()
const auth = useAuthStore()
const themeStore = useThemeStore()
const isDark = computed(() => themeStore.isDark)

const form    = ref({ email: '', password: '' })
const loading = ref(false), error = ref(''), showPwd = ref(false)

const hints = [
  { label: 'Admin',      icon: '👑', email: 'admin1@esatic.ci', password: 'Admin@Esatic2024' },
  { label: 'Enseignant', icon: '🎓', email: 'prof1@esatic.ci',  password: 'Prof@Esatic2024' },
  { label: 'Étudiant',   icon: '📚', email: 'etud1@esatic.ci',  password: 'Etud@Esatic2024' },
]
const fill = (h) => { form.value.email = h.email; form.value.password = h.password; error.value = '' }
const handleLogin = async () => {
  error.value = ''; loading.value = true
  try {
    const user = await auth.login(form.value.email, form.value.password)
    const map = { ADMIN:'/admin', ENSEIGNANT:'/enseignant', ETUDIANT:'/etudiant' }
    router.push(map[user.role] || '/')
  } catch(e) {
    error.value = e.response?.data?.message || 'Identifiants incorrects. Vérifiez et réessayez.'
  } finally { loading.value = false }
}
</script>

<style scoped>
.login-root { min-height: 100vh; }

.login-bg {
  min-height: 100vh;
  display: flex; align-items: center; justify-content: center;
  padding: 1rem; position: relative; overflow: hidden;
  background: linear-gradient(160deg, #001624 0%, #003a5c 35%, #006ea8 70%, #0090d0 100%);
}
.dark .login-bg {
  background: linear-gradient(160deg, #000c14 0%, #001829 35%, #002d47 70%, #003d5c 100%);
}

.grid-lines {
  position: absolute; inset: 0; pointer-events: none;
  background-image:
    linear-gradient(rgba(255,255,255,.03) 1px, transparent 1px),
    linear-gradient(90deg, rgba(255,255,255,.03) 1px, transparent 1px);
  background-size: 52px 52px;
}
.orb { position:absolute; border-radius:50%; filter:blur(100px); pointer-events:none; }
.orb-1 { width:520px; height:520px; background:rgba(0,192,224,.16); top:-160px; right:-100px; animation:orbFloat1 9s ease-in-out infinite; }
.orb-2 { width:380px; height:380px; background:rgba(0,60,100,.5); bottom:-100px; left:-60px; animation:orbFloat2 11s ease-in-out infinite; }

.theme-fab {
  position:fixed; top:18px; right:18px; z-index:100;
  width:42px; height:42px; border-radius:12px; border:none; cursor:pointer;
  background:rgba(255,255,255,.12); backdrop-filter:blur(10px);
  font-size:18px; display:flex; align-items:center; justify-content:center;
  box-shadow:0 4px 16px rgba(0,0,0,.25); transition:all .2s;
}
.theme-fab:hover { background:rgba(255,255,255,.22); transform:scale(1.08); }

/* Card */
.login-card {
  width:100%; max-width:440px;
  background: var(--c-surface);
  border-radius:24px; overflow:hidden;
  box-shadow:0 40px 100px rgba(0,0,0,.45), 0 0 0 1px rgba(255,255,255,.1);
  transition:background .3s;
}

/* ─ Banner ─ */
.banner {
  position:relative; overflow:hidden; padding:28px 32px 22px;
  text-align:center;
  background:linear-gradient(145deg, #001624 0%, #00457a 55%, #007bbd 100%);
}
.banner-glow {
  position:absolute; inset:0;
  background:radial-gradient(circle at 50% 85%, rgba(0,192,224,.28), transparent 65%);
}

/* ── WHITE logo box — logo at natural colours on white ── */
.logo-box {
  position: relative; z-index: 2;
  display: inline-flex;
  align-items: center; justify-content: center;
  background: #ffffff;
  border-radius: 12px;
  padding: 10px 20px;
  box-shadow: 0 6px 24px rgba(0,0,0,.3), 0 0 0 1px rgba(255,255,255,.6);
}
.logo-img {
  /* Show at natural colours — no filter needed */
  height: 52px;
  width: auto;
  max-width: 260px;
  object-fit: contain;
  display: block;
}

.banner-sub {
  color:rgba(255,255,255,.6); font-size:10.5px; font-weight:700;
  letter-spacing:.14em; text-transform:uppercase;
  margin-top:14px; position:relative; z-index:1;
}
.banner-wave {
  position:absolute; bottom:-1px; left:0; right:0; height:24px;
  background: var(--c-surface);
  clip-path:ellipse(58% 100% at 50% 100%);
  transition:background .3s;
}

/* Form area */
.form-area { padding:28px 32px 34px; }
.form-title { font-family:'Syne',sans-serif; font-size:1.6rem; font-weight:800; color:var(--c-primary); }
.form-sub   { font-size:.875rem; color:var(--c-text-sub); margin-top:4px; }

.f-label { display:block; font-size:11px; font-weight:700; color:var(--c-text-sub); text-transform:uppercase; letter-spacing:.08em; margin-bottom:6px; }
.f-wrap  { position:relative; }
.f-ico   { position:absolute; left:12px; top:50%; transform:translateY(-50%); font-size:13px; opacity:.42; pointer-events:none; }
.f-eye   { position:absolute; right:10px; top:50%; transform:translateY(-50%); background:none; border:none; cursor:pointer; font-size:15px; opacity:.42; transition:opacity .2s; }
.f-eye:hover { opacity:.85; }

.err-box {
  display:flex; align-items:center; gap:8px;
  background:rgba(239,68,68,.09); border:1px solid rgba(239,68,68,.3);
  color:#dc2626; font-size:13px; font-weight:500;
  padding:11px 14px; border-radius:12px;
}
.err-enter-active,.err-leave-active { transition:all .2s; }
.err-enter-from,.err-leave-to { opacity:0; transform:translateY(-5px); }

.dots { display:inline-flex; gap:5px; align-items:center; }
.dots span { width:6px; height:6px; border-radius:50%; background:white; animation:dotB .65s ease-in-out infinite; }
.dots span:nth-child(2){animation-delay:.13s} .dots span:nth-child(3){animation-delay:.26s}
@keyframes dotB { 0%,60%,100%{transform:translateY(0)} 30%{transform:translateY(-7px)} }

.demo-section { margin-top:22px; padding-top:18px; border-top:1px solid var(--c-border); }
.demo-label   { font-size:10.5px; font-weight:800; color:var(--c-text-muted); text-align:center; text-transform:uppercase; letter-spacing:.1em; margin-bottom:10px; }
.demo-chip {
  display:flex; flex-direction:column; align-items:center; gap:4px;
  padding:10px 6px; border-radius:12px; border:1.5px solid var(--c-border);
  background:var(--c-primary-pale); cursor:pointer; transition:all .22s;
}
.demo-chip:hover { background:var(--c-primary-soft); border-color:var(--c-primary); transform:translateY(-3px); box-shadow:0 6px 18px rgba(0,123,189,.2); }
.demo-chip-label { font-size:11px; font-weight:700; color:var(--c-primary); }

.copyright {
  position:absolute; bottom:16px; left:50%; transform:translateX(-50%);
  color:rgba(255,255,255,.28); font-size:11px; white-space:nowrap;
}

/* Responsive */
@media (max-width: 480px) {
  .login-card { border-radius: 18px; }
  .banner { padding: 22px 20px 18px; }
  .logo-img { height: 40px; }
  .form-area { padding: 20px 20px 24px; }
}
</style>
