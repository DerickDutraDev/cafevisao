import { FormEvent, useEffect, useState } from 'react'
import type { Session } from '@supabase/supabase-js'
import { Analysis, auth, request, statusNames } from './api'

const message = (error: unknown) => error instanceof Error ? error.message : 'Falha de conexão.'

function Login() {
  const [register, setRegister] = useState(false)
  const [notice, setNotice] = useState('')
  const [busy, setBusy] = useState(false)
  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const form = new FormData(e.currentTarget)
    const credentials = { email: String(form.get('email')), password: String(form.get('password')) }
    setBusy(true)
    try {
      const result = register ? await auth.signUp(credentials) : await auth.signInWithPassword(credentials)
      if (result.error) throw result.error
      if (!result.data.session) setNotice('Confira seu e-mail para confirmar o cadastro.')
    } catch (err) { setNotice(message(err)) } finally { setBusy(false) }
  }
  return <section className="login"><h2>{register ? 'Criar conta' : 'Acessar sua área'}</h2>
    <form onSubmit={submit}><label>E-mail<input name="email" type="email" required autoComplete="email"/></label>
    <label>Senha<input name="password" type="password" required minLength={6} autoComplete={register ? 'new-password' : 'current-password'}/></label>
    <button disabled={busy}>{register ? 'Cadastrar' : 'Entrar'}</button></form>
    <button className="link" onClick={() => {setRegister(!register); setNotice('')}}>{register ? 'Já tenho conta' : 'Criar minha conta'}</button>
    <p role="status">{notice}</p></section>
}

function Dashboard({ session }: { session: Session }) {
  const token = session.access_token
  const [preview, setPreview] = useState('')
  useEffect(() => () => { if (preview) URL.revokeObjectURL(preview) }, [preview])
  const [rows, setRows] = useState<Analysis[]>([])
  const [page, setPage] = useState(0)
  const [revision, refresh] = useState(0)
  const [notice, setNotice] = useState('')
  const [busy, setBusy] = useState(false)
  useEffect(() => {
    const controller = new AbortController()
    let timer: ReturnType<typeof setTimeout>
    async function load() {
      try {
        const res = await request('/analyses?limit=10&offset=' + page * 10, token, {signal: controller.signal})
        const items: Analysis[] = await res.json()
        if (controller.signal.aborted) return
        setRows(items)
        if (items.some(item => item.status === 'pending')) timer = setTimeout(load, 2500)
      } catch (err) { if (!controller.signal.aborted) setNotice(message(err)) }
    }
    void load()
    return () => { controller.abort(); clearTimeout(timer) }
  }, [page, token, revision])

  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const form = e.currentTarget
    const data = new FormData(form)
    if (!data.get('soil_ph')) data.delete('soil_ph')
    setBusy(true)
    try {
      await request('/analyses', token, { method: 'POST', body: data })
      form.reset(); setPreview(''); setPage(0); refresh(x => x + 1); setNotice('Imagem enviada para análise.')
    } catch (err) { setNotice(message(err)) } finally { setBusy(false) }
  }

  async function download(id: string) {
    try {
      const response = await request('/analyses/' + id + '/report', token)
      const url = URL.createObjectURL(await response.blob())
      const link = document.createElement('a')
      link.href = url; link.download = 'cafevisao-' + id + '.pdf'; link.click()
      setTimeout(() => URL.revokeObjectURL(url), 1000)
    } catch (err) { setNotice(message(err)) }
  }
  return <><nav>{session.user.email}<button className="link" onClick={() => void auth.signOut()}>Sair</button></nav>
    <div className="grid"><section><h2>Nova análise</h2><form onSubmit={submit}>
      <p>Triagem experimental de Arábica. Fotografe de perto a região da folha que deseja avaliar.</p>
      <label>Espécie<select name="species"><option value="arabica">Arábica</option><option value="conilon" disabled>Conilon · em avaliação</option></select></label>
      <label className="upload">
        {preview ? <img src={preview} alt="Prévia da amostra"/> : <span aria-hidden="true">↑</span>}
        {preview ? 'Trocar fotografia' : 'Selecionar fotografia'}
        <input name="image" type="file" accept="image/jpeg,image/png" required
          onChange={event => {
            const file = event.target.files?.[0]
            setPreview(file ? URL.createObjectURL(file) : '')
          }}/>
      </label><small>JPEG ou PNG · até 8 MiB e 16 megapixels</small>
      <label>pH do solo (opcional)<input name="soil_ph" type="number" min="0" max="14" step="any"/></label>
      <button disabled={busy}>{busy ? 'Enviando…' : 'Analisar folha'}</button></form>
      <p role="status">{notice}</p></section><section><h2>Histórico</h2>
      {rows.length > 0 && <details><summary>Distribuição desta página</summary>{Object.entries(statusNames).map(([key, label]) =>
        <div key={key}>{label} <meter min={0} max={rows.length} value={rows.filter(r => r.status === key).length}/> {rows.filter(r => r.status === key).length}</div>)}</details>}
      {!rows.length && <p>As análises enviadas aparecerão aqui.</p>}
      {rows.map(r => <article key={r.id} className={r.status}><small>{new Date(r.created_at).toLocaleString('pt-BR')} · {r.species === 'arabica' ? 'Arábica' : 'Conilon'}</small>
      <h3>{r.diagnosis || statusNames[r.status]}</h3>{r.confidence !== null && <p>Maior pontuação · {r.confidence.toLocaleString('pt-BR', {style: 'percent', minimumFractionDigits: 1})}</p>}
      {r.soil_ph !== null && <p>pH do solo · {r.soil_ph}</p>}<p>{r.recommendation}</p>
      {(r.status === 'completed' || r.status === 'inconclusive') && <button className="link" onClick={() => void download(r.id)}>Baixar PDF</button>}</article>)}
      {(page > 0 || rows.length === 10) && <footer><button disabled={!page} onClick={() => setPage(page-1)}>Anterior</button><span>Página {page+1}</span>
      <button disabled={rows.length < 10} onClick={() => setPage(page+1)}>Próxima</button></footer>}</section></div></>
}

export default function App() {
  const [session, setSession] = useState<Session | null>(null)
  useEffect(() => {
    const { data } = auth.onAuthStateChange((_event, next) => setSession(next))
    return () => data.subscription.unsubscribe()
  }, [])
  return <main className={session ? 'workspace' : 'welcome'}><header><h1>CaféVisão</h1><p>Triagem de folhas de café Arábica</p></header>
    {session ? <Dashboard key={session.user.id} session={session}/> : <Login/>}</main>
}
