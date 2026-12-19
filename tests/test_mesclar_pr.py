"""VTX-214/VTX-227: merge só com CI verde e veredito da identidade do revisor."""

from __future__ import annotations

import json
import os
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SCRIPT = RAIZ / "scripts" / "mesclar_pr.sh"
FIXTURES = RAIZ / "tests" / "fixtures" / "mesclar_pr"
CHECKS_PASS = json.loads((FIXTURES / "checks-pass-pr36.json").read_text(encoding="utf-8"))
# Fixture histórica do PR #36 não tinha lint-python/ci-required; o portão
# exige os obrigatórios do ruleset por nome, então o conjunto verde dos
# testes completa a fixture com esses dois pass/SUCCESS sintéticos.
CHECKS_OK = [
    *CHECKS_PASS,
    {"bucket": "pass", "name": "lint-python", "state": "SUCCESS"},
    {"bucket": "pass", "name": "ci-required", "state": "SUCCESS"},
]

# Campos reais de `gh pr checks --json` no gh 2.103.0 (ver checks-pass-pr36.meta.txt).
CAMPOS_PR_CHECKS = {
    "bucket",
    "completedAt",
    "description",
    "event",
    "link",
    "name",
    "startedAt",
    "state",
    "workflow",
}

SHA = "38fd0c8423704291106a24170169fc3c39bc6e83"
CURTO = SHA[:7]


def _check(*, name: str = "unittest", bucket: str, state: str) -> dict:
    return {"bucket": bucket, "name": name, "state": state}


def _gh_stub(
    dir_tmp: Path, *, checks, labels, comments, estado="OPEN",
    autor="produtor", executor="verificador", reviews=None,
    base="main", rascunho=False, repo="SamAlencar/vtx-core",
) -> Path:
    binario = dir_tmp / "gh"
    payload = {
        "checks": checks,
        "labels": labels,
        "comments": comments,
        "estado": estado,
        "sha": SHA,
        "autor": autor,
        "executor": executor,
        "reviews": reviews or [],
        "base": base,
        "rascunho": rascunho,
        "repo": repo,
    }
    (dir_tmp / "payload.json").write_text(json.dumps(payload), encoding="utf-8")
    binario.write_text(
        f"""#!/usr/bin/env python3
import json, sys
from pathlib import Path
base = Path({str(dir_tmp)!r})
log = base / "gh.log"
payload = json.loads((base / "payload.json").read_text())
log.write_text((log.read_text() if log.exists() else "") + " ".join(sys.argv[1:]) + "\\n")
args = sys.argv[1:]
campos = {sorted(CAMPOS_PR_CHECKS)!r}
if args[:2] == ["repo", "view"]:
    print(payload["repo"] if "--jq" in args else json.dumps({{"nameWithOwner": payload["repo"]}}))
    sys.exit(0)
if args[:2] == ["pr", "view"]:
    labels = [n if isinstance(n, dict) else {{"name": n}} for n in payload["labels"]]
    print(json.dumps({{
        "headRefOid": payload["sha"],
        "state": payload["estado"],
        "labels": labels,
        "url": "https://github.com/SamAlencar/vtx-core/pull/1",
        "author": {{"login": payload["autor"]}},
        "baseRefName": payload["base"],
        "isDraft": payload["rascunho"],
    }}))
    sys.exit(0)
if args[:2] == ["pr", "checks"]:
    if "--json" not in args:
        sys.stderr.write("Specify one or more comma-separated fields for --json\\n")
        sys.exit(1)
    pedidas = args[args.index("--json") + 1].split(",")
    desconhecidos = [c for c in pedidas if c not in campos]
    if desconhecidos:
        sys.stderr.write('Unknown JSON field: "' + desconhecidos[0] + '"\\n')
        sys.stderr.write("Available fields:\\n")
        for c in campos:
            sys.stderr.write("  " + c + "\\n")
        sys.exit(1)
    filtrados = [{{k: item[k] for k in pedidas if k in item}} for item in payload["checks"]]
    print(json.dumps(filtrados, separators=(",", ":")))
    buckets = {{item.get("bucket") for item in payload["checks"]}}
    if "fail" in buckets or "cancel" in buckets:
        sys.exit(1)
    if "pending" in buckets:
        sys.exit(8)
    sys.exit(0)
if args[:2] == ["api", "user"]:
    print(payload["executor"])
    sys.exit(0)
if args[:1] == ["api"] and any("/reviews" in a for a in args):
    reviews = payload["reviews"]
    if "--paginate" not in args:
        reviews = reviews[:30]
    print(json.dumps(reviews))
    sys.exit(0)
if args[:1] == ["api"] and any("comments" in a for a in args):
    comments = payload["comments"]
    if "--paginate" not in args:
        comments = comments[:30]
    print(json.dumps(comments))
    sys.exit(0)
if args[:2] == ["pr", "merge"]:
    (base / "merged").write_text(" ".join(args) + "\\n")
    sys.exit(0)
sys.stderr.write("gh stub: comando inesperado: " + " ".join(args) + "\\n")
sys.exit(2)
""",
        encoding="utf-8",
    )
    binario.chmod(binario.stat().st_mode | stat.S_IEXEC)
    return dir_tmp / "gh.log"


def _rodar(
    dir_tmp: Path, revisores: str | None = "revisor-ia", exigir: str | None = None
) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["PATH"] = f"{dir_tmp}:{env['PATH']}"
    env["GH_CONFIG_DIR"] = str(dir_tmp / "ghconfig")
    if revisores is None:
        env.pop("VTX_REVISOR_LOGINS", None)
    else:
        env["VTX_REVISOR_LOGINS"] = revisores
    if exigir is None:
        env.pop("VTX_EXIGIR_IDENTIDADE_REVISOR", None)
    else:
        env["VTX_EXIGIR_IDENTIDADE_REVISOR"] = exigir
    return subprocess.run(
        ["bash", str(SCRIPT), "1"],
        check=False,
        cwd=str(RAIZ),
        env=env,
        text=True,
        capture_output=True,
    )


def _comentario(
    veredito: str,
    sha: str = CURTO,
    login: str = "revisor-ia",
    tempo: str | None = "2026-12-17T02:00:00Z",
) -> dict:
    comentario = {
        "body": f"**Veredito: {veredito}** (HEAD `{sha}`)\n\nTexto.",
        "user": {"login": login},
    }
    if tempo is not None:
        comentario["created_at"] = tempo
        comentario["updated_at"] = tempo
    return comentario


def _comentario_corpo(
    corpo: str, tempo: str = "2026-12-17T03:00:00Z"
) -> dict:
    return {
        "body": corpo,
        "user": {"login": "revisor-ia"},
        "created_at": tempo,
        "updated_at": tempo,
    }


def _review(
    estado: str,
    *,
    login: str = "revisor-ia",
    commit: str = SHA,
    tempo: str = "2026-12-17T03:00:00Z",
    corpo: str = "",
) -> dict:
    return {
        "state": estado,
        "body": corpo,
        "commit_id": commit,
        "submitted_at": tempo,
        "user": {"login": login},
    }


class TestMesclarPr(unittest.TestCase):
    def test_fixture_real_usa_campos_do_gh(self) -> None:
        self.assertGreater(len(CHECKS_PASS), 0)
        for item in CHECKS_PASS:
            self.assertNotIn("conclusion", item)
            self.assertEqual(set(item), {"bucket", "name", "state"})
            self.assertIn(item["bucket"], {"pass", "fail", "pending", "skipping", "cancel"})
            self.assertIn(item["state"], {"SUCCESS", "FAILURE", "IN_PROGRESS", "CANCELLED", "SKIPPED"})

    def test_stub_recusa_campo_conclusion(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(d, checks=CHECKS_OK, labels=[], comments=[])
            r = subprocess.run(
                [str(d / "gh"), "pr", "checks", "1", "--json", "name,state,conclusion"],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(r.returncode, 0)
            self.assertIn("Unknown JSON field", r.stderr)
            self.assertIn("conclusion", r.stderr)

    def test_produtor_nao_pode_integrar_proprio_pr(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[_comentario("Aprovado")],
                autor="samuel",
                executor="samuel",
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("produtor não pode integrar", r.stderr)
            comandos = (d / "gh.log").read_text()
            self.assertIn("api user --jq .login", comandos)
            self.assertNotIn("pr merge", comandos)

    def test_check_vermelho_nao_mescla(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=[_check(bucket="fail", state="FAILURE")],
                labels=[],
                comments=[_comentario("Aprovado")],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("vermelho", r.stderr)

    def test_check_pendente_nao_mescla(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=[_check(bucket="pending", state="IN_PROGRESS")],
                labels=[],
                comments=[_comentario("Aprovado")],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("pendente", r.stderr)

    def test_check_cancel_nao_mescla(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=[_check(bucket="cancel", state="CANCELLED")],
                labels=[],
                comments=[_comentario("Aprovado")],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("vermelho", r.stderr)

    def test_check_skipping_com_pass_mescla(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=[
                    *CHECKS_OK,
                    _check(name="opcional", bucket="skipping", state="SKIPPED"),
                ],
                labels=[],
                comments=[_comentario("Aprovado")],
            )
            r = _rodar(d)
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
            self.assertTrue((d / "merged").exists())

    def test_sem_veredito_na_head_nao_mescla(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[_comentario("Aprovado", sha="deadbee")],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())

    def test_aprovado_sem_cabecalho_veredito_nao_mescla(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[{"body": f"Aprovado na HEAD `{CURTO}`. Sem o cabeçalho do revisor."}],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("formato", r.stderr)

    def test_veredito_fora_da_primeira_linha_nao_mescla(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[{
                    "body": (
                        "Cito um veredito antigo no meio do texto.\n\n"
                        f"**Veredito: Aprovado** (HEAD `{CURTO}`)\n"
                    )
                }],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("formato", r.stderr)

    def test_aprovado_com_ressalvas_nao_mescla(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[_comentario("Aprovado com ressalvas")],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("ressalvas", r.stderr)

    def test_sensivel_sem_aval_delegado_nao_mescla(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=["precisa do Samuel"],
                comments=[_comentario("Aprovado")],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("delegado", r.stderr)

    def test_verde_com_aprovado_mescla(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[_comentario("Aprovado")],
            )
            r = _rodar(d)
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
            merged = (d / "merged").read_text()
            self.assertIn("pr merge 1 --squash --match-head-commit " + SHA, merged)
            self.assertNotIn("--auto", merged)

    def test_sensivel_com_aval_delegado_mescla(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=["precisa do Samuel"],
                comments=[_comentario("Aprovado (aval do Samuel delegado ao Tzu)")],
            )
            r = _rodar(d)
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
            self.assertTrue((d / "merged").exists())

    def test_veredito_depois_de_30_comentarios_exige_paginate(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            antigos = [{"body": f"comentario {i}"} for i in range(30)]
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[*antigos, _comentario("Aprovado")],
            )
            r = _rodar(d)
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
            self.assertTrue((d / "merged").exists())
            self.assertIn("--paginate", (d / "gh.log").read_text())

    def test_pr_fechado_nao_mescla(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[_comentario("Aprovado")],
                estado="MERGED",
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("não está aberto", r.stderr)

    def test_veredito_de_outra_identidade_nao_mescla(self) -> None:
        # Aceite VTX-227: formato de veredito publicado por identidade fora
        # da allowlist configurada é recusado, mesmo com CI verde.
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[_comentario("Aprovado", login="intruso")],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("identidade fora de VTX_REVISOR_LOGINS", r.stderr)

    def test_veredito_do_autor_na_allowlist_nao_mescla(self) -> None:
        # Autor listado por engano na allowlist continua sem poder aprovar
        # o próprio PR: a distinção autor != revisor é do portão.
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[_comentario("Aprovado", login="produtor")],
            )
            r = _rodar(d, revisores="produtor,revisor-ia")
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("próprio autor", r.stderr)

    def test_veredito_da_identidade_do_revisor_mescla_e_registra_login(self) -> None:
        # Aceite VTX-227: veredito da identidade configurada, na HEAD exata,
        # libera; login de GitHub App ([bot]) e caixa alta são aceitos.
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[_comentario("Aprovado", login="Revisor-IA[bot]")],
            )
            r = _rodar(d, revisores=" outro-revisor , revisor-ia[bot] ")
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
            self.assertTrue((d / "merged").exists())
            self.assertIn("revisor: revisor-ia[bot]", r.stdout)

    def test_veredito_de_outra_identidade_nao_sobrescreve_o_do_revisor(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[
                    _comentario("Aprovado"),
                    _comentario("Mudanças necessárias", login="intruso"),
                ],
            )
            r = _rodar(d)
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
            self.assertTrue((d / "merged").exists())

    def test_login_invalido_na_allowlist_recusa(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[_comentario("Aprovado")],
            )
            r = _rodar(d, revisores="revisor-ia,login com espaco")
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("login inválido", r.stderr)

    def test_sem_allowlist_avisa_fase_atual_e_mantem_portao_anterior(self) -> None:
        # Sem identidade distinta configurada vale a fase atual registrada,
        # com aviso — nunca em silêncio. Só o veredito do usuário
        # autenticado (executor, distinto do autor) libera.
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[_comentario("Aprovado", login="verificador")],
            )
            r = _rodar(d, revisores=None)
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
            self.assertTrue((d / "merged").exists())
            self.assertIn("VTX_REVISOR_LOGINS não configurada", r.stderr)

    def test_exigir_identidade_sem_allowlist_recusa(self) -> None:
        # Modo de ativação (VTX-227): configuração perdida não cai para a
        # fase atual; sem allowlist, mesmo veredito aprovado não mescla.
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[_comentario("Aprovado", login="samuel")],
            )
            r = _rodar(d, revisores=None, exigir="1")
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("VTX_EXIGIR_IDENTIDADE_REVISOR=1", r.stderr)

    def test_exigir_identidade_valor_invalido_recusa(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(d, checks=CHECKS_OK, labels=[], comments=[_comentario("Aprovado")])
            r = _rodar(d, exigir="sim")
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("VTX_EXIGIR_IDENTIDADE_REVISOR inválida", r.stderr)

    def test_exigir_identidade_com_allowlist_e_veredito_mescla(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(d, checks=CHECKS_OK, labels=[], comments=[_comentario("Aprovado")])
            r = _rodar(d, exigir="1")
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
            self.assertTrue((d / "merged").exists())

    def test_allowlist_so_com_autor_recusa_nomeando_configuracao(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[_comentario("Aprovado", login="produtor")],
            )
            r = _rodar(d, revisores="Produtor")
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("só contém o autor", r.stderr)

    def test_review_formal_aprovado_do_revisor_mescla_sem_comentario(self) -> None:
        # Identidade distinta aprova pelo review formal do GitHub, com
        # commit_id igual à HEAD exata: libera e registra o login.
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[],
                reviews=[_review("APPROVED")],
            )
            r = _rodar(d, exigir="1")
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
            self.assertTrue((d / "merged").exists())
            self.assertIn("Aprovado (review formal)", r.stdout)
            self.assertIn("revisor: revisor-ia", r.stdout)

    def test_review_commented_nao_conta_como_veredito_formal(self) -> None:
        # COMMENTED não é aprovação nem solicitação formal de mudanças;
        # mesmo com texto de veredito no corpo, não pode liberar o merge.
        corpo = f"**Veredito: Aprovado** (HEAD `{SHA}`)\n\nComentário sem aprovação formal."
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[],
                reviews=[_review("COMMENTED", corpo=corpo)],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("não tem veredito", r.stderr)

    def test_review_formal_de_outra_identidade_nao_mescla(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[],
                reviews=[_review("APPROVED", login="intruso")],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("identidade fora de VTX_REVISOR_LOGINS", r.stderr)

    def test_review_formal_de_commit_antigo_nao_mescla(self) -> None:
        # Aprovação stale: commit_id diferente da HEAD atual não conta.
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[],
                reviews=[_review("APPROVED", commit="0" * 40)],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())

    def test_review_dispensado_nao_mescla(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[],
                reviews=[_review("DISMISSED")],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())

    def test_mudancas_necessarias_formal_depois_da_aprovacao_bloqueia(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[_comentario("Aprovado", tempo="2026-12-17T02:00:00Z")],
                reviews=[_review("CHANGES_REQUESTED", tempo="2026-12-17T03:00:00Z")],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("Mudanças necessárias (review formal)", r.stderr)

    def test_aprovacao_formal_depois_das_mudancas_libera(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[
                    _comentario("Mudanças necessárias", tempo="2026-12-17T02:00:00Z")
                ],
                reviews=[_review("APPROVED", tempo="2026-12-17T03:00:00Z")],
            )
            r = _rodar(d)
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
            self.assertTrue((d / "merged").exists())

    def test_comentario_editado_por_ultimo_vale_na_posicao_da_edicao(self) -> None:
        # A rejeição é o primeiro comentário da lista, mas foi editada
        # depois da aprovação: vale o updated_at, não a ordem de criação.
        rejeicao = _comentario("Mudanças necessárias", tempo="2026-12-17T03:00:00Z")
        rejeicao["created_at"] = "2026-12-17T01:00:00Z"
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[
                    rejeicao,
                    _comentario("Aprovado", tempo="2026-12-17T02:00:00Z"),
                ],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())

    def test_sensivel_review_formal_sem_aval_delegado_nao_mescla(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=["precisa do Samuel"],
                comments=[],
                reviews=[_review("APPROVED")],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("aval do Samuel delegado", r.stderr)

    def test_sensivel_review_com_aval_delegado_no_corpo_mescla(self) -> None:
        corpo = f"**Veredito: Aprovado (aval do Samuel delegado ao Tzu)** (HEAD `{SHA}`)"
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=["precisa do Samuel"],
                comments=[],
                reviews=[_review("APPROVED", corpo=corpo)],
            )
            r = _rodar(d)
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
            self.assertTrue((d / "merged").exists())

    def test_produtor_com_caixa_diferente_nao_integra_proprio_pr(self) -> None:
        # Login do GitHub não distingue caixa: mesma conta com grafia
        # diferente continua sendo o produtor integrando o próprio PR.
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[_comentario("Aprovado")],
                autor="SamAlencar",
                executor="samalencar",
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("produtor não pode integrar", r.stderr)

    def test_veredito_liberador_fora_do_formato_exato_nao_mescla(self) -> None:
        # Negação ou texto fora do formato exato torna a linha ambígua:
        # o portão recusa em vez de interpretar a favor do merge.
        corpos = [
            f"**Veredito: Aprovado** revogado, não mesclar (HEAD `{SHA}`)",
            f"**Veredito: Aprovado** (HEAD `{SHA}`) — mas aguardar o Samuel",
            f"**Veredito: Aprovado** HEAD `{SHA}`",
        ]
        for corpo in corpos:
            with self.subTest(corpo=corpo), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d,
                    checks=CHECKS_OK,
                    labels=[],
                    comments=[_comentario_corpo(corpo)],
                )
                r = _rodar(d)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())
                # O primeiro corpo também é bloqueio explícito amplo;
                # nos dois caminhos a recusa é fail-closed, sem merge.
                self.assertTrue(
                    "formato ambíguo recusado" in r.stderr
                    or "não está Aprovado" in r.stderr,
                    r.stderr,
                )

    def test_veredito_bloqueador_fora_do_formato_exato_bloqueia(self) -> None:
        # A ambiguidade só recusa liberação: bloqueio fora do formato
        # exato continua bloqueando atrás de aprovação anterior.
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            corpo = (
                f"**Veredito: Mudanças necessárias** (HEAD `{SHA}`)"
                " — ver achados abaixo"
            )
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[
                    _comentario("Aprovado", tempo="2026-12-17T02:00:00Z"),
                    _comentario_corpo(corpo),
                ],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("Mudanças necessárias", r.stderr)

    def test_changes_requested_com_linha_liberadora_nao_mescla(self) -> None:
        # Estado formal e corpo em conflito não liberam, nem o aval
        # delegado em PR sensível dentro de CHANGES_REQUESTED.
        casos = [
            ([], f"**Veredito: Aprovado** (HEAD `{SHA}`)"),
            (
                ["precisa do Samuel"],
                "**Veredito: Aprovado (aval do Samuel delegado ao Tzu)**"
                f" (HEAD `{SHA}`)",
            ),
        ]
        for labels, corpo in casos:
            with self.subTest(labels=labels), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d,
                    checks=CHECKS_OK,
                    labels=labels,
                    comments=[],
                    reviews=[_review("CHANGES_REQUESTED", corpo=corpo)],
                )
                r = _rodar(d)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())
                self.assertIn("Mudanças necessárias (review formal)", r.stderr)

    def test_review_commented_negativo_depois_da_aprovacao_bloqueia(self) -> None:
        # COMMENTED liberador não libera (teste anterior), mas veredito
        # negativo explícito em COMMENTED não fica escondido atrás da
        # aprovação formal anterior.
        corpo = f"**Veredito: Mudanças necessárias** (HEAD `{SHA}`)"
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[],
                reviews=[
                    _review("APPROVED", tempo="2026-12-17T02:00:00Z"),
                    _review(
                        "COMMENTED",
                        tempo="2026-12-17T03:00:00Z",
                        corpo=corpo,
                    ),
                ],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("Mudanças necessárias", r.stderr)

    def test_review_commented_negativo_sem_allowlist_bloqueia(self) -> None:
        # Na fase atual (sem allowlist), aprovação formal não conta,
        # mas o bloqueio explícito em COMMENTED conta.
        corpo = f"**Veredito: Mudanças necessárias** (HEAD `{SHA}`)"
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[
                    _comentario("Aprovado", tempo="2026-12-17T02:00:00Z")
                ],
                reviews=[
                    _review(
                        "COMMENTED",
                        tempo="2026-12-17T03:00:00Z",
                        corpo=corpo,
                    )
                ],
            )
            r = _rodar(d, revisores=None)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("Mudanças necessárias", r.stderr)

    def test_empate_de_instante_entre_sinais_nao_mescla(self) -> None:
        # Aprovação formal e bloqueio no mesmo instante: a ordem é
        # ambígua e o portão bloqueia em vez de desempatar a favor.
        tempo = "2026-12-17T03:00:00Z"
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[_comentario("Mudanças necessárias", tempo=tempo)],
                reviews=[_review("APPROVED", tempo=tempo)],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("Mudanças necessárias", r.stderr)

    def test_bloqueio_fora_da_primeira_linha_nao_fica_escondido(self) -> None:
        # Revisão independente: bloqueio indentado, citado, em outra
        # linha, sem HEAD, com HEAD em caixa alta ou no mesmo corpo da
        # liberação liberava atrás de aprovação anterior. Liberação
        # segue exigindo primeira linha exata; bloqueio é amplo.
        corpos = [
            f"  **Veredito: Mudanças necessárias** (HEAD `{SHA}`)",
            f"> **Veredito: Mudanças necessárias** (HEAD `{SHA}`)",
            f"texto\n**Veredito: Mudanças necessárias** (HEAD `{SHA}`)",
            "**Veredito: Mudanças necessárias**",
            f"**Veredito: Mudanças necessárias** (HEAD `{SHA.upper()}`)",
            f"- **Veredito: Mudanças necessárias** (HEAD `{SHA}`)",
            f">> **Veredito: Mudanças necessárias** (HEAD `{SHA}`)",
            f"1. **Veredito: Mudanças necessárias** (HEAD `{SHA}`)",
            f"**VEREDITO: Mudanças necessárias** (HEAD `{SHA}`)",
            f"__Veredito: Mudanças necessárias__ (HEAD `{SHA}`)",
            f"**Veredito:** Mudanças necessárias (HEAD `{SHA}`)",
            # HEAD antiga citada antes da atual não esconde o bloqueio.
            f"**Veredito: Mudanças necessárias** (HEAD `0000000`, HEAD `{SHA}`)",
        ]
        for corpo in corpos:
            with self.subTest(corpo=corpo), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d,
                    checks=CHECKS_OK,
                    labels=[],
                    comments=[
                        _comentario("Aprovado", tempo="2026-12-17T02:00:00Z"),
                        _comentario_corpo(corpo),
                    ],
                )
                r = _rodar(d)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())
                self.assertIn("Mudanças necessárias", r.stderr)
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            corpo = (
                f"**Veredito: Aprovado** (HEAD `{SHA}`)\n"
                f"**Veredito: Mudanças necessárias** (HEAD `{SHA}`)"
            )
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[_comentario_corpo(corpo)],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())

    def test_bloqueio_no_corpo_de_review_nao_fica_escondido(self) -> None:
        # COMMENTED negativo sem HEAD (commit_id já amarra à HEAD) ou
        # fora da primeira linha, e APPROVED com bloqueio no corpo,
        # liberavam na revisão independente.
        casos = [
            (
                [_comentario("Aprovado", tempo="2026-12-17T02:00:00Z")],
                [_review("COMMENTED", corpo="**Veredito: Mudanças necessárias**")],
            ),
            (
                [_comentario("Aprovado", tempo="2026-12-17T02:00:00Z")],
                [
                    _review(
                        "COMMENTED",
                        corpo=(
                            "texto\n**Veredito: Mudanças necessárias**"
                            f" (HEAD `{SHA}`)"
                        ),
                    )
                ],
            ),
            (
                [],
                [_review("APPROVED", corpo="**Veredito: Mudanças necessárias**")],
            ),
        ]
        for comments, reviews in casos:
            with self.subTest(reviews=reviews), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d,
                    checks=CHECKS_OK,
                    labels=[],
                    comments=comments,
                    reviews=reviews,
                )
                r = _rodar(d)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())
                self.assertIn("Mudanças necessárias", r.stderr)

    def test_sem_allowlist_autor_e_terceiro_nao_liberam(self) -> None:
        # Fase atual sem allowlist: o autor nunca libera o próprio PR e
        # terceiro qualquer também não; só o executor autenticado conta.
        for login in ("produtor", "intruso"):
            with self.subTest(login=login), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d,
                    checks=CHECKS_OK,
                    labels=[],
                    comments=[_comentario("Aprovado", login=login)],
                )
                r = _rodar(d, revisores=None)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())
                self.assertIn("autor e terceiro qualquer nunca liberam", r.stderr)

    def test_bloqueio_sem_negrito_e_em_outras_grafias_nao_fica_escondido(self) -> None:
        # Bloqueio explícito sem negrito, com negrito só no valor, em
        # cabeçalho/checkbox/tabela/HTML, após citação em lista ou com
        # invisível/BOM partindo a palavra liberava atrás de aprovação.
        corpos = [
            f"Veredito: Mudanças necessárias (HEAD `{SHA}`)",
            f"Veredito: **Mudanças necessárias** (HEAD `{SHA}`)",
            f"## **Veredito: Mudanças necessárias** (HEAD `{SHA}`)",
            f"- [ ] **Veredito: Mudanças necessárias** (HEAD `{SHA}`)",
            f"| **Veredito: Mudanças necessárias** (HEAD `{SHA}`) |",
            f"<strong>Veredito: Mudanças necessárias</strong> (HEAD `{SHA}`)",
            f"- > **Veredito: Mudanças necessárias** (HEAD `{SHA}`)",
            "\ufeff**Veredito: Mudanças necessárias** (HEAD `" + SHA + "`)",
            f"**Veredito\u200b: Mudanças necessárias** (HEAD `{SHA}`)",
            "**Veredito:** Mudanças necessárias",
        ]
        for corpo in corpos:
            with self.subTest(corpo=corpo), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d,
                    checks=CHECKS_OK,
                    labels=[],
                    comments=[
                        _comentario("Aprovado", tempo="2026-12-17T02:00:00Z"),
                        _comentario_corpo(corpo),
                    ],
                )
                r = _rodar(d)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())
                self.assertIn("Mudanças necessárias", r.stderr)
        # Bloqueio só de HEAD antiga, mesmo sem negrito, segue ignorado.
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[
                    _comentario("Aprovado", tempo="2026-12-17T02:00:00Z"),
                    _comentario_corpo(
                        "Veredito: Mudanças necessárias (HEAD `0000000`)"
                    ),
                ],
            )
            r = _rodar(d)
            self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
            self.assertTrue((d / "merged").exists())

    def test_sensivel_etiqueta_em_outra_caixa_exige_aval(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=["Precisa do Samuel"],
                comments=[_comentario("Aprovado")],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("aval do Samuel delegado", r.stderr)

    def test_rascunho_e_base_fora_da_main_nao_mesclam(self) -> None:
        for kwargs, trecho in (
            ({"rascunho": True}, "rascunho"),
            ({"base": "feature"}, "só integra na main"),
        ):
            with self.subTest(kwargs=kwargs), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d,
                    checks=CHECKS_OK,
                    labels=[],
                    comments=[_comentario("Aprovado")],
                    **kwargs,
                )
                r = _rodar(d)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())
                self.assertIn(trecho, r.stderr)


    def test_so_skipping_nao_libera(self) -> None:
        # Check pulado não é check verde: sem nenhum pass, recusa.
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=[_check(bucket="skipping", state="SKIPPED")],
                labels=[],
                comments=[_comentario("Aprovado")],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("não tem check verde", r.stderr)


    def test_comentario_liberador_editado_nao_mescla(self) -> None:
        # A API expõe quem criou o comentário, não quem editou: texto
        # liberador editado pode não ser do revisor aparente. Veredito
        # novo se publica em comentário novo; bloqueio editado bloqueia
        # (teste do comentário editado por último, acima).
        editado = _comentario("Aprovado", tempo="2026-12-17T04:00:00Z")
        editado["created_at"] = "2026-12-17T01:00:00Z"
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[
                    _comentario(
                        "Mudanças necessárias", tempo="2026-12-17T03:00:00Z"
                    ),
                    editado,
                ],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("comentário editado recusado", r.stderr)

    def test_checks_obrigatorios_por_nome_e_bucket_state(self) -> None:
        # Um pass genérico não prova o CI do portão: faltar obrigatório,
        # obrigatório skipping/duplicado contraditório ou bucket pass
        # com state FAILURE recusam.
        casos = [
            [_check(name="foo", bucket="pass", state="SUCCESS")],
            [
                _check(name=n, bucket="pass", state="SUCCESS")
                for n in ("unittest", "qualidade")
            ],
            [
                *CHECKS_OK,
                _check(name="unittest", bucket="skipping", state="SKIPPED"),
            ],
            [
                _check(name=n, bucket="pass", state="FAILURE")
                if n == "unittest"
                else _check(name=n, bucket="pass", state="SUCCESS")
                for n in ("unittest", "lint-python", "qualidade", "ci-required")
            ],
        ]
        for checks in casos:
            with self.subTest(checks=checks), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d,
                    checks=checks,
                    labels=[],
                    comments=[_comentario("Aprovado")],
                )
                r = _rodar(d)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())

    def test_outro_repositorio_e_metadado_malformado_nao_mesclam(self) -> None:
        casos = [
            ({"repo": "outro/repo"}, "só integra SamAlencar/vtx-core"),
            ({"rascunho": 1}, "metadados"),
            ({"labels": [{"name": 123}]}, "metadados"),
            ({"labels": ["precisa\u200b do Samuel"]}, "aval do Samuel delegado"),
        ]
        for kwargs, trecho in casos:
            with self.subTest(kwargs=kwargs), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                labels = kwargs.pop("labels", [])
                _gh_stub(
                    d,
                    checks=CHECKS_OK,
                    labels=labels,
                    comments=[_comentario("Aprovado")],
                    **kwargs,
                )
                r = _rodar(d)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())
                self.assertIn(trecho, r.stderr)

    def test_sinal_sem_instante_valido_nao_fica_escondido(self) -> None:
        # Bloqueio sem tempo ordenava antes da aprovação e sumia;
        # liberação sem tempo também não prova ordem. Ambos recusam.
        sem_tempo = _comentario("Mudanças necessárias", tempo=None)
        liberador_sem_tempo = _comentario("Aprovado", tempo=None)
        casos = [
            [sem_tempo, _comentario("Aprovado")],
            [liberador_sem_tempo],
        ]
        for comments in casos:
            with self.subTest(comments=comments), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(d, checks=CHECKS_OK, labels=[], comments=comments)
                r = _rodar(d)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())

    def test_bloqueio_em_link_codigo_entidade_e_meio_de_linha(self) -> None:
        corpos = [
            f"[Veredito: Mudanças necessárias](https://example.invalid) (HEAD `{SHA}`)",
            f"`Veredito: Mudanças necessárias` (HEAD `{SHA}`)",
            f"_Veredito: Mudanças necessárias_ (HEAD `{SHA}`)",
            f"Veredito&#58; Mudanças necessárias (HEAD `{SHA}`)",
            "\uff36\uff45\uff52\uff45\uff44\uff49\uff54\uff4f\uff1a "
            f"Mudanças necessárias (HEAD `{SHA}`)",
            f"texto **Veredito: Mudanças necessárias** (HEAD `{SHA}`)",
            f"Veredito - Mudanças necessárias (HEAD `{SHA}`)",
            f"| Veredito | Mudanças necessárias | HEAD `{SHA}` |",
        ]
        for corpo in corpos:
            with self.subTest(corpo=corpo), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d,
                    checks=CHECKS_OK,
                    labels=[],
                    comments=[
                        _comentario("Aprovado", tempo="2026-12-17T02:00:00Z"),
                        _comentario_corpo(corpo),
                    ],
                )
                r = _rodar(d)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())
                self.assertIn("Mudanças necessárias", r.stderr)


    def test_bloqueio_em_outros_separadores_e_sinais_no_mesmo_corpo(self) -> None:
        # Variantes do mesmo mecanismo (revisão independente): só o
        # primeiro sinal da linha era varrido, negação entre parênteses
        # depois de valor liberador sumia e separador =/;/nenhum,
        # entidade sem ponto e vírgula, homoglifo/combinante na palavra
        # e valor na linha seguinte ficavam escondidos atrás da
        # aprovação anterior.
        corpos = [
            "Veredito: Aprovado (não mesclar)",
            f"Veredito: Aprovado (HEAD `{CURTO}`) Veredito: Reprovado",
            "Veredito = Reprovado",
            "Veredito; Reprovado",
            "Veredito Reprovado",
            "Veredito&colon; Reprovado",
            "Veredito&#58 Reprovado",
            "Ver\u0435dito: Reprovado",
            "Vere\u0301dito: Reprovado",
            "Veredito:\nReprovado",
            f"**Veredito: Aprovado** (HEAD `{CURTO}`)\n\n"
            "Veredito: Aprovado (não mesclar)",
        ]
        for corpo in corpos:
            with self.subTest(corpo=corpo), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d,
                    checks=CHECKS_OK,
                    labels=[],
                    comments=[
                        _comentario("Aprovado", tempo="2026-12-17T02:00:00Z"),
                        _comentario_corpo(corpo),
                    ],
                )
                r = _rodar(d)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())

    def test_instante_fora_do_calendario_e_etiqueta_variante_recusam(self) -> None:
        # Instante com formato certo mas data impossível ordenava
        # depois do bloqueio; etiqueta sensível com outro invisível,
        # espaço Unicode ou espaços duplos não exigia o aval delegado.
        liberador = _comentario("Aprovado", tempo="2026-13-40T99:99:99Z")
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[
                    _comentario_corpo("Veredito: Reprovado"),
                    liberador,
                ],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("sem instante válido", r.stderr)
        for etiqueta in (
            "preci\u00adsa do Samuel",
            "precisa\u00a0do Samuel",
            "precisa\u061c do Samuel",
            "precisa  do  Samuel",
        ):
            with self.subTest(etiqueta=etiqueta), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d,
                    checks=CHECKS_OK,
                    labels=[etiqueta],
                    comments=[_comentario("Aprovado")],
                )
                r = _rodar(d)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())
                self.assertIn("aval do Samuel delegado", r.stderr)


    def test_bloqueio_com_qualificador_e_outras_grafias_nao_some(self) -> None:
        # Qualificador/plural/fechamento de negrito entre a palavra e o
        # separador, acento precomposto e invisível novo (tag, braille)
        # escondiam o bloqueio atrás de aprovação anterior.
        aprovado = _comentario("Aprovado", tempo="2026-12-17T02:00:00Z")
        for corpo in (
            f"Veredito final: Mudanças necessárias (HEAD `{CURTO}`)",
            "Veredito (final): Mudanças necessárias",
            "Veredito do revisor: Reprovado",
            "Vereditos: Mudanças necessárias",
            "**Veredito**: Mudanças necessárias",
            "Veredíto: Mudanças necessárias",
            "Vered\U000e0069ito: Mudanças necessárias",
            "Vered\u2800ito: Mudanças necessárias",
            "Veredito — Mudanças necessárias",
        ):
            with self.subTest(corpo=corpo), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d,
                    checks=CHECKS_OK,
                    labels=[],
                    comments=[aprovado, _comentario_corpo(corpo)],
                )
                r = _rodar(d)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())
        # Sem sobrebloquear: prosa que só menciona o veredito e bloqueio
        # só de HEAD antiga com qualificador não seguram a aprovação.
        for corpo in (
            "O veredito anterior foi discutido e o plano segue.",
            "Veredito final: Mudanças necessárias (HEAD `0000000`)",
        ):
            with self.subTest(corpo=corpo), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d,
                    checks=CHECKS_OK,
                    labels=[],
                    comments=[aprovado, _comentario_corpo(corpo)],
                )
                r = _rodar(d)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertTrue((d / "merged").exists())

    def test_sinal_malformado_nao_some_da_fila(self) -> None:
        # Identidade ausente, estado em caixa variante e corpo não-texto
        # faziam o sinal sumir e a aprovação anterior liberar sozinha.
        aprovado = _comentario("Aprovado", tempo="2026-12-17T02:00:00Z")
        casos = [
            (
                [aprovado, {
                    "body": f"**Veredito: Mudanças necessárias** (HEAD `{CURTO}`)",
                    "user": None,
                    "created_at": "2026-12-17T03:00:00Z",
                    "updated_at": "2026-12-17T03:00:00Z",
                }],
                [],
            ),
            (
                [aprovado],
                [{
                    "state": "CHANGES_REQUESTED",
                    "body": "",
                    "commit_id": SHA,
                    "submitted_at": "2026-12-17T03:00:00Z",
                    "user": None,
                }],
            ),
            (
                [aprovado],
                [_review(
                    "commented",
                    corpo=f"**Veredito: Mudanças necessárias** (HEAD `{CURTO}`)",
                )],
            ),
            (
                [],
                [{
                    "state": "APPROVED",
                    "body": 123,
                    "commit_id": SHA,
                    "submitted_at": "2026-12-17T03:00:00Z",
                    "user": {"login": "revisor-ia"},
                }],
            ),
        ]
        for comentarios, reviews in casos:
            with self.subTest(reviews=reviews), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d,
                    checks=CHECKS_OK,
                    labels=[],
                    comments=comentarios,
                    reviews=reviews,
                )
                r = _rodar(d)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())
                self.assertIn("malformad", r.stderr)

    def test_instante_futuro_e_cronologia_invertida_nao_liberam(self) -> None:
        # Aprovação com instante futuro ordenava depois de qualquer
        # bloqueio; bloqueio com updated_at anterior à criação ordenava
        # antes da aprovação e sumia.
        bloqueio = _comentario(
            "Mudanças necessárias", tempo="2026-12-17T03:00:00Z"
        )
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[
                    bloqueio,
                    _comentario("Aprovado", tempo="9998-01-01T00:00:00Z"),
                ],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[bloqueio],
                reviews=[_review("APPROVED", tempo="9998-01-01T00:00:00Z")],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[
                    _comentario("Aprovado", tempo="2026-12-17T02:00:00Z"),
                    {
                        "body": (
                            f"**Veredito: Mudanças necessárias** "
                            f"(HEAD `{CURTO}`)"
                        ),
                        "user": {"login": "revisor-ia"},
                        "created_at": "2026-12-17T03:00:00Z",
                        "updated_at": "2026-12-17T01:00:00Z",
                    },
                ],
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())

    def test_etiqueta_variante_e_login_malformado_recusam(self) -> None:
        # Etiqueta sensível com combinante, pontuação ou hífen não
        # exigia o aval delegado; autor com espaço no login parecia
        # outra pessoa para o portão.
        for etiqueta in (
            "pre\u0301cisa do Samuel",
            "precisa do Samuel!",
            "precisa-do-Samuel",
        ):
            with self.subTest(etiqueta=etiqueta), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d,
                    checks=CHECKS_OK,
                    labels=[etiqueta],
                    comments=[_comentario("Aprovado")],
                )
                r = _rodar(d)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())
                self.assertIn("aval do Samuel delegado", r.stderr)
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp)
            _gh_stub(
                d,
                checks=CHECKS_OK,
                labels=[],
                comments=[_comentario("Aprovado")],
                autor="verificador ",
            )
            r = _rodar(d)
            self.assertNotEqual(r.returncode, 0, r.stderr)
            self.assertFalse((d / "merged").exists())
            self.assertIn("malformado", r.stderr)


    def test_qualificador_longo_e_outras_grafias_nao_some(self) -> None:
        # Follow-up do PR #746: qualificador longo, com nº, colchetes,
        # guillemets, barra, vírgula, itálico ou HTML escondia o bloqueio.
        aprovado = _comentario("Aprovado", tempo="2026-12-17T02:00:00Z")
        for corpo in (
            "Veredito final do revisor independente: Mudanças necessárias",
            "Veredito final do revisor independente e completo: "
            "Mudanças necessárias",
            "Veredito nº 2: Mudanças necessárias",
            "Veredito (final) (revisado): Mudanças necessárias",
            "Veredito do revisor (final): Mudanças necessárias",
            "**Veredito final**: Mudanças necessárias",
            "*Veredito final*: Mudanças necessárias",
            "<strong>Veredito final</strong>: Mudanças necessárias",
            "Veredito [final]: Mudanças necessárias",
            "Veredito «final»: Mudanças necessárias",
            "Veredito final/revisado: Mudanças necessárias",
            "Veredito final, Mudanças necessárias",
            "Veredito final... Mudanças necessárias",
            # Correção do revisor do PR #752: qualificador com mais de
            # oito tokens, n.º, chaves ou ângulos também não some.
            "Veredito final do revisor independente completo e "
            "definitivo da rodada: Mudanças necessárias",
            "Veredito n.º 2: Mudanças necessárias",
            "Veredito {final}: Mudanças necessárias",
            "Veredito <final>: Mudanças necessárias",
            # Follow-up da revisão do PR #752: parênteses longos ou
            # aninhados, 【】, separador fraco ?!~… e qualificador com
            # &/+/@/apóstrofo também não somem.
            "Veredito (" + "palavra " * 12 + "final): Mudanças necessárias",
            "Veredito ((final)): Mudanças necessárias",
            "Veredito 【final】: Mudanças necessárias",
            "Veredito final? Mudanças necessárias",
            "Veredito final! Mudanças necessárias",
            "Veredito final~ Mudanças necessárias",
            "Veredito final… Mudanças necessárias",
            "Veredito final & revisado: Mudanças necessárias",
            "Veredito final + revisado: Mudanças necessárias",
            "Veredito final @revisor: Mudanças necessárias",
            "Veredito do revisor's final: Mudanças necessárias",
            # Correção do revisor do PR #763: parênteses com mais de
            # 200 caracteres, qualificador com mais de 32 tokens,
            # 〚〛/⁽⁾, separador fraco /•·→» e símbolo #/$/% no
            # qualificador também não somem.
            "Veredito (" + "palavra " * 40 + "final): Mudanças necessárias",
            "Veredito " + "palavra " * 40 + ": Mudanças necessárias",
            "Veredito 〚final〛: Mudanças necessárias",
            "Veredito ⁽final⁾: Mudanças necessárias",
            "Veredito final / Mudanças necessárias",
            "Veredito final • Mudanças necessárias",
            "Veredito final → Mudanças necessárias",
            "Veredito final » Mudanças necessárias",
            "Veredito final #revisado: Mudanças necessárias",
            "Veredito final $revisado: Mudanças necessárias",
            "Veredito final %revisado: Mudanças necessárias",
            # Continuação da revisão do PR #763: qualificador com mais
            # de 128 tokens, colchetes 〈〉/《》/\u3014\u3015/⟦⟧/⟪⟫/\u2768\u2769/⦃⦄,
            # separadores fracos ^\\/"'`_*+&@#$% e de colchete, símbolos
            # ^\\/"'` no qualificador e \u203a/‣/◦/▪ também não somem.
            "Veredito " + "palavra " * 140 + ": Mudanças necessárias",
            # Reconciliação do achado do revisor dedicado
            # (comentário 7833522830): acima do antigo teto de 512
            # tokens o bloqueio também não some; grafias ambíguas
            # deste arquivo vão em escape Unicode (RUF001/RUF003)
            # sem perder a cobertura sintética.
            "Veredito " + "palavra " * 513 + ": Mudanças necessárias",
            "Veredito " + "@ " * 600 + ": Mudanças necessárias",
            "Veredito 〈final〉: Mudanças necessárias",
            "Veredito 《final》: Mudanças necessárias",
            "Veredito \u3014final\u3015: Mudanças necessárias",
            "Veredito ⟦final⟧: Mudanças necessárias",
            "Veredito ⟪final⟫: Mudanças necessárias",
            "Veredito \u2768final\u2769: Mudanças necessárias",
            "Veredito ⦃final⦄: Mudanças necessárias",
            "Veredito final ^ Mudanças necessárias",
            "Veredito final \\ Mudanças necessárias",
            'Veredito final " Mudanças necessárias',
            "Veredito final ' Mudanças necessárias",
            "Veredito final ` Mudanças necessárias",
            "Veredito final _ Mudanças necessárias",
            "Veredito final * Mudanças necessárias",
            "Veredito final + Mudanças necessárias",
            "Veredito final & Mudanças necessárias",
            "Veredito final @ Mudanças necessárias",
            "Veredito final # Mudanças necessárias",
            "Veredito final $ Mudanças necessárias",
            "Veredito final % Mudanças necessárias",
            "Veredito final ( Mudanças necessárias",
            "Veredito final ) Mudanças necessárias",
            "Veredito final [ Mudanças necessárias",
            "Veredito final ] Mudanças necessárias",
            "Veredito final { Mudanças necessárias",
            "Veredito final } Mudanças necessárias",
            "Veredito final < Mudanças necessárias",
            "Veredito final « Mudanças necessárias",
            "Veredito final \u2039 Mudanças necessárias",
            "Veredito final \u203a Mudanças necessárias",
            "Veredito final ‣ Mudanças necessárias",
            "Veredito final ◦ Mudanças necessárias",
            "Veredito final ▪ Mudanças necessárias",
            "Veredito final ^revisado: Mudanças necessárias",
            "Veredito final \\revisado: Mudanças necessárias",
            'Veredito final "revisado": Mudanças necessárias',
            "Veredito final 'revisado': Mudanças necessárias",
            "Veredito final `revisado`: Mudanças necessárias",
            # Revisao independente rodada 05:20: separadores fracos
            # fullwidth/geometricos, colchetes novos como token solto,
            # simbolos no qualificador e aspas-colchete tambem nao
            # somem (grafias em escape Unicode, RUF001/RUF003).
            "Veredito final \uff1d Mudanças necessárias",
            "Veredito final \uff1b Mudanças necessárias",
            "Veredito final \uff5c Mudanças necessárias",
            "Veredito final \u00a6 Mudanças necessárias",
            "Veredito final \u203d Mudanças necessárias",
            "Veredito final \u25b6 Mudanças necessárias",
            "Veredito final \u276f Mudanças necessárias",
            "Veredito final \u21d2 Mudanças necessárias",
            "Veredito final \u00d7 Mudanças necessárias",
            "Veredito final \u2260 Mudanças necessárias",
            "Veredito final \u00a9 Mudanças necessárias",
            "Veredito final \u2019 Mudanças necessárias",
            "Veredito final \u00ab Mudanças necessárias",
            "Veredito final \u201a Mudanças necessárias",
            "Veredito \u2987final\u2988: Mudanças necessárias",
            "Veredito \u27eefinal\u27ef: Mudanças necessárias",
            "Veredito \u201afinal\u2018: Mudanças necessárias",
            "Veredito \u201efinal\u201c: Mudanças necessárias",
            "Veredito final \u00a6revisado: Mudanças necessárias",
            "Veredito final \u2022 revisado: Mudanças necessárias",
            # Revisao rodada 06:50: separador fraco generico,
            # colchete/simbolo generico no qualificador e bloqueio
            # sem separador tambem nao somem (escapes Unicode).
            "Veredito final \u2212 Mudanças necessárias",
            "Veredito final \u25cf Mudanças necessárias",
            "Veredito final \u25a0 Mudanças necessárias",
            "Veredito final \u21a6 Mudanças necessárias",
            "Veredito final \u27f6 Mudanças necessárias",
            "Veredito final \uff1f Mudanças necessárias",
            "Veredito final \uff01 Mudanças necessárias",
            "Veredito final \uff5e Mudanças necessárias",
            "Veredito final \uff0f Mudanças necessárias",
            "Veredito final \u3001 Mudanças necessárias",
            "Veredito final \u3002 Mudanças necessárias",
            "Veredito final \u2025 Mudanças necessárias",
            "Veredito final \u2e3a Mudanças necessárias",
            "Veredito final \u2010 Mudanças necessárias",
            "Veredito final \u2215 Mudanças necessárias",
            "Veredito final \u2571 Mudanças necessárias",
            "Veredito final \u29f8 Mudanças necessárias",
            "Veredito final \u0387 Mudanças necessárias",
            "Veredito final \u2027 Mudanças necessárias",
            "Veredito final \u30fb Mudanças necessárias",
            "Veredito final \u2606 Mudanças necessárias",
            "Veredito final \u2666 Mudanças necessárias",
            "Veredito final \u2714 Mudanças necessárias",
            "Veredito final \u2103 Mudanças necessárias",
            "Veredito \u29d8final\u29d9: Mudanças necessárias",
            "Veredito \u29fcfinal\u29fd: Mudanças necessárias",
            "Veredito \u2e02final\u2e03: Mudanças necessárias",
            "Veredito \u2e09final\u2e0a: Mudanças necessárias",
            "Veredito \u2e1cfinal\u2e1d: Mudanças necessárias",
            "Veredito \u300cfinal\u300d: Mudanças necessárias",
            "Veredito \ufe59final\ufe5a: Mudanças necessárias",
            "Veredito \uff08final\uff09: Mudanças necessárias",
            "Veredito \uff3bfinal\uff3d: Mudanças necessárias",
            "Veredito \u27c5final\u27c6: Mudanças necessárias",
            "Veredito \u208dfinal\u208e: Mudanças necessárias",
            "Veredito final ~revisado: Mudanças necessárias",
            "Veredito final \u00b6revisado: Mudanças necessárias",
            "Veredito final \u2605revisado: Mudanças necessárias",
            "Veredito final \u00aerevisado: Mudanças necessárias",
            "Veredito final \u2122revisado: Mudanças necessárias",
            "Veredito final \u00b1revisado: Mudanças necessárias",
            "Veredito final \u2264revisado: Mudanças necessárias",
            "Veredito final \u221erevisado: Mudanças necessárias",
            "Veredito final \u2211revisado: Mudanças necessárias",
            "Veredito final \u0394revisado: Mudanças necessárias",
            "Veredito final Mudanças necessárias",
        ):
            with self.subTest(corpo=corpo), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d,
                    checks=CHECKS_OK,
                    labels=[],
                    comments=[aprovado, _comentario_corpo(corpo)],
                )
                r = _rodar(d)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())
        # Sem sobrebloquear prosa nem bloqueio só de HEAD antiga.
        for corpo in (
            "O veredito anterior foi discutido e o plano segue.",
            "Veredito final do revisor independente: "
            "Mudanças necessárias (HEAD `0000000`)",
            "Veredito final, Mudanças necessárias (HEAD `0000000`)",
            "Veredito final? O plano segue sem bloqueio.",
            "Veredito final / o plano segue sem bloqueio.",
            "Veredito final • o plano segue.",
            "Veredito final ^ o plano segue.",
            "Veredito final *destaque* do plano segue.",
            "Veredito 〈final〉 o plano segue sem bloqueio.",
            "Veredito final ( o plano segue.",
            "Veredito final \u203a o plano segue.",
            "Veredito final \u00a6 o plano segue sem bloqueio.",
            "Veredito final \uff1d o plano segue sem bloqueio.",
            "Veredito final \u2212 o plano segue sem bloqueio.",
            "Veredito final \u25cf o plano segue.",
            "Veredito \u29d8final\u29d9 o plano segue sem bloqueio.",
            "Veredito " + "palavra " * 600 + "o plano segue sem bloqueio.",
        ):
            with self.subTest(corpo=corpo), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d,
                    checks=CHECKS_OK,
                    labels=[],
                    comments=[aprovado, _comentario_corpo(corpo)],
                )
                r = _rodar(d)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertTrue((d / "merged").exists())

    def test_etiqueta_fullwidth_tab_e_sufixo_exige_aval(self) -> None:
        # Follow-up do PR #746: etiqueta fullwidth, com tab/quebra ou
        # sufixo depois da frase não exigia o aval delegado.
        for etiqueta in (
            "\uff50\uff52\uff45\uff43\uff49\uff53\uff41 "
            "\uff44\uff4f \uff53\uff41\uff4d\uff55\uff45\uff4c",
            "precisa\tdo Samuel",
            "precisa\ndo Samuel",
            "precisa do Samuel (urgente)",
            # Correção do revisor do PR #752: prefixo antes da frase
            # também não dispensa o aval.
            "urgente: precisa do Samuel",
            # Follow-up da revisão do PR #752: pontuação/barra/
            # travessão entre as palavras, prefixo/sufixo com barra e
            # letras math-bold/circled também exigem o aval.
            "precisa.do.Samuel",
            "precisa/do/Samuel",
            "precisa—do—Samuel",
            "x/precisa do Samuel",
            "precisa do Samuel/urgente",
            "\U0001d429\U0001d42b\U0001d41e\U0001d41c\U0001d422"
            "\U0001d42c\U0001d41a \U0001d41d\U0001d428 "
            "\U0001d412\U0001d41a\U0001d426\U0001d42e\U0001d41e"
            "\U0001d425",
            "\u24df\u24e1\u24d4\u24d2\u24d8\u24e2\u24d0 "
            "\u24d3\u24de \u24e2\u24d0\u24dc\u24e4\u24d4\u24db",
            # Correção do revisor do PR #763: outros estilos Unicode
            # (math-italic, sans, monospace, double-struck, fraktur e
            # parenthesized) também exigem o aval.
            "\U0001d45d\U0001d45f\U0001d452\U0001d450\U0001d456\U0001d460\U0001d44e \U0001d451\U0001d45c \U0001d460\U0001d44e\U0001d45a\U0001d462\U0001d452\U0001d459",
            "\U0001d5c9\U0001d5cb\U0001d5be\U0001d5bc\U0001d5c2\U0001d5cc\U0001d5ba \U0001d5bd\U0001d5c8 \U0001d5cc\U0001d5ba\U0001d5c6\U0001d5ce\U0001d5be\U0001d5c5",
            "\U0001d699\U0001d69b\U0001d68e\U0001d68c\U0001d692\U0001d69c\U0001d68a \U0001d68d\U0001d698 \U0001d69c\U0001d68a\U0001d696\U0001d69e\U0001d68e\U0001d695",
            "\U0001d561\U0001d563\U0001d556\U0001d554\U0001d55a\U0001d564\U0001d552 \U0001d555\U0001d560 \U0001d564\U0001d552\U0001d55e\U0001d566\U0001d556\U0001d55d",
            "\U0001d52d\U0001d52f\U0001d522\U0001d520\U0001d526\U0001d530\U0001d51e \U0001d521\U0001d52c \U0001d530\U0001d51e\U0001d52a\U0001d532\U0001d522\U0001d529",
            "\U000024ab\U000024ad\U000024a0\U0000249e\U000024a4\U000024ae\U0000249c \U0000249f\U000024aa \U000024ae\U0000249c\U000024a8\U000024b0\U000024a0\U000024a7",
            # Continuação da revisão do PR #763: etiqueta em small
            # caps, sobrescrito/modificador e indicador regional
            # também exige o aval.
            "ᴘʀᴇᴄɪꜱᴀ ᴅ\u1d0f ꜱᴀᴍᴜᴇʟ",
            "ᵖʳᵉᶜⁱˢᵃ ᵈᵒ ˢᵃᵐᵘᵉˡ",
            "\U0001f1f5\U0001f1f7\U0001f1ea\U0001f1e8\U0001f1ee"
            "\U0001f1f8\U0001f1e6 \U0001f1e9\U0001f1f4 "
            "\U0001f1f8\U0001f1e6\U0001f1f2\U0001f1fa\U0001f1ea"
            "\U0001f1f1",
            # Revisao rodada 05:20: etiqueta subscrita tambem exige.
            "\u209a\u1d63\u2091\u1d9c\u2071\u02e2\u1d43 \u1d48\u1d52 "
            "\u02e2\u1d43\u1d50\u1d58\u2091\u029f",
            # Revisao rodada 06:50: homoglifo cirilico/grego/
            # armenio/IPA na etiqueta tambem exige o aval.
            "pre\u0441isa do Samuel",
            "\u0440recisa do Samuel",
            "preci\u0455a do Samuel",
            "prec\u0456sa do Samuel",
            "precisa \u0501o Samuel",
            "precisa do Sa\u043cuel",
            "precisa do Sam\u0443el",
            "precisa do Samue\u04bb",
            "\u03c1recisa do Samuel",
            "prec\u03b9sa do Samuel",
            "precisa do Sa\u03bcuel",
            "precisa do Sam\u03c5el",
            "preci\u057da do Samuel",
            "prec\u056bsa do Samuel",
            "precisa do Sa\u0574uel",
            "\u057arecisa do Samuel",
            "\u01a5\u027e\u025b\u0255\u026a\u0282\u0251 do Samuel",
            # Revisao rodada 07:20: homoglifo copta/schwa/sigma
            # lunate/cherokee/lisu na etiqueta tambem exige o aval
            # (escapes Unicode, RUF001/RUF003).
            "\u2ca1recisa do Samuel",
            "p\u2ca3ecisa do Samuel",
            "pr\u2c89cisa do Samuel",
            "pre\u2ca5isa do Samuel",
            "prec\u2c93sa do Samuel",
            "preci\u2c8ba do Samuel",
            "precis\u2c81 do Samuel",
            "precisa \u2c87o Samuel",
            "precisa d\u2c9f Samuel",
            "precisa do \u2c8bamuel",
            "precisa do Sa\u2c99uel",
            "precisa do Sam\u2ca9el",
            "precisa do Samu\u2c89l",
            "precisa do Samue\u2c97",
            "precisa do Samu\u0259l",
            "preci\u03f2a do Samuel",
            "precisa do S\u13aamuel",
            "\ua4d1recisa do Samuel",
            "pre\ua4daisa do Samuel",
            "precisa do \ua4e2amuel",
            "precisa do Samu\ua4f0l",
            # Revisao rodada 08:05: homoglifo maiusculo cirilico/
            # grego/armenio, marca envolvente combinante e variantes
            # latinas/gregas/cirilicas na etiqueta tambem exige o
            # aval (escapes Unicode, RUF001/RUF003).
            "\u0420recisa do Samuel",
            "p\u0413ecisa do Samuel",
            "pr\u0415cisa do Samuel",
            "pre\u0421isa do Samuel",
            "prec\u0406sa do Samuel",
            "preci\u0405a do Samuel",
            "precis\u0410 do Samuel",
            "precisa \u0500o Samuel",
            "precisa d\u041e Samuel",
            "precisa do S\u0410\u041cuel",
            "precisa do Sam\u0423el",
            "precisa do Samue\u041b",
            "\u03a1recisa do Samuel",
            "pr\u0395cisa do Samuel",
            "prec\u0399sa do Samuel",
            "precis\u0391 do Samuel",
            "precisa d\u039f Samuel",
            "precisa do S\u0391\u039cuel",
            "precisa do Sam\u03a5el",
            "\u054arecisa do Samuel",
            "p\u054cecisa do Samuel",
            "pr\u0535cisa do Samuel",
            "prec\u053bsa do Samuel",
            "preci\u054da do Samuel",
            "precis\u0531 do Samuel",
            "precisa \u0534o Samuel",
            "precisa d\u0555 Samuel",
            "precisa do Sa\u0544uel",
            "precisa do Sam\u0552el",
            "precisa do Samue\u053c",
            "prec\u0131sa do Samuel",
            "preci\u017fa do Samuel",
            "preci\u03c2a do Samuel",
            "p\u0433ecisa do Samuel",
            "pr\u0454cisa do Samuel",
            "precisa \u0111o Samuel",
            "precisa d\u00f8 Samuel",
            "precisa do Samue\u0142",
            "precis\uab7a do Samuel",
            "p\u20ddrecisa do Samuel",
            "p\u20derecisa do Samuel",
            "precisa do Samue\u20e3l",
            # Revisao rodada 09:50: modificador maiusculo, numeral
            # romano, script/letterlike, IPA, cirilico estendido,
            # armenio vo, cherokee, ligadura e invisivel/combinante
            # novo na etiqueta tambem exige o aval (escapes Unicode).
            "\u1d3erecisa do Samuel",
            "p\u1d3fecisa do Samuel",
            "pr\u1d31cisa do Samuel",
            "prec\u1d35sa do Samuel",
            "precis\u1d2c do Samuel",
            "precisa \u1d30o Samuel",
            "precisa d\u1d3c Samuel",
            "precisa do Sa\u1d39uel",
            "precisa do Sam\u1d41el",
            "precisa do Samue\u1d38",
            "pre\u217disa do Samuel",
            "prec\u2170sa do Samuel",
            "precisa \u217eo Samuel",
            "precisa do Sa\u216fue\u216c",
            "pr\u212fcisa do Samuel",
            "precisa d\u2134 Samuel",
            "precisa do Sa\u2133uel",
            "precisa do Samue\u2113",
            "precis\u212b do Samuel",
            "precisa d\u2126 Samuel",
            "preci\u0283a do Samuel",
            "precisa do Sa\u026fuel",
            "precis\u028c do Samuel",
            "precisa d\u04e9 Samuel",
            "pr\u04d9cisa do Samuel",
            "prec\u04c0sa do Samuel",
            "precisa do Sam\u04aeel",
            "precisa do Samue\u04c5",
            "precisa do Sa\u04cduel",
            "pre\u04b7isa do Samuel",
            "precisa d\u0578 Samuel",
            "pr\u13a1cisa do Samuel",
            "prec\u13a2sa do Samuel",
            "precisa d\u13a3 Samuel",
            "precisa do Sam\u13a4el",
            "preci\u13cda do Samuel",
            "precisa do Sa\u13b9uel",
            "precis\uab70 do Samuel",
            "preci\u00dfa do Samuel",
            "precisa d\u0153 Samuel",
            "precis\u00e6 do Samuel",
            "precis\U000e0100a do Samuel",
            "precis\U000e0000a do Samuel",
            "precis\u180ba do Samuel",
            "precis\u1dc4a do Samuel",
            "precis\u0483a do Samuel",
            "precis\u05b0a do Samuel",
            "precis\u064ba do Samuel",
            "precis\u0902a do Samuel",
            "precis\ufff9a do Samuel",
            "precis\ufffca do Samuel",
            "precis\U0001bca0a do Samuel",
            "precis\U0001d173a do Samuel",
            "\u03f1recisa do Samuel",
            # Revisao rodada 12:05: homoglifo latino/IPA restante
            # na etiqueta tambem exige o aval (escapes Unicode).
            "\ua7fcrecisa do Samuel",
            "\u2c63recisa do Samuel",
            "p\u027decisa do Samuel",
            "p\u1d1aecisa do Samuel",
            "pr\u0247cisa do Samuel",
            "pr\uab32cisa do Samuel",
            "pre\u0254isa do Samuel",
            "pre\u0188isa do Samuel",
            "prec\u0269sa do Samuel",
            "preci\uab9da do Samuel",
            "precis\u0252 do Samuel",
            "precisa \u0257o Samuel",
            "precisa d\u0275 Samuel",
            "precisa do Sa\u1dacuel",
            "precisa do Sam\u0289el",
            "precisa do Samue\u026c",
            # Revisao rodada 13:50: digito/simbolo como letra e
            # homoglifo restante na etiqueta tambem exige o aval
            # (escapes Unicode, RUF001/RUF003).
            "precisa d0 Samuel",
            "prec1sa do Samuel",
            "pr3cisa do Samuel",
            "preci5a do Samuel",
            "precisa do S@muel",
            "precisa do Samue1",
            "precisa d\u00ba Samuel",
            "precisa d\u00b0 Samuel",
            "precisa do Samue|",
            "x|precisa do Samuel",
            "@precisa do Samuel",
            "precisa do Samu\u03f5l",
            "prec\u0457sa do Samuel",
            "p\u027cecisa do Samuel",
            "pre\u03f2isa do Samuel",
            "precisa do Samue\u04c0",
            "precisa \u0256o Samuel",
            "precisa do Sa\u0271uel",
            "prec\u2139sa do Samuel",
        ):
            with self.subTest(etiqueta=etiqueta), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d,
                    checks=CHECKS_OK,
                    labels=[etiqueta],
                    comments=[_comentario("Aprovado")],
                )
                r = _rodar(d)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())
                self.assertIn("aval do Samuel delegado", r.stderr)
        # Etiqueta distinta não vira sensível.
        for etiqueta in (
            "precisa do Samuelzinho",
            "não precisa do Samuel",
            "urgente: não precisa do Samuel",
            "não-precisa do Samuel",
            "imprecisa do Samuel",
            "não " + "\U0001d45d\U0001d45f\U0001d452\U0001d450\U0001d456\U0001d460\U0001d44e \U0001d451\U0001d45c \U0001d460\U0001d44e\U0001d45a\U0001d462\U0001d452\U0001d459",
            "ɴᴀ̃\u1d0f ᴘʀᴇᴄɪꜱᴀ ᴅ\u1d0f ꜱᴀᴍᴜᴇʟ",
            "ⁿᵃᵒ ᵖʳᵉᶜⁱˢᵃ ᵈᵒ ˢᵃᵐᵘᵉˡ",
            "ᴘʀᴇᴄɪꜱᴀ ᴅ\u1d0f ꜱᴀᴍᴜᴇʟᴢɪɴʜ\u1d0f",
            "n\u0430o pre\u0441isa do Samuel",
            "nao \u2ca1recisa do Samuel",
            "nao \u0420recisa do Samuel",
            "nao p\u20ddrecisa do Samuel",
            "\u0420recisa do Samuelzinho",
            "nao \u1d3erecisa do Samuel",
            "\u014bao precisa do Samuel",
            "nao precis\U000e0100a do Samuel",
            "\u1d3erecisa do Samuelzinho",
            "nao \ua7fcrecisa do Samuel",
            "\ua7fcrecisa do Samuelzinho",
            "n\u00e3o precisa d0 Samuel",
            "n\u00e3o prec1sa do Samuel",
            "precisa do samuel2",
            "precisa do Samue1zinho",
        ):
            with self.subTest(etiqueta=etiqueta), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d,
                    checks=CHECKS_OK,
                    labels=[etiqueta],
                    comments=[_comentario("Aprovado")],
                )
                r = _rodar(d)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertTrue((d / "merged").exists())

    def test_revisao_763_watchdog_2035_valor_e_etiqueta_restantes(self) -> None:
        # Revisao watchdog 20:35: valor de bloqueio fora da lista
        # (sem cedilha, sinonimo, substantivo, feminino/plural,
        # ingles) com separador fraco ou sem separador escondia o
        # bloqueio atras de aprovacao anterior; etiqueta com
        # sigma/weierstrass/estimated/armenio restante/mtavruli
        # dispensava o aval. Fecha no mesmo portao fail-closed sem
        # sobrebloquear prosa nem etiqueta distinta negada.
        aprovado = _comentario("Aprovado", tempo="2026-12-17T02:00:00Z")
        for corpo in (
            "Veredito? Mudancas necessarias",
            "Veredito (final) Mudancas necessarias",
            "Veredito? Mudan\u00e7a necess\u00e1ria",
            "Veredito? Rejeitado",
            "Veredito? Indeferido",
            "Veredito? Desaprovado",
            "Veredito? Vetado",
            "Veredito? Changes requested",
            "Veredito? Reprova\u00e7\u00e3o",
            "Veredito? Bloqueio",
            "Veredito? Negativa",
            "Veredito? Recusa",
            "Veredito? Pend\u00eancia",
            "Veredito? Corre\u00e7\u00f5es necess\u00e1rias",
            "Veredito? Aguardando corre\u00e7\u00f5es",
            "Veredito? Suspenso",
            "Veredito? Impedido",
            "Veredito? Reprovada",
            "Veredito? Bloqueada",
            "Veredito? Aprovada",
            "Veredito? Reprovados",
            "Veredito? N\u00e3o aprovada",
        ):
            with self.subTest(corpo=corpo), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d, checks=CHECKS_OK, labels=[],
                    comments=[aprovado, _comentario_corpo(corpo)],
                )
                r = _rodar(d)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())
        for corpo in (
            "O veredito anterior foi discutido na reuni\u00e3o de ontem.",
            "O veredito final sai amanh\u00e3 depois do CI.",
            "Qual foi o veredito da rodada passada?",
        ):
            with self.subTest(corpo=corpo), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d, checks=CHECKS_OK, labels=[],
                    comments=[aprovado, _comentario_corpo(corpo)],
                )
                r = _rodar(d)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertTrue((d / "merged").exists())
        for etiqueta in (
            "preci\u03c3a do Samuel",
            "preci\u03a3a do Samuel",
            "\u2118recisa do Samuel",
            "pr\u212ecisa do Samuel",
            "precisa do Sam\u0582el",
            "\u0583recisa do Samuel",
            "\u0553recisa do Samuel",
            "\u1c9erecisa do Samuel",
            "preci\u1ca1a do Samuel",
            "precisa do \u1ca1amuel",
            "precisa do Samu\u1c94l",
        ):
            with self.subTest(etiqueta=etiqueta), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d, checks=CHECKS_OK, labels=[etiqueta],
                    comments=[_comentario("Aprovado")],
                )
                r = _rodar(d)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())
                self.assertIn("aval do Samuel delegado", r.stderr)
        for etiqueta in (
            "\u03bdao precisa do Samuel",
            "\u1c9cao precisa do Samuel",
            "n\u00e3o preci\u03c3a do Samuel",
            "preci\u03c3a do Samuelzinho",
        ):
            with self.subTest(etiqueta=etiqueta), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d, checks=CHECKS_OK, labels=[etiqueta],
                    comments=[_comentario("Aprovado")],
                )
                r = _rodar(d)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertTrue((d / "merged").exists())


    def test_revisao_763_watchdog_2105_valor_e_etiqueta_restantes(self) -> None:
        # Revisao watchdog 21:05: valor de bloqueio em ingles ou
        # substantivo restante com separador fraco ou sem separador
        # escondia o bloqueio atras de aprovacao anterior; etiqueta
        # com digito/simbolo inicial ou final e homoglifo restante
        # dispensava o aval. Fecha no mesmo portao fail-closed sem
        # sobrebloquear prosa nem etiqueta distinta negada.
        aprovado = _comentario("Aprovado", tempo="2026-12-17T02:00:00Z")
        for corpo in (
            "Veredito? Rejected",
            "Veredito? Blocked",
            "Veredito? Denied",
            "Veredito? Refused",
            "Veredito? Declined",
            "Veredito? Disapproved",
            "Veredito? Vetoed",
            "Veredito? Failed",
            "Veredito? Pending",
            "Veredito? Not approved",
            "Veredito? On hold",
            "Veredito? Hold",
            "Veredito Rejected",
            "Veredito (final) Blocked",
            "Veredito? Rejei\u00e7\u00e3o",
            "Veredito? Indeferimento",
            "Veredito? Desaprova\u00e7\u00e3o",
            "Veredito? Veto",
            "Veredito? Suspens\u00e3o",
            "Veredito? Impedimento",
            "Veredito? Obje\u00e7\u00e3o",
            "Veredito? Ressalvas",
            "Veredito? Em espera",
            "Veredito? Segurar",
        ):
            with self.subTest(corpo=corpo), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d, checks=CHECKS_OK, labels=[],
                    comments=[aprovado, _comentario_corpo(corpo)],
                )
                r = _rodar(d)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())
        for corpo in (
            "O veredito anterior foi discutido na reuni\u00e3o de ontem.",
            "Qual foi o veredito da rodada passada?",
        ):
            with self.subTest(corpo=corpo), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d, checks=CHECKS_OK, labels=[],
                    comments=[aprovado, _comentario_corpo(corpo)],
                )
                r = _rodar(d)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertTrue((d / "merged").exists())
        for etiqueta in (
            "precisa do 5amuel",
            "precisa do $amuel",
            "precisa do Samue!",
            "p\u0580ecisa do Samuel",
            "precisa do Samue\ua781",
            "precisa do Samue\ua7b0",
            "preci\ua7a9a do Samuel",
            "prec\u0475sa do Samuel",
            "precisa do Sam\ua64bel",
        ):
            with self.subTest(etiqueta=etiqueta), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d, checks=CHECKS_OK, labels=[etiqueta],
                    comments=[_comentario("Aprovado")],
                )
                r = _rodar(d)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())
                self.assertIn("aval do Samuel delegado", r.stderr)
        for etiqueta in (
            "n\u00e3o precisa do 5amuel",
            "precisa do 5amuelzinho",
            "n\u00e3o preci\ua7a9a do Samuel",
            "precisa do $amuelzinho",
            "n\u00e3o precisa do Samue!",
        ):
            with self.subTest(etiqueta=etiqueta), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d, checks=CHECKS_OK, labels=[etiqueta],
                    comments=[_comentario("Aprovado")],
                )
                r = _rodar(d)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertTrue((d / "merged").exists())


    def test_revisao_763_watchdog_2135_etiqueta_excedente(self) -> None:
        # Revisao watchdog 21:35: o CI da HEAD despachada falhou so em
        # "precisa do Samuel!" -- a normalizacao trocava o "!" final
        # por "l" (Samuell) e a etiqueta escapava do padrao. Mesmo
        # mecanismo: digito/simbolo como letra ou excedente curto
        # apos palavra completa da etiqueta e "!" interno dispensavam
        # o aval. Fecha no mesmo portao fail-closed sem sobrebloquear
        # etiqueta distinta (sufixo numerico comum) nem negacao.
        for etiqueta in (
            "precisa do Samuel!",
            "precisa do Samuel1",
            "precisa do Samuel0",
            "precisa do Samuel|",
            "precisa do Samuel\u00ba",
            "prec!sa do Samuel",
            "precisa1 do Samuel",
            "precisa doo Samuel",
            "precisa do Samuell",
            "precisa do $amuel!",
            "precisa do 5amuel1",
        ):
            with self.subTest(etiqueta=etiqueta), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d, checks=CHECKS_OK, labels=[etiqueta],
                    comments=[_comentario("Aprovado")],
                )
                r = _rodar(d)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())
                self.assertIn("aval do Samuel delegado", r.stderr)
        for etiqueta in (
            "n\u00e3o precisa do Samuel!",
            "n\u00e3o precisa do Samuel1",
            "n\u00e3o prec!sa do Samuel",
            "precisa do Samuelzinho",
            "precisa do Samuelzinho!",
            "precisamente do Samuel",
            "precisa do samuel2",
        ):
            with self.subTest(etiqueta=etiqueta), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d, checks=CHECKS_OK, labels=[etiqueta],
                    comments=[_comentario("Aprovado")],
                )
                r = _rodar(d)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertTrue((d / "merged").exists())


    def test_revisao_763_watchdog_2220_etiqueta_letra_duplicada(self) -> None:
        # Revisao watchdog 22:20: letra duplicada dentro da palavra da
        # etiqueta (precisaa, Samueel, Samuelll) dispensava o aval,
        # mesmo mecanismo do excedente de homoglifo. A normalizacao
        # colapsa letras repetidas; etiqueta distinta e negacao seguem
        # liberando.
        for etiqueta in (
            "precisaa do Samuel",
            "preecisa do Samuel",
            "precissaa do Samuel",
            "precisa dooo Samuel",
            "precisa do Samueel",
            "precisa do Samuelll",
        ):
            with self.subTest(etiqueta=etiqueta), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d, checks=CHECKS_OK, labels=[etiqueta],
                    comments=[_comentario("Aprovado")],
                )
                r = _rodar(d)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())
                self.assertIn("aval do Samuel delegado", r.stderr)
        for etiqueta in (
            "n\u00e3o precisaa do Samuel",
            "n\u00e3o precisa do Samueel",
            "precisa do Samuelzinho",
            "precisamente do Samuel",
            "precisa do samuel2",
        ):
            with self.subTest(etiqueta=etiqueta), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d, checks=CHECKS_OK, labels=[etiqueta],
                    comments=[_comentario("Aprovado")],
                )
                r = _rodar(d)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertTrue((d / "merged").exists())


    def test_revisao_763_watchdog_2250_etiqueta_preposicao_e_interposto(self) -> None:
        # Revisao watchdog 22:50: etiqueta semanticamente identica
        # com preposicao variante/omitida, adverbio ou titulo
        # interposto, "needs Samuel" e omissao de letra dispensava
        # o aval delegado. Fecha no mesmo portao fail-closed,
        # espelhado na negacao, sem sobrebloquear etiqueta distinta.
        for etiqueta in (
            "precisa de Samuel",
            "precisa Samuel",
            "precisa muito do Samuel",
            "precisa urgentemente do Samuel",
            "precisa ja do Samuel",
            "precisa do sr Samuel",
            "precisa de senhor Samuel",
            "needs Samuel",
            "need Samuel",
            "precsa do Samuel",
            "precisa do Samul",
        ):
            with self.subTest(etiqueta=etiqueta), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d, checks=CHECKS_OK, labels=[etiqueta],
                    comments=[_comentario("Aprovado")],
                )
                r = _rodar(d)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())
                self.assertIn("aval do Samuel delegado", r.stderr)
        for etiqueta in (
            "n\u00e3o precisa de Samuel",
            "n\u00e3o precisa muito do Samuel",
            "precisa de Samuelzinho",
            "precisa muito do Samuelzinho",
            "needs Samuelzinho",
            "precisa de Maria",
            "precisamente do Samuel",
        ):
            with self.subTest(etiqueta=etiqueta), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d, checks=CHECKS_OK, labels=[etiqueta],
                    comments=[_comentario("Aprovado")],
                )
                r = _rodar(d)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertTrue((d / "merged").exists())


    def test_revisao_763_watchdog_2320_etiqueta_4_apelido_e_valor_restante(self) -> None:
        # Revisao watchdog 23:20: etiqueta com 4 como A e apelido
        # Sam/Samu dispensava o aval delegado, e valor de bloqueio
        # restante com separador fraco ficava escondido atras de
        # aprovacao anterior. Fecha no mesmo portao fail-closed,
        # espelhado na negacao, sem sobrebloquear distinta nem prosa.
        for etiqueta in (
            "precisa do S4muel",
            "precisa do 54muel",
            "precisa d4 Samuel",
            "precisa do Sam",
            "precisa do Samu",
            "needs Sam",
        ):
            with self.subTest(etiqueta=etiqueta), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d, checks=CHECKS_OK, labels=[etiqueta],
                    comments=[_comentario("Aprovado")],
                )
                r = _rodar(d)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())
                self.assertIn("aval do Samuel delegado", r.stderr)
        for etiqueta in (
            "n\u00e3o precisa do Sam",
            "n\u00e3o precisa do S4muel",
            "precisa do Samira",
            "precisa do Sandra",
            "precisa do Samuca",
            "precisa do Samuelzinho",
        ):
            with self.subTest(etiqueta=etiqueta), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d, checks=CHECKS_OK, labels=[etiqueta],
                    comments=[_comentario("Aprovado")],
                )
                r = _rodar(d)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertTrue((d / "merged").exists())
        for valor in (
            "barrado", "travado", "congelado", "cancelado",
            "devolvido", "aguardar", "segura", "n\u00e3o mesclar",
            "do not merge", "not ready", "ajustes necess\u00e1rios",
        ):
            with self.subTest(valor=valor), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d, checks=CHECKS_OK, labels=[],
                    comments=[
                        _comentario("Aprovado"),
                        _comentario_corpo(f"Veredito? {valor}"),
                    ],
                )
                r = _rodar(d)
                self.assertNotEqual(r.returncode, 0, r.stderr)
                self.assertFalse((d / "merged").exists())
        for corpo in (
            "Veredito? Aprovado",
            "Veredito? o relat\u00f3rio foi publicado ontem",
            "Veredito? conferir o CI amanh\u00e3",
        ):
            with self.subTest(corpo=corpo), tempfile.TemporaryDirectory() as tmp:
                d = Path(tmp)
                _gh_stub(
                    d, checks=CHECKS_OK, labels=[],
                    comments=[
                        _comentario("Aprovado"),
                        _comentario_corpo(corpo),
                    ],
                )
                r = _rodar(d)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertTrue((d / "merged").exists())


if __name__ == "__main__":
    unittest.main()
