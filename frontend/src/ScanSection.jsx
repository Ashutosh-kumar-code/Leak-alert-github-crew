import { useState } from 'react'
import { sampleReport } from './data.js'

const STORE = 'leak-alert-false-alarms'

function loadIgnored() {
  try {
    return JSON.parse(localStorage.getItem(STORE)) || []
  } catch {
    return []
  }
}

export default function ScanSection() {
  const [url, setUrl] = useState('')
  const [report, setReport] = useState(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [ignored, setIgnored] = useState(loadIgnored)

  const save = (next) => {
    setIgnored(next)
    localStorage.setItem(STORE, JSON.stringify(next))
  }

  const scan = async (event) => {
    event.preventDefault()
    setBusy(true)
    setError('')
    setReport(null)
    try {
      const response = await fetch('/api/scan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url }),
      })
      const body = await response.json().catch(() => null)
      if (!response.ok || !body) {
        throw new Error(typeof body?.detail === 'string' ? body.detail : 'The scan service is not responding. Is the backend running?')
      }
      if (body.memory === 'meko') {
        // Shared memory wins over what this browser remembered for this repository.
        const others = loadIgnored().filter((key) => !key.startsWith(`${body.repo}:`))
        save([...others, ...body.findings.filter((f) => f.falseAlarm).map((f) => `${body.repo}:${f.id}`)])
      }
      setReport(body)
    } catch (problem) {
      setError(problem.message)
    } finally {
      setBusy(false)
    }
  }

  const toggle = async (findingId) => {
    const key = `${report.repo}:${findingId}`
    const falseAlarm = !ignored.includes(key)
    save(falseAlarm ? [...ignored, key] : ignored.filter((item) => item !== key))
    if (report.memory !== 'meko') return
    setError('')
    const response = await fetch('/api/feedback', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ repo: report.repo, findingId, falseAlarm }),
    }).catch(() => null)
    if (!response?.ok) setError('Saved in this browser only. Shared memory did not accept it.')
  }

  return (
    <section id="scan" className="scan">
      <h2>Scan a repository</h2>
      <p className="note">Public GitHub repositories only. Secrets are masked. The AI agents, when switched on, send only the leak type, file path, line number and risk to Google Gemini. Scan only code you own or have permission to check.</p>
      <form onSubmit={scan}>
        <input value={url} onChange={(e) => setUrl(e.target.value)} aria-label="GitHub repository URL" placeholder="https://github.com/owner/repository" type="url" required />
        <button className="cta" disabled={busy}>{busy ? 'SCANNING…' : 'RUN SCAN'}</button>
      </form>
      <button className="link" onClick={() => { setError(''); setReport(sampleReport) }}>See a sample report</button>

      {error && <p className="error" role="alert">{error}</p>}

      {report && (
        <div className="results" aria-live="polite">
          <div className="summary">
            <b>{report.grade}</b>
            <div>
              <strong>{report.repo}</strong>
              <p>{report.findings.length} finding(s), {report.filesScanned} file(s) scanned, {report.filesSkipped} skipped. {report.gitleaks ? 'Checked with our rules and Gitleaks.' : 'Checked with our rules only.'} The grade is only a guide.</p>
              <p>{report.memory === 'meko' ? 'False alarms are remembered in Meko shared memory.' : report.memory === 'unavailable' ? 'Meko could not be reached. False alarms are kept in this browser.' : 'False alarms are kept in this browser.'}</p>
            </div>
          </div>
          {report.crew && (
            <ol className="crew">
              {report.crew.map((agent) => (
                <li key={agent.name}>
                  <strong>{agent.name}</strong>
                  <span>{agent.note}</span>
                </li>
              ))}
            </ol>
          )}
          {report.findings.length === 0 && <p>No secrets matched our rules. This does not guarantee the repository is safe.</p>}
          {report.findings.map((f, index) => {
            const key = `${report.repo}:${f.id}`
            const skipped = ignored.includes(key)
            return (
              <article key={`${f.id}-${index}`} className={skipped ? 'finding skipped' : 'finding'}>
                <div>
                  <span className={`risk ${f.risk.toLowerCase()}`}>{f.risk === 'High' ? '▲' : '●'} {f.risk}</span>
                  <strong>{f.type}</strong>
                  <code>{f.secret}</code>
                </div>
                <p className="where">{f.file}, line {f.line}</p>
                {!skipped && f.why && <p>{f.whyByAi && <strong>AI: </strong>}{f.why}</p>}
                {!skipped && f.review === 'approved' && <p className="where">✓ Auditor approved: {f.reviewNote}</p>}
                {!skipped && f.review === 'rejected' && <p className="where">✕ Auditor rejected the AI draft, so built-in advice is shown: {f.reviewNote}</p>}
                <p>{skipped ? 'You marked this as a false alarm.' : f.fix}</p>
                <button className="link" onClick={() => toggle(f.id)}>{skipped ? 'Undo' : 'Mark as false alarm'}</button>
              </article>
            )
          })}
        </div>
      )}
    </section>
  )
}
