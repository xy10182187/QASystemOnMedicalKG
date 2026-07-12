import { mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const mock = vi.hoisted(() => {
  const destroy = vi.fn()
  const add = vi.fn()
  const remove = vi.fn()
  const layoutRun = vi.fn()
  const on = vi.fn()
  const cytoscape = vi.fn(() => ({
    add,
    destroy,
    elements: () => ({ remove }),
    layout: () => ({ run: layoutRun }),
    on,
  }))
  return { add, cytoscape, destroy, layoutRun, remove }
})

vi.mock('cytoscape', () => ({ default: mock.cytoscape }))

import GraphCanvas from '../src/components/GraphCanvas.vue'

describe('GraphCanvas', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('updates graph elements and destroys the Cytoscape instance', async () => {
    const wrapper = mount(GraphCanvas, {
      props: {
        nodes: [{
          id: 'Disease:糖尿病',
          name: '糖尿病',
          type: 'Disease',
          properties: {},
        }],
        edges: [],
        centerId: 'Disease:糖尿病',
        highlightedNodeIds: new Set(['Disease:糖尿病']),
        highlightedEdgeIds: new Set<string>(),
      },
    })

    expect(mock.cytoscape).toHaveBeenCalled()
    expect(mock.add).toHaveBeenCalled()
    expect(wrapper.attributes('data-highlighted')).toBe('true')

    await wrapper.unmount()

    expect(mock.destroy).toHaveBeenCalled()
  })
})