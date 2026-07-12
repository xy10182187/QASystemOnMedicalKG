export const ENTITY_COLORS = {
  Disease: '#167d78',
  Symptom: '#d65b66',
  Check: '#2c76be',
  Drug: '#8764bf',
  Food: '#b88320',
  Department: '#278b9a',
  Producer: '#6f687b',
} as const

export const cytoscapeStyles = [
  {
    selector: 'node',
    style: {
      'background-color': '#69747a',
      label: 'data(name)',
      color: '#172328',
      'font-size': 12,
      'text-wrap': 'wrap',
      'text-max-width': 86,
      'text-valign': 'bottom',
      'text-margin-y': 6,
      width: 34,
      height: 34,
      'border-width': 2,
      'border-color': '#ffffff',
    },
  },
  {
    selector: 'edge',
    style: {
      width: 2,
      'line-color': '#aab6bb',
      'target-arrow-color': '#aab6bb',
      'target-arrow-shape': 'triangle',
      'curve-style': 'bezier',
      label: 'data(label)',
      'font-size': 10,
      color: '#526069',
      'text-rotation': 'autorotate',
      'text-background-color': '#f4f7f8',
      'text-background-opacity': 0.9,
      'text-background-padding': 2,
    },
  },
  {
    selector: '.Disease',
    style: { 'background-color': ENTITY_COLORS.Disease },
  },
  {
    selector: '.Symptom',
    style: { 'background-color': ENTITY_COLORS.Symptom },
  },
  {
    selector: '.Check',
    style: { 'background-color': ENTITY_COLORS.Check },
  },
  {
    selector: '.Drug',
    style: { 'background-color': ENTITY_COLORS.Drug },
  },
  {
    selector: '.Food',
    style: { 'background-color': ENTITY_COLORS.Food },
  },
  {
    selector: '.Department',
    style: { 'background-color': ENTITY_COLORS.Department },
  },
  {
    selector: '.Producer',
    style: { 'background-color': ENTITY_COLORS.Producer },
  },
  {
    selector: '.center',
    style: {
      width: 46,
      height: 46,
      'border-width': 4,
      'border-color': '#0f514e',
    },
  },
  {
    selector: '.highlighted',
    style: {
      'border-color': '#ffb100',
      'border-width': 5,
      width: 46,
      height: 46,
      'line-color': '#ff9f1c',
      'target-arrow-color': '#ff9f1c',
      opacity: 1,
    },
  },
  {
    selector: '.dimmed',
    style: { opacity: 0.22 },
  },
]