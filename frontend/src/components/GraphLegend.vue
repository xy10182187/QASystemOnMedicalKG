<script setup lang="ts">
import { ENTITY_COLORS } from '../constants/graphStyle'

const items = [
  ['Disease', '疾病'],
  ['Symptom', '症状'],
  ['Check', '检查'],
  ['Drug', '药品'],
  ['Food', '食物'],
] as const
</script>

<template>
  <ul class="graph-legend" aria-label="实体图例">
    <li v-for="[type, label] in items" :key="type">
      <span class="legend-swatch" :style="{ backgroundColor: ENTITY_COLORS[type] }"></span>
      <span>{{ label }}</span>
    </li>
  </ul>
</template>

<style scoped>
.graph-legend { color: #56646b; display: flex; flex-wrap: wrap; font-size: 12px; gap: 12px; list-style: none; margin: 0; padding: 0; }
.graph-legend li { align-items: center; display: flex; gap: 5px; }
.legend-swatch { border-radius: 50%; height: 9px; width: 9px; }
</style>