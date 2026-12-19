#!/usr/bin/env python3
"""Sincroniza os arquivos geridos pelo vtx-core num repositório de cliente (VTX-061, VTX-236, VTX-242, VTX-262).

Uso: python scripts/sincronizar_regras.py [--dry-run|--verificar] <repo_do_cliente>
     python scripts/sincronizar_regras.py --verificar-lote <manifesto>
     python scripts/sincronizar_regras.py --verificar-inventario <inventario.json>

O inventário operacional de clientes é um JSON no formato
{"clientes": [{"nome": "...", "caminho": "..."}]} e deve ficar fora deste
repositório (privado), pois nomeia repositórios de clientes. A verificação
do inventário é somente leitura: valida o esquema, rejeita nomes/caminhos
duplicados e alerta cada cliente defasado em relação aos arquivos geridos.
Inventário vazio é válido e significa nenhum cliente gerado registrado.

Fonte única: a lista GERIDOS abaixo, usada também pelo bootstrap_projeto.sh. A versão SemVer em templates/VERSION é gravada em .vtx/template-version.
Sem --verificar, copia o que estiver diferente e lista o que mudou.
Com --dry-run (ou --verificar), não escreve nada e sai com código 1 se algo
estiver diferente. Na aplicação, cada arquivo gerido existente e divergente
é copiado antes da substituição para .vtx/backups/sincronizacao/<timestamp>/;
arquivos ausentes não geram backup. Nenhum outro arquivo do cliente é tocado.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import sys
from datetime import UTC, datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
VERSAO_ARQUIVO = RAIZ / "templates" / "VERSION"


def validar_versao(versao: str) -> str:
    """Valida o formato SemVer MAJOR.MINOR.PATCH."""
    if not re.fullmatch(r"(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)\.(?:0|[1-9]\d*)", versao):
        raise ValueError(f"versão SemVer inválida: {versao!r}")
    return versao


def versao_templates() -> str:
    """Lê e valida a versão SemVer do conjunto de templates."""
    return validar_versao(VERSAO_ARQUIVO.read_text(encoding="utf-8").strip())

# Origem no vtx-core -> destino no repositório do cliente. As regras de
# assuntos/stacks e a superfície VS Code têm versão própria do cliente em
# templates/projeto/ (VTX-236, VTX-242),
# sem caminhos do vtx-core; as demais têm origem igual ao destino.
GERIDOS = (
    (
        ".cursor/rules/eficiencia-de-tokens.mdc",
        ".cursor/rules/eficiencia-de-tokens.mdc",
    ),
    (
        ".cursor/rules/economia-de-contexto.mdc",
        ".cursor/rules/economia-de-contexto.mdc",
    ),
    (".pre-commit-config.yaml", ".pre-commit-config.yaml"),
    (
        "templates/projeto/docs/instrucoes-de-uso.md",
        "docs/instrucoes-de-uso.md",
    ),
    (
        "templates/projeto/.cursor/rules/fluxo-padrao-editor.mdc",
        ".cursor/rules/fluxo-padrao-editor.mdc",
    ),
    (
        "templates/projeto/.cursor/rules/assuntos/testes-api.mdc",
        ".cursor/rules/assuntos/testes-api.mdc",
    ),
    (
        "templates/projeto/.cursor/rules/assuntos/frontend-seguranca.mdc",
        ".cursor/rules/assuntos/frontend-seguranca.mdc",
    ),
    (
        "templates/projeto/.cursor/rules/stacks/comum.mdc",
        ".cursor/rules/stacks/comum.mdc",
    ),
    (
        "templates/projeto/.cursor/rules/stacks/typescript.mdc",
        ".cursor/rules/stacks/typescript.mdc",
    ),
    (
        "templates/projeto/.cursor/rules/stacks/react.mdc",
        ".cursor/rules/stacks/react.mdc",
    ),
    (
        "templates/projeto/.cursor/rules/stacks/react-native.mdc",
        ".cursor/rules/stacks/react-native.mdc",
    ),
    (
        "templates/projeto/.cursor/rules/stacks/python.mdc",
        ".cursor/rules/stacks/python.mdc",
    ),
    (
        "templates/projeto/.github/prompts/buscar-repositorio.prompt.md",
        ".github/prompts/buscar-repositorio.prompt.md",
    ),
    (
        "templates/projeto/.github/agents/arquiteto.agent.md",
        ".github/agents/arquiteto.agent.md",
    ),
    (
        "templates/projeto/.github/agents/dev-backend.agent.md",
        ".github/agents/dev-backend.agent.md",
    ),
    (
        "templates/projeto/.github/agents/dev-frontend-mobile.agent.md",
        ".github/agents/dev-frontend-mobile.agent.md",
    ),
    (
        "templates/projeto/.github/agents/devops-sre.agent.md",
        ".github/agents/devops-sre.agent.md",
    ),
    (
        "templates/projeto/.github/agents/orquestrador.agent.md",
        ".github/agents/orquestrador.agent.md",
    ),
    (
        "templates/projeto/.github/agents/produto.agent.md",
        ".github/agents/produto.agent.md",
    ),
    (
        "templates/projeto/.github/agents/qa.agent.md",
        ".github/agents/qa.agent.md",
    ),
    (
        "templates/projeto/.github/agents/revisor.agent.md",
        ".github/agents/revisor.agent.md",
    ),
    (
        "templates/projeto/.github/hooks/bloquear_segredo.py",
        ".github/hooks/bloquear_segredo.py",
    ),
    (
        "templates/projeto/.github/hooks/guardrails.json",
        ".github/hooks/guardrails.json",
    ),
    (
        "templates/projeto/.github/instructions/frontend-seguranca.instructions.md",
        ".github/instructions/frontend-seguranca.instructions.md",
    ),
    (
        "templates/projeto/.github/instructions/papel-execucao.instructions.md",
        ".github/instructions/papel-execucao.instructions.md",
    ),
    (
        "templates/projeto/.github/instructions/papel-planejamento.instructions.md",
        ".github/instructions/papel-planejamento.instructions.md",
    ),
    (
        "templates/projeto/.github/instructions/stack-comum.instructions.md",
        ".github/instructions/stack-comum.instructions.md",
    ),
    (
        "templates/projeto/.github/instructions/stack-python.instructions.md",
        ".github/instructions/stack-python.instructions.md",
    ),
    (
        "templates/projeto/.github/instructions/stack-react-native.instructions.md",
        ".github/instructions/stack-react-native.instructions.md",
    ),
    (
        "templates/projeto/.github/instructions/stack-react.instructions.md",
        ".github/instructions/stack-react.instructions.md",
    ),
    (
        "templates/projeto/.github/instructions/stack-typescript.instructions.md",
        ".github/instructions/stack-typescript.instructions.md",
    ),
    (
        "templates/projeto/.github/instructions/testes-api.instructions.md",
        ".github/instructions/testes-api.instructions.md",
    ),
    (
        "templates/projeto/.github/copilot-instructions.md",
        ".github/copilot-instructions.md",
    ),
    (
        "templates/projeto/.github/prompts/auditar-repositorio.prompt.md",
        ".github/prompts/auditar-repositorio.prompt.md",
    ),
    (
        "templates/projeto/.github/prompts/executar-tarefa.prompt.md",
        ".github/prompts/executar-tarefa.prompt.md",
    ),
    (
        "templates/projeto/.github/prompts/registrar-diario.prompt.md",
        ".github/prompts/registrar-diario.prompt.md",
    ),
    (
        "templates/projeto/.github/prompts/revisar-pr.prompt.md",
        ".github/prompts/revisar-pr.prompt.md",
    ),
    (
        "templates/projeto/.github/skills/brainstorming/SKILL.md",
        ".github/skills/brainstorming/SKILL.md",
    ),
    (
        "templates/projeto/.github/skills/diagramas/SKILL.md",
        ".github/skills/diagramas/SKILL.md",
    ),
    (
        "templates/projeto/.github/skills/ifc-python/SKILL.md",
        ".github/skills/ifc-python/SKILL.md",
    ),
    (
        "templates/projeto/.github/skills/ifc-web/SKILL.md",
        ".github/skills/ifc-web/SKILL.md",
    ),
    (
        "templates/projeto/.github/skills/verification-before-completion/SKILL.md",
        ".github/skills/verification-before-completion/SKILL.md",
    ),
    (
        "templates/projeto/.github/skills/writing-plans/SKILL.md",
        ".github/skills/writing-plans/SKILL.md",
    ),
    (
        "templates/projeto/.vscode/mcp.json",
        ".vscode/mcp.json",
    ),
    (
        ".cursor/skills/brainstorming/SKILL.md",
        ".cursor/skills/brainstorming/SKILL.md",
    ),
    (
        ".cursor/skills/diagramas/SKILL.md",
        ".cursor/skills/diagramas/SKILL.md",
    ),
    (
        ".cursor/skills/ifc-python/SKILL.md",
        ".cursor/skills/ifc-python/SKILL.md",
    ),
    (
        ".cursor/skills/ifc-web/SKILL.md",
        ".cursor/skills/ifc-web/SKILL.md",
    ),
    (
        ".cursor/skills/verification-before-completion/SKILL.md",
        ".cursor/skills/verification-before-completion/SKILL.md",
    ),
    (
        ".cursor/skills/writing-plans/SKILL.md",
        ".cursor/skills/writing-plans/SKILL.md",
    ),
    (
        "templates/projeto/.cursor/automations/README.md",
        ".cursor/automations/README.md",
    ),
    (
        "templates/projeto/.cursor/automations/manutencao-da-base.automation.md",
        ".cursor/automations/manutencao-da-base.automation.md",
    ),
    (
        "templates/projeto/.cursor/automations/quadro-do-dia.automation.md",
        ".cursor/automations/quadro-do-dia.automation.md",
    ),
    (
        "templates/projeto/.cursor/automations/retrospectiva-de-etapa.automation.md",
        ".cursor/automations/retrospectiva-de-etapa.automation.md",
    ),
    (
        "templates/projeto/.github/automations/README.md",
        ".github/automations/README.md",
    ),
    (
        "templates/projeto/.github/automations/manutencao-da-base.automation.md",
        ".github/automations/manutencao-da-base.automation.md",
    ),
    (
        "templates/projeto/.github/automations/quadro-do-dia.automation.md",
        ".github/automations/quadro-do-dia.automation.md",
    ),
    (
        "templates/projeto/.github/automations/retrospectiva-de-etapa.automation.md",
        ".github/automations/retrospectiva-de-etapa.automation.md",
    ),
    ("templates/VERSION", ".vtx/template-version"),
)


def diferentes(destino: Path) -> list[tuple[str, str]]:
    return [
        (origem, rel)
        for origem, rel in GERIDOS
        if not (destino / rel).is_file()
        or (destino / rel).read_bytes() != (RAIZ / origem).read_bytes()
    ]


def _resolver(caminho: Path) -> Path | None:
    """Resolve sem propagar loop de link simbólico nem erro de leitura."""
    try:
        return caminho.resolve()
    except (OSError, RuntimeError):
        return None


def _sem_escrita(caminho: Path, modo: int, *, diretorio: bool = False) -> bool:
    """Sem escrita pelo modo ou pelo acesso efetivo (dono/grupo/outros).

    O modo pega o somente-leitura mesmo rodando como root (que escreveria
    apesar do 0o444); o acesso efetivo pega o arquivo gravável só pelo
    dono quando quem roda é outro usuário. Diretório também precisa de
    execução para criar/abrir o que fica dentro dele.
    """
    if not modo & 0o222 or not os.access(caminho, os.W_OK):
        return True
    return diretorio and (not modo & 0o111 or not os.access(caminho, os.X_OK))


def validar_destino(destino: Path) -> str | None:
    """Valida o diretório sem permitir escrita fora do repositório do cliente.

    Pré-voo fail-closed (VTX-061, 2026-12-17): nenhum componente de um
    caminho gerido pode ser link simbólico — nem apontando para dentro do
    destino, porque a cópia seguiria o link e sobrescreveria outro arquivo
    do cliente (ou criaria a regra no lugar errado, onde o editor não a
    carrega). Arquivo gerido existente precisa ser arquivo regular de um
    único link: hardlink escreveria no inode compartilhado fora do destino,
    e diretório/FIFO/outro tipo derrubava a cópia no meio, com escrita
    parcial e traceback. Componente pai existente que não é diretório
    também recusa antes de qualquer escrita. Follow-up do mesmo mecanismo
    (2026-12-17): o caminho de backup das divergências
    (.vtx/backups/sincronizacao) segue a mesma regra — link simbólico em
    qualquer componente, mesmo interno, faria o backup escrever fora dos
    caminhos geridos — e arquivo gerido, diretório pai ou componente de
    backup sem permissão de escrita recusa no pré-voo, em vez de derrubar
    a cópia no meio com escrita parcial.
    """
    if not destino.is_dir():
        return "destino não é diretório"
    if _sem_escrita(destino, destino.stat().st_mode, diretorio=True):
        return "destino sem permissão de escrita"
    if destino == RAIZ or RAIZ in destino.parents:
        return "destino está dentro do vtx-core"
    fora = []
    for _, rel in GERIDOS:
        resolvido = _resolver(destino / rel)
        if resolvido is None:
            return "caminho gerido ilegível ou link simbólico em loop"
        if not resolvido.is_relative_to(destino):
            fora.append(rel)
            continue
        atual = destino
        partes = Path(rel).parts
        for indice, parte in enumerate(partes):
            atual = atual / parte
            if atual.is_symlink():
                return f"caminho gerido com link simbólico: {rel}"
            if not atual.exists():
                break
            try:
                estado = atual.stat()
            except OSError:
                return f"caminho gerido ilegível: {rel}"
            if indice < len(partes) - 1:
                if not atual.is_dir():
                    return f"componente do caminho gerido não é diretório: {rel}"
                if _sem_escrita(atual, estado.st_mode, diretorio=True):
                    return f"diretório do caminho gerido sem permissão de escrita: {rel}"
            elif not atual.is_file():
                return f"caminho gerido existente não é arquivo regular: {rel}"
            elif estado.st_nlink > 1:
                return f"caminho gerido com hardlink (inode compartilhado): {rel}"
            elif _sem_escrita(atual, estado.st_mode):
                return f"caminho gerido sem permissão de escrita: {rel}"
    if fora:
        return f"caminho fora do destino por link simbólico: {', '.join(fora)}"
    # O backup das divergências também não pode seguir link: componente de
    # .vtx/backups/sincronizacao como link simbólico (mesmo interno) faria a
    # sincronização criar/escrever fora dos caminhos geridos do cliente.
    atual = destino
    for parte in (".vtx", "backups", "sincronizacao"):
        atual = atual / parte
        if atual.is_symlink():
            return "caminho de backup com link simbólico: .vtx/backups/sincronizacao"
        if atual.exists() and not atual.is_dir():
            return "caminho de backup não é diretório: .vtx/backups/sincronizacao"
        if atual.exists() and _sem_escrita(
            atual, atual.stat().st_mode, diretorio=True
        ):
            return (
                "caminho de backup sem permissão de escrita: "
                ".vtx/backups/sincronizacao"
            )
    return None


def _verificar_destinos(
    entradas: list[tuple[str, Path]], versao: str, *, duplicado_invalido: bool
) -> int:
    """Verifica destinos nomeados sem escrever em nenhum deles."""
    vistos: set[Path] = set()
    verificados = 0
    desatualizados = 0
    invalidos = 0
    for rotulo, destino in entradas:
        if destino in vistos:
            if duplicado_invalido:
                print(f"inválido: {rotulo}: caminho duplicado no inventário", file=sys.stderr)
                invalidos += 1
            continue
        vistos.add(destino)

        erro = validar_destino(destino)
        if erro:
            print(f"inválido: {rotulo}: {erro}", file=sys.stderr)
            invalidos += 1
            continue

        try:
            faltam = diferentes(destino)
        except OSError:
            print(
                f"inválido: {rotulo}: leitura dos arquivos geridos falhou",
                file=sys.stderr,
            )
            invalidos += 1
            continue
        verificados += 1
        if faltam:
            desatualizados += 1
            for _, rel in faltam:
                print(f"desatualizado: {rotulo}: {rel}")

    print(
        f"verificados: {verificados}; desatualizados: {desatualizados}; "
        f"inválidos: {invalidos}; versão esperada: {versao}"
    )
    if invalidos:
        return 2
    return 1 if desatualizados else 0


def verificar_lote(manifesto: Path, versao: str) -> int:
    """Verifica vários repositórios sem escrever em nenhum deles."""
    manifesto_resolvido = _resolver(manifesto.expanduser())
    if manifesto_resolvido is None or not manifesto_resolvido.is_file():
        print("manifesto não encontrado ou ilegível", file=sys.stderr)
        return 2
    manifesto = manifesto_resolvido
    try:
        texto = manifesto.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        print("manifesto inválido: leitura ou codificação UTF-8 falhou", file=sys.stderr)
        return 2
    entradas = [
        linha.strip()
        for linha in texto.splitlines()
        if linha.strip() and not linha.lstrip().startswith("#")
    ]
    if not entradas:
        print("manifesto vazio: informe um diretório por linha", file=sys.stderr)
        return 2

    destinos = []
    for entrada in entradas:
        caminho = Path(entrada).expanduser()
        if not caminho.is_absolute():
            caminho = manifesto.parent / caminho
        resolvido = _resolver(caminho)
        if resolvido is None:
            print(f"inválido: {entrada}: caminho ilegível ou link em loop", file=sys.stderr)
            return 2
        destinos.append((entrada, resolvido))
    return _verificar_destinos(destinos, versao, duplicado_invalido=False)


def _objeto_sem_chaves_duplicadas(pares: list[tuple[str, object]]) -> dict:
    """Recusa chave JSON repetida: a última não pode esconder a primeira."""
    objeto: dict = {}
    for chave, valor in pares:
        if chave in objeto:
            raise ValueError("chave duplicada")
        objeto[chave] = valor
    return objeto


def verificar_inventario(inventario: Path, versao: str) -> int:
    """Valida o inventário completo de clientes e alerta os defasados.

    Esquema estrito: {"clientes": [{"nome": str, "caminho": str}]}.
    Nome e caminho são obrigatórios, não vazios e únicos; campos extras
    são rejeitados para o inventário não virar depósito de dado de cliente.
    Somente leitura: nenhum repositório listado é escrito.
    """
    inventario_resolvido = _resolver(inventario.expanduser())
    if inventario_resolvido is None or not inventario_resolvido.is_file():
        print("inventário não encontrado ou ilegível", file=sys.stderr)
        return 2
    inventario = inventario_resolvido
    try:
        dados = json.loads(
            inventario.read_text(encoding="utf-8"),
            object_pairs_hook=_objeto_sem_chaves_duplicadas,
        )
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        print(f"inventário inválido: {exc}", file=sys.stderr)
        return 2
    if not isinstance(dados, dict) or set(dados) != {"clientes"}:
        print('inventário inválido: esperado objeto com a chave "clientes"', file=sys.stderr)
        return 2
    clientes = dados["clientes"]
    if not isinstance(clientes, list):
        print('inventário inválido: "clientes" deve ser uma lista', file=sys.stderr)
        return 2
    if not clientes:
        print(
            "inventário vazio: nenhum cliente gerado registrado; "
            f"verificados: 0; desatualizados: 0; inválidos: 0; versão esperada: {versao}"
        )
        return 0

    destinos: list[tuple[str, Path]] = []
    nomes: set[str] = set()
    for indice, cliente in enumerate(clientes):
        rotulo = f"clientes[{indice}]"
        if not isinstance(cliente, dict) or set(cliente) != {"nome", "caminho"}:
            print(
                f'inventário inválido: {rotulo} deve ter só "nome" e "caminho"',
                file=sys.stderr,
            )
            return 2
        nome = cliente["nome"]
        caminho_bruto = cliente["caminho"]
        if not isinstance(nome, str) or not nome.strip():
            print(f"inventário inválido: {rotulo}.nome vazio", file=sys.stderr)
            return 2
        if not isinstance(caminho_bruto, str) or not caminho_bruto.strip():
            print(f"inventário inválido: {rotulo}.caminho vazio", file=sys.stderr)
            return 2
        if any(
            ord(c) < 32 or ord(c) == 127 or 0xD800 <= ord(c) <= 0xDFFF
            for c in nome.strip() + caminho_bruto.strip()
        ):
            print(
                f"inventário inválido: {rotulo} com caractere de controle",
                file=sys.stderr,
            )
            return 2
        chave = nome.strip().casefold()
        if chave in nomes:
            print(f"inventário inválido: nome duplicado: {nome.strip()}", file=sys.stderr)
            return 2
        nomes.add(chave)
        caminho = Path(caminho_bruto.strip()).expanduser()
        if not caminho.is_absolute():
            caminho = inventario.parent / caminho
        resolvido = _resolver(caminho)
        if resolvido is None:
            print(
                f"inventário inválido: {rotulo}.caminho ilegível ou link em loop",
                file=sys.stderr,
            )
            return 2
        destinos.append((nome.strip(), resolvido))
    return _verificar_destinos(destinos, versao, duplicado_invalido=True)


def main(args: list[str]) -> int:
    try:
        versao = versao_templates()
    except (OSError, ValueError) as exc:
        print(f"Erro na versão dos templates: {exc}", file=sys.stderr)
        return 2

    if args and args[0] == "--verificar-lote":
        if len(args) != 2:
            print(__doc__.strip(), file=sys.stderr)
            return 2
        return verificar_lote(Path(args[1]), versao)

    if args and args[0] == "--verificar-inventario":
        if len(args) != 2:
            print(__doc__.strip(), file=sys.stderr)
            return 2
        return verificar_inventario(Path(args[1]), versao)

    modos_leitura = {"--verificar", "--dry-run"}
    if sum(arg in modos_leitura for arg in args) > 1:
        print("Use apenas uma opção de simulação: --dry-run ou --verificar.", file=sys.stderr)
        return 2
    verificar = any(arg in modos_leitura for arg in args)
    resto = [a for a in args if a not in modos_leitura]
    if len(resto) != 1 or resto[0].startswith("-"):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    destino_resolvido = _resolver(Path(resto[0]))
    if destino_resolvido is None:
        print("Recusado: destino ilegível ou link simbólico em loop", file=sys.stderr)
        return 2
    destino = destino_resolvido
    erro = validar_destino(destino)
    if erro:
        print(f"Recusado: {erro}: {destino}", file=sys.stderr)
        return 2
    try:
        faltam = diferentes(destino)
    except OSError:
        print("Recusado: leitura dos arquivos geridos falhou", file=sys.stderr)
        return 2
    if verificar:
        for _, rel in faltam:
            print(f"desatualizado: {rel}")
        return 1 if faltam else 0
    divergentes_existentes = [
        rel for _, rel in faltam if (destino / rel).is_file()
    ]
    pasta_backup = None
    if divergentes_existentes:
        carimbo = datetime.now(UTC).strftime("%Y%m%dT%H%M%S.%fZ")
        pasta_backup = destino / ".vtx" / "backups" / "sincronizacao" / carimbo
        try:
            raiz_resolvida = destino.resolve()
            if not pasta_backup.resolve().is_relative_to(raiz_resolvida):
                raise ValueError("diretório de backup aponta para fora do destino")
            if pasta_backup.exists():
                raise FileExistsError(f"backup já existe: {pasta_backup}")
            for rel in divergentes_existentes:
                origem_backup = destino / rel
                arquivo_backup = pasta_backup / rel
                if not arquivo_backup.resolve().is_relative_to(raiz_resolvida):
                    raise ValueError(f"caminho de backup fora do destino: {rel}")
                arquivo_backup.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(origem_backup, arquivo_backup)
        except (OSError, ValueError) as exc:
            print(f"Falha ao preservar divergências; nenhum arquivo gerido foi atualizado: {exc}", file=sys.stderr)
            return 2
        print(f"backup das divergências: {pasta_backup.relative_to(destino)}")
    for origem, rel in faltam:
        try:
            (destino / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(RAIZ / origem, destino / rel)
        except OSError as exc:
            print(
                f"Falha ao atualizar {rel}: {exc}; "
                "rode --verificar para ver o que ficou defasado",
                file=sys.stderr,
            )
            return 2
        print(f"atualizado: {rel}")
    print(f"versão aplicada: {versao}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
