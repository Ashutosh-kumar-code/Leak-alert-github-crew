import { useEffect, useState } from 'react'
import Mascot from './Mascot.jsx'
import { agents, findings } from './data.js'

const toScan = () => document.getElementById('scan').scrollIntoView({ behavior: 'smooth' })

function Brand() {
  return (
    <span className="brand">
      <i /> LEAK ALERT.
    </span>
  )
}

function Cta({ children = 'SCAN A REPOSITORY' }) {
  return (
    <button className="cta" onClick={toScan}>
      {children}
    </button>
  )
}

function FeatureCards() {
  return (
    <section className="cards">
      <article className="card">
        <span className="tag warm">NEEDS YOU</span>
        <h2>Every leak, and what to do.</h2>
        <p>Each one comes with its fix.</p>
        <Cta />
        <div className="art">
          <ul className="rows">
            <li /><li /><li />
          </ul>
          <Mascot pose="search" className="pip corner" />
        </div>
        <Brand />
      </article>

      <article className="card">
        <div className="art shapes">
          <b className="tri" /><b className="hex" /><b className="dot" /><b className="box" /><b className="dia" />
          <Mascot pose="sort" className="pip" />
        </div>
        <h2>Every risk has its own shape.</h2>
        <p>The report reads without colour.</p>
        <Cta />
        <Brand />
      </article>

      <article className="card">
        <div className="art panel">
          <ul className="lines">
            <li /><li /><li />
          </ul>
          <Mascot pose="plan" className="pip corner" />
        </div>
        <span className="tag cool">REMEMBER</span>
        <h2>Told once, remembered next time.</h2>
        <p>Mark a false alarm. The crew keeps the note.</p>
        <Cta />
        <Brand />
      </article>

      <article className="card">
        <h2>The agent that finds it never signs it off.</h2>
        <p>A second agent always reviews.</p>
        <Cta />
        <div className="art handoff">
          <span /><span />
          <Mascot pose="review" className="pip middle" />
        </div>
        <Brand />
      </article>
    </section>
  )
}

export default function App() {
  const [url, setUrl] = useState('https://github.com/demo/sample-app')
  const [step, setStep] = useState(-1) // -1 idle, agents.length = done
  const [ignored, setIgnored] = useState([])
  const running = step >= 0 && step < agents.length
  const done = step === agents.length

  useEffect(() => {
    if (!running) return
    const timer = setTimeout(() => setStep(step + 1), 500)
    return () => clearTimeout(timer)
  }, [step, running])

  const scan = (event) => {
    event.preventDefault()
    setStep(0)
  }

  return (
    <>
      <header>
        <Brand />
        <Cta>TRY THE DEMO</Cta>
      </header>

      <main>
        <section className="hero">
          <h1>Find leaked keys before someone else does.</h1>
          <p>A crew of AI agents checks your repository, explains each risk and remembers what you told them.</p>
        </section>

        <FeatureCards />

        <section id="scan" className="scan">
          <h2>Try a scan</h2>
          <p className="note">Demo with sample data. Nothing is downloaded or scanned yet.</p>
          <form onSubmit={scan}>
            <input value={url} onChange={(e) => setUrl(e.target.value)} aria-label="GitHub repository URL" type="url" required />
            <button className="cta" disabled={running}>{running ? 'SCANNING…' : 'RUN SCAN'}</button>
          </form>

          <ol className="crew">
            {agents.map((agent, i) => (
              <li key={agent.name} className={i < step ? 'done' : i === step ? 'active' : ''}>
                <strong>{agent.name}</strong>
                <span>{agent.job}</span>
              </li>
            ))}
          </ol>

          {done && (
            <div className="results" aria-live="polite">
              {findings.map((f) => {
                const skipped = ignored.includes(f.id)
                return (
                  <article key={f.id} className={skipped ? 'finding skipped' : 'finding'}>
                    <div>
                      <span className={`risk ${f.risk.toLowerCase()}`}>{f.risk === 'High' ? '▲' : '●'} {f.risk}</span>
                      <strong>{f.type}</strong>
                      <code>{f.secret}</code>
                    </div>
                    <p className="where">{f.file}, line {f.line}</p>
                    <p>{skipped ? 'Remembered: you marked this as a false alarm.' : f.fix}</p>
                    <button className="link" onClick={() => setIgnored(skipped ? ignored.filter((id) => id !== f.id) : [...ignored, f.id])}>
                      {skipped ? 'Undo' : 'Mark as false alarm'}
                    </button>
                  </article>
                )
              })}
            </div>
          )}
        </section>
      </main>

      <footer>
        <Brand />
        <span>Hackathon project · UI preview</span>
      </footer>
    </>
  )
}
