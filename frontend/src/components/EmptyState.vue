<script setup lang="ts">
import type { ExampleCase } from '../types/api'

defineProps<{ examples: ExampleCase[]; disabled: boolean }>()
const emit = defineEmits<{ select: [entity: ExampleCase] }>()
</script>

<template>
  <section class="empty-state" aria-label="推荐演示案例">
    <p class="empty-eyebrow">从一个演示案例开始</p>
    <h2 class="empty-title">查看疾病与症状、检查、药品和饮食之间的关系</h2>
    <div class="example-grid">
      <button
        v-for="example in examples"
        :key="example.id"
        class="example-button"
        :disabled="disabled"
        type="button"
        @click="emit('select', example)"
      >
        <span class="example-name">{{ example.name }}</span>
        <span class="example-question">{{ example.questions[0] }}</span>
      </button>
    </div>
  </section>
</template>

<style scoped>
.empty-state { align-self: center; margin: auto; max-width: 700px; padding: 32px; text-align: center; }
.empty-eyebrow { color: #167d78; font-size: 14px; font-weight: 700; margin: 0 0 8px; }
.empty-title { font-size: 22px; line-height: 1.4; margin: 0; }
.example-grid { display: grid; gap: 10px; grid-template-columns: repeat(3, minmax(0, 1fr)); margin-top: 24px; }
.example-button { background: #ffffff; border: 1px solid #c9d5d8; border-radius: 4px; cursor: pointer; min-height: 100px; padding: 12px; text-align: left; }
.example-button:hover, .example-button:focus-visible { border-color: #167d78; outline: 3px solid #bce9e5; outline-offset: 1px; }
.example-button:disabled { cursor: not-allowed; opacity: 0.55; }
.example-name { display: block; font-weight: 800; }
.example-question { color: #627178; display: block; font-size: 13px; line-height: 1.45; margin-top: 8px; }
@media (max-width: 700px) { .example-grid { grid-template-columns: 1fr; } }
</style>