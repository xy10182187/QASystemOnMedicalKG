export type EntityType =
  | 'Disease'
  | 'Symptom'
  | 'Check'
  | 'Drug'
  | 'Food'
  | 'Department'
  | 'Producer'

export interface EntityRef {
  id: string
  name: string
  type: EntityType
  typeLabel?: string
}

export interface GraphNode {
  id: string
  name: string
  type: EntityType
  properties: Record<string, unknown>
}

export interface GraphEdge {
  id: string
  source: string
  target: string
  type: string
  label: string
}

export interface GraphData {
  centerId: string | null
  nodes: GraphNode[]
  edges: GraphEdge[]
  truncated: boolean
  totalNodes: number
  totalEdges: number
}

export interface EvidencePath {
  nodeIds: string[]
  edgeIds: string[]
  label: string
}

export interface QuestionResponse {
  resultStatus: 'success' | 'unrecognized' | 'no_result'
  answer: string
  questionType: string | null
  questionTypeLabel: string | null
  entities: EntityRef[]
  graph: GraphData
  evidencePaths: EvidencePath[]
  suggestedQuestions: string[]
}

export interface HealthResponse {
  status: 'ok' | 'degraded'
  neo4j: 'connected' | 'disconnected' | 'not_configured'
  classifier: 'ready' | 'unavailable'
}

export interface ExampleCase extends EntityRef {
  questions: string[]
}