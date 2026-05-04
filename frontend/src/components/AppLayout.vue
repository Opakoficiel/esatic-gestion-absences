<template>
  <div class="app-layout" :class="{ dark: isDark }">
    <AppSidebar />
    <div class="app-main">
      <AppNavbar />
      <main class="app-content">
        <router-view v-slot="{ Component }">
          <Transition name="page" mode="out-in">
            <component :is="Component" />
          </Transition>
        </router-view>
      </main>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import AppSidebar from './AppSidebar.vue'
import AppNavbar  from './AppNavbar.vue'
import { useThemeStore } from '@/stores/theme'

const isDark = computed(() => useThemeStore().isDark)
</script>

<style scoped>
.app-layout {
  display: flex; height: 100vh; overflow: hidden;
  background: var(--c-bg); transition: background .3s;
}
.app-main   { flex:1; display:flex; flex-direction:column; overflow:hidden; min-width:0; }
.app-content { flex:1; overflow-y:auto; padding:24px 28px; }
@media (max-width:768px) { .app-content { padding:14px; } }
</style>
