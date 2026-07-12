<script setup lang="ts">
defineEmits<{ reset: []; clearHighlight: [] }>()
</script>

<template>
  <div class="graph-toolbar" aria-label="图谱工具">
    <button class="tool-button" title="恢复中心实体的初始关系" type="button" @click="$emit('reset')">重置图谱</button>
    <button class="tool-button" title="清除问答高亮" type="button" @click="$emit('clearHighlight')">清除高亮</button>
  </div>
</template>

<style scoped>
.graph-toolbar { display: flex; gap: 8px; }
.tool-button { background: #ffffff; border: 1px solid #c9d5d8; border-radius: 4px; color: #253339; cursor: pointer; min-height: 36px; padding: 0 10px; }
.tool-button:hover, .tool-button:focus-visible { border-color: #167d78; outline: 3px solid #bce9e5; outline-offset: 1px; }
</style>