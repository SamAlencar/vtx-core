#!/usr/bin/env python3
"""Ensaio local de rotação/revogação com valores sintéticos somente em memória."""

import json
import secrets
import time
from typing import Any


def _simular(
    antiga: str, candidata_falha: str, nova: str
) -> dict[str, Any]:
    """Executa a máquina de estados sem devolver ou imprimir valores secretos."""
    inicio = time.perf_counter_ns()
    if len({antiga, candidata_falha, nova}) != 3 or not all(
        (antiga, candidata_falha, nova)
    ):
        raise ValueError("O ensaio exige três valores sintéticos distintos.")

    ativa = antiga
    aceitas = {antiga}
    revogadas: set[str] = set()
    etapas: list[dict[str, str]] = []

    def autenticar(valor: str) -> bool:
        return valor in aceitas and valor not in revogadas

    etapas.append({"etapa": "credencial_antiga", "resultado": "valida"})
    # Primeira candidata falha no health check; o corte é desfeito antes
    # da revogação, mantendo a credencial anterior operacional.
    aceitas.add(candidata_falha)
    ativa = candidata_falha
    health_check_falhou = True
    if health_check_falhou:
        ativa = antiga
        aceitas.discard(candidata_falha)
    assert ativa == antiga and autenticar(antiga)
    etapas.append({"etapa": "rollback_pre_revogacao", "resultado": "sucesso"})

    # Segunda candidata passa na validação, entra em sobreposição controlada
    # e assume o tráfego antes da revogação da anterior.
    aceitas.add(nova)
    assert autenticar(nova)
    etapas.append({"etapa": "validacao_nova", "resultado": "sucesso"})
    ativa = nova
    assert autenticar(ativa) and autenticar(antiga)
    etapas.append({"etapa": "cutover", "resultado": "sucesso"})

    revogadas.add(antiga)
    aceitas.discard(antiga)
    antiga_rejeitada = not autenticar(antiga)
    nova_validada = autenticar(nova) and ativa == nova
    assert antiga_rejeitada and nova_validada
    etapas.append({"etapa": "revogacao_antiga", "resultado": "sucesso"})
    etapas.append({"etapa": "teste_negativo_antiga", "resultado": "negada"})
    etapas.append({"etapa": "teste_positivo_nova", "resultado": "aceita"})

    decorrido_ms = (time.perf_counter_ns() - inicio) / 1_000_000
    return {
        "resultado": "sucesso",
        "etapas": etapas,
        "tempo_decorrido_ms": round(decorrido_ms, 3),
        "antiga_rejeitada": antiga_rejeitada,
        "nova_validada": nova_validada,
        "rollback_pre_revogacao": True,
        "valores_secretos_emitidos": False,
        "credencial_real_utilizada": False,
        "arquivos_gravados": False,
        "servicos_externos_acessados": False,
    }


def executar_ensaio() -> dict[str, Any]:
    """Gera três valores descartáveis e executa o ensaio inteiramente em memória."""
    valores = [secrets.token_urlsafe(32) for _ in range(3)]
    return _simular(*valores)


def main() -> None:
    print(json.dumps(executar_ensaio(), ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
