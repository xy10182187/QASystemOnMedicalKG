<script setup lang="ts">
const props = defineProps<{ active: string[] }>()
const emit = defineEmits<{ toggle: [relation: string] }>()

const relations = [
  ['has_symptom', '症状'],
  ['need_check', '检查'],
  ['common_drug', '常用药品'],
  ['recommand_drug', '推荐药品'],
  ['do_eat', '宜吃'],
  ['no_eat', '忌吃'],
  ['recommand_eat', '推荐食谱'],
  ['acompany_with', '并发疾病'],
]

function isActive(relation: string): boolean {
  return props.active.includes(relation)
}
</script>

<template>
  <fieldset class="relation-filters">
    <legend>关系筛选</legend>
    <label v-for="[relation, label] in relations" :key="relation" class="filter-option">
      <input :checked="isActive(relation)" type="checkbox" @change="emit('toggle', relation)" />
      <span>{{ label }}</span>
    </label>
  </fieldset>
</template>

<style scoped>
.relation-filters { border: 0; display: flex; flex-wrap: wrap; gap: 7px 12px; margin: 0; padding: 0; }
.relation-filters legend { color: #627178; font-size: 12px; font-weight: 700; margin-bottom: 6px; padding: 0; }
.filter-option { align-items: center; display: flex; font-size: 12px; gap: 5px; min-height: 28px; }
</style>