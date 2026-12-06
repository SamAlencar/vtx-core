import { describe, expect, it } from "vitest";
import { GET, dynamic } from "@/app/api/health/route";

describe("GET /api/health", () => {
  it("responde 200 com status ok, sem autenticação", async () => {
    const res = await GET();
    expect(res.status).toBe(200);
    await expect(res.json()).resolves.toEqual({ status: "ok" });
  });

  it("não é cacheada (o monitor precisa da resposta ao vivo)", async () => {
    const res = await GET();
    expect(res.headers.get("cache-control")).toContain("no-store");
    expect(dynamic).toBe("force-dynamic");
  });
});
