import { ref, shallowRef } from 'vue'

import type { GraphData, GraphEdge, GraphNode } from '../types/api'

export function useMedicalGraph() {
  const nodes = ref<GraphNode[]>([])
  const edges = ref<GraphEdge[]>([])
  const centerId = shallowRef<string | null>(null)
  const truncated = shallowRef(false)
  const totalNodes = shallowRef(0)
  const totalEdges = shallowRef(0)
  const highlightedNodeIds = shallowRef(new Set<string>())
  const highlightedEdgeIds = shallowRef(new Set<string>())

  function replaceGraph(data: GraphData, nextCenterId?: string): void {
    nodes.value = [...data.nodes]
    edges.value = [...data.edges]
    centerId.value = nextCenterId ?? data.centerId
    truncated.value = data.truncated
    totalNodes.value = data.totalNodes
    totalEdges.value = data.totalEdges
  }

  function mergeGraph(data: GraphData): void {
    nodes.value = mergeById(nodes.value, data.nodes)
    edges.value = mergeById(edges.value, data.edges)
    truncated.value = data.truncated
    totalNodes.value = data.totalNodes
    totalEdges.value = data.totalEdges
  }

  function setHighlight(nodeIds: string[], edgeIds: string[]): void {
    highlightedNodeIds.value = new Set(nodeIds)
    highlightedEdgeIds.value = new Set(edgeIds)
  }

  function clearHighlight(): void {
    setHighlight([], [])
  }

  function reset(): void {
    nodes.value = []
    edges.value = []
    centerId.value = null
    truncated.value = false
    totalNodes.value = 0
    totalEdges.value = 0
    clearHighlight()
  }

  return {
    nodes,
    edges,
    centerId,
    truncated,
    totalNodes,
    totalEdges,
    highlightedNodeIds,
    highlightedEdgeIds,
    replaceGraph,
    mergeGraph,
    setHighlight,
    clearHighlight,
    reset,
  }
}

function mergeById<T extends { id: string }>(existing: T[], incoming: T[]): T[] {
  const merged = new Map(existing.map((item) => [item.id, item]))
  for (const item of incoming) {
    merged.set(item.id, item)
  }
  return Array.from(merged.values())
}