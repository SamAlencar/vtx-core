// Página do harness e2e da VTX-144: carrega a fixture IFC4 no visualizador
// real (That Open + Fragments Worker + web-ifc WASM, tudo do próprio domínio
// local), seleciona por raycast + GlobalId, lê os dados, navega com a câmera
// e publica o resultado em window.__VTX144__ para o executor conferir.
// Não acessa rede externa: só busca caminhos relativos desta origem.
import { criarVisualizador } from "/visualizador.js";
import {
  categoriasDiff,
  gerarIfcSintetico,
  resumirQuadros,
} from "/gerar-modelo-sintetico.mjs";

// GlobalId da "Parede externa" em fixtures/parede-ifc4.ifc.
const GLOBAL_ID_PAREDE = "2gMSkhfITBHh_i95ScMPFk";

const resultado = { etapas: [] };
window.__VTX144__ = resultado;

function etapa(nome, dados) {
  resultado.etapas.push({ nome, ...dados });
}

function resumirDados(item) {
  // ItemData do Fragments: atributos { value } e relações como listas,
  // com ciclos (IsDefinedBy <-> DefinesOccurrence): serializa sem repetir.
  const vistos = new WeakSet();
  const texto = JSON.stringify(item ?? null, (_chave, valor) => {
    if (valor && typeof valor === "object") {
      if (vistos.has(valor)) return undefined;
      vistos.add(valor);
    }
    return valor;
  });
  return {
    temGlobalId: texto.includes(GLOBAL_ID_PAREDE),
    temNomeParede: texto.includes("Parede externa"),
    temPsetWallCommon: texto.includes("Pset_WallCommon"),
    tamanhoJson: texto.length,
  };
}

async function selecionarPorRaycast(viz, modelo, canvas) {
  // Varre uma grade determinística de posições de clique (px de cliente,
  // como num clique real) até o raycast atingir um elemento.
  const rect = canvas.getBoundingClientRect();
  for (const fy of [0.5, 0.4, 0.6, 0.3, 0.7]) {
    for (const fx of [0.5, 0.4, 0.6, 0.3, 0.7, 0.2, 0.8]) {
      const clienteX = rect.left + rect.width * fx;
      const clienteY = rect.top + rect.height * fy;
      const localId = await viz.selecionar(modelo, canvas, clienteX, clienteY);
      if (Number.isInteger(localId)) {
        return { localId, clique: { fx, fy } };
      }
    }
  }
  return null;
}

function contarPixels(viz, canvas) {
  // Renderiza um quadro e lê pixels do buffer WebGL no mesmo turno:
  // prova que há geometria desenhada, não só canvas em branco.
  const renderer = viz.world.renderer.three;
  renderer.render(viz.world.scene.three, viz.world.camera.three);
  const gl = canvas.getContext("webgl2") || canvas.getContext("webgl");
  if (!gl) return { webgl: false, pixelsNaoFundo: 0, coresDistintas: 0 };
  const largura = gl.drawingBufferWidth;
  const altura = gl.drawingBufferHeight;
  const pixels = new Uint8Array(largura * altura * 4);
  gl.readPixels(0, 0, largura, altura, gl.RGBA, gl.UNSIGNED_BYTE, pixels);
  const fundo = [pixels[0], pixels[1], pixels[2]];
  const cores = new Set();
  let naoFundo = 0;
  for (let i = 0; i < pixels.length; i += 16) {
    const cor = `${pixels[i]},${pixels[i + 1]},${pixels[i + 2]}`;
    cores.add(cor);
    if (
      Math.abs(pixels[i] - fundo[0]) > 8 ||
      Math.abs(pixels[i + 1] - fundo[1]) > 8 ||
      Math.abs(pixels[i + 2] - fundo[2]) > 8
    ) {
      naoFundo++;
    }
  }
  return {
    webgl: true,
    largura,
    altura,
    pixelsNaoFundo: naoFundo,
    coresDistintas: cores.size,
  };
}

// VTX-152 (parte 3, lado That Open): modelo sintético em escala, diff
// visual por GlobalId (alterado âmbar, adicionado verde, removido vermelho
// sobre a união das versões) e fluidez durante órbita da câmera. Números
// são do navegador headless do CI (renderização por software quando não há
// GPU): piso de desempenho, não promessa para o aparelho do usuário.
async function medirDesempenhoDiffVisual(viz, canvas) {
  const escalas = [];
  for (const total of [2000, 10000]) {
    const inicioGeracao = performance.now();
    const bytes = new TextEncoder().encode(gerarIfcSintetico(total));
    const gerarMs = performance.now() - inicioGeracao;

    const inicioCarga = performance.now();
    const modelo = await viz.carregar(bytes, `sintetico-vtx152-${total}`);
    const carregarMs = performance.now() - inicioCarga;

    const categorias = categoriasDiff(total);
    const inicioDiff = performance.now();
    const destacados = {
      alterados: await viz.destacar(modelo, categorias.alterados, "#f5c400"),
      adicionados: await viz.destacar(modelo, categorias.adicionados, "#2e9e4f"),
      removidos: await viz.destacar(modelo, categorias.removidos, "#d43a2f"),
    };
    const diffVisualMs = performance.now() - inicioDiff;

    // Órbita: gira a câmera um passo por quadro e mede os deltas de rAF.
    const controls = viz.world.camera.controls;
    const deltas = [];
    let anterior = null;
    for (let quadro = 0; quadro < 60; quadro++) {
      const agora = await new Promise((r) => requestAnimationFrame(r));
      if (anterior !== null) deltas.push(agora - anterior);
      anterior = agora;
      if (typeof controls.rotate === "function") {
        await controls.rotate(Math.PI / 180, 0, false);
      }
      if (typeof controls.update === "function") controls.update(0);
    }
    const info = viz.world.renderer.three.info.render;
    escalas.push({
      total,
      bytesIfc: bytes.byteLength,
      gerarMs: Math.round(gerarMs * 10) / 10,
      carregarMs: Math.round(carregarMs * 10) / 10,
      diffVisualMs: Math.round(diffVisualMs * 10) / 10,
      esperados: {
        alterados: categorias.alterados.length,
        adicionados: categorias.adicionados.length,
        removidos: categorias.removidos.length,
      },
      destacados,
      quadros: resumirQuadros(deltas),
      desenho: { chamadas: info.calls, triangulos: info.triangles },
      pixels: contarPixels(viz, canvas),
    });
  }
  return escalas;
}

async function executar() {
  const container = document.getElementById("visualizador");
  const viz = await criarVisualizador(container, "/");
  etapa("visualizador-criado");

  const resposta = await fetch("/fixtures/parede-ifc4.ifc");
  if (!resposta.ok) throw new Error(`fixture HTTP ${resposta.status}`);
  const bytes = new Uint8Array(await resposta.arrayBuffer());
  const modelo = await viz.carregar(bytes, "parede-ifc4");
  const canvas = container.querySelector("canvas");
  if (!canvas) throw new Error("visualizador sem canvas após carregar");
  etapa("carregado", {
    bytesFixture: bytes.byteLength,
    filhosDoModelo: modelo.object?.children?.length ?? null,
    canvas: { largura: canvas.width, altura: canvas.height },
  });

  // Selecionar: raycast (clique simulado) + destaque por GlobalId + dados.
  const clique = await selecionarPorRaycast(viz, modelo, canvas);
  const [localIdParede] = await modelo.getLocalIdsByGuids([GLOBAL_ID_PAREDE]);
  const destacados = await viz.destacar(modelo, [GLOBAL_ID_PAREDE], "#f5c400");
  const dadosParede =
    localIdParede === null ? null : resumirDados(await viz.dados(modelo, localIdParede));
  etapa("selecionado", {
    raycast: clique,
    localIdParede,
    destacados,
    dadosParede,
  });

  // Navegar: gira a câmera pelos controles reais e mede o deslocamento.
  const camera = viz.world.camera.three;
  const antes = camera.position.toArray();
  const controls = viz.world.camera.controls;
  if (typeof controls.rotate === "function") {
    await controls.rotate(Math.PI / 4, 0, false);
  } else if (typeof controls.setPosition === "function") {
    await controls.setPosition(antes[0] + 5, antes[1] + 5, antes[2], false);
  }
  if (typeof controls.update === "function") controls.update(0);
  const depois = camera.position.toArray();
  const deslocamento = Math.hypot(
    depois[0] - antes[0],
    depois[1] - antes[1],
    depois[2] - antes[2],
  );
  etapa("navegado", { antes, depois, deslocamento });

  // Dois quadros para o Worker aplicar destaque/câmera antes dos pixels.
  await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  etapa("renderizado", contarPixels(viz, canvas));

  etapa("desempenho-diff-visual", {
    escalas: await medirDesempenhoDiffVisual(viz, canvas),
  });

  resultado.ok = true;
  resultado.concluido = true;
}

executar().catch((erro) => {
  resultado.ok = false;
  resultado.concluido = true;
  resultado.erro = String(erro?.stack || erro);
});
