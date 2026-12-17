type Props = {
  open?: number;
  className?: string;
};

export function Mark({ open = 1, className }: Props) {
  return (
    <svg className={`mark ${className ?? ""}`} viewBox="0 0 26 24" aria-hidden="true" style={{ "--open": open } as React.CSSProperties}>
      <rect x="0" y="19" width="5" height="3" fill="currentColor" />
      <rect x="21" y="19" width="5" height="3" fill="currentColor" />
      <path className="mark-swing" d="M21 20.5 A16 16 0 0 0 5 4.5" pathLength="1" fill="none" stroke="currentColor" strokeWidth="1" />
      <path className="mark-leaf" d="M5 20.5 H21" fill="none" stroke="currentColor" strokeWidth="1.6" />
    </svg>
  );
}

export function Logo({ open, className }: Props) {
  return (
    <span className={`logo ${className ?? ""}`}>
      <Mark open={open} />
      <span className="logo-word">Ctrl Build</span>
    </span>
  );
}
