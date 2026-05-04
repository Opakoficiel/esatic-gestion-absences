<template>
  <div class="stat-card animate-fade-up" :style="{ animationDelay: delay + 'ms' }">
    <div class="stat-bar"></div>
    <div class="stat-ico" :class="colorClass">{{ icon }}</div>
    <div class="flex-1 min-w-0">
      <p class="stat-val animate-count-up" :style="{ animationDelay: (delay+100)+'ms' }">{{ value }}</p>
      <p class="stat-lbl">{{ label }}</p>
    </div>
  </div>
</template>
<script setup>
defineProps({
  icon:       { type: String,  default: '📊' },
  value:      { type: [String, Number], default: 0 },
  label:      { type: String,  default: '' },
  colorClass: { type: String,  default: 'ic-blue' },
  delay:      { type: Number,  default: 0 },
})
</script>
<style scoped>
.stat-card {
  display:flex; align-items:center; gap:14px;
  padding:20px; background:var(--c-surface); border-radius:18px;
  border:1px solid var(--c-border);
  box-shadow:var(--shadow);
  transition:all .28s; position:relative; overflow:hidden;
}
.stat-card:hover { transform:translateY(-3px); box-shadow:var(--shadow-lg); border-color:var(--c-primary); }
.stat-bar {
  position:absolute; top:0; left:0; right:0; height:3px;
  background:linear-gradient(90deg, var(--c-primary), var(--c-accent));
  border-radius:0 0 3px 3px;
}
.stat-ico {
  width:50px; height:50px; border-radius:14px;
  display:flex; align-items:center; justify-content:center;
  font-size:22px; flex-shrink:0;
}
/* Light mode icon bg */
.ic-blue   { background:rgba(0,123,189,.1); }
.ic-red    { background:rgba(239,68,68,.1); }
.ic-green  { background:rgba(34,197,94,.1); }
.ic-amber  { background:rgba(245,158,11,.1); }
.ic-purple { background:rgba(139,92,246,.1); }
.ic-teal   { background:rgba(20,184,166,.1); }
/* Dark mode — slightly more vibrant */
.dark .ic-blue   { background:rgba(26,172,223,.15); }
.dark .ic-red    { background:rgba(248,113,113,.14); }
.dark .ic-green  { background:rgba(74,222,128,.12); }
.dark .ic-amber  { background:rgba(251,191,36,.12); }
.dark .ic-purple { background:rgba(196,181,253,.12); }
.dark .ic-teal   { background:rgba(94,234,212,.12); }
.stat-val { font-family:'Syne',sans-serif; font-size:28px; font-weight:800; line-height:1; color:var(--c-text); }
.stat-lbl { font-size:12px; color:var(--c-text-sub); margin-top:4px; font-weight:500; }
</style>
