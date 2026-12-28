import Mascot from './Mascot.jsx'
import ScanSection from './ScanSection.jsx'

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
  return (
    <>
      <header>
        <Brand />
        <Cta>TRY IT</Cta>
      </header>

      <main>
        <section className="hero">
          <h1>Find leaked keys before someone else does.</h1>
          <p>Paste a public GitHub repository. See what is exposed and how to fix it.</p>
        </section>

        <FeatureCards />
        <ScanSection />
      </main>

      <footer>
        <Brand />
        <span>Hackathon project · AI agents and shared memory are coming next</span>
      </footer>
    </>
  )
}
