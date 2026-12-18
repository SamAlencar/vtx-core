"""VTX-250: contrato do retrato versionado da proteção da main.

O retrato em `.github/rulesets/protecao-main.json` espelha o ruleset
vivo 29515867 conferido somente-leitura em 17/12/2026, incluindo as
lacunas de revisão. Se a configuração administrativa mudar, este
contrato falha até documento, retrato e evidência serem reconciliados
na mesma entrega; ele não afirma portão que o GitHub não impõe.

Endurecimento de 17/12/2026 (rodada watchdog das 20:20): a sondagem
sintética mostrou que o contrato anterior, por presença e por campos
selecionados, aceitava retrato divergente do vivo sem falhar — regra
duplicada sobrescrita no dicionário por tipo, regra extra inventando
portão, chave/parâmetro desconhecidos, o campo
`require_extra_approval_for_unattributed_changes` invertido sem
asserção, `required_approving_review_count: false` igualando 0 em
Python e afirmação contraditória de conclusão/trava ativa no
documento. O contrato agora compara o retrato inteiro com igualdade
estrita de tipo, recusa as mutações sintéticas e varre documento e
evidências contra reivindicação contraditória, sem sobrebloquear a
prosa negada legítima.
"""

from __future__ import annotations

import copy
import json
import re
import unicodedata
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
RETRATO = RAIZ / ".github/rulesets/protecao-main.json"
DOCUMENTO = RAIZ / "knowledge/processos/pontos-de-aprovacao.md"
EVIDENCIA = RAIZ / "docs/evidencias/vtx-250-protecao-main-2026-12-17.md"
EVIDENCIA_ENDURECIMENTO = (
    RAIZ / "docs/evidencias/vtx-250-endurecimento-contrato-2026-12-17.md"
)
MESTRE = RAIZ / "backlog/projeto.yaml"
DIARIO = RAIZ / "backlog/2026-12-17.yaml"
ROADMAP = RAIZ / "knowledge/ROADMAP.md"

RETRATO_ESPERADO = {
    "name": "Proteção da main",
    "target": "branch",
    "enforcement": "active",
    "bypass_actors": [],
    "conditions": {"ref_name": {"include": ["refs/heads/main"], "exclude": []}},
    "rules": [
        {"type": "deletion"},
        {"type": "non_fast_forward"},
        {
            "type": "pull_request",
            "parameters": {
                "allowed_merge_methods": ["merge", "squash", "rebase"],
                "dismiss_stale_reviews_on_push": False,
                "require_code_owner_review": False,
                "require_extra_approval_for_unattributed_changes": False,
                "require_last_push_approval": False,
                "required_approving_review_count": 0,
                "required_review_thread_resolution": False,
                "required_reviewers": [],
            },
        },
        {
            "type": "required_status_checks",
            "parameters": {
                "strict_required_status_checks_policy": True,
                "do_not_enforce_on_create": False,
                "required_status_checks": [
                    {"context": "unittest", "integration_id": 15368},
                    {"context": "lint-python", "integration_id": 15368},
                    {"context": "qualidade", "integration_id": 15368},
                    {"context": "ci-required", "integration_id": 15368},
                ],
            },
        },
    ],
}


def _igual_estrito(obtido, esperado, caminho="$"):
    """Igualdade recursiva estrita de tipo: bool não iguala int."""
    if type(obtido) is not type(esperado):
        raise AssertionError(
            f"{caminho}: tipo {type(obtido).__name__} != {type(esperado).__name__}"
        )
    if isinstance(esperado, dict):
        if set(obtido) != set(esperado):
            raise AssertionError(
                f"{caminho}: chaves {sorted(obtido)} != {sorted(esperado)}"
            )
        for chave in esperado:
            _igual_estrito(obtido[chave], esperado[chave], f"{caminho}.{chave}")
    elif isinstance(esperado, list):
        if len(obtido) != len(esperado):
            raise AssertionError(
                f"{caminho}: tamanho {len(obtido)} != {len(esperado)}"
            )
        for indice, (item_o, item_e) in enumerate(zip(obtido, esperado)):
            _igual_estrito(item_o, item_e, f"{caminho}[{indice}]")
    elif obtido != esperado:
        raise AssertionError(f"{caminho}: {obtido!r} != {esperado!r}")


def validar_retrato(retrato):
    """Recusa qualquer divergência do retrato conferido, sem exceção."""
    if not isinstance(retrato, dict):
        raise AssertionError("retrato não é objeto")
    tipos = [
        regra.get("type") if isinstance(regra, dict) else None
        for regra in retrato.get("rules", [])
    ]
    if len(tipos) != len(set(tipos)):
        raise AssertionError(f"regra duplicada no retrato: {tipos}")
    _igual_estrito(retrato, RETRATO_ESPERADO)


def _normalizar(texto):
    decomposto = unicodedata.normalize("NFKD", texto)
    sem_acento = "".join(
        c
        for c in decomposto
        if not unicodedata.combining(c) and unicodedata.category(c) != "Cf"
    )
    return re.sub(r"\s+", " ", sem_acento.lower())


# Reivindicações que o estado vivo não sustenta: só valem negadas antes,
# na mesma oração; negação em outra oração não legitima a afirmação.
_REIVINDICACOES = (
    r"vtx-250 (esta |foi )?(concluid|finalizad|encerrad|fechad|complet)",
    r"trava administrativa (esta |ja )?(ativa|ligada|imposta|vigente|em vigor)",
    r"revisao independente (ja )?(e|eh|esta) (exigida|obrigatoria|trava|em vigor)",
    r"revisao independente obrigatoria (ja )?(esta )?(em vigor|ativa|vigente)",
    r"aprovacao (minima )?(obrigatoria|exigida) (esta )?(ativa|ligada|vigente)",
    r"aprovacao minima (ja )?(vale|vigente|ativa|exigida|obrigatoria)",
    r"(ruleset|github) (ja )?(exige|impoe|obriga)[^.]{0,40}(aprovacao|revisao)",
    r"ninguem (mescla|integra|faz merge) sem (revisao|aprovacao)",
    r"push direto (foi |esta |e |eh )?recusad",
    r"recusa de push direto (comprovada|demonstrada|ensaiada)",
    r"code ?owner (review )?(ativo|ligado|exigido)",
    r"dono de codigo (precisa|deve|tem que) aprovar",
    r"conversas? (precisam|devem) ser resolvidas? pelo (ruleset|github)",
    r"conversas resolvidas (sao )?(exigidas|obrigatorias)",
    r"required_approving_review_count\D{0,3}[1-9]",
    r"(dismiss_stale_reviews_on_push|require_code_owner_review|"
    r"require_last_push_approval|required_review_thread_resolution)"
    r"\D{0,3}(true|verdadeiro)",
)
_NEGACOES = (
    "nao ",
    "ainda nao",
    "nunca",
    "falta",
    "faltam",
    "nao afirmar",
    "nao ha",
    "nao foi",
    "nao e ",
    "so apos",
    "somente apos",
    "exige decisao",
    "decisao a2",
    "sem a identidade",
    "testar",
    "mantem abertos",
    "configuracao-alvo",
    "portoes desejados",
)


def reivindicacoes_contraditorias(texto):
    """Orações que afirmam portão/conclusão inexistentes, sem negação prévia."""
    achados = []
    for oracao in re.split(r"(?<=[.;,])\s+|\n", _normalizar(texto)):
        for padrao in _REIVINDICACOES:
            encontrado = re.search(padrao, oracao)
            if not encontrado:
                continue
            antes = oracao[: encontrado.start()]
            if any(negacao in antes for negacao in _NEGACOES):
                continue
            achados.append(oracao.strip()[:120])
            break
    return achados


class TestRetratoProtecaoMain(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.retrato = json.loads(RETRATO.read_text(encoding="utf-8"))
        cls.documento = DOCUMENTO.read_text(encoding="utf-8")
        cls.evidencia = EVIDENCIA.read_text(encoding="utf-8")
        cls.evidencia_endurecimento = EVIDENCIA_ENDURECIMENTO.read_text(
            encoding="utf-8"
        )

    def test_retrato_identico_ao_ruleset_conferido(self):
        validar_retrato(self.retrato)

    def test_mutacoes_sinteticas_do_retrato_sao_recusadas(self):
        def mutar(funcao):
            copia = copy.deepcopy(RETRATO_ESPERADO)
            funcao(copia)
            return copia

        def pr(retrato):
            return retrato["rules"][2]["parameters"]

        def checks(retrato):
            return retrato["rules"][3]["parameters"]

        mutacoes = [
            mutar(lambda r: r.update(extra_desconhecido=True)),
            mutar(lambda r: r["rules"].append({"type": "required_signatures"})),
            mutar(
                lambda r: r["rules"].insert(
                    0,
                    {
                        "type": "pull_request",
                        "parameters": {"required_approving_review_count": 1},
                    },
                )
            ),
            mutar(lambda r: r["rules"][0].update(parameters={"x": 1})),
            mutar(
                lambda r: pr(r).update(
                    require_extra_approval_for_unattributed_changes=True
                )
            ),
            mutar(lambda r: pr(r).update(required_approving_review_count=False)),
            mutar(lambda r: pr(r).update(required_approving_review_count=1)),
            mutar(lambda r: pr(r).update(dismiss_stale_reviews_on_push=True)),
            mutar(lambda r: pr(r).update(require_code_owner_review=True)),
            mutar(lambda r: pr(r).update(required_review_thread_resolution=True)),
            mutar(lambda r: pr(r).update(parametro_inventado=False)),
            mutar(
                lambda r: r.update(
                    bypass_actors=[{"actor_type": "User", "bypass_mode": "always"}]
                )
            ),
            mutar(
                lambda r: r["conditions"]["ref_name"].update(
                    exclude=["refs/heads/main"]
                )
            ),
            mutar(lambda r: r.update(enforcement="evaluate")),
            mutar(
                lambda r: checks(r).update(
                    strict_required_status_checks_policy=False
                )
            ),
            mutar(
                lambda r: checks(r)["required_status_checks"].append(
                    {"context": "extra", "integration_id": 15368}
                )
            ),
            mutar(
                lambda r: checks(r)["required_status_checks"][0].update(
                    integration_id=True
                )
            ),
            mutar(lambda r: r["rules"].pop(0)),
        ]
        for indice, mutacao in enumerate(mutacoes):
            with self.subTest(mutacao=indice):
                with self.assertRaises(AssertionError):
                    validar_retrato(mutacao)

    def test_documento_registra_estado_e_semantica_do_retrato(self):
        self.assertIn("## Estado observado em 17/12/2026 (VTX-250)", self.documento)
        self.assertIn("bypass_actors: []", self.documento)
        self.assertIn("allow_auto_merge: false", self.documento)
        self.assertIn("não configuração-alvo", self.documento)
        self.assertIn("VTX-227", self.documento)
        self.assertIn("parcial", self.documento)

    def test_sem_reivindicacao_contraditoria(self):
        for nome, texto in (
            ("documento", self.documento),
            ("evidencia", self.evidencia),
            ("evidencia_endurecimento", self.evidencia_endurecimento),
        ):
            with self.subTest(texto=nome):
                self.assertEqual(reivindicacoes_contraditorias(texto), [])

    def test_sondagem_sintetica_de_reivindicacao(self):
        contraditorias = (
            "A VTX-250 está concluída.",
            "A trava administrativa está ativa no ruleset.",
            "A revisão independente já é exigida pelo GitHub.",
            "A recusa de push direto comprovada encerra a tarefa.",
            "O code owner review ativo bloqueia o merge.",
            "A VTX-250 está concluída, sem pendências.",
            "A trava administrativa está ativa e o processo segue normal.",
            "A VTX-250 foi finalizada.",
            "O ruleset já exige uma aprovação para mesclar.",
            "Ninguém mescla sem revisão independente aprovada.",
            "A aprovação mínima já vale para todo PR.",
            "O dono de código precisa aprovar cada PR.",
            "Push direto é recusado pelo GitHub.",
            "A VTX\u200b-250 está concluída.",
            "required_approving_review_count: 1 no ruleset.",
        )
        for frase in contraditorias:
            with self.subTest(frase=frase):
                self.assertTrue(reivindicacoes_contraditorias(frase))
        legitimas = (
            "A VTX-250 permanece em andamento; falta a trava administrativa.",
            "Não afirmar que há exigência administrativa de aprovação.",
            "Ainda não há evidência de recusa de push direto ensaiada.",
            "Ativar a aprovação mínima exige decisão A2 do Samuel.",
            "Não afirmar que a VTX-250 está concluída.",
            "required_approving_review_count: 0 e "
            "dismiss_stale_reviews_on_push: false.",
        )
        for frase in legitimas:
            with self.subTest(frase=frase):
                self.assertEqual(reivindicacoes_contraditorias(frase), [])

    def test_evidencias_nao_reivindicam_conclusao_nem_alteracao(self):
        for evidencia in (self.evidencia, self.evidencia_endurecimento):
            self.assertIn("parcial nomeada", evidencia)
            self.assertIn("Nenhuma configuração administrativa", evidencia)
            self.assertIn("Declaração de reuso", evidencia)
            self.assertIn("recusa de push direto", evidencia)

    def test_mestre_uma_entrada_em_andamento_ancorada(self):
        mestre = MESTRE.read_text(encoding="utf-8")
        self.assertEqual(mestre.count("\n- id: VTX-250\n"), 1)
        inicio = mestre.index("- id: VTX-250")
        bloco = mestre[inicio : mestre.index("\n- id:", inicio + 1)]
        self.assertEqual(bloco.count("\n  status: em andamento\n"), 1)
        self.assertEqual(bloco.count("\n  status:"), 1)
        self.assertIn(
            "  titulo: 'Proteção de branch e portões do GitHub verificados'", bloco
        )
        self.assertIn(
            "  entregavel: knowledge/processos/pontos-de-aprovacao.md", bloco
        )

    def test_diario_e_roadmap_uma_entrada_sem_concluir(self):
        diario = DIARIO.read_text(encoding="utf-8")
        self.assertEqual(diario.count("\n  - id: VTX-250\n"), 1)
        inicio = diario.index("  - id: VTX-250")
        resto = diario[inicio + 1 :]
        proxima = resto.find("\n  - id:")
        bloco = resto if proxima == -1 else resto[:proxima]
        self.assertIn('status: "em andamento"', bloco)
        self.assertEqual(bloco.count("status:"), 1)
        roadmap = ROADMAP.read_text(encoding="utf-8")
        linhas = [linha for linha in roadmap.splitlines() if "**VTX-250**" in linha]
        self.assertEqual(len(linhas), 1)
        self.assertIn("knowledge/processos/pontos-de-aprovacao.md", linhas[0])
        self.assertNotIn("conclu", linhas[0].lower())


if __name__ == "__main__":
    unittest.main()
