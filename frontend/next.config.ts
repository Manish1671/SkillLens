import type { NextConfig } from "next";

const apiUrl =
  process.env.API_URL ?? process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

const moved = (source: string, destination: string) => ({ source, destination, permanent: false });

const nextConfig: NextConfig = {
  output: "standalone",
  outputFileTracingRoot: __dirname,
  poweredByHeader: false,
  // The AI interviewer and the email job can take longer than the default 30 seconds.
  experimental: { proxyTimeout: 180_000 },
  async headers() {
    return [
      {
        source: "/:path*",
        headers: [
          { key: "X-Content-Type-Options", value: "nosniff" },
          { key: "X-Frame-Options", value: "DENY" },
          { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
        ],
      },
    ];
  },
  async redirects() {
    return [
      {
        // The first deployment's address. It has no API behind it, and old links still point there.
        ...moved("/:path*", "https://sl-manish1671.onrender.com/:path*"),
        has: [{ type: "host" as const, value: "skilllens-manish1671-web.onrender.com" }],
      },
      moved("/problems", "/practice"),
      moved("/problems/:slug", "/practice/:slug"),
      moved("/problems/:slug/attempt/:id", "/practice/:slug"),
      moved("/core-cs", "/practice?kind=quiz"),
      moved("/assessment", "/mocks"),
      moved("/assess", "/mocks"),
      moved("/account", "/settings"),
      moved("/profile", "/settings"),
    ];
  },
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${apiUrl}/api/:path*` }];
  },
};

export default nextConfig;
