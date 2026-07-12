<script setup lang="ts">
import type { EntityRef } from '../types/api'

const model = defineModel<string>({ default: '' })
defineProps<{ items: EntityRef[]; loading: boolean; disabled: boolean }>()
const emit = defineEmits<{ select: [entity: EntityRef] }>()

function selectEntity(entity: EntityRef): void {
  model.value = entity.name
  emit('select', entity)
}
</script>

<template>
  <div class="entity-search">
    <label class="search-label" for="entity-search">搜索实体</label>
    <input
      id="entity-search"
      v-model="model"
      class="search-input"
      :disabled="disabled"
      placeholder="输入疾病、症状、检查或药品"
      type="search"
    />
    <span v-if="loading" class="search-progress">检索中</span>
    <ul v-if="items.length > 0" class="search-results">
      <li v-for="item in items" :key="item.id">
        <button class="result-button" type="button" @click="selectEntity(item)">
          <span>{{ item.name }}</span>
          <small>{{ item.typeLabel }}</small>
        </button>
      </li>
    </ul>
  </div>
</template>

<style scoped>
.entity-search { min-width: min(420px, 100%); position: relative; }
.search-label { color: #627178; display: block; font-size: 12px; font-weight: 700; margin-bottom: 5px; }
.search-input { background: #ffffff; border: 1px solid #b9c8cc; border-radius: 4px; min-height: 42px; padding: 0 36px 0 12px; width: 100%; }
.search-input:focus-visible { outline: 3px solid #8dd8d2; outline-offset: 1px; }
.search-progress { color: #627178; font-size: 12px; position: absolute; right: 10px; top: 31px; }
.search-results { background: #ffffff; border: 1px solid #b9c8cc; list-style: none; margin: 4px 0 0; padding: 4px; position: absolute; width: 100%; z-index: 8; }
.result-button { background: transparent; border: 0; cursor: pointer; display: flex; justify-content: space-between; min-height: 42px; padding: 0 8px; text-align: left; width: 100%; }
.result-button:hover, .result-button:focus-visible { background: #e7f5f3; outline: 0; }
.result-button small { color: #627178; }
@media (max-width: 640px) { .entity-search { min-width: 0; width: 100%; } }
</style>