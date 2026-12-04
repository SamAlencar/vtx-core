import type { NextConfig } from "next";

// Site estático: `next build` gera out/, servido por qualquer hospedagem estática.
const nextConfig: NextConfig = {
  output: "export",
  trailingSlash: true,
  images: { unoptimized: true },
  poweredByHeader: false,
};

export default nextConfig;
