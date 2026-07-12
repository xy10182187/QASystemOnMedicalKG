import type {
  EntityRef,
  ExampleCase,
  GraphData,
  HealthResponse,
  QuestionResponse,
} from '../types/api'

interface ApiErrorBody {
  detail?: {
    code?: string
    message?: string
  }
}

export class ApiError extends Error {
  constructor(
    public readonly status: number,
    public readonly code: string,
    message: string,
  ) {
    super(message)
    this.name = 'ApiError'
  }
}

async function request<T>(
  url: string,
  init?: RequestInit,
): Promise<T> {
  const response = await fetch(url, init)
  if (!response.ok) {
    const body = await response.json().catch(() => ({} as ApiErrorBody))
    const detail = (body as ApiErrorBody).detail
    throw new ApiError(
      response.status,
      detail?.code ?? 'request_failed',
      detail?.message ?? '服务暂时不可用，请稍后重试。',
    )
  }
  return response.json() as Promise<T>
}

export function getHealth(): Promise<HealthResponse> {
  return request<HealthResponse>('/api/health')
}

export function getExamples(): Promise<{ items: ExampleCase[] }> {
  return request<{ items: ExampleCase[] }>('/api/examples')
}

export function searchEntities(
  query: string,
  limit = 10,
  signal?: AbortSignal,
): Promise<{ items: EntityRef[] }> {
  const params = new URLSearchParams({ q: query, limit: String(limit) })
  return request<{ items: EntityRef[] }>(
    `/api/entities/search?${params.toString()}`,
    { signal },
  )
}

export function getGraph(
  entityId: string,
  relationTypes: string[] = [],
  limit = 20,
): Promise<GraphData> {
  const params = new URLSearchParams({ limit: String(limit) })
  if (relationTypes.length > 0) {
    params.set('relationTypes', relationTypes.join(','))
  }
  return request<GraphData>(
    `/api/graph/${encodeURIComponent(entityId)}?${params.toString()}`,
  )
}

export function askQuestion(question: string): Promise<QuestionResponse> {
  return request<QuestionResponse>('/api/qa', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question }),
  })
}