<template>
  <Teleport to="body">
    <Transition name="modal">
      <div v-if="show" class="modal-backdrop" @click.self="$emit('close')">
        <div class="modal-box animate-scale-in">
          <div class="modal-hdr">
            <div class="modal-hdr-icon" v-if="icon">{{ icon }}</div>
            <h3 class="font-display font-bold text-lg" style="color:var(--c-text)">{{ title }}</h3>
            <button @click="$emit('close')" class="modal-close">✕</button>
          </div>
          <div class="modal-body"><slot /></div>
          <div v-if="$slots.footer" class="modal-ftr"><slot name="footer" /></div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
defineProps({ show: Boolean, title: String, icon: { type: String, default: '' } })
defineEmits(['close'])
</script>

<style scoped>
.modal-backdrop {
  position: fixed; inset: 0; z-index: 50;
  display: flex; align-items: center; justify-content: center; padding: 16px;
  background: rgba(0,0,0,.55); backdrop-filter: blur(10px);
}
.modal-box {
  background: var(--c-surface);
  border: 1px solid var(--c-border);
  border-radius: 24px; width: 100%; max-width: 520px; max-height: 90vh; overflow-y: auto;
  box-shadow: var(--shadow-xl);
  transition: background .3s, border-color .3s;
}
.modal-hdr {
  display: flex; align-items: center; gap: 10px;
  padding: 20px 24px 16px; border-bottom: 1px solid var(--c-border);
}
.modal-hdr-icon { font-size: 22px; }
.modal-close {
  margin-left: auto; width: 30px; height: 30px; border-radius: 8px; border: none;
  background: var(--c-primary-pale); color: var(--c-text-sub); cursor: pointer;
  font-size: 12px; display: flex; align-items: center; justify-content: center;
  transition: all .2s;
}
.modal-close:hover { background: rgba(239,68,68,.15); color: #ef4444; }
.modal-body { padding: 20px 24px; }
.modal-ftr { padding: 14px 24px 20px; border-top: 1px solid var(--c-border); display: flex; justify-content: flex-end; gap: 10px; }
.modal-enter-active, .modal-leave-active { transition: all .25s cubic-bezier(.16,1,.3,1); }
.modal-enter-from, .modal-leave-to { opacity: 0; }
.modal-enter-from .modal-box, .modal-leave-to .modal-box { transform: scale(.93) translateY(12px); }
</style>
