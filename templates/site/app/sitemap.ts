import type { MetadataRoute } from "next";
import { rotas, site } from "@/lib/site";

export const dynamic = "force-static";

export default function sitemap(): MetadataRoute.Sitemap {
  return rotas.map((rota) => ({ url: `${site.url}${rota}` }));
}
