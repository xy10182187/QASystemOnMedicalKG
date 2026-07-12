<script setup lang="ts">
import cytoscape, { type Core, type ElementDefinition } from 'cytoscape'
import { computed, onBeforeUnmount, onMounted, useTemplateRef, watch } from 'vue'

import { cytoscapeStyles } from '../constants/graphStyle'
import type { GraphEdge, GraphNode } from '../types/api'

const props = defineProps<{
  nodes: GraphNode[]
  edges: GraphEdge[]
  centerId: string | null
  highlightedNodeIds: Set<string>
  highlightedEdgeIds: Set<string>
}>()

const emit = defineEmits<{ nodeSelected: [node: GraphNode] }>()

const canvasRef = useTemplateRef<HTMLDivElement>('graphCanvas')
let graph: Core | null = null

const hasHighlight = computed(
  () => props.highlightedNodeIds.size > 0 || props.highlightedEdgeIds.size > 0,
)

function elements(): ElementDefinition[] {
  const nodeElements = props.nodes.map((node) => {
    const classes = [
      node.type,
      node.id === props.centerId ? 'center' : '',
      props.highlightedNodeIds.has(node.id) ? 'highlighted' : '',
      hasHighlight.value && !props.highlightedNodeIds.has(node.id) ? 'dimmed' : '',
    ].filter(Boolean).join(' ')

    return { data: { ...node }, classes }
  })

  const edgeElements = props.edges.map((edge) => {
    const classes = [
      props.highlightedEdgeIds.has(edge.id) ? 'highlighted' : '',
      hasHighlight.value && !props.highlightedEdgeIds.has(edge.id) ? 'dimmed' : '',
    ].filter(Boolean).join(' ')

    return {
      data: { ...edge, source: edge.source, target: edge.target },
      classes,
    }
  })

  return [...nodeElements, ...edgeElements]
}

function refreshGraph(): void {
  if (!graph) return
  graph.elements().remove()
  graph.add(elements())
  graph.layout({ name: 'cose', animate: false, padding: 42 }).run()
}

onMounted(() => {
  if (!canvasRef.value) return
  graph = cytoscape({
    container: canvasRef.value,
    elements: [],
    style: cytoscapeStyles as never,
    layout: { name: 'cose', animate: false, padding: 42 },
  })
  graph.on('tap', 'node', (event) => {
    const node = props.nodes.find((item) => item.id === event.target.id())
    if (node) emit('nodeSelected', node)
  })
  refreshGraph()
})

watch(
  () => [
    props.nodes,
    props.edges,
    props.centerId,
    props.highlightedNodeIds,
    props.highlightedEdgeIds,
  ],
  refreshGraph,
  { deep: true },
)

onBeforeUnmount(() => {
  graph?.destroy()
  graph = null
})
</script>

<template>
  <div
    ref="graphCanvas"
    class="graph-canvas"
    :data-highlighted="hasHighlight ? 'true' : 'false'"
    role="img"
    aria-label="医疗知识图谱关系图"
  ></div>
</template>

<style scoped>
.graph-canvas { background: #ffffff; height: 100%; min-height: 360px; width: 100%; }
</style>