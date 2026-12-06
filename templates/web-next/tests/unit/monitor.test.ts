import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { z } from "zod";

const raiz = join(__dirname, "..", "..");
const httpsOuVazio = z.union([z.literal(""), z.url({ protocol: /^https$/ })]);
const minimoFree = { uptimerobot: 5, betterstack: 3 } as const;

const esquema = z
  .object({
    projeto: z.string().min(1),
    provedor: z.enum(["uptimerobot", "betterstack"]),
    plano: z.literal("free"),
    tipo: z.literal("http"),
    caminho: z.literal("/api/health"),
    status_esperado: z.literal(200),
    intervalo_minutos: z.number().int(),
    alerta: z.object({ canal: z.literal("email"), destino: z.union([z.literal(""), z.email()]) }),
    url_publica: httpsOuVazio,
    url_do_monitor: httpsOuVazio,
    configurado_em: z.union([z.literal(""), z.iso.date()]),
  })
  .refine((m) => m.intervalo_minutos >= minimoFree[m.provedor], "intervalo abaixo do mínimo do plano free")
  .refine((m) => m.url_do_monitor === "" || (m.url_publica !== "" && m.alerta.destino !== "" && m.configurado_em !== ""),
    "monitor registrado exige url_publica, e-mail de alerta e data");

describe("ops/monitor.json", () => {
  const monitor = JSON.parse(readFileSync(join(raiz, "ops", "monitor.json"), "utf8"));

  it("segue o esquema do monitor gratuito (um HTTP, e-mail, sem SMS)", () => {
    expect(esquema.safeParse(monitor).error).toBeUndefined();
  });

  it("aponta para uma rota que existe", () => {
    expect(existsSync(join(raiz, "app", "api", "health", "route.ts"))).toBe(true);
  });

  it("recusa monitor registrado sem URL pública", () => {
    const quebrado = { ...monitor, url_do_monitor: "https://stats.uptimerobot.com/x" };
    expect(esquema.safeParse(quebrado).success).toBe(false);
  });
});
