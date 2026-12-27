import { useEffect, useState } from 'react'
import { getHealth } from './api/client'
import './App.css'

const navigation = [
  { label: 'Overview', icon: '◫', section: 'WORKSPACE' },
  { label: 'Virtual machines', icon: '▣', section: 'WORKSPACE' },
  { label: 'Physical hosts', icon: '▤', section: 'WORKSPACE' },
  { label: 'Billing', icon: '◉', section: 'MANAGEMENT' },
  { label: 'Events', icon: '◷', section: 'MANAGEMENT' },
  { label: 'Settings', icon: '⚙', section: 'MANAGEMENT' },
]

const hosts = [
  { id: 'nimbus-h01', cpu: 68, ram: 54, vms: 5, tone: 'blue' },
  { id: 'nimbus-h02', cpu: 82, ram: 71, vms: 7, tone: 'violet' },
  { id: 'nimbus-h03', cpu: 43, ram: 62, vms: 4, tone: 'teal' },
  { id: 'nimbus-h04', cpu: 29, ram: 38, vms: 2, tone: 'orange' },
]

const events = [
  { kind: 'play', title: 'VM started', detail: 'python-lab-04 · tenant acme-labs', time: '2 min ago', color: 'green' },
  { kind: 'move', title: 'Live migration completed', detail: 'web-staging-02 · h01 → h03', time: '18 min ago', color: 'blue' },
  { kind: 'plus', title: 'New VM provisioned', detail: 'data-worker-01 · 4 vCPU · 8 GB', time: '46 min ago', color: 'purple' },
  { kind: 'stop', title: 'VM stopped', detail: 'ubuntu-dev-07 · tenant northwind', time: '1 hr ago', color: 'orange' },
]

function MetricCard({ label, value, note, icon, accent }) {
  return <article className="metric-card">
    <div className="metric-top"><span>{label}</span><span className={`metric-icon ${accent}`} aria-hidden="true">{icon}</span></div>
    <strong>{value}</strong><p>{note}</p>
  </article>
}

function UsageBar({ label, value, color }) {
  return <div className="usage-line">
    <div className="usage-label"><span>{label}</span><strong>{value}%</strong></div>
    <div className="track"><span className={color} style={{ width: `${value}%` }} /></div>
  </div>
}

function Dashboard({ navigate }) {
  return <>
    <div className="page-heading">
      <div><div className="eyebrow">WORKSPACE / OVERVIEW</div><h1>Good morning, Alex <span className="wave">✳</span></h1><p className="page-subtitle">Here’s what’s happening across your cloud today.</p></div>
      <button className="primary-button" onClick={() => navigate('Create VM')}><span>＋</span> Create virtual machine</button>
    </div>
    <div className="demo-note"><span className="pulse-dot" /> Sample dashboard data <span>·</span> Connect the API in a later step to show live resources.</div>
    <section className="metrics-grid" aria-label="Cloud summary">
      <MetricCard label="Physical hosts" value="04" note="All hosts operational" icon="▤" accent="blue" />
      <MetricCard label="Virtual machines" value="18" note={<><b className="green-text">14 running</b> · 4 stopped</>} icon="▣" accent="purple" />
      <MetricCard label="Allocated vCPU" value="42 / 96" note="43.8% of cluster capacity" icon="◉" accent="teal" />
      <MetricCard label="Allocated memory" value="91 / 128 GB" note="71.1% of cluster capacity" icon="▰" accent="orange" />
    </section>
    <section className="dashboard-grid">
      <article className="panel host-panel">
        <div className="panel-heading"><div><h2>Host utilization</h2><p>Resource allocation across your physical fleet</p></div><button className="text-button" onClick={() => navigate('Physical hosts')}>View hosts <span>↗</span></button></div>
        <div className="host-list">{hosts.map((host) => <div className="host-row" key={host.id}>
          <div className="host-identity"><span className={`host-glyph ${host.tone}`}>▤</span><div><strong>{host.id}</strong><small>{host.vms} virtual machines</small></div></div>
          <div className="host-usage"><UsageBar label="CPU" value={host.cpu} color={host.tone} /><UsageBar label="RAM" value={host.ram} color={host.tone} /></div>
          <span className="status-pill"><i /> Healthy</span>
        </div>)}</div>
        <div className="capacity-footer"><span><i className="legend-dot cpu-dot" /> CPU allocation</span><span><i className="legend-dot ram-dot" /> Memory allocation</span><span className="capacity-total">Cluster capacity <b>96 vCPU · 128 GB RAM</b></span></div>
      </article>
      <article className="panel events-panel">
        <div className="panel-heading"><div><h2>Recent activity</h2><p>Latest events from your environment</p></div><button className="more-button" aria-label="More activity options">•••</button></div>
        <div className="event-list">{events.map((event) => <div className="event-row" key={event.title}>
          <span className={`event-icon ${event.color}`}>{event.kind === 'play' ? '▶' : event.kind === 'move' ? '↗' : event.kind === 'plus' ? '+' : '■'}</span>
          <div className="event-copy"><strong>{event.title}</strong><small>{event.detail}</small></div><time>{event.time}</time>
        </div>)}</div>
        <button className="all-events" onClick={() => navigate('Events')}>View all events <span>→</span></button>
      </article>
    </section>
    <section className="bottom-grid">
      <article className="panel allocation-panel">
        <div className="panel-heading"><div><h2>Resource allocation</h2><p>Live capacity snapshot</p></div><span className="mini-select">This cluster⌄</span></div>
        <div className="allocation-stats">
          <div className="allocation-item"><div className="ring cpu-ring"><span>44%<small>used</small></span></div><div><strong>42 vCPU</strong><small>54 vCPU available</small></div></div>
          <div className="allocation-item"><div className="ring ram-ring"><span>71%<small>used</small></span></div><div><strong>91 GB RAM</strong><small>37 GB available</small></div></div>
        </div>
      </article>
      <article className="tip-card"><div className="tip-spark">✦</div><div><span className="tip-label">NIMBUS INSIGHT</span><h2>Room to grow</h2><p>Your cluster has enough free capacity for about <strong>9 medium VMs</strong> with 4 vCPU and 4 GB RAM each.</p><button onClick={() => navigate('Create VM')}>Provision a VM <span>→</span></button></div><div className="tip-orbit orbit-one" /><div className="tip-orbit orbit-two" /></article>
    </section>
  </>
}

function App() {
  const [page, setPage] = useState('Overview')
  const [dark, setDark] = useState(false)
  const [search, setSearch] = useState('')
  const [apiState, setApiState] = useState({ status: 'checking', detail: '' })

  useEffect(() => {
    const handleNavigation = (event) => setPage(event.detail)
    window.addEventListener('nimbus:navigate', handleNavigation)
    return () => window.removeEventListener('nimbus:navigate', handleNavigation)
  }, [])

  useEffect(() => {
    let active = true
    getHealth()
      .then((health) => {
        if (active) setApiState({ status: 'connected', detail: `Problem ${health.problem} API connected` })
      })
      .catch((error) => {
        if (active) setApiState({ status: 'unavailable', detail: error.message })
      })
    return () => { active = false }
  }, [])

  const navigate = (nextPage) => setPage(nextPage)
  const sections = [...new Set(navigation.map((item) => item.section))]
  const filteredNav = navigation.filter((item) => item.label.toLowerCase().includes(search.toLowerCase()))

  return <div className={`app-shell ${dark ? 'dark-theme' : ''}`}>
    <aside className="sidebar">
      <a className="brand" href="#overview" onClick={(event) => { event.preventDefault(); navigate('Overview') }}><span className="brand-mark">n<span>·</span></span><span className="brand-name">nimbus<span>lab</span><small>CLOUD CONSOLE</small></span></a>
      <div className="workspace-switch"><span className="workspace-avatar">A</span><span><strong>Acme Labs</strong><small>Organization</small></span><span className="chevrons">⌄</span></div>
      <label className="nav-search"><span>⌕</span><input aria-label="Filter navigation" placeholder="Quick search..." value={search} onChange={(event) => setSearch(event.target.value)} /><kbd>⌘ K</kbd></label>
      <nav aria-label="Main navigation">{sections.map((section) => <div className="nav-section" key={section}><span className="section-label">{section}</span>{filteredNav.filter((item) => item.section === section).map((item) => <button key={item.label} className={`nav-item ${page === item.label ? 'selected' : ''}`} onClick={() => navigate(item.label)}><span className="nav-icon">{item.icon}</span>{item.label}{item.label === 'Virtual machines' && <span className="nav-count">18</span>}</button>)}</div>)}</nav>
      <div className="sidebar-spacer" />
      <div className="help-card"><span className="help-icon">?</span><strong>Need a hand?</strong><p>Explore the docs or reach out to our team.</p><button>Visit documentation <span>↗</span></button></div>
      <button className="profile-row"><span className="profile-avatar">AC</span><span><strong>Alex Chen</strong><small>Administrator</small></span><span className="profile-menu">•••</span></button>
    </aside>
    <main className="main-area">
      <header className="topbar"><div className="breadcrumbs"><span>Acme Labs</span><b>/</b><strong>{page}</strong></div><div className="top-actions"><span className="region-chip"><i /> US East <span>⌄</span></span><button className="icon-button theme-button" aria-label="Toggle theme" onClick={() => setDark(!dark)}>{dark ? '☼' : '◐'}</button><button className="icon-button notification-button" aria-label="Notifications">♧<i /></button><span className="top-avatar">AC</span></div></header>
      <div className="content-area">
        {page === 'Overview' ? <Dashboard navigate={navigate} /> : <div className="page-placeholder"><span className="placeholder-icon">{navigation.find((item) => item.label === page)?.icon || '▣'}</span><div className="eyebrow">NIMBUSLAB / {page.toUpperCase()}</div><h1>{page}</h1><p>This section is part of the console. We’ll build it in a later frontend step.</p>{page === 'Create VM' && <div className="placeholder-callout">The form will collect a VM name, vCPU, memory, and operating system before making an API request.</div>}</div>}
        <footer className="app-footer"><span>© 2026 NimbusLab</span><span><i className="footer-status" /> Sample dashboard data</span><span className={`api-status ${apiState.status}`}><i /> API {apiState.status === 'checking' ? 'checking…' : apiState.status === 'connected' ? 'connected' : 'unavailable'}{apiState.detail && <small>{apiState.detail}</small>}</span></footer>
      </div>
    </main>
  </div>
}

export default App
