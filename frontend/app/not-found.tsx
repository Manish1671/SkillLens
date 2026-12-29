import Link from "next/link";

export default function NotFound() {
  return (
    <main className="mx-auto max-w-md px-4 py-24 text-center">
      <h1 className="text-2xl">This stop is not on the map</h1>
      <p className="mb-6 mt-2 text-muted">The link may be old, or the address has a typo.</p>
      <Link href="/" className="btn btn-primary">
        Go home
      </Link>
    </main>
  );
}
