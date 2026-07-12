import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'

import QuestionComposer from '../src/components/QuestionComposer.vue'

describe('QuestionComposer', () => {
  it('submits trimmed text on Enter', async () => {
    const wrapper = mount(QuestionComposer, {
      props: { loading: false, suggestions: [] },
    })

    await wrapper.get('textarea').setValue('  糖尿病有哪些症状？ ')
    await wrapper.get('textarea').trigger('keydown', { key: 'Enter' })

    expect(wrapper.emitted('submit')?.[0]).toEqual(['糖尿病有哪些症状？'])
  })

  it('does not submit on Shift+Enter', async () => {
    const wrapper = mount(QuestionComposer, {
      props: { loading: false, suggestions: [] },
    })

    await wrapper.get('textarea').setValue('糖尿病')
    await wrapper.get('textarea').trigger('keydown', {
      key: 'Enter',
      shiftKey: true,
    })

    expect(wrapper.emitted('submit')).toBeUndefined()
  })
})