import { createClient } from '@supabase/supabase-js'

export const auth = createClient(import.meta.env.VITE_SUPABASE_URL, import.meta.env.VITE_SUPABASE_ANON_KEY).auth
export const statusNames = { pending: 'Na fila', completed: 'Concluída', inconclusive: 'Inconclusiva', failed: 'Falhou' }
export type Analysis = {
  id: string; created_at: string; species: string; soil_ph: number | null
  status: keyof typeof statusNames; diagnosis: string | null; confidence: number | null; recommendation: string | null
}
export async function request(path: string, token: string, options: RequestInit = {}) {
  const response = await fetch((import.meta.env.VITE_API_URL || 'http://localhost:8000') + path, {
    ...options, headers: { Authorization: 'Bearer ' + token }
  })
  if (!response.ok) {
    const body = await response.json().catch(() => ({}))
    throw new Error(typeof body.detail === 'string' ? body.detail : 'Não foi possível concluir a solicitação.')
  }
  return response
}
