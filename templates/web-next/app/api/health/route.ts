import { NextResponse } from "next/server";

/** Liveness para o monitor de disponibilidade: público, sem env e sem cache. */
export const dynamic = "force-dynamic";

export function GET(): Response {
  return NextResponse.json(
    { status: "ok" },
    { headers: { "Cache-Control": "no-store" } },
  );
}
