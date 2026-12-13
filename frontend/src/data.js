// Sample data for the UI. Replace with the backend response later.
export const findings = [
  { id: 'f1', file: 'config.py', line: 12, type: 'AI service key', secret: 'sk-a****9f', risk: 'High', fix: 'Revoke the key, create a new one and load it from an environment variable.' },
  { id: 'f2', file: 'db/settings.js', line: 4, type: 'Database password', secret: 'Pa****3!', risk: 'High', fix: 'Change the password, then move the connection string into .env.' },
  { id: 'f3', file: 'tests/fixtures.py', line: 30, type: 'Test token', secret: 'te****01', risk: 'Low', fix: 'If this is only a dummy value, mark it as a false alarm.' },
]

export const agents = [
  { name: 'Scanner', job: 'Looks for exposed secrets' },
  { name: 'Threat analyst', job: 'Rates how serious each one is' },
  { name: 'Memory', job: 'Recalls your earlier feedback' },
  { name: 'Fixer', job: 'Suggests how to repair it' },
  { name: 'Auditor', job: 'Records why each decision was made' },
]
