import { beforeEach, describe, expect, it, vi } from 'vitest'

import { askQuestion, searchEntities } from '../src/api/client'

describe('api client', () => {
  beforeEach(() => vi.restoreAllMocks())

  it('encodes entity search parameters', async () => {
    const fetchMock = vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      new Response(JSON.stringify({ items: [] }), { status: 200 }),
    )

    await searchEntities('糖尿 病')

    expect(fetchMock.mock.calls[0][0]).toBe(
      '/api/entities/search?q=%E7%B3%96%E5%B0%BF+%E7%97%85&limit=10',
    )
  })

  it('posts a JSON question', async () => {
    const fetchMock = vi.spyOn(globalThis, 'fetch').mockResolvedValue(
      new Response(JSON.stringify({ resultStatus: 'no_result' }), {
        status: 200,
      }),
    )

    await askQuestion('糖尿病有哪些症状？')

    expect(fetchMock.mock.calls[0][1]).toMatchObject({ method: 'POST' })
  })
})