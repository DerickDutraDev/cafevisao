import {
  Eye,
  EyeOff,
  Leaf,
  LayoutDashboard,
  History,
  Upload,
  LogOut,
  Download,
  Mail,
  LockKeyhole,
  Camera,
  Search,
} from 'lucide-react'
import { lazy, Suspense } from 'react'
import { FormEvent, useEffect, useState } from 'react'
import type { Session } from '@supabase/supabase-js'
import { Analysis, auth, request, statusNames } from './api'

const Overview = lazy(() => import('./Overview'))

const message = (error: unknown) =>
  error instanceof Error ? error.message : 'Falha de conexão.'

function Brand() {
  return (
    <div className="brand">
      <Leaf size={30} />
      CaféVisão
    </div>
  )
}

function Login() {
  const [visible, show] = useState(false)
  const [register, setRegister] = useState(false)
  const [notice, setNotice] = useState('')
  const [busy, setBusy] = useState(false)
  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const form = new FormData(e.currentTarget)
    const credentials = {
      email: String(form.get('email')),
      password: String(form.get('password')),
    }
    setBusy(true)
    try {
      const result = register
        ? await auth.signUp(credentials)
        : await auth.signInWithPassword(credentials)
      if (result.error) throw result.error
      if (!result.data.session)
        setNotice('Confira seu e-mail para confirmar o cadastro.')
    } catch (err) {
      setNotice(message(err))
    } finally {
      setBusy(false)
    }
  }
  return (
    <div className="access">
      <div className="pane">
        <Brand />
        <section className="login">
          <h1>{register ? 'Criar conta' : 'Acesse sua conta'}</h1>
          <p>
            {register
              ? 'Crie seu acesso para acompanhar as análises da lavoura.'
              : 'Consulte suas análises foliares e baixe os relatórios.'}
          </p>
          <form onSubmit={submit}>
            <label>
              E-mail
              <span className="field">
                <Mail />
                <input
                  type="email"
                  name="email"
                  autoComplete="email"
                  placeholder="seu@email.com"
                  required
                />
              </span>
            </label>
            <label htmlFor="password">Senha</label>
            <div className="field password">
              <LockKeyhole />
              <input
                id="password"
                name="password"
                type={visible ? 'text' : 'password'}
                placeholder={register ? 'Mínimo de 6 caracteres' : 'Sua senha'}
                autoComplete={register ? 'new-password' : 'current-password'}
                required
                minLength={6}
              />
              <button
                type="button"
                aria-label={visible ? 'Ocultar senha' : 'Mostrar senha'}
                onClick={() => show(!visible)}
              >
                {visible ? <EyeOff /> : <Eye />}
              </button>
            </div>
            {notice && <p role="status">{notice}</p>}
            <button disabled={busy}>
              {busy ? 'Aguarde…' : register ? 'Cadastrar' : 'Entrar'}
            </button>
          </form>
          <button
            className="link"
            onClick={() => {
              setRegister(!register)
              show(false)
              setNotice('')
            }}
          >
            {register ? 'Voltar para o login' : 'Criar minha conta'}
          </button>
        </section>
      </div>
      <aside className="plant">
        <p>Coffea arabica</p>
        <h2>Triagem de folhas de café por fotografia</h2>
      </aside>
    </div>
  )
}

function Dashboard({ session }: { session: Session }) {
  const tabs = ['Nova análise', 'Histórico', 'Painel']
  const [route, navigate] = useState(location.hash)
  const view =
    route === '#historico'
      ? 'Histórico'
      : route === '#painel'
        ? 'Painel'
        : 'Nova análise'
  const [photo, setPhoto] = useState<File>()
  const [submitted, setSubmitted] = useState('')
  useEffect(() => {
    function update() {
      navigate(location.hash)
      setPage(0)
      search('')
      setNotice('')
      window.scrollTo(0, 0)
    }
    window.addEventListener('hashchange', update)
    return () => window.removeEventListener('hashchange', update)
  }, [])
  const [query, search] = useState('')
  const [more, setMore] = useState(false)
  const overview = view === 'Painel'
  function openView(next: string) {
    location.hash =
      next === 'Painel'
        ? 'painel'
        : next === 'Histórico'
          ? 'historico'
          : 'analisar'
    setPage(0)
    search('')
    setNotice('')
  }
  const token = session.access_token
  const [preview, setPreview] = useState('')
  useEffect(
    () => () => {
      if (preview) URL.revokeObjectURL(preview)
    },
    [preview],
  )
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
        const res = await request(
          '/analyses?limit=11&offset=' + page * 10,
          token,
          { signal: controller.signal },
        )
        const items: Analysis[] = await res.json()
        if (controller.signal.aborted) return
        setRows(items.slice(0, 10))
        setMore(items.length > 10)
        if (items.some((item) => item.status === 'pending'))
          timer = setTimeout(load, 2500)
      } catch (err) {
        if (!controller.signal.aborted) setNotice(message(err))
      }
    }
    void load()
    return () => {
      controller.abort()
      clearTimeout(timer)
    }
  }, [page, token, revision])

  async function submit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const form = e.currentTarget
    const data = new FormData(form)
    if (!photo) return
    data.set('image', photo)
    if (!data.get('soil_ph')) data.delete('soil_ph')
    setBusy(true)
    try {
      const response = await request('/analyses', token, {
        method: 'POST',
        body: data,
      })
      setSubmitted((await response.json()).id)
      setPhoto(undefined)
      form.reset()
      openView('Histórico')
      setPreview('')
      setPage(0)
      refresh((x) => x + 1)
    } catch (err) {
      setNotice(message(err))
    } finally {
      setBusy(false)
    }
  }

  async function download(id: string) {
    try {
      const response = await request('/analyses/' + id + '/report', token)
      const url = URL.createObjectURL(await response.blob())
      const link = document.createElement('a')
      link.href = url
      link.download = 'cafevisao-' + id + '.pdf'
      link.click()
      setTimeout(() => URL.revokeObjectURL(url), 1000)
    } catch (err) {
      setNotice(message(err))
    }
  }
  const filtered = rows.filter((row) =>
    [
      row.diagnosis,
      statusNames[row.status],
      row.recommendation,
      row.species === 'arabica' ? 'Arábica' : 'Conilon',
    ]
      .join(' ')
      .toLowerCase()
      .includes(query.trim().toLowerCase()),
  )
  return (
    <>
      <header>
        <Brand />
        <div className="profile">
          <span>{session.user.email}</span>
          <b>{session.user.email?.slice(0, 2).toUpperCase()}</b>
          <button className="link" onClick={() => void auth.signOut()}>
            <LogOut /> Sair
          </button>
        </div>
      </header>
      <div className="shell">
        <nav aria-label="Principal">
          {tabs.map((name, i) => (
            <button
              key={name}
              aria-current={name === view ? 'page' : undefined}
              onClick={() => openView(name)}
            >
              {[<Camera />, <History />, <LayoutDashboard />][i]}
              {name}
            </button>
          ))}
        </nav>
        <div className="body">
          <div className="heading">
            <h1>{view}</h1>
          </div>
          {notice && <p role="status">{notice}</p>}
          {overview && (
            <>
              <p>Resumo de até 10 análises recentes</p>
              <Suspense fallback={<p>Carregando gráficos…</p>}>
                <Overview rows={rows} />
              </Suspense>
            </>
          )}
          <section hidden={view !== 'Nova análise'}>
            <form onSubmit={submit}>
              <input type="hidden" name="species" value="arabica" />
              <h2>Folha de café Arábica</h2>
              <p>
                Centralize a região com sintomas e use luz natural, sem sombras
                fortes.
              </p>
              {preview && (
                <img className="sample" src={preview} alt="Prévia da amostra" />
              )}
              <div className="choices">
                {['Tirar foto', 'Escolher arquivo'].map((label, index) => (
                  <label
                    className={index === 0 ? 'upload camera' : 'upload'}
                    key={label}
                  >
                    {index === 0 ? <Camera /> : <Upload />}
                    {label}
                    <input
                      type="file"
                      accept="image/jpeg,image/png"
                      capture={index === 0 ? 'environment' : undefined}
                      onChange={(event) => {
                        const file = event.target.files?.[0]
                        if (!file) return
                        setPhoto(file)
                        setPreview(URL.createObjectURL(file))
                        event.target.value = ''
                      }}
                    />
                  </label>
                ))}
              </div>
              <small>JPEG ou PNG · até 8 MiB e 16 megapixels</small>
              <label>
                pH do solo (opcional)
                <input
                  name="soil_ph"
                  type="number"
                  min="0"
                  max="14"
                  step="any"
                />
              </label>
              <button disabled={busy || !photo}>
                {busy ? 'Enviando…' : 'Analisar folha'}
              </button>
            </form>
          </section>
          {view !== 'Nova análise' && (
            <section>
              {overview ? (
                <div className="heading">
                  <h2>Análises recentes</h2>
                  <button
                    className="link"
                    onClick={() => openView('Histórico')}
                  >
                    Ver histórico
                  </button>
                </div>
              ) : (
                <div className="field">
                  <Search />
                  <input
                    type="search"
                    aria-label="Buscar nesta página"
                    placeholder="Buscar nesta página"
                    value={query}
                    onChange={(e) => search(e.target.value)}
                  />
                </div>
              )}
              {!filtered.length && (
                <p>
                  {query
                    ? 'Nenhum resultado nesta página.'
                    : 'As análises enviadas aparecerão aqui.'}
                </p>
              )}
              {filtered.slice(0, overview ? 3 : 10).map((r) => (
                <article key={r.id} className={r.status}>
                  {r.id === submitted && (
                    <strong>
                      {r.status === 'pending'
                        ? 'Processando sua foto…'
                        : 'Último envio'}
                    </strong>
                  )}
                  <small>
                    {new Date(r.created_at).toLocaleString('pt-BR')} ·{' '}
                    {r.species === 'arabica' ? 'Arábica' : 'Conilon'}
                  </small>
                  <h3>{r.diagnosis || statusNames[r.status]}</h3>
                  {r.confidence !== null && (
                    <p>
                      Maior pontuação ·{' '}
                      {r.confidence.toLocaleString('pt-BR', {
                        style: 'percent',
                        minimumFractionDigits: 1,
                      })}
                    </p>
                  )}
                  {r.soil_ph !== null && <p>pH do solo · {r.soil_ph}</p>}
                  <p>{r.recommendation}</p>
                  {(r.status === 'completed' ||
                    r.status === 'inconclusive') && (
                    <button
                      className="link"
                      onClick={() => void download(r.id)}
                    >
                      <Download />
                      Baixar PDF
                    </button>
                  )}
                </article>
              ))}
              {!overview && (page > 0 || more) && (
                <footer>
                  <button disabled={!page} onClick={() => setPage(page - 1)}>
                    Anterior
                  </button>
                  <span>Página {page + 1}</span>
                  <button disabled={!more} onClick={() => setPage(page + 1)}>
                    Próxima
                  </button>
                </footer>
              )}
            </section>
          )}
        </div>
      </div>
    </>
  )
}

export default function App() {
  const [session, setSession] = useState<Session | null>(null)
  useEffect(() => {
    const { data } = auth.onAuthStateChange((_event, next) => setSession(next))
    return () => data.subscription.unsubscribe()
  }, [])
  return (
    <main className={session ? 'workspace' : 'welcome'}>
      {session ? (
        <Dashboard key={session.user.id} session={session} />
      ) : (
        <Login />
      )}
    </main>
  )
}
