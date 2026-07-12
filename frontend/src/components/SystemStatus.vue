<script setup lang="ts">
import { computed } from 'vue'

import type { HealthResponse } from '../types/api'

const props = defineProps<{ health: HealthResponse | null; error: boolean }>()
const emit = defineEmits<{ retry: [] }>()

const label = computed(() => {
  if (props.error) return '服务连接失败'
  if (!props.health) return '正在连接本地服务'
  if (props.health.neo4j !== 'connected') return '图谱服务暂不可用'
  return '本地服务已就绪'
})
</script>

<template>
  <div class="system-status" :class="{ warning: error || health?.neo4j !== 'connected' }">
    <span class="status-dot" aria-hidden="true"></span>
    <span>{{ label }}</span>
    <button v-if="error" class="retry-button" type="button" @click="emit('retry')">重试</button>
  </div>
</template>

<style scoped>
.system-status { align-items: center; color: #28725f; display: flex; font-size: 13px; gap: 8px; }
.system-status.warning { color: #9b6611; }
.status-dot { background: currentColor; border-radius: 50%; height: 8px; width: 8px; }
.retry-button { background: transparent; border: 0; color: inherit; cursor: pointer; min-height: 32px; padding: 0 4px; text-decoration: underline; }
</style>