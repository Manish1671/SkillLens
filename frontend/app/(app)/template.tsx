/** Mounted afresh on every page, so each one arrives with the same short movement. */
export default function Template({ children }: { children: React.ReactNode }) {
  return <div className="page-in">{children}</div>;
}
