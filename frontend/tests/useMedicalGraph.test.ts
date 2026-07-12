import { describe, expect, it } from 'vitest'

import { useMedicalGraph } from '../src/composables/useMedicalGraph'

describe('useMedicalGraph', () => {
  it('merges graph slices without duplicate nodes or edges', () => {
    const graph = useMedicalGraph()
    graph.mergeGraph({
      centerId: 'Disease:糖尿病',
      nodes: [{
        id: 'Disease:糖尿病',
        name: '糖尿病',
        type: 'Disease',
        properties: {},
      }],
      edges: [],
      truncated: false,
      totalNodes: 1,
      totalEdges: 0,
    })
    graph.mergeGraph({
      centerId: 'Disease:糖尿病',
      nodes: [{
        id: 'Disease:糖尿病',
        name: '糖尿病',
        type: 'Disease',
        properties: {},
      }],
      edges: [],
      truncated: false,
      totalNodes: 1,
      totalEdges: 0,
    })

    expect(graph.nodes.value).toHaveLength(1)
  })

  it('replaces highlight while preserving graph data', () => {
    const graph = useMedicalGraph()
    graph.setHighlight(['Disease:糖尿病'], ['edge-1'])
    graph.setHighlight(['Symptom:多饮'], ['edge-2'])

    expect([...graph.highlightedNodeIds.value]).toEqual(['Symptom:多饮'])
    expect([...graph.highlightedEdgeIds.value]).toEqual(['edge-2'])
    expect(graph.nodes.value).toEqual([])
  })
})