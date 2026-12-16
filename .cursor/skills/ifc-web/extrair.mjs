// Extração de dados IFC com web-ifc (MPL-2.0). Mesma API no navegador e no Node.
// Entradas passam pelo contrato fail-closed (contrato.mjs, VTX-144): sem CDN
// em runtime e erro claro antes de tocar o WASM.
import * as WEBIFC from "web-ifc";
import {
  nomeObrigatorio,
  validarBytesIFC,
  validarCaminhoLocal,
  validarIdInteiro,
  validarTipoIFC,
} from "./contrato.mjs";

/** Inicia o web-ifc. `wasmPath` = pasta servida pelo próprio app (sem CDN). */
export async function iniciar(wasmPath) {
  const caminho =
    wasmPath === undefined
      ? undefined
      : validarCaminhoLocal(wasmPath, "caminho do WASM");
  const api = new WEBIFC.IfcAPI();
  if (caminho) api.SetWasmPath(caminho, true);
  try {
    await api.Init();
  } catch (e) {
    throw new Error(`WASM do web-ifc não carregou de "${caminho ?? "padrão"}": ${e.message}`);
  }
  return api;
}

function exigirApi(api, metodos) {
  for (const metodo of metodos) {
    if (!api || typeof api[metodo] !== "function") {
      throw new Error(`API do web-ifc não inicializada (falta ${metodo})`);
    }
  }
}

/** Abre bytes de um .ifc. Devolve { modelID, schema }. */
export function abrirModelo(api, bytes) {
  exigirApi(api, ["OpenModel", "GetModelSchema"]);
  const visao = validarBytesIFC(bytes);
  let modelID;
  try {
    modelID = api.OpenModel(visao, { COORDINATE_TO_ORIGIN: true });
  } catch (e) {
    throw new Error(`arquivo IFC inválido: ${e.message}`);
  }
  if (!Number.isInteger(modelID) || modelID < 0) {
    throw new Error("arquivo IFC inválido");
  }
  const schema = api.GetModelSchema(modelID);
  if (typeof schema !== "string" || !schema) {
    if (typeof api.CloseModel === "function") api.CloseModel(modelID);
    throw new Error("arquivo IFC inválido: esquema não identificado");
  }
  return { modelID, schema };
}

/** Fecha um modelo aberto; id de outro tipo é erro, não silêncio. */
export function fecharModelo(api, modelID) {
  exigirApi(api, ["CloseModel"]);
  api.CloseModel(validarIdInteiro(modelID, "modelID", { permitirZero: true }));
}

const valor = (v) => (v && typeof v === "object" && "value" in v ? v.value : v);

/** Lista elementos de um tipo (ex.: "IFCWALL") com expressID, GlobalId e Name. */
export function listarElementos(api, modelID, tipo) {
  exigirApi(api, ["GetLineIDsWithType", "GetLine"]);
  const modelo = validarIdInteiro(modelID, "modelID", { permitirZero: true });
  const codigo = WEBIFC[validarTipoIFC(tipo)];
  if (typeof codigo !== "number") throw new Error(`tipo IFC desconhecido: ${tipo}`);
  const ids = api.GetLineIDsWithType(modelo, codigo, true);
  const out = [];
  for (let i = 0; i < ids.size(); i++) {
    const expressID = ids.get(i);
    const l = api.GetLine(modelo, expressID);
    if (!l || typeof l !== "object") {
      throw new Error(`elemento ${expressID} ilegível no modelo IFC`);
    }
    out.push({
      expressID: l.expressID ?? expressID,
      GlobalId: valor(l.GlobalId) ?? null,
      Name: valor(l.Name) ?? null,
    });
  }
  return out;
}

/** Psets do elemento (inclui os herdados do tipo): { NomePset: { prop: valor } }. */
export async function propriedades(api, modelID, expressID) {
  const modelo = validarIdInteiro(modelID, "modelID", { permitirZero: true });
  const elemento = validarIdInteiro(expressID, "expressID");
  if (!api?.properties || typeof api.properties.getPropertySets !== "function") {
    throw new Error("API do web-ifc não inicializada (falta properties)");
  }
  // 4º argumento true devolve SÓ os Psets do tipo; por isso duas chamadas (tipo primeiro, instância sobrescreve).
  const doTipo = await api.properties.getPropertySets(modelo, elemento, true, true);
  const daInstancia = await api.properties.getPropertySets(modelo, elemento, true, false);
  const out = {};
  for (const ps of [...doTipo, ...daInstancia]) {
    if (!ps.HasProperties) continue;
    const props = {};
    for (const p of ps.HasProperties) {
      props[nomeObrigatorio(valor(p.Name), "propriedade")] =
        valor(p.NominalValue) ?? null;
    }
    out[nomeObrigatorio(valor(ps.Name), "Pset")] = props;
  }
  return out;
}
