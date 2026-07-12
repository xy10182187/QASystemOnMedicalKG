<script setup lang="ts">
defineProps<{ subtitle: string }>()
</script>

<template>
  <header class="app-header">
    <div class="brand">
      <span class="brand-mark" aria-hidden="true">KG</span>
      <div>
        <h1 class="brand-title">医疗知识图谱</h1>
        <p class="brand-subtitle">{{ subtitle }}</p>
      </div>
    </div>
    <span class="header-note">仅用于知识展示，不构成医疗建议</span>
  </header>
</template>

<style scoped>
.app-header { align-items: center; background: #ffffff; border-bottom: 1px solid #dfe7e9; display: flex; height: 56px; justify-content: space-between; padding: 0 24px; }
.brand { align-items: center; display: flex; gap: 10px; min-width: 0; }
.brand-mark { align-items: center; background: #167d78; color: #ffffff; display: inline-flex; font-size: 12px; font-weight: 800; height: 30px; justify-content: center; width: 30px; }
.brand-title { font-size: 17px; line-height: 1.2; margin: 0; }
.brand-subtitle { color: #627178; font-size: 12px; margin: 2px 0 0; }
.header-note { color: #627178; font-size: 12px; }
@media (max-width: 640px) { .app-header { padding: 0 14px; } .header-note { display: none; } }
</style>