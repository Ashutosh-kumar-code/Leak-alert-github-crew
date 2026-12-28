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
      setReport(body)
    } catch (problem) {
      setError(problem.message)
    } finally {
      setBusy(false)
    }
  }

  const toggle = (key) => {
    const next = ignored.includes(key) ? ignored.filter((item) => item !== key) : [...ignored, key]
    setIgnored(next)
    localStorage.setItem(STORE, JSON.stringify(next))
  }

  return (
    <section id="scan" className="scan">
      <h2>Scan a repository</h2>
      <p className="note">Public GitHub repositories only. Secrets are masked. AI explanations, when switched on, send only the leak type, file path, line number and risk to Google Gemini. Scan only code you own or have permission to check.</p>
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
            </div>
          </div>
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
                <p>{skipped ? 'You marked this as a false alarm.' : f.fix}</p>
                <button className="link" onClick={() => toggle(key)}>{skipped ? 'Undo' : 'Mark as false alarm'}</button>
              </article>
            )
          })}
        </div>
      )}
    </section>
  )
}
