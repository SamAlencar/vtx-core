import { afterEach, describe, expect, it, vi } from "vitest";

afterEach(() => {
  vi.unstubAllEnvs();
  vi.resetModules();
});

describe("site", () => {
  it("sitemap lista as rotas com a URL base", async () => {
    vi.stubEnv("NEXT_PUBLIC_SITE_URL", "https://cliente.example.com");
    const { default: sitemap } = await import("@/app/sitemap");
    const urls = sitemap().map((e) => e.url);
    expect(urls).toEqual([
      "https://cliente.example.com/",
      "https://cliente.example.com/contato/",
      "https://cliente.example.com/privacidade/",
    ]);
  });

  it("URL inválida cai no padrão local", async () => {
    vi.stubEnv("NEXT_PUBLIC_SITE_URL", "não é url");
    const { site } = await import("@/lib/site");
    expect(site.url).toBe("http://localhost:3000");
  });

  it("robots aponta para o sitemap", async () => {
    vi.stubEnv("NEXT_PUBLIC_SITE_URL", "https://cliente.example.com/");
    const { default: robots } = await import("@/app/robots");
    expect(robots().sitemap).toBe("https://cliente.example.com/sitemap.xml");
  });
});
