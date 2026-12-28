// Made-up report, shown by "See a sample report".
export const sampleReport = {
  repo: 'sample/demo-app',
  grade: 'D',
  filesScanned: 12,
  filesSkipped: 0,
  findings: [
    { id: 'f1', file: 'config.py', line: 12, type: 'AI service key', secret: 'sk-p****9f', risk: 'High', fix: 'Revoke the key, create a new one and load it from an environment variable.' },
    { id: 'f2', file: 'db/settings.js', line: 4, type: 'Database password', secret: 'Pa****', risk: 'High', fix: 'Change the password, then move the connection string into an environment variable.' },
    { id: 'f3', file: 'tests/fixtures.py', line: 30, type: 'Possible secret', secret: 'te****', risk: 'Low', fix: 'If this is only a dummy value, mark it as a false alarm.' },
  ],
}
