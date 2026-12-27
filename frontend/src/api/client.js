const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000').replace(/\/$/, '')

export async function getHealth() {
  const response = await fetch(`${API_BASE_URL}/health`, {
    headers: { Accept: 'application/json' },
  })

  if (!response.ok) {
    throw new Error(`Health request failed with status ${response.status}`)
  }

  const payload = await response.json()
  if (
    typeof payload.roll_no !== 'string' ||
    typeof payload.problem !== 'number' ||
    typeof payload.commit !== 'string'
  ) {
    throw new Error('Health endpoint returned an unexpected response')
  }

  return payload
}

export { API_BASE_URL }
