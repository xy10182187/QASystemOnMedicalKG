<script setup lang="ts">
import type { QuestionResponse } from '../types/api'

defineProps<{ response: QuestionResponse }>()
defineEmits<{ close: [] }>()
</script>

<template>
  <aside class="answer-drawer" aria-label="答案依据">
    <header class="drawer-header">
      <div>
        <p class="drawer-eyebrow">问答结果</p>
        <h2 class="drawer-title">{{ response.questionTypeLabel ?? '知识图谱问答' }}</h2>
      </div>
      <button class="close-button" aria-label="关闭答案依据" title="关闭答案依据" type="button" @click="$emit('close')">关闭</button>
    </header>

    <p class="answer-text">{{ response.answer }}</p>

    <section v-if="response.entities.length > 0" class="drawer-section">
      <h3>识别实体</h3>
      <div class="entity-tags">
        <span v-for="entity in response.entities" :key="entity.id" class="entity-tag">
          {{ entity.name }}
        </span>
      </div>
    </section>

    <section v-if="response.evidencePaths.length > 0" class="drawer-section">
      <h3>答案依据</h3>
      <ol class="evidence-list">
        <li v-for="path in response.evidencePaths" :key="path.label">{{ path.label }}</li>
      </ol>
    </section>

    <section v-if="response.suggestedQuestions.length > 0" class="drawer-section">
      <h3>可继续了解</h3>
      <ul class="suggestion-list">
        <li v-for="question in response.suggestedQuestions" :key="question">{{ question }}</li>
      </ul>
    </section>

    <footer class="drawer-disclaimer">仅用于知识展示，不构成医疗建议</footer>
  </aside>
</template>

<style scoped>
.answer-drawer { background: #ffffff; border-left: 1px solid #dfe7e9; box-shadow: -12px 0 28px rgba(31, 54, 60, 0.12); display: flex; flex-direction: column; height: 100%; overflow-y: auto; padding: 20px; }
.drawer-header { align-items: flex-start; display: flex; justify-content: space-between; gap: 12px; }
.drawer-eyebrow { color: #167d78; font-size: 12px; font-weight: 700; margin: 0 0 4px; }
.drawer-title { font-size: 18px; margin: 0; }
.close-button { background: transparent; border: 1px solid #c9d5d8; border-radius: 4px; cursor: pointer; min-height: 36px; padding: 0 8px; }
.answer-text { font-size: 16px; line-height: 1.7; white-space: pre-line; }
.drawer-section { border-top: 1px solid #e4eaec; margin-top: 16px; padding-top: 14px; }
.drawer-section h3 { font-size: 13px; margin: 0 0 8px; }
.entity-tags { display: flex; flex-wrap: wrap; gap: 6px; }
.entity-tag { background: #e7f5f3; border: 1px solid #b7e0dc; border-radius: 4px; color: #0f514e; font-size: 13px; padding: 4px 7px; }
.evidence-list, .suggestion-list { color: #4b5a61; font-size: 14px; line-height: 1.55; margin: 0; padding-left: 20px; }
.drawer-disclaimer { border-top: 1px solid #e4eaec; color: #718087; font-size: 12px; margin-top: auto; padding-top: 16px; }
</style>