<script setup lang="ts">
import { shallowRef } from 'vue'

const props = defineProps<{
  loading: boolean
  disabled?: boolean
  suggestions: string[]
}>()

const emit = defineEmits<{ submit: [question: string] }>()
const draft = shallowRef('')

function submit(): void {
  const question = draft.value.trim()
  if (!question || props.loading || props.disabled) return
  emit('submit', question)
}

function onKeydown(event: KeyboardEvent): void {
  if (event.key === 'Enter' && !event.shiftKey) {
    event.preventDefault()
    submit()
  }
}

function useSuggestion(question: string): void {
  draft.value = question
  submit()
}

function clearDraft(): void {
  draft.value = ''
}

defineExpose({ clearDraft })
</script>

<template>
  <section class="question-composer" aria-label="医疗问题">
    <div class="composer-main">
      <label class="composer-label" for="medical-question">医疗问题</label>
      <textarea
        id="medical-question"
        v-model="draft"
        class="composer-input"
        :disabled="disabled"
        placeholder="例如：糖尿病有哪些症状？"
        rows="1"
        @keydown="onKeydown"
      ></textarea>
    </div>
    <button
      class="send-button"
      :disabled="loading || disabled || !draft.trim()"
      type="button"
      @click="submit"
    >
      {{ loading ? '查询中' : '发送问题' }}
    </button>
    <div v-if="suggestions.length > 0" class="suggestions">
      <button
        v-for="question in suggestions"
        :key="question"
        class="suggestion-button"
        :disabled="disabled"
        type="button"
        @click="useSuggestion(question)"
      >
        {{ question }}
      </button>
    </div>
  </section>
</template>

<style scoped>
.question-composer { align-items: center; background: #ffffff; border-top: 1px solid #dfe7e9; display: grid; gap: 10px; grid-template-columns: minmax(0, 1fr) auto; min-height: 72px; padding: 10px 24px; position: relative; }
.composer-main { min-width: 0; }
.composer-label { color: #627178; display: block; font-size: 12px; font-weight: 700; margin-bottom: 4px; }
.composer-input { border: 1px solid #b9c8cc; border-radius: 4px; min-height: 40px; padding: 8px 10px; resize: none; width: 100%; }
.composer-input:focus-visible { outline: 3px solid #8dd8d2; outline-offset: 1px; }
.send-button { background: #167d78; border: 1px solid #167d78; border-radius: 4px; color: #ffffff; cursor: pointer; min-height: 44px; padding: 0 16px; }
.send-button:disabled { cursor: not-allowed; opacity: 0.5; }
.suggestions { display: flex; gap: 8px; grid-column: 1 / -1; overflow-x: auto; padding-bottom: 1px; }
.suggestion-button { background: #f4f7f8; border: 1px solid #d1dde0; border-radius: 4px; cursor: pointer; min-height: 30px; padding: 0 8px; white-space: nowrap; }
@media (max-width: 640px) { .question-composer { grid-template-columns: 1fr; padding: 10px 14px; } .send-button { width: 100%; } }
</style>