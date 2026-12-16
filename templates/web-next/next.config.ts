import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Next 16 bloqueia recursos de dev cross-origin por padrão; o e2e
  // (Playwright) acessa o dev server por 127.0.0.1 (ver playwright.config.ts).
  allowedDevOrigins: ["127.0.0.1"],
};

export default nextConfig;
