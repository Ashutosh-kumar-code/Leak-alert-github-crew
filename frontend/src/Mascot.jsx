// "Pip", the crew's robot mascot. Drawn for this project.
const ink = '#111'

export default function Mascot({ pose = 'search', className = '' }) {
  const mouth = {
    search: <path d="M88 92q12 8 24 0" />,
    sort: <circle cx="100" cy="93" r="5" />,
    plan: <path d="M86 90q14 14 28 0" />,
    review: <path d="M90 93h20" />,
  }[pose]

  return (
    <svg className={className} viewBox="0 0 200 200" role="img" aria-label="Pip the robot">
      <g fill="#fff" stroke={ink} strokeWidth="4" strokeLinecap="round" strokeLinejoin="round">
        <path d="M100 38V20" />
        <circle cx="100" cy="15" r="7" fill={ink} />
        <rect x="42" y="38" width="116" height="80" rx="30" />
        <rect x="56" y="52" width="88" height="52" rx="18" />
        <rect x="30" y="66" width="12" height="26" rx="6" fill={ink} />
        <rect x="158" y="66" width="12" height="26" rx="6" fill={ink} />
        <path d="M66 126h68l10 66H56z" />
        <path d="M100 138l15 9v17l-15 9-15-9v-17z" fill={ink} />
        <circle cx="80" cy="74" r="6" fill={ink} />
        <circle cx="120" cy="74" r="6" fill={ink} />
        <g fill="none">{mouth}</g>

        {pose === 'search' && (
          <g>
            <path d="M64 138q-28 8-22 34" fill="none" />
            <circle cx="160" cy="142" r="22" />
            <path d="M144 158l-20 18" strokeWidth="9" />
          </g>
        )}
        {pose === 'sort' && (
          <g fill="none">
            <path d="M64 138L30 112" />
            <path d="M136 138l34-26" />
            <rect x="16" y="92" width="22" height="22" rx="4" fill="#fff" />
            <circle cx="176" cy="102" r="13" fill="#fff" />
          </g>
        )}
        {pose === 'plan' && (
          <g>
            <rect x="126" y="126" width="48" height="60" rx="6" />
            <path d="M137 144l5 5 9-9M137 166l5 5 9-9" fill="none" />
            <path d="M64 138q-28 8-22 34" fill="none" />
          </g>
        )}
        {pose === 'review' && (
          <g fill="none">
            <path d="M136 140q34-4 26-46" />
            <path d="M64 138q-28 8-22 34" />
          </g>
        )}
      </g>
    </svg>
  )
}
