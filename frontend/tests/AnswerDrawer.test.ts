import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'

import AnswerDrawer from '../src/components/AnswerDrawer.vue'

describe('AnswerDrawer', () => {
  it('renders answer, evidence and disclaimer without resetting graph', async () => {
    const wrapper = mount(AnswerDrawer, {
      props: {
        response: {
          resultStatus: 'success',
          answer: '糖尿病的症状包括：多饮',
          questionType: 'disease_symptom',
          questionTypeLabel: '疾病症状',
          entities: [],
          graph: {
            centerId: null,
            nodes: [],
            edges: [],
            truncated: false,
            totalNodes: 0,
            totalEdges: 0,
          },
          evidencePaths: [{
            nodeIds: ['Disease:糖尿病', 'Symptom:多饮'],
            edgeIds: ['edge-1'],
            label: '糖尿病 → 症状 → 多饮',
          }],
          suggestedQuestions: [],
        },
      },
    })

    expect(wrapper.text()).toContain('疾病症状')
    expect(wrapper.text()).toContain('糖尿病 → 症状 → 多饮')
    expect(wrapper.text()).toContain('仅用于知识展示，不构成医疗建议')

    await wrapper.get('[aria-label="关闭答案依据"]').trigger('click')

    expect(wrapper.emitted('close')).toHaveLength(1)
    expect(wrapper.emitted('reset')).toBeUndefined()
  })
})