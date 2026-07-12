<script setup lang="ts">
import { computed, onMounted, ref, shallowRef, useTemplateRef, watch } from 'vue'

import {
  askQuestion,
  getExamples,
  getGraph,
  getHealth,
  searchEntities,
} from './api/client'
import AnswerDrawer from './components/AnswerDrawer.vue'
import AppHeader from './components/AppHeader.vue'
import EmptyState from './components/EmptyState.vue'
import EntitySearch from './components/EntitySearch.vue'
import GraphCanvas from './components/GraphCanvas.vue'
import GraphLegend from './components/GraphLegend.vue'
import GraphToolbar from './components/GraphToolbar.vue'
import QuestionComposer from './components/QuestionComposer.vue'
import RelationFilters from './components/RelationFilters.vue'
import SystemStatus from './components/SystemStatus.vue'
import { useMedicalGraph } from './composables/useMedicalGraph'
import type {
  EntityRef,
  ExampleCase,
  HealthResponse,
  QuestionResponse,
} from './types/api'

const {
  nodes,
  edges,
  centerId,
  truncated,
  totalEdges,
  highlightedNodeIds,
  highlightedEdgeIds,
  replaceGraph,
  mergeGraph,
  setHighlight,
  clearHighlight,
  reset,
} = useMedicalGraph()

const health = shallowRef<HealthResponse | null>(null)
const healthError = shallowRef(false)
const loadingGraph = shallowRef(false)
const loadingQuestion = shallowRef(false)
const searchLoading = shallowRef(false)
const appMessage = shallowRef('')
const searchQuery = shallowRef('')
const searchResults = ref<EntityRef[]>([])
const examples = ref<ExampleCase[]>([])
const activeRelations = ref([
  'has_symptom',
  'need_check',
  'common_drug',
  'recommand_drug',
  'do_eat',
  'no_eat',
  'recommand_eat',
  'acompany_with',
])
const answer = shallowRef<QuestionResponse | null>(null)
const answerOpen = shallowRef(false)
const suggestions = ref<string[]>([])
const composerRef = useTemplateRef<{ clearDraft: () => void }>('composer')

const graphEnabled = computed(() => health.value?.neo4j === 'connected')
const qaEnabled = computed(
  () => graphEnabled.value && health.value?.classifier === 'ready',
)
const visibleEdges = computed(() =>
  edges.value.filter((edge) => activeRelations.value.includes(edge.type)),
)
const visibleNodes = computed(() => {
  const ids = new Set<string>()
  if (centerId.value) ids.add(centerId.value)
  for (const edge of visibleEdges.value) {
    ids.add(edge.source)
    ids.add(edge.target)
  }
  return nodes.value.filter((node) => ids.has(node.id))
})
const undisplayedRelations = computed(() =>
  Math.max(totalEdges.value - edges.value.length, 0),
)

async function loadHealth(): Promise<void> {
  healthError.value = false
  try {
    health.value = await getHealth()
  } catch {
    healthError.value = true
    health.value = null
  }
}

async function loadExamples(): Promise<void> {
  try {
    examples.value = (await getExamples()).items
    suggestions.value = examples.value[0]?.questions ?? []
  } catch {
    examples.value = []
  }
}

async function selectEntity(entity: EntityRef | ExampleCase): Promise<void> {
  if (!graphEnabled.value) return
  await loadGraph(entity.id, true)
}

async function loadGraph(entityId: string, replace: boolean): Promise<void> {
  loadingGraph.value = true
  appMessage.value = ''
  try {
    const data = await getGraph(entityId, activeRelations.value, 50)
    if (replace) {
      replaceGraph(data, entityId)
      clearHighlight()
    } else {
      mergeGraph(data)
    }
  } catch {
    appMessage.value = '暂时无法加载图谱关系，请稍后重试。'
  } finally {
    loadingGraph.value = false
  }
}

function toggleRelation(relation: string): void {
  activeRelations.value = activeRelations.value.includes(relation)
    ? activeRelations.value.filter((item) => item !== relation)
    : [...activeRelations.value, relation]
}

async function resetGraph(): Promise<void> {
  if (!centerId.value) {
    reset()
    return
  }
  await loadGraph(centerId.value, true)
}

async function selectNode(node: EntityRef): Promise<void> {
  if (!graphEnabled.value || node.id === centerId.value) return
  await loadGraph(node.id, false)
}

async function submitQuestion(question: string): Promise<void> {
  if (!qaEnabled.value) return
  loadingQuestion.value = true
  appMessage.value = ''
  try {
    const response = await askQuestion(question)
    answer.value = response
    answerOpen.value = true
    suggestions.value = response.suggestedQuestions
    if (response.resultStatus === 'success') {
      mergeGraph(response.graph)
      setHighlight(
        response.evidencePaths.flatMap((path) => path.nodeIds),
        response.evidencePaths.flatMap((path) => path.edgeIds),
      )
    }
    composerRef.value?.clearDraft()
  } catch {
    appMessage.value = '问答服务暂不可用，请稍后重试。'
  } finally {
    loadingQuestion.value = false
  }
}

watch(searchQuery, (query, _previous, onCleanup) => {
  const trimmed = query.trim()
  if (!trimmed || !graphEnabled.value) {
    searchResults.value = []
    return
  }

  const controller = new AbortController()
  const timer = window.setTimeout(async () => {
    searchLoading.value = true
    try {
      searchResults.value = (await searchEntities(
        trimmed,
        10,
        controller.signal,
      )).items
    } catch {
      if (!controller.signal.aborted) searchResults.value = []
    } finally {
      if (!controller.signal.aborted) searchLoading.value = false
    }
  }, 250)

  onCleanup(() => {
    window.clearTimeout(timer)
    controller.abort()
  })
})

onMounted(async () => {
  await Promise.all([loadHealth(), loadExamples()])
})
</script>

<template>
  <main v-if="healthError" class="offline-page">
    <section class="offline-content">
      <p class="offline-eyebrow">本地服务未连接</p>
      <h1>医疗知识图谱演示暂时无法打开</h1>
      <p>请确认 FastAPI 服务已在本机 8000 端口运行。</p>
      <button class="primary-button" type="button" @click="loadHealth">重新连接</button>
    </section>
  </main>

  <main v-else class="app-workbench">
    <AppHeader subtitle="面向医疗业务沟通的本地演示" />

    <section class="control-band">
      <EntitySearch
        v-model="searchQuery"
        :disabled="!graphEnabled"
        :items="searchResults"
        :loading="searchLoading"
        @select="selectEntity"
      />
      <SystemStatus :error="healthError" :health="health" @retry="loadHealth" />
    </section>

    <section class="graph-region">
      <div class="graph-meta">
        <div>
          <p class="graph-kicker">关系图谱</p>
          <p class="graph-hint">点击节点可展开相邻关系</p>
        </div>
        <GraphToolbar @clear-highlight="clearHighlight" @reset="resetGraph" />
      </div>

      <div class="graph-controls">
        <RelationFilters :active="activeRelations" @toggle="toggleRelation" />
        <GraphLegend />
      </div>

      <p v-if="appMessage" class="app-message" role="status">{{ appMessage }}</p>
      <p v-if="truncated" class="truncated-note">还有 {{ undisplayedRelations }} 个关系未展示</p>

      <div v-if="visibleNodes.length === 0" class="graph-empty-wrap">
        <EmptyState :disabled="!graphEnabled" :examples="examples" @select="selectEntity" />
      </div>
      <GraphCanvas
        v-else
        :center-id="centerId"
        :edges="visibleEdges"
        :highlighted-edge-ids="highlightedEdgeIds"
        :highlighted-node-ids="highlightedNodeIds"
        :nodes="visibleNodes"
        @node-selected="selectNode"
      />
      <p v-if="loadingGraph" class="graph-loading">正在加载关系图谱</p>
    </section>

    <QuestionComposer
      ref="composer"
      :disabled="!qaEnabled"
      :loading="loadingQuestion"
      :suggestions="suggestions"
      @submit="submitQuestion"
    />

    <div v-if="answerOpen && answer" class="drawer-layer">
      <AnswerDrawer :response="answer" @close="answerOpen = false" />
    </div>
  </main>
</template>