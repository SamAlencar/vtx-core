// Visualizador mínimo: That Open Components 3.6 (MIT) + Fragments + web-ifc (MPL-2.0).
// Sem CDN em runtime: sirva /wasm/web-ifc.wasm e /worker/worker.mjs do próprio app
// (copie de node_modules/web-ifc/ e node_modules/@thatopen/fragments/dist/Worker/).
import { Color, Vector2 } from "three";
import {
  Components, Worlds, SimpleScene, SimpleRenderer, OrthoPerspectiveCamera,
  FragmentsManager, IfcLoader,
} from "@thatopen/components";
import type { FragmentsModel } from "@thatopen/fragments";
import {
  validarBytesIFC, validarCaminhoLocal, validarCor, validarGuids,
  validarIdInteiro, validarNomeModelo,
} from "./contrato.mjs";

export async function criarVisualizador(container: HTMLElement, base = "/") {
  // Contrato fail-closed (VTX-144): base é caminho do próprio domínio,
  // nunca CDN; barra final garantida para WASM/Worker não quebrarem.
  base = validarCaminhoLocal(base, "base do visualizador");
  if (!container || typeof container.appendChild !== "function") {
    throw new Error("container do visualizador inválido");
  }
  const components = new Components();
  const world = components.get(Worlds).create<SimpleScene, OrthoPerspectiveCamera, SimpleRenderer>();
  world.scene = new SimpleScene(components);
  world.scene.setup();
  world.renderer = new SimpleRenderer(components, container);
  world.camera = new OrthoPerspectiveCamera(components);
  components.init();

  const fragments = components.get(FragmentsManager);
  fragments.init(`${base}worker/worker.mjs`); // não use FragmentsManager.getWorker(): baixa do unpkg
  world.camera.controls.addEventListener("rest", () => fragments.core.update(true));
  fragments.list.onItemSet.add(({ value: model }) => {
    model.useCamera(world.camera.three);
    world.scene.three.add(model.object);
    fragments.core.update(true);
  });

  const loader = components.get(IfcLoader);
  await loader.setup({ autoSetWasm: false, wasm: { path: `${base}wasm/`, absolute: true } });

  /** Converte o IFC em Fragments (no Worker) e mostra. Para arquivo grande, guarde o .frag convertido. */
  async function carregar(bytes: Uint8Array, nome: string): Promise<FragmentsModel> {
    const model = await loader.load(validarBytesIFC(bytes), true, validarNomeModelo(nome));
    await world.camera.fitToItems();
    return model;
  }

  /** Seleção por clique: raycast do Fragments a partir das coordenadas de cliente (px). */
  async function selecionar(model: FragmentsModel, canvas: HTMLCanvasElement, clienteX: number, clienteY: number) {
    if (!canvas || typeof canvas.getBoundingClientRect !== "function") {
      throw new Error("canvas do visualizador inválido para selecionar");
    }
    if (!Number.isFinite(clienteX) || !Number.isFinite(clienteY)) {
      throw new Error("coordenadas do clique inválidas para selecionar");
    }
    const hit = await model.raycast({
      camera: world.camera.three,
      mouse: new Vector2(clienteX, clienteY),
      dom: canvas,
    });
    return hit && Number.isInteger(hit.localId) ? hit.localId : null;
  }

  /** Pinta elementos por GlobalId (ex.: diff da VTX-151: verde adicionado, amarelo alterado). */
  async function destacar(model: FragmentsModel, guids: string[], cor = "#f5c400") {
    guids = validarGuids(guids);
    const ids = (await model.getLocalIdsByGuids(guids)).filter((i): i is number => i !== null);
    await model.setColor(ids, new Color(validarCor(cor)));
    await fragments.core.update(true);
    return ids.length;
  }

  /** Atributos e Psets de um elemento, para o painel de propriedades. */
  async function dados(model: FragmentsModel, localId: number) {
    localId = validarIdInteiro(localId, "localId", { permitirZero: true });
    const [item] = await model.getItemsData([localId], { relations: { IsDefinedBy: { attributes: true, relations: true } } });
    return item;
  }

  return { components, world, carregar, selecionar, destacar, dados, descartar: () => components.dispose() };
}
