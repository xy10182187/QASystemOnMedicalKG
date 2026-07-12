import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const api = vi.hoisted(() => ({
  askQuestion: vi.fn(),
  getExamples: vi.fn(),
  getGraph: vi.fn(),
  getHealth: vi.fn(),
  searchEntities: vi.fn(),
}))

vi.mock('../src/api/client', () => api)

import App from '../src/App.vue'

describe('App', () => {
  beforeEach(() => {
    vi.resetAllMocks()
    api.getExamples.mockResolvedValue({ items: [] })
  })

  it('shows a full-page retry state when the API is unavailable', async () => {
    api.getHealth.mockRejectedValue(new Error('offline'))

    const wrapper = mount(App)
    await flushPromises()

    expect(wrapper.text()).toContain('医疗知识图谱演示暂时无法打开')
    expect(wrapper.get('button').text()).toContain('重新连接')
  })

  it('keeps the shell visible but disables graph and Q&A when Neo4j is unavailable', async () => {
    api.getHealth.mockResolvedValue({
      status: 'degraded',
      neo4j: 'disconnected',
      classifier: 'ready',
    })

    const wrapper = mount(App)
    await flushPromises()

    expect(wrapper.text()).toContain('图谱服务暂不可用')
    expect(wrapper.get('#entity-search').attributes('disabled')).toBeDefined()
    expect(wrapper.get('.send-button').attributes('disabled')).toBeDefined()
  })

  it('shows the undisplayed relation count for a truncated graph', async () => {
    api.getHealth.mockResolvedValue({
      status: 'ok',
      neo4j: 'connected',
      classifier: 'ready',
    })
    api.getExamples.mockResolvedValue({
      items: [{
        id: 'Disease:糖尿病',
        name: '糖尿病',
        type: 'Disease',
        typeLabel: '疾病',
        questions: ['糖尿病有哪些症状？'],
      }],
    })
    api.getGraph.mockResolvedValue({
      centerId: 'Disease:糖尿病',
      nodes: [{
        id: 'Disease:糖尿病',
        name: '糖尿病',
        type: 'Disease',
        properties: {},
      }],
      edges: [],
      truncated: true,
      totalNodes: 1,
      totalEdges: 3,
    })

    const wrapper = mount(App, {
      global: {
        stubs: { GraphCanvas: true },
      },
    })
    await flushPromises()
    await wrapper.get('.example-button').trigger('click')
    await flushPromises()

    expect(wrapper.text()).toContain('还有 3 个关系未展示')
  })
})