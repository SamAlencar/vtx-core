import contextlib
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
import zlib
from datetime import UTC, datetime, timedelta
from pathlib import Path
from unittest.mock import patch

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "scripts"))

from backup import (
    PoliticaRetencao,
    Repositorio,
    aplicar_retencao,
    espelhar,
    gravar_relatorio,
    ler_manifesto,
    main,
    selecionar_retencao,
    verificar_saude,
)


def git(comando: list[str], cwd: Path | None = None) -> str:
    return subprocess.run(
        ["git", *comando], cwd=cwd, check=True, text=True, capture_output=True,
    ).stdout.strip()


def criar_origem(raiz: Path) -> tuple[Path, Path]:
    remoto = raiz / "origem.git"
    trabalho = raiz / "trabalho"
    git(["init", "--bare", str(remoto)])
    git(["init", str(trabalho)])
    git(["config", "user.name", "Teste"], cwd=trabalho)
    git(["config", "user.email", "teste@example.invalid"], cwd=trabalho)
    (trabalho / "arquivo.txt").write_text("conteudo inicial\n", encoding="utf-8")
    git(["add", "arquivo.txt"], cwd=trabalho)
    git(["commit", "-m", "inicial"], cwd=trabalho)
    git(["branch", "-M", "main"], cwd=trabalho)
    git(["tag", "v1.0"], cwd=trabalho)
    git(["remote", "add", "origin", str(remoto)], cwd=trabalho)
    git(["push", "-u", "origin", "main", "--tags"], cwd=trabalho)
    return remoto, trabalho



def bundle_sintetico(
    conteudo: bytes = b"conteudo sintetico\n", *, filho_do_sintetico: bool = False,
) -> bytes:
    """Bundle Git real mínimo (commit+tree+blob) montado só com sintético:
    fixture saudável precisa restaurar de verdade, não só começar com PACK."""
    def objeto(tipo: bytes, dados: bytes) -> tuple[bytes, bytes]:
        sha = hashlib.sha1(tipo + b" " + str(len(dados)).encode() + b"\x00" + dados)
        return sha.digest(), dados

    blob_sha, blob = objeto(b"blob", conteudo)
    tree_sha, tree = objeto(b"tree", b"100644 arquivo.txt\x00" + blob_sha)
    commit_sha, commit = objeto(
        b"commit",
        b"tree " + tree_sha.hex().encode() + b"\n"
        b"author Teste <teste@example.invalid> 0 +0000\n"
        b"committer Teste <teste@example.invalid> 0 +0000\n\ninicial\n",
    )
    objetos = [(1, commit), (2, tree), (3, blob)]
    if filho_do_sintetico:
        # Fork plantado: compartilha o commit sintético real como pai,
        # mas a história alcançável tem commit fora da referência.
        pai_sha, pai = objeto(
            b"commit",
            b"tree " + tree_sha.hex().encode() + b"\n"
            b"author Teste <teste@example.invalid> 0 +0000\n"
            b"committer Teste <teste@example.invalid> 0 +0000\n\ninicial\n",
        )
        filho_sha, filho = objeto(
            b"commit",
            b"tree " + tree_sha.hex().encode() + b"\n"
            b"parent " + pai_sha.hex().encode() + b"\n"
            b"author Teste <teste@example.invalid> 0 +0000\n"
            b"committer Teste <teste@example.invalid> 0 +0000\n\nfork\n",
        )
        # pai é o commit padrão (mesma tree/conteúdo): objetos já o têm.
        assert pai == commit
        commit_sha = filho_sha
        objetos = [(1, filho), *objetos]
    pack = b"PACK" + (2).to_bytes(4, "big") + len(objetos).to_bytes(4, "big")
    for tipo, dados in objetos:
        tamanho = len(dados)
        cabecalho = bytes([(tipo << 4) | (tamanho & 0x0F)])
        tamanho >>= 4
        while tamanho:
            cabecalho = bytes([cabecalho[0] | 0x80]) + cabecalho[1:]
            cabecalho += bytes([tamanho & 0x7F])
            tamanho >>= 7
        pack += cabecalho + zlib.compress(dados)
    pack += hashlib.sha1(pack).digest()
    ref = commit_sha.hex().encode()
    return (
        b"# v2 git bundle\n" + ref + b" refs/heads/main\n"
        + ref + b" HEAD\n\n" + pack
    )


class TestBackup(unittest.TestCase):
    def test_cria_snapshot_bundle_e_valida_restauracao(self):
        with tempfile.TemporaryDirectory() as temporario:
            raiz = Path(temporario)
            remoto, _ = criar_origem(raiz)
            destino = raiz / "backups"
            destino.mkdir()
            resultado = espelhar(Repositorio("teste", str(remoto)), destino)
            self.assertEqual(resultado["restauracao"], "validada")
            self.assertEqual(resultado["integridade"], "git-fsck-e-bundle-verify-ok")
            self.assertEqual(resultado["refs"], 2)
            self.assertGreater(resultado["bundle_bytes"], 0)
            bundle = destino / str(resultado["snapshot"])
            self.assertEqual(
                resultado["bundle_sha256"],
                hashlib.sha256(bundle.read_bytes()).hexdigest(),
            )
            self.assertIsNotNone(resultado["ultimo_dado_recuperavel_em"])
            self.assertGreaterEqual(resultado["rpo_observado_segundos"], 0)
            self.assertGreaterEqual(resultado["rto_observado_segundos"], 0)
            self.assertTrue((destino / "teste.git" / "HEAD").exists())
            self.assertTrue((destino / str(resultado["snapshot"])).is_file())

    def test_rpo_usa_data_committer_conhecida_e_formula_do_snapshot(self):
        data_committer = "2026-12-01T00:00:00+00:00"
        with tempfile.TemporaryDirectory() as temporario:
            raiz = Path(temporario)
            with patch.dict(os.environ, {"GIT_COMMITTER_DATE": data_committer}):
                remoto, _ = criar_origem(raiz)
            destino = raiz / "backups"
            destino.mkdir()
            resultado = espelhar(Repositorio("teste", str(remoto)), destino)

            snapshot_em = datetime.fromisoformat(str(resultado["snapshot_em"]))
            ultimo_commit = datetime.fromisoformat(str(resultado["ultimo_dado_recuperavel_em"]))
            self.assertEqual(ultimo_commit, datetime.fromisoformat(data_committer))
            rpo_esperado = round((snapshot_em - ultimo_commit).total_seconds(), 3)
            self.assertAlmostEqual(
                float(resultado["rpo_observado_segundos"]),
                rpo_esperado,
                delta=0.001,
            )

    def test_manifesto_rejeita_nome_duplicado_url_invalida_e_credenciais(self):
        casos = [
            ("repo https://github.com/org/repo.git\nrepo https://github.com/org/outro.git\n", "duplicado"),
            ("repo https://\n", "URL"),
            ("repo https://usuario:segredo@github.com/org/repo.git\n", "credenciais"),
            ("repo https://github.com/org/repo.git?token=segredo\n", "Parâmetros"),
        ]
        with tempfile.TemporaryDirectory() as temporario:
            manifesto = Path(temporario) / "repos.txt"
            for conteudo, mensagem in casos:
                manifesto.write_text(conteudo, encoding="utf-8")
                with self.subTest(mensagem=mensagem), self.assertRaisesRegex(ValueError, mensagem):
                    ler_manifesto(manifesto)

    def test_recusa_destino_existente_que_nao_e_git(self):
        with tempfile.TemporaryDirectory() as temporario:
            raiz = Path(temporario)
            remoto, _ = criar_origem(raiz)
            destino = raiz / "backups"
            destino.mkdir()
            (destino / "teste.git").mkdir()
            with self.assertRaisesRegex(RuntimeError, "não é um repositório"):
                espelhar(Repositorio("teste", str(remoto)), destino)

    def test_recusa_url_de_origem_divergente(self):
        with tempfile.TemporaryDirectory() as temporario:
            raiz = Path(temporario)
            remoto, _ = criar_origem(raiz)
            destino = raiz / "backups"
            espelhar(Repositorio("teste", str(remoto)), destino)
            with self.assertRaisesRegex(RuntimeError, "diverge"):
                espelhar(Repositorio("teste", str(raiz / "outra.git")), destino)

    def test_segunda_execucao_atualiza_sem_prune_e_preserva_snapshots(self):
        with tempfile.TemporaryDirectory() as temporario:
            raiz = Path(temporario)
            remoto, trabalho = criar_origem(raiz)
            destino = raiz / "backups"
            primeiro = espelhar(Repositorio("teste", str(remoto)), destino)
            (trabalho / "arquivo.txt").write_text("conteudo novo\n", encoding="utf-8")
            git(["commit", "-am", "segundo"], cwd=trabalho)
            git(["push", "origin", "main"], cwd=trabalho)
            segundo = espelhar(Repositorio("teste", str(remoto)), destino)
            self.assertNotEqual(primeiro["snapshot"], segundo["snapshot"])
            self.assertTrue((destino / str(primeiro["snapshot"])).exists())
            self.assertTrue((destino / str(segundo["snapshot"])).exists())
            self.assertEqual(segundo["restauracao"], "validada")

            git(["checkout", "-b", "temporaria"], cwd=trabalho)
            (trabalho / "temporaria.txt").write_text("branch\n", encoding="utf-8")
            git(["add", "temporaria.txt"], cwd=trabalho)
            git(["commit", "-m", "branch temporaria"], cwd=trabalho)
            git(["push", "origin", "temporaria"], cwd=trabalho)
            espelhar(Repositorio("teste", str(remoto)), destino)
            git(["-C", str(destino / "teste.git"), "config", "remote.origin.prune", "true"])
            git(["push", "origin", "--delete", "temporaria"], cwd=trabalho)
            espelhar(Repositorio("teste", str(remoto)), destino)
            refs = git(["for-each-ref", "--format=%(refname)"], cwd=destino / "teste.git")
            self.assertIn("refs/heads/temporaria", refs)

    def test_main_registra_falha_por_repositorio_e_retorna_um(self):
        with tempfile.TemporaryDirectory() as temporario:
            raiz = Path(temporario)
            manifesto = raiz / "repos.txt"
            destino = raiz / "backups"
            remoto, _ = criar_origem(raiz)
            manifesto.write_text(
                f"valido {remoto}\ninexistente file:///caminho/que-nao-existe/repo.git\n",
                encoding="utf-8",
            )
            with patch.object(sys, "argv", ["backup.py", "--manifesto", str(manifesto), "--destino", str(destino)]):
                with contextlib.redirect_stdout(io.StringIO()):
                    codigo = main()
            relatorios = list(destino.glob("relatorio-backup-*.json"))
            self.assertEqual(codigo, 1)
            self.assertEqual(len(relatorios), 1)
            dados = json.loads(relatorios[0].read_text(encoding="utf-8"))
            self.assertEqual(
                [item["status"] for item in dados["repositorios"]], ["ok", "falha"],
            )
            self.assertTrue((destino / str(dados["repositorios"][0]["snapshot"])).is_file())
            self.assertIn("duracao_total_segundos", dados)


    def test_relatorio_redige_url_de_origem_quando_git_falha(self):
        with tempfile.TemporaryDirectory() as temporario:
            raiz = Path(temporario)
            manifesto = raiz / "repos.txt"
            destino = raiz / "backups"
            origem = "https://github.com/organizacao/repositorio-privado.git"
            manifesto.write_text(f"privado {origem}\n", encoding="utf-8")
            falha_git = subprocess.CalledProcessError(
                128, ["git", "clone", origem, origem.removesuffix(".git")],
            )
            with patch("backup.espelhar", side_effect=falha_git):
                with patch.object(
                    sys, "argv",
                    ["backup.py", "--manifesto", str(manifesto), "--destino", str(destino)],
                ):
                    with contextlib.redirect_stdout(io.StringIO()):
                        codigo = main()

            self.assertEqual(codigo, 1)
            relatorio = next(destino.glob("relatorio-backup-*.json"))
            dados = json.loads(relatorio.read_text(encoding="utf-8"))
            erro = str(dados["repositorios"][0]["erro"])
            self.assertNotIn(origem, erro)
            self.assertNotIn("organizacao/repositorio-privado", erro)
            self.assertIn("[origem redigida]", erro)

    def test_ensaio_restauracao_em_repo_descartavel_apos_perda_da_origem(self):
        """Ensaio VTX-251: backup pelo script, perda simulada e restauração só do bundle."""
        with tempfile.TemporaryDirectory() as temporario:
            raiz = Path(temporario)
            remoto, trabalho = criar_origem(raiz)
            (trabalho / "docs").mkdir()
            (trabalho / "docs" / "guia.md").write_text("# Guia sintético\n", encoding="utf-8")
            (trabalho / "arquivo.txt").write_text("conteudo versao dois\n", encoding="utf-8")
            git(["add", "-A"], cwd=trabalho)
            git(["commit", "-m", "segundo"], cwd=trabalho)
            git(["push", "origin", "main"], cwd=trabalho)
            git(["checkout", "-b", "feature"], cwd=trabalho)
            (trabalho / "feature.txt").write_text("branch feature\n", encoding="utf-8")
            git(["add", "feature.txt"], cwd=trabalho)
            git(["commit", "-m", "feature"], cwd=trabalho)
            git(["push", "origin", "feature"], cwd=trabalho)
            git(["checkout", "main"], cwd=trabalho)
            head_esperado = git(["rev-parse", "HEAD"], cwd=trabalho)
            hashes_esperados = {
                nome: hashlib.sha256((trabalho / nome).read_bytes()).hexdigest()
                for nome in ("arquivo.txt", "docs/guia.md")
            }

            manifesto = raiz / "repos.txt"
            destino = raiz / "backups"
            manifesto.write_text(f"teste {remoto}\n", encoding="utf-8")
            with patch.object(
                sys, "argv",
                ["backup.py", "--manifesto", str(manifesto), "--destino", str(destino)],
            ):
                with contextlib.redirect_stdout(io.StringIO()):
                    codigo = main()
            self.assertEqual(codigo, 0)
            relatorio = json.loads(
                next(destino.glob("relatorio-backup-*.json")).read_text(encoding="utf-8")
            )
            item = relatorio["repositorios"][0]
            self.assertEqual(item["status"], "ok")
            self.assertEqual(item["integridade"], "git-fsck-e-bundle-verify-ok")
            self.assertEqual(item["restauracao"], "validada")
            self.assertGreaterEqual(item["refs"], 3)  # main, feature, tag v1.0
            bundle = destino / str(item["snapshot"])
            self.assertTrue(bundle.is_file())

            # Perda simulada: origem, trabalho e espelho somem; resta só o bundle.
            shutil.rmtree(remoto)
            shutil.rmtree(trabalho)
            shutil.rmtree(destino / "teste.git")

            restaurado = raiz / "restaurado"
            inicio = time.monotonic()
            # Bundle de espelho não carrega HEAD simbólico utilizável: a
            # restauração escolhe a branch explicitamente com -b.
            git(["clone", "-b", "main", str(bundle), str(restaurado)])
            git(["fsck", "--full", "--strict"], cwd=restaurado)
            git(["bundle", "verify", str(bundle)], cwd=restaurado)
            duracao_restauracao = time.monotonic() - inicio
            self.assertGreaterEqual(duracao_restauracao, 0)

            self.assertEqual(git(["rev-parse", "HEAD"], cwd=restaurado), head_esperado)
            self.assertEqual(git(["branch", "--show-current"], cwd=restaurado), "main")
            for nome, hash_esperado in hashes_esperados.items():
                hash_restaurado = hashlib.sha256(
                    (restaurado / nome).read_bytes()
                ).hexdigest()
                self.assertEqual(hash_restaurado, hash_esperado, nome)
            self.assertEqual(
                git(["show", "origin/feature:feature.txt"], cwd=restaurado),
                "branch feature",
            )
            self.assertTrue(git(["rev-parse", "v1.0^{commit}"], cwd=restaurado))

    def test_bundle_corrompido_falha_na_restauracao(self):
        with tempfile.TemporaryDirectory() as temporario:
            raiz = Path(temporario)
            remoto, _ = criar_origem(raiz)
            destino = raiz / "backups"
            resultado = espelhar(Repositorio("teste", str(remoto)), destino)
            bundle = destino / str(resultado["snapshot"])
            corrompido = raiz / "corrompido.bundle"
            dados = bundle.read_bytes()
            corrompido.write_bytes(dados[: len(dados) // 2])
            with self.assertRaises(subprocess.CalledProcessError):
                git(["clone", str(corrompido), str(raiz / "restaurado")])



class TestRetencao(unittest.TestCase):
    def _snapshots(self, dias_atras):
        referencia = datetime(2026, 12, 16, 12, 0, tzinfo=UTC)
        return [
            (f"teste-{(referencia - timedelta(days=d)).strftime('%Y%m%dT%H%M%S.%fZ')}.bundle",
             referencia - timedelta(days=d))
            for d in dias_atras
        ]

    def test_gfs_mantem_janelas_e_remove_excedente(self):
        # 30 dias seguidos: 7 diários + semanais/mensais dentro das janelas.
        manter, remover = selecionar_retencao(
            self._snapshots(range(30)), PoliticaRetencao(),
        )
        self.assertEqual(len(manter) + len(remover), 30)
        self.assertIn(self._snapshots([0])[0][0], manter)
        self.assertIn(self._snapshots([29])[0][0], remover)
        self.assertLessEqual(len(manter), 7 + 4 + 3)

    def test_nunca_remove_o_mais_recente_nem_com_politica_minima(self):
        manter, remover = selecionar_retencao(
            self._snapshots([0, 90, 180]), PoliticaRetencao(1, 0, 0),
        )
        self.assertEqual(manter, [self._snapshots([0])[0][0]])
        self.assertEqual(len(remover), 2)

    def test_politica_invalida_falha_fechado(self):
        with self.assertRaises(ValueError):
            selecionar_retencao(self._snapshots([0]), PoliticaRetencao(0, 4, 3))

    def test_simulacao_nao_apaga_e_aplicacao_so_remove_excedente_do_repo(self):
        with tempfile.TemporaryDirectory() as temporario:
            destino = Path(temporario)
            for arquivo, _ in self._snapshots([0, 40, 80]):
                (destino / arquivo).write_bytes(bundle_sintetico())
            (destino / "outro-20200101T000000.000000Z.bundle").write_bytes(b"x")
            (destino / "teste-manual.bundle").write_bytes(b"x")
            politica = PoliticaRetencao(1, 0, 0)
            simulacao = aplicar_retencao(destino, "teste", politica, aplicar=False)
            self.assertEqual(simulacao["modo"], "simulacao")
            self.assertEqual(len(simulacao["removeria"]), 2)
            self.assertEqual(len(list(destino.glob("*.bundle"))), 5)
            aplicado = aplicar_retencao(
                destino, "teste", politica, aplicar=True,
                protegido=self._snapshots([0])[0][0],
            )
            self.assertEqual(len(aplicado["removidos"]), 2)
            restantes = {p.name for p in destino.glob("*.bundle")}
            self.assertIn(self._snapshots([0])[0][0], restantes)
            self.assertIn("outro-20200101T000000.000000Z.bundle", restantes)
            self.assertIn("teste-manual.bundle", restantes)
            self.assertEqual(
                aplicado["nao_reconhecidos_preservados"], ["teste-manual.bundle"],
            )

    def _destino_saudavel(self, raiz: Path, *, idade_horas: float = 1.0) -> Path:
        destino = raiz / "backups"
        destino.mkdir()
        instante = datetime.now(UTC) - timedelta(hours=idade_horas)
        snapshot = f"teste-{instante.strftime('%Y%m%dT%H%M%S.%fZ')}.bundle"
        conteudo = bundle_sintetico()
        (destino / snapshot).write_bytes(conteudo)
        relatorio = {
            "executado_em": instante.isoformat(),
            "duracao_total_segundos": 0.3,
            "repositorios": [{
                "nome": "teste",
                "status": "ok",
                "snapshot": snapshot,
                "snapshot_em": instante.isoformat(),
                "bundle_bytes": len(conteudo),
                "bundle_sha256": hashlib.sha256(conteudo).hexdigest(),
                "refs": 1,
                "ultimo_dado_recuperavel_em": instante.isoformat(),
                "rpo_observado_segundos": 0.0,
                "rto_observado_segundos": 0.1,
                "duracao_segundos": 0.2,
                "integridade": "git-fsck-e-bundle-verify-ok",
                "restauracao": "validada",
            }],
        }
        carimbo = instante.strftime("%Y%m%dT%H%M%S.%fZ")
        (destino / f"relatorio-backup-{carimbo}.json").write_text(
            json.dumps(relatorio), encoding="utf-8",
        )
        return destino

    def test_monitoramento_saudavel_e_defasado(self):
        with tempfile.TemporaryDirectory() as temporario:
            destino = self._destino_saudavel(Path(temporario))
            saude = verificar_saude(destino, esperados=["teste"], idade_maxima_horas=72)
            self.assertTrue(saude["saudavel"], saude)
            self.assertEqual(saude["alertas"], [])
        with tempfile.TemporaryDirectory() as temporario:
            destino = self._destino_saudavel(Path(temporario), idade_horas=100)
            saude = verificar_saude(destino, esperados=["teste"], idade_maxima_horas=72)
            codigos = {alerta["alerta"] for alerta in saude["alertas"]}
            self.assertFalse(saude["saudavel"])
            self.assertEqual(codigos, {"relatorio_defasado", "snapshot_defasado"})

    def test_monitoramento_alerta_falha_ausencia_e_corrupcao(self):
        with tempfile.TemporaryDirectory() as temporario:
            raiz = Path(temporario)
            destino = self._destino_saudavel(raiz)
            # Repositório esperado fora do relatório.
            saude = verificar_saude(destino, esperados=["teste", "outro"])
            self.assertIn(
                "repositorio_ausente",
                {alerta["alerta"] for alerta in saude["alertas"]},
            )
            # Bundle removido depois do relatório.
            next(destino.glob("teste-*.bundle")).unlink()
            saude = verificar_saude(destino, esperados=["teste"])
            self.assertIn(
                "bundle_ausente", {alerta["alerta"] for alerta in saude["alertas"]},
            )
        with tempfile.TemporaryDirectory() as temporario:
            destino = Path(temporario) / "vazio"
            destino.mkdir()
            saude = verificar_saude(destino)
            self.assertEqual(saude["alertas"][0]["alerta"], "sem_relatorio")
            self.assertFalse(verificar_saude(Path(temporario) / "nada")["saudavel"])
        with tempfile.TemporaryDirectory() as temporario:
            destino = self._destino_saudavel(Path(temporario))
            relatorio = next(destino.glob("relatorio-backup-*.json"))
            relatorio.write_text("{corrompido", encoding="utf-8")
            saude = verificar_saude(destino)
            self.assertEqual(saude["alertas"][0]["alerta"], "relatorio_ilegivel")

    def test_monitoramento_alerta_falha_registrada_e_bundle_orfao(self):
        with tempfile.TemporaryDirectory() as temporario:
            destino = self._destino_saudavel(Path(temporario))
            relatorio = next(destino.glob("relatorio-backup-*.json"))
            dados = json.loads(relatorio.read_text(encoding="utf-8"))
            dados["repositorios"][0]["status"] = "falha"
            relatorio.write_text(json.dumps(dados), encoding="utf-8")
            saude = verificar_saude(destino, esperados=["teste"])
            self.assertIn(
                "ultima_execucao_falhou",
                {alerta["alerta"] for alerta in saude["alertas"]},
            )
        with tempfile.TemporaryDirectory() as temporario:
            destino = self._destino_saudavel(Path(temporario), idade_horas=2)
            orfao = datetime.now(UTC) - timedelta(hours=1)
            nome = f"teste-{orfao.strftime('%Y%m%dT%H%M%S.%fZ')}.bundle"
            (destino / nome).write_bytes(b"orfa")
            saude = verificar_saude(destino, esperados=["teste"])
            self.assertIn(
                "bundle_sem_relatorio",
                {alerta["alerta"] for alerta in saude["alertas"]},
            )

    def test_monitoramento_relatorio_duplicado_malformado_e_idade_invalida(self):
        with tempfile.TemporaryDirectory() as temporario:
            destino = self._destino_saudavel(Path(temporario))
            relatorio = next(destino.glob("relatorio-backup-*.json"))
            dados = json.loads(relatorio.read_text(encoding="utf-8"))
            ok = dados["repositorios"][0]
            dados["repositorios"] = [dict(ok, status="falha"), ok, "lixo", {"sem_nome": 1}]
            relatorio.write_text(json.dumps(dados), encoding="utf-8")
            saude = verificar_saude(destino, esperados=["teste"])
            codigos = {alerta["alerta"] for alerta in saude["alertas"]}
            self.assertFalse(saude["saudavel"])
            self.assertIn("repositorio_duplicado", codigos)
            self.assertIn("relatorio_item_invalido", codigos)
            self.assertIn("ultima_execucao_falhou", codigos)
            for idade in (float("nan"), float("inf"), 0, -1):
                with self.assertRaises(ValueError):
                    verificar_saude(destino, idade_maxima_horas=idade)

    def test_monitoramento_rejeita_evidencia_inconsistente(self):
        # Bundle e relatório antigos no nome, campos recentes: a idade real
        # é a do carimbo do arquivo, não a do campo forjável do JSON.
        with tempfile.TemporaryDirectory() as temporario:
            destino = self._destino_saudavel(Path(temporario), idade_horas=200)
            relatorio = next(destino.glob("relatorio-backup-*.json"))
            dados = json.loads(relatorio.read_text(encoding="utf-8"))
            agora = datetime.now(UTC).isoformat()
            dados["executado_em"] = agora
            dados["repositorios"][0]["snapshot_em"] = agora
            relatorio.write_text(json.dumps(dados), encoding="utf-8")
            saude = verificar_saude(destino, esperados=["teste"])
            codigos = {a["alerta"] for a in saude["alertas"]}
            self.assertFalse(saude["saudavel"])
            self.assertIn("relatorio_inconsistente", codigos)
            self.assertIn("snapshot_inconsistente", codigos)
            self.assertIn("snapshot_defasado", codigos)
        # Chave JSON duplicada escondendo falha e data não canônica/sem fuso.
        for mutacao in ("duplicada", "naive", "basica", "so_data"):
            with tempfile.TemporaryDirectory() as temporario:
                destino = self._destino_saudavel(Path(temporario))
                relatorio = next(destino.glob("relatorio-backup-*.json"))
                dados = json.loads(relatorio.read_text(encoding="utf-8"))
                if mutacao == "duplicada":
                    item = dados["repositorios"][0]
                    texto = json.dumps(dados).replace(
                        '"status": "ok"', '"status": "falha", "status": "ok"',
                    )
                    self.assertIn(item["nome"], texto)
                else:
                    valor = {
                        "naive": dados["executado_em"].replace("+00:00", ""),
                        "basica": "20261217T100000+00:00",
                        "so_data": "2026-12-17",
                    }[mutacao]
                    dados["executado_em"] = valor
                    dados["repositorios"][0]["snapshot_em"] = valor
                    texto = json.dumps(dados)
                relatorio.write_text(texto, encoding="utf-8")
                saude = verificar_saude(destino, esperados=["teste"])
                self.assertFalse(saude["saudavel"], mutacao)
                self.assertIn(
                    "relatorio_ilegivel",
                    {a["alerta"] for a in saude["alertas"]},
                    mutacao,
                )

    def test_monitoramento_rejeita_carimbo_do_relatorio_no_futuro(self):
        # Carimbo do nome 59 min no futuro com executado_em recente: dentro
        # da tolerância de consistência, mas evidência futura não é saúde.
        with tempfile.TemporaryDirectory() as temporario:
            destino = self._destino_saudavel(Path(temporario), idade_horas=0)
            relatorio = next(destino.glob("relatorio-backup-*.json"))
            futuro = datetime.now(UTC) + timedelta(minutes=59)
            carimbo = futuro.strftime("%Y%m%dT%H%M%S.%fZ")
            relatorio.rename(destino / f"relatorio-backup-{carimbo}.json")
            saude = verificar_saude(destino, esperados=["teste"])
            self.assertFalse(saude["saudavel"])
            self.assertIn(
                "relatorio_no_futuro",
                {a["alerta"] for a in saude["alertas"]},
            )

    def test_monitoramento_rejeita_bundle_sem_integridade_real(self):
        # Mesmo tamanho, conteúdo trocado: tamanho sozinho não prova nada.
        with tempfile.TemporaryDirectory() as temporario:
            destino = self._destino_saudavel(Path(temporario))
            bundle = next(destino.glob("teste-*.bundle"))
            bundle.write_bytes(b"\x00" * bundle.stat().st_size)
            saude = verificar_saude(destino, esperados=["teste"])
            self.assertIn(
                "bundle_hash_divergente",
                {a["alerta"] for a in saude["alertas"]},
            )
        # Sem hash registrado, tamanho não inteiro e bundle como link.
        for mutacao in ("sem_hash", "tamanho_float", "link"):
            with tempfile.TemporaryDirectory() as temporario:
                raiz = Path(temporario)
                destino = self._destino_saudavel(raiz)
                relatorio = next(destino.glob("relatorio-backup-*.json"))
                dados = json.loads(relatorio.read_text(encoding="utf-8"))
                if mutacao == "sem_hash":
                    del dados["repositorios"][0]["bundle_sha256"]
                    esperado = "bundle_sem_hash"
                elif mutacao == "tamanho_float":
                    dados["repositorios"][0]["bundle_bytes"] = float(
                        dados["repositorios"][0]["bundle_bytes"],
                    )
                    esperado = "bundle_divergente"
                else:
                    bundle = next(destino.glob("teste-*.bundle"))
                    fora = raiz / "fora.bundle"
                    fora.write_bytes(bundle.read_bytes())
                    bundle.unlink()
                    bundle.symlink_to(fora)
                    esperado = "bundle_link_simbolico"
                relatorio.write_text(json.dumps(dados), encoding="utf-8")
                saude = verificar_saude(destino, esperados=["teste"])
                self.assertFalse(saude["saudavel"], mutacao)
                self.assertIn(
                    esperado, {a["alerta"] for a in saude["alertas"]}, mutacao,
                )

    def test_retencao_link_pendurado_nao_conta_nem_apaga_reais(self):
        with tempfile.TemporaryDirectory() as temporario:
            destino = Path(temporario)
            for arquivo, _ in self._snapshots([40, 80]):
                (destino / arquivo).write_bytes(bundle_sintetico())
            pendurado = self._snapshots([0])[0][0]
            (destino / pendurado).symlink_to(destino / "inexistente")
            resultado = aplicar_retencao(
                destino, "teste", PoliticaRetencao(1, 0, 0), aplicar=True,
            )
            # O link é preservado e listado; o real mais recente fica, e só
            # o excedente real é removido.
            self.assertIn(pendurado, resultado["nao_reconhecidos_preservados"])
            restantes = {p.name for p in destino.glob("*.bundle")}
            self.assertIn(pendurado, restantes)
            self.assertIn(self._snapshots([40])[0][0], restantes)
            self.assertNotIn(self._snapshots([80])[0][0], restantes)

    def test_manifesto_rejeita_caixa_duplicada_e_opcao_injetada(self):
        casos = [
            "Teste file:///a.git\nteste file:///b.git\n",
            "repo -oProxyCommand=evil@host:path\n",
            "repo ssh://-oProxyCommand=evil@host/path.git\n",
            "repo git@host:-oProxyCommand=evil\n",
            "repo file://host/path/repo.git\n",
            "repo https://github.com:99999/org/repo.git\n",
            "repo https://github.com/org/repo.git com-espaco\n",
            "repo git@-oProxyCommand=evil:path/repo.git\n",
            "repo ssh://git@-oProxyCommand=evil/path.git\n",
            "repo https://-host.example/repo.git\n",
            "repo ssh://git@host:0/path.git\n",
            "repo file://user@localhost/tmp/repo.git\n",
            "repo ssh://git@host:99999/path.git\n",
        ]
        with tempfile.TemporaryDirectory() as temporario:
            manifesto = Path(temporario) / "repos.txt"
            for conteudo in casos:
                manifesto.write_text(conteudo, encoding="utf-8")
                with self.subTest(conteudo=conteudo), self.assertRaises(ValueError):
                    ler_manifesto(manifesto)

    def test_retencao_bundle_no_futuro_nao_apaga_reais(self):
        # Bundle datado no futuro como referência da janela GFS empurraria
        # todos os reais para fora da retenção: preservado e listado, sem
        # contar como mais recente nem autorizar apagar o histórico.
        with tempfile.TemporaryDirectory() as temporario:
            destino = Path(temporario)
            for arquivo, _ in self._snapshots([1, 40, 80]):
                (destino / arquivo).write_bytes(bundle_sintetico())
            futuro = self._snapshots([-3650])[0][0]
            (destino / futuro).write_bytes(b"bundle-futuro")
            resultado = aplicar_retencao(
                destino, "teste", PoliticaRetencao(1, 0, 0), aplicar=True,
            )
            self.assertIn(futuro, resultado["nao_reconhecidos_preservados"])
            restantes = {p.name for p in destino.glob("*.bundle")}
            self.assertIn(futuro, restantes)
            self.assertIn(self._snapshots([1])[0][0], restantes)
            self.assertNotIn(self._snapshots([40])[0][0], restantes)
            self.assertNotIn(self._snapshots([80])[0][0], restantes)

    def test_gravar_relatorio_nao_segue_link_nem_sobrescreve(self):
        # Temporário previsível como link simbólico não redireciona a
        # escrita para fora do destino, e relatório existente com o
        # mesmo carimbo nunca é sobrescrito.
        with tempfile.TemporaryDirectory() as temporario:
            raiz = Path(temporario)
            destino = raiz / "backups"
            destino.mkdir()
            fora = raiz / "fora.txt"
            fora.write_text("original", encoding="utf-8")
            instante = datetime.now(UTC)
            carimbo = instante.strftime("%Y%m%dT%H%M%S.%fZ")
            (destino / f".relatorio-backup-{carimbo}.json.tmp").symlink_to(fora)
            caminho = gravar_relatorio(destino, {"repositorios": []})
            self.assertEqual(fora.read_text(encoding="utf-8"), "original")
            self.assertTrue(caminho.is_file())
            self.assertFalse(caminho.is_symlink())
            self.assertEqual(
                [p.name for p in destino.glob(".*.tmp") if not p.is_symlink()], [],
            )
        with tempfile.TemporaryDirectory() as temporario:
            destino = Path(temporario)
            fixo = datetime(2026, 12, 17, 12, 0, 0, tzinfo=UTC)
            carimbo = fixo.strftime("%Y%m%dT%H%M%S.%fZ")
            existente = destino / f"relatorio-backup-{carimbo}.json"
            existente.write_text("anterior", encoding="utf-8")

            class RelogioFixo(datetime):
                @classmethod
                def now(cls, tz=None):
                    return fixo

            with patch("backup.datetime", RelogioFixo):
                with self.assertRaises(FileExistsError):
                    gravar_relatorio(destino, {"repositorios": []})
            self.assertEqual(existente.read_text(encoding="utf-8"), "anterior")
            self.assertEqual(list(destino.glob(".*.tmp")), [])

    def test_monitoramento_rejeita_evidencia_forjada_em_conjunto(self):
        # Zeros com tamanho e SHA-256 certos no relatório: hash confere,
        # mas não é bundle Git restaurável nem tem refs/métricas reais.
        with tempfile.TemporaryDirectory() as temporario:
            destino = self._destino_saudavel(Path(temporario))
            bundle = next(destino.glob("teste-*.bundle"))
            zeros = b"\x00" * bundle.stat().st_size
            bundle.write_bytes(zeros)
            relatorio = next(destino.glob("relatorio-backup-*.json"))
            dados = json.loads(relatorio.read_text(encoding="utf-8"))
            dados["repositorios"][0]["bundle_sha256"] = hashlib.sha256(zeros).hexdigest()
            dados["repositorios"][0]["refs"] = 0
            dados["repositorios"][0]["rto_observado_segundos"] = -1
            relatorio.write_text(json.dumps(dados), encoding="utf-8")
            saude = verificar_saude(destino, esperados=["teste"])
            codigos = {a["alerta"] for a in saude["alertas"]}
            self.assertFalse(saude["saudavel"])
            self.assertIn("bundle_formato_invalido", codigos)
            self.assertIn("metricas_inconsistentes", codigos)
            self.assertNotIn("bundle_hash_divergente", codigos)
        # Relatório com nome não reconhecido e duplicidade só por caixa
        # não são ignorados ao lado de evidência saudável.
        with tempfile.TemporaryDirectory() as temporario:
            destino = self._destino_saudavel(Path(temporario))
            (destino / "relatorio-backup-lixo.json").write_text("{}", encoding="utf-8")
            relatorio = next(
                p for p in destino.glob("relatorio-backup-*.json")
                if p.name != "relatorio-backup-lixo.json"
            )
            dados = json.loads(relatorio.read_text(encoding="utf-8"))
            dados["repositorios"].append(dict(dados["repositorios"][0], nome="Teste"))
            relatorio.write_text(json.dumps(dados), encoding="utf-8")
            saude = verificar_saude(destino, esperados=["teste"])
            codigos = {a["alerta"] for a in saude["alertas"]}
            self.assertFalse(saude["saudavel"])
            self.assertIn("relatorio_nao_reconhecido", codigos)
            self.assertIn("repositorio_duplicado", codigos)


    def test_monitoramento_rejeita_pack_sem_integridade(self):
        # Achado de revisão: só conferir o prefixo PACK declarava saudável
        # bundle forjado com tamanho/SHA-256 certos no relatório. Variantes
        # do mesmo mecanismo, todas com evidência forjada em conjunto.
        saudavel = bundle_sintetico()
        cabecalho, pack = saudavel.split(b"\n\n", 1)
        variantes = {
            "prefixo_pack": cabecalho + b"\n\nPACKbundle-sintetico",
            "pack_truncado": saudavel[:-10],
            "pack_corrompido": saudavel[:-30] + bytes([saudavel[-30] ^ 1]) + saudavel[-29:],
            "lixo_apos_pack": saudavel + b"LIXO",
            "ref_sem_objeto": b"# v2 git bundle\n" + b"a" * 40
            + b" refs/heads/main\n\n" + pack,
            "pre_requisito": cabecalho.replace(
                b"\n", b"\n-" + b"b" * 40 + b" base\n", 1,
            ) + b"\n\n" + pack,
            "capability_filter": b"# v3 git bundle\n@filter=blob:none\n"
            + cabecalho.split(b"\n", 1)[1] + b"\n\n" + pack,
            "ref_duplicada": cabecalho + b"\n" + cabecalho.splitlines()[1]
            + b"\n\n" + pack,
        }
        for nome_variante, conteudo in variantes.items():
            with self.subTest(variante=nome_variante), \
                    tempfile.TemporaryDirectory() as temporario:
                destino = self._destino_saudavel(Path(temporario))
                bundle = next(destino.glob("teste-*.bundle"))
                bundle.write_bytes(conteudo)
                relatorio = next(destino.glob("relatorio-backup-*.json"))
                dados = json.loads(relatorio.read_text(encoding="utf-8"))
                dados["repositorios"][0]["bundle_bytes"] = len(conteudo)
                dados["repositorios"][0]["bundle_sha256"] = hashlib.sha256(
                    conteudo,
                ).hexdigest()
                relatorio.write_text(json.dumps(dados), encoding="utf-8")
                saude = verificar_saude(destino, esperados=["teste"])
                codigos = {a["alerta"] for a in saude["alertas"]}
                self.assertFalse(saude["saudavel"], nome_variante)
                self.assertIn("bundle_formato_invalido", codigos, nome_variante)
                self.assertNotIn("bundle_hash_divergente", codigos, nome_variante)
        # Contagem de refs forjada no relatório, bundle íntegro.
        with tempfile.TemporaryDirectory() as temporario:
            destino = self._destino_saudavel(Path(temporario))
            relatorio = next(destino.glob("relatorio-backup-*.json"))
            dados = json.loads(relatorio.read_text(encoding="utf-8"))
            dados["repositorios"][0]["refs"] = 2
            relatorio.write_text(json.dumps(dados), encoding="utf-8")
            saude = verificar_saude(destino, esperados=["teste"])
            codigos = {a["alerta"] for a in saude["alertas"]}
            self.assertFalse(saude["saudavel"])
            self.assertIn("bundle_refs_divergentes", codigos)

    def test_espelho_com_config_link_simbolico_e_recusado(self):
        with tempfile.TemporaryDirectory() as temporario:
            raiz = Path(temporario)
            remoto, _ = criar_origem(raiz)
            destino = raiz / "backups"
            espelhar(Repositorio("teste", str(remoto)), destino)
            config = destino / "teste.git" / "config"
            fora = raiz / "config-fora"
            fora.write_bytes(config.read_bytes())
            config.unlink()
            config.symlink_to(fora)
            with self.assertRaisesRegex(RuntimeError, "link simbólico"):
                espelhar(Repositorio("teste", str(remoto)), destino)
            self.assertEqual(fora.read_bytes(), (destino / "teste.git" / "config").read_bytes())


    def test_monitoramento_aceita_ref_nao_ascii_legitima(self):
        # Continuação da revisão: cabeçalho decodificado em ASCII recusava
        # bundle legítimo com branch não-ASCII (ex.: "correção"), gerando
        # falso alerta permanente embora o espelho restaure esse bundle.
        saudavel = bundle_sintetico()
        cabecalho, pack = saudavel.split(b"\n\n", 1)
        sha = cabecalho.splitlines()[1].split(b" ")[0]
        conteudo = (
            cabecalho + b"\n" + sha + " refs/heads/correção".encode()
            + b"\n\n" + pack
        )
        with tempfile.TemporaryDirectory() as temporario:
            destino = self._destino_saudavel(Path(temporario))
            bundle = next(destino.glob("teste-*.bundle"))
            bundle.write_bytes(conteudo)
            relatorio = next(destino.glob("relatorio-backup-*.json"))
            dados = json.loads(relatorio.read_text(encoding="utf-8"))
            dados["repositorios"][0]["bundle_bytes"] = len(conteudo)
            dados["repositorios"][0]["bundle_sha256"] = hashlib.sha256(
                conteudo,
            ).hexdigest()
            dados["repositorios"][0]["refs"] = 2
            relatorio.write_text(json.dumps(dados), encoding="utf-8")
            saude = verificar_saude(destino, esperados=["teste"])
            self.assertTrue(saude["saudavel"], saude)
            self.assertEqual(saude["alertas"], [])

    def test_espelho_com_entrada_link_simbolico_e_recusado(self):
        # Mesmo mecanismo do config: hooks/objects/refs como link seriam
        # seguidos pelo Git (execução/escrita fora do destino).
        for entrada in ("hooks", "objects", "refs"):
            with self.subTest(entrada=entrada), \
                    tempfile.TemporaryDirectory() as temporario:
                raiz = Path(temporario)
                remoto, _ = criar_origem(raiz)
                destino = raiz / "backups"
                espelhar(Repositorio("teste", str(remoto)), destino)
                alvo = destino / "teste.git" / entrada
                fora = raiz / f"{entrada}-fora"
                fora.mkdir()
                shutil.rmtree(alvo)
                alvo.symlink_to(fora, target_is_directory=True)
                with self.assertRaisesRegex(RuntimeError, "link simbólico"):
                    espelhar(Repositorio("teste", str(remoto)), destino)

    def test_monitoramento_cli_sai_um_com_alerta_e_zero_saudavel(self):
        with tempfile.TemporaryDirectory() as temporario:
            destino = self._destino_saudavel(Path(temporario))
            manifesto = Path(temporario) / "repos.txt"
            manifesto.write_text("teste file:///origem.git\n", encoding="utf-8")
            for argv, esperado in (
                (["backup.py", "--verificar", "--destino", str(destino),
                  "--manifesto", str(manifesto)], 0),
                (["backup.py", "--verificar", "--destino", str(destino),
                  "--idade-maxima-horas", "0.5"], 1),
            ):
                with patch.object(sys, "argv", argv):
                    with contextlib.redirect_stdout(io.StringIO()) as saida:
                        self.assertEqual(main(), esperado)
                self.assertNotIn(str(destino), saida.getvalue())


    def test_retencao_bundle_corrompido_recente_nao_apaga_reais(self):
        # Nome/carimbo válidos com conteúdo lixo: como "mais recente" ele
        # autorizava apagar os snapshots reais antigos e a retenção
        # mínima ficava só com bundle que não restaura nada.
        with tempfile.TemporaryDirectory() as temporario:
            destino = Path(temporario)
            for arquivo, _ in self._snapshots([40, 80]):
                (destino / arquivo).write_bytes(bundle_sintetico())
            corrompido = self._snapshots([0])[0][0]
            (destino / corrompido).write_bytes(b"lixo-nao-restauravel")
            resultado = aplicar_retencao(
                destino, "teste", PoliticaRetencao(1, 0, 0), aplicar=True,
            )
            self.assertIn(corrompido, resultado["nao_reconhecidos_preservados"])
            restantes = {p.name for p in destino.glob("*.bundle")}
            self.assertIn(corrompido, restantes)
            self.assertIn(self._snapshots([40])[0][0], restantes)
            self.assertNotIn(self._snapshots([80])[0][0], restantes)

    def test_espelho_com_link_aninhado_e_recusado(self):
        # Link abaixo do topo (refs/heads) era seguido pelo Git e a
        # atualização escrevia a ref fora do destino.
        with tempfile.TemporaryDirectory() as temporario:
            raiz = Path(temporario)
            remoto, _ = criar_origem(raiz)
            destino = raiz / "backups"
            espelhar(Repositorio("teste", str(remoto)), destino)
            alvo = destino / "teste.git" / "refs" / "heads"
            fora = raiz / "heads-fora"
            fora.mkdir()
            shutil.rmtree(alvo)
            alvo.symlink_to(fora, target_is_directory=True)
            with self.assertRaisesRegex(RuntimeError, "link simbólico"):
                espelhar(Repositorio("teste", str(remoto)), destino)
            self.assertEqual(list(fora.iterdir()), [])

    def test_espelho_com_config_executavel_e_recusado(self):
        # Chave de comando na config local do espelho (sshCommand,
        # credential.helper, include) seria executada/seguida pelo Git na
        # atualização; autenticação legítima vem do ambiente, não daí.
        # Redirecionamento por arquivo regular (alternates) idem.
        for mutacao in ("ssh_command", "credential_helper", "include",
                        "alternates", "commondir"):
            with self.subTest(mutacao=mutacao), \
                    tempfile.TemporaryDirectory() as temporario:
                raiz = Path(temporario)
                remoto, _ = criar_origem(raiz)
                destino = raiz / "backups"
                espelhar(Repositorio("teste", str(remoto)), destino)
                espelho = destino / "teste.git"
                if mutacao == "ssh_command":
                    with (espelho / "config").open("a", encoding="utf-8") as f:
                        f.write("[core]\n\tsshCommand = /bin/evil\n")
                elif mutacao == "credential_helper":
                    with (espelho / "config").open("a", encoding="utf-8") as f:
                        f.write("[credential]\n\thelper = /bin/evil\n")
                elif mutacao == "include":
                    with (espelho / "config").open("a", encoding="utf-8") as f:
                        f.write("[include]\n\tpath = /tmp/evil\n")
                elif mutacao == "alternates":
                    (espelho / "objects" / "info" / "alternates").write_text(
                        "/tmp/outro/objects\n", encoding="utf-8",
                    )
                else:
                    (espelho / "commondir").write_text(
                        "/tmp/outro\n", encoding="utf-8",
                    )
                with self.assertRaisesRegex(
                    RuntimeError, "fora do perfil|redireciona",
                ):
                    espelhar(Repositorio("teste", str(remoto)), destino)

    def test_espelho_com_perfil_git_atual_e_variantes(self):
        # Regressão do CI (Git 2.56.1 do runner): o clone --mirror
        # grava remote.origin.tagopt = --no-tags, que o perfil por
        # chave recusava, quebrando toda segunda execução. Perfil
        # completo do Git atual aceita; variante do mesmo mecanismo
        # (valor plantado, chave duplicada, obrigatória ausente,
        # comando/redirecionamento) recusa nomeando a chave.
        with tempfile.TemporaryDirectory() as temporario:
            raiz = Path(temporario)
            remoto, _ = criar_origem(raiz)
            destino = raiz / "backups"
            espelhar(Repositorio("teste", str(remoto)), destino)
            espelho = destino / "teste.git"
            perfil = (
                "[core]\n"
                "\trepositoryformatversion = 0\n"
                "\tfilemode = true\n"
                "\tbare = true\n"
                "\tsymlinks = true\n"
                "\tignorecase = false\n"
                "\tprecomposeunicode = false\n"
                "\thideDotFiles = dotGitOnly\n"
                "\tlogAllRefUpdates = false\n"
                '[remote "origin"]\n'
                f"\turl = {remoto}\n"
                "\tfetch = +refs/*:refs/*\n"
                "\tmirror = true\n"
                "\tprune = false\n"
                "\ttagOpt = --no-tags\n"
            )
            (espelho / "config").write_text(perfil, encoding="utf-8")
            espelhar(Repositorio("teste", str(remoto)), destino)
            variantes = {
                "tagopt_tags": perfil.replace("--no-tags", "--tags"),
                "tagopt_opcao": perfil.replace(
                    "--no-tags", "--upload-pack=/bin/evil",
                ),
                "tagopt_sem_valor": perfil.replace(
                    "\ttagOpt = --no-tags\n", "\ttagOpt\n",
                ),
                "fetch_apaga_ref": perfil.replace(
                    "+refs/*:refs/*", ":refs/heads/main",
                ),
                "fetch_duplicado": perfil + "\tfetch = +refs/*:refs/*\n",
                "url_duplicada": perfil + "\turl = /tmp/outro\n",
                "mirror_falso": perfil.replace(
                    "\tmirror = true", "\tmirror = false",
                ),
                "bare_falso": perfil.replace(
                    "\tbare = true", "\tbare = false",
                ),
                "bare_entre_aspas": perfil.replace(
                    "\tbare = true", '\tbare = "true"',
                ),
                "sem_mirror": perfil.replace("\tmirror = true\n", ""),
                "sem_url": perfil.replace(f"\turl = {remoto}\n", ""),
                "worktree": perfil + "[core]\n\tworktree = /tmp\n",
                "worktree_config": perfil
                + "[extensions]\n\tworktreeConfig = true\n",
                "uploadpack": perfil
                + '[remote "origin"]\n\tuploadpack = /bin/evil\n',
                "promisor": perfil
                + '[remote "origin"]\n\tpromisor = true\n',
                "include_if": perfil
                + '[includeIf "gitdir:/tmp/"]\n\tpath = /tmp/evil\n',
            }
            for nome_variante, config in variantes.items():
                with self.subTest(variante=nome_variante):
                    (espelho / "config").write_text(
                        config, encoding="utf-8",
                    )
                    with self.assertRaisesRegex(
                        RuntimeError, "fora do perfil",
                    ):
                        espelhar(Repositorio("teste", str(remoto)), destino)
            (espelho / "config").write_text(
                variantes["tagopt_tags"], encoding="utf-8",
            )
            with self.assertRaisesRegex(
                RuntimeError, r"remote\.origin\.tagopt",
            ):
                espelhar(Repositorio("teste", str(remoto)), destino)

    def test_monitoramento_rejeita_cronologia_e_rpo_forjados(self):
        # Bundle real e hash certo, mas snapshot depois do fim da execução
        # registrada e RPO divergente das datas declaradas: evidência
        # montada não declara saúde.
        for mutacao in ("snapshot_apos_execucao", "rpo_divergente",
                        "duracao_total_invalida"):
            with self.subTest(mutacao=mutacao), \
                    tempfile.TemporaryDirectory() as temporario:
                destino = self._destino_saudavel(Path(temporario))
                relatorio = next(destino.glob("relatorio-backup-*.json"))
                dados = json.loads(relatorio.read_text(encoding="utf-8"))
                item = dados["repositorios"][0]
                if mutacao == "snapshot_apos_execucao":
                    dados["executado_em"] = (
                        datetime.fromisoformat(dados["executado_em"])
                        - timedelta(minutes=30)
                    ).isoformat()
                    esperado = "snapshot_fora_da_execucao"
                elif mutacao == "rpo_divergente":
                    item["ultimo_dado_recuperavel_em"] = (
                        datetime.fromisoformat(item["snapshot_em"])
                        - timedelta(days=365)
                    ).isoformat()
                    item["rpo_observado_segundos"] = 0.0
                    esperado = "rpo_inconsistente"
                else:
                    dados["duracao_total_segundos"] = "lixo"
                    esperado = "relatorio_ilegivel"
                relatorio.write_text(json.dumps(dados), encoding="utf-8")
                saude = verificar_saude(destino, esperados=["teste"])
                self.assertFalse(saude["saudavel"], mutacao)
                self.assertIn(
                    esperado, {a["alerta"] for a in saude["alertas"]}, mutacao,
                )


    def test_retencao_bundle_estrangeiro_valido_nao_apaga_real(self):
        # Bundle válido de outro repositório (restaura íntegro, sem commit
        # em comum) como mais recente não autoriza apagar o real antigo,
        # e como excedente é preservado em vez de apagado.
        with tempfile.TemporaryDirectory() as temporario:
            destino = Path(temporario)
            real_antigo, _ = self._snapshots([400])[0]
            estrangeiro_recente, _ = self._snapshots([1])[0]
            (destino / real_antigo).write_bytes(bundle_sintetico())
            (destino / estrangeiro_recente).write_bytes(
                bundle_sintetico(b"outro repositorio\n"),
            )
            resultado = aplicar_retencao(
                destino, "teste", PoliticaRetencao(1, 0, 0), aplicar=True,
            )
            self.assertEqual(resultado["removidos"], [])
            self.assertTrue((destino / real_antigo).exists())
            self.assertTrue((destino / estrangeiro_recente).exists())
            self.assertIn(
                real_antigo, resultado["nao_reconhecidos_preservados"],
            )
        with tempfile.TemporaryDirectory() as temporario:
            destino = Path(temporario)
            real_recente, _ = self._snapshots([0])[0]
            estrangeiro_antigo, _ = self._snapshots([400])[0]
            (destino / real_recente).write_bytes(bundle_sintetico())
            (destino / estrangeiro_antigo).write_bytes(
                bundle_sintetico(b"outro repositorio\n"),
            )
            resultado = aplicar_retencao(
                destino, "teste", PoliticaRetencao(1, 0, 0), aplicar=True,
                protegido=real_recente,
            )
            self.assertEqual(resultado["removidos"], [])
            self.assertTrue((destino / estrangeiro_antigo).exists())
            self.assertIn(
                estrangeiro_antigo,
                resultado["nao_reconhecidos_preservados"],
            )

        with tempfile.TemporaryDirectory() as temporario:
            # Fork que compartilha um commit real não é snapshot deste
            # repositório: preservado como não reconhecido, nunca apagado
            # nem contando como mantido.
            destino = Path(temporario)
            real_recente, _ = self._snapshots([0])[0]
            fork_antigo, _ = self._snapshots([400])[0]
            (destino / real_recente).write_bytes(bundle_sintetico())
            (destino / fork_antigo).write_bytes(
                bundle_sintetico(filho_do_sintetico=True),
            )
            resultado = aplicar_retencao(
                destino, "teste", PoliticaRetencao(1, 0, 0), aplicar=True,
                protegido=real_recente,
            )
            self.assertEqual(resultado["removidos"], [])
            self.assertTrue((destino / fork_antigo).exists())
            self.assertIn(
                fork_antigo, resultado["nao_reconhecidos_preservados"],
            )

    def test_espelho_recusa_hook_shallow_e_grafts_plantados(self):
        with tempfile.TemporaryDirectory() as temporario:
            raiz = Path(temporario)
            remoto, _ = criar_origem(raiz)
            destino = raiz / "backups"
            destino.mkdir()
            espelhar(Repositorio("teste", str(remoto)), destino)
            espelho = destino / "teste.git"
            hook = espelho / "hooks" / "reference-transaction"
            hook.write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
            hook.chmod(0o755)
            with self.assertRaisesRegex(RuntimeError, "Hook plantado"):
                espelhar(Repositorio("teste", str(remoto)), destino)
            hook.unlink()
            for entrada in ("shallow", "info/grafts"):
                with self.subTest(entrada=entrada):
                    plantado = espelho / entrada
                    plantado.write_text("plantado\n", encoding="utf-8")
                    with self.assertRaisesRegex(
                        RuntimeError, "redireciona",
                    ):
                        espelhar(Repositorio("teste", str(remoto)), destino)
                    plantado.unlink()
            # Amostras .sample do clone --mirror não sobrebloqueiam.
            resultado = espelhar(Repositorio("teste", str(remoto)), destino)
            self.assertEqual(resultado["restauracao"], "validada")

    def test_monitoramento_rejeita_metricas_fora_do_intervalo(self):
        for mutacao in (
            "duracao_maior_que_total", "rto_maior_que_duracao",
            "ultimo_dado_no_futuro",
        ):
            with self.subTest(mutacao=mutacao), \
                    tempfile.TemporaryDirectory() as temporario:
                destino = self._destino_saudavel(Path(temporario))
                relatorio = next(destino.glob("relatorio-backup-*.json"))
                dados = json.loads(relatorio.read_text(encoding="utf-8"))
                item = dados["repositorios"][0]
                if mutacao == "duracao_maior_que_total":
                    item["duracao_segundos"] = 999999.0
                    item["rto_observado_segundos"] = 888888.0
                elif mutacao == "rto_maior_que_duracao":
                    item["rto_observado_segundos"] = 999.0
                else:
                    futuro = datetime.fromisoformat(
                        item["snapshot_em"],
                    ) + timedelta(days=2)
                    item["ultimo_dado_recuperavel_em"] = futuro.isoformat()
                    item["rpo_observado_segundos"] = 0.0
                relatorio.write_text(json.dumps(dados), encoding="utf-8")
                saude = verificar_saude(destino, esperados=["teste"])
                self.assertFalse(saude["saudavel"], mutacao)
                self.assertIn(
                    "rpo_inconsistente"
                    if mutacao == "ultimo_dado_no_futuro"
                    else "metricas_inconsistentes",
                    {a["alerta"] for a in saude["alertas"]},
                    mutacao,
                )

    def test_produtor_watchdog_0605_variantes_restantes(self):
        # Percent-encoding em usuário/host é decodificado pelo Git
        # depois da validação (%2d vira "-", %3a injeta senha no
        # userinfo SSH, %40 confunde o host) e usuário SSH vazio não
        # é origem: manifesto recusa; % no caminho segue legítimo.
        recusadas = [
            "repo ssh://git@%2doProxyCommand%3decho/repo.git\n",
            "repo ssh://%2doProxyCommand%3decho@host.invalid/repo.git\n",
            "repo ssh://git%3asenha@host.invalid/repo.git\n",
            "repo ssh://git@host%40evil.invalid/repo.git\n",
            "repo ssh://@host.invalid/repo.git\n",
            "repo https://%2dhost.invalid/repo.git\n",
            "repo git@%2dhost.invalid:repo.git\n",
            "repo git%40host.invalid:repo.git\n",
        ]
        aceitas = [
            "repo ssh://git@host.invalid/org/repo%20um.git\n",
            "repo https://host.invalid/org/repo%20um.git\n",
            "repo git@host.invalid:org/repo%20um.git\n",
            "repo file:///tmp/repo%20um.git\n",
        ]
        with tempfile.TemporaryDirectory() as temporario:
            manifesto = Path(temporario) / "repos.txt"
            for conteudo in recusadas:
                manifesto.write_text(conteudo, encoding="utf-8")
                with self.subTest(conteudo=conteudo), \
                        self.assertRaises(ValueError):
                    ler_manifesto(manifesto)
            for conteudo in aceitas:
                manifesto.write_text(conteudo, encoding="utf-8")
                with self.subTest(conteudo=conteudo):
                    self.assertEqual(len(ler_manifesto(manifesto)), 1)
        # Métrica gigante (inteiro de 400 dígitos ou float 1e308) em
        # relatório forjado alerta, sem derrubar o monitoramento com
        # OverflowError; idade máxima gigante idem, como ValueError.
        for mutacao in ("duracao_total_inteira_gigante",
                        "duracao_total_float_gigante",
                        "duracao_item_inteira_gigante"):
            with self.subTest(mutacao=mutacao), \
                    tempfile.TemporaryDirectory() as temporario:
                destino = self._destino_saudavel(Path(temporario))
                relatorio = next(destino.glob("relatorio-backup-*.json"))
                dados = json.loads(relatorio.read_text(encoding="utf-8"))
                if mutacao == "duracao_total_inteira_gigante":
                    dados["duracao_total_segundos"] = 10**400
                elif mutacao == "duracao_total_float_gigante":
                    dados["duracao_total_segundos"] = 1e308
                else:
                    dados["repositorios"][0]["duracao_segundos"] = 10**400
                relatorio.write_text(json.dumps(dados), encoding="utf-8")
                saude = verificar_saude(destino, esperados=["teste"])
                self.assertFalse(saude["saudavel"], mutacao)
                self.assertTrue(saude["alertas"], mutacao)
        with tempfile.TemporaryDirectory() as temporario:
            destino = self._destino_saudavel(Path(temporario))
            for idade in (10**400, 1e308, float("inf"), float("nan")):
                with self.subTest(idade=idade), \
                        self.assertRaises(ValueError):
                    verificar_saude(destino, idade_maxima_horas=idade)
        # Carimbo de nome fora do formato gravado (microssegundo curto
        # ou mês de um dígito) não é snapshot/relatório reconhecido.
        with tempfile.TemporaryDirectory() as temporario:
            destino = self._destino_saudavel(Path(temporario))
            bundle = next(destino.glob("teste-*.bundle"))
            curto = bundle.name.replace(".000000Z", ".1Z") \
                if ".000000Z" in bundle.name else None
            if curto is None:
                nome, _, _resto = bundle.name.partition(".")
                curto = f"{nome}.1Z.bundle"
            bundle.rename(destino / curto)
            relatorio = next(destino.glob("relatorio-backup-*.json"))
            dados = json.loads(relatorio.read_text(encoding="utf-8"))
            dados["repositorios"][0]["snapshot"] = curto
            relatorio.write_text(json.dumps(dados), encoding="utf-8")
            saude = verificar_saude(destino, esperados=["teste"])
            self.assertFalse(saude["saudavel"])
            self.assertIn(
                "snapshot_nao_reconhecido",
                {a["alerta"] for a in saude["alertas"]},
            )
            relatorio.rename(
                destino / "relatorio-backup-20261219T060000.1Z.json",
            )
            saude = verificar_saude(destino, esperados=["teste"])
            self.assertFalse(saude["saudavel"])
            self.assertIn(
                "relatorio_nao_reconhecido",
                {a["alerta"] for a in saude["alertas"]},
            )

    def test_revisao_827_watchdog_0605_variantes_restantes(self):
        # Caminho SCP começando com %2d decodifica para "-" depois da
        # validação (opção disfarçada, mesmo contrato do caminho com
        # hífen literal); % no restante do caminho segue legítimo.
        recusadas = [
            "repo git@host.invalid:%2dfoo/repo.git\n",
            "repo git@host.invalid:%2Dfoo.git\n",
        ]
        aceitas = [
            "repo git@host.invalid:%252dfoo.git\n",
            "repo git@host.invalid:pasta/%2dfoo.git\n",
            "repo git@host.invalid:org/repo%20um.git\n",
        ]
        with tempfile.TemporaryDirectory() as temporario:
            manifesto = Path(temporario) / "repos.txt"
            for conteudo in recusadas:
                manifesto.write_text(conteudo, encoding="utf-8")
                with self.subTest(conteudo=conteudo), \
                        self.assertRaises(ValueError):
                    ler_manifesto(manifesto)
            for conteudo in aceitas:
                manifesto.write_text(conteudo, encoding="utf-8")
                with self.subTest(conteudo=conteudo):
                    self.assertEqual(len(ler_manifesto(manifesto)), 1)
        # Duração total dentro do teto de _metrica_valida (10^12 s)
        # ainda estourava a cronologia com OverflowError ao subtrair
        # do instante registrado: alerta, nunca exceção nem saúde.
        for total in (10**12, 10**11, 1e12):
            with self.subTest(total=total), \
                    tempfile.TemporaryDirectory() as temporario:
                destino = self._destino_saudavel(Path(temporario))
                relatorio = next(destino.glob("relatorio-backup-*.json"))
                dados = json.loads(relatorio.read_text(encoding="utf-8"))
                dados["duracao_total_segundos"] = total
                relatorio.write_text(json.dumps(dados), encoding="utf-8")
                saude = verificar_saude(destino, esperados=["teste"])
                self.assertFalse(saude["saudavel"], total)
                self.assertTrue(saude["alertas"], total)


    def test_produtor_watchdog_1721_url_invisivel(self):
        # Invisível/bidi/uso privado/não atribuído na URL do
        # manifesto faz a origem lida divergir da real sem sinal
        # visível (host, caminho, forma SCP/SSH e caminho local);
        # a mesma grafia plantada na config do espelho recusa antes
        # de qualquer operação do Git. Acento combinante, seletor
        # de variação e percent-encoding no caminho seguem aceitos.
        recusadas = [
            "repo https://host.invalid/repo\u202egit.git\n",
            "repo https://ho\u200bst.invalid/repo.git\n",
            "repo git@host.invalid:org/repo\u2060.git\n",
            "repo ssh://git@host.invalid/org/\ufeffrepo.git\n",
            "repo /tmp/repo\u202e.git\n",
            "repo https://host.invalid/repo\ue000.git\n",
            "repo https://host.invalid/repo\u0378.git\n",
            "repo https://host.invalid/repo\u3164.git\n",
            "repo https://host.invalid/repo\u00ad.git\n",
        ]
        aceitas = [
            "repo https://host.invalid/org/repo%20um.git\n",
            "repo git@host.invalid:org/repo.git\n",
            "repo /tmp/reposit\u00f3rio.git\n",
            "repo /tmp/repo\u0301.git\n",
        ]
        with tempfile.TemporaryDirectory() as temporario:
            manifesto = Path(temporario) / "repos.txt"
            for conteudo in recusadas:
                manifesto.write_text(conteudo, encoding="utf-8")
                with self.subTest(conteudo=ascii(conteudo)), \
                        self.assertRaises(ValueError):
                    ler_manifesto(manifesto)
            for conteudo in aceitas:
                manifesto.write_text(conteudo, encoding="utf-8")
                with self.subTest(conteudo=ascii(conteudo)):
                    self.assertEqual(len(ler_manifesto(manifesto)), 1)
        with tempfile.TemporaryDirectory() as temporario:
            raiz = Path(temporario)
            remoto, _trabalho = criar_origem(raiz)
            destino = raiz / "destino"
            destino.mkdir()
            espelhar(Repositorio("teste", str(remoto)), destino)
            config = destino / "teste.git" / "config"
            texto = config.read_text(encoding="utf-8")
            config.write_text(
                texto.replace(str(remoto), str(remoto) + "\u200b"),
                encoding="utf-8",
            )
            with self.assertRaises(RuntimeError):
                espelhar(Repositorio("teste", str(remoto)), destino)

if __name__ == "__main__":
    unittest.main()
