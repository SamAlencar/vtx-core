import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Lote 53 (2026-12-16): promovidos com evidência formal das tarefas
# concluídas VTX-064/148/149/289/290/291; os demais lotes históricos
# seguem pendentes sem inferência.
PROMOVIDOS_LOTE53 = {
    "knowledge/processos/pontos-de-aprovacao.md",
    "knowledge/engenharia/ia/medicao-tokens-byok.md",
    "knowledge/engenharia/ia/orquestracao-llm.md",
    "knowledge/seguranca/lgpd-por-projeto.md",
    "knowledge/seguranca/cofre-de-segredos.md",
    "knowledge/seguranca/rotacao-de-segredos.md",
}
# Lote 54 (2026-12-16): promovidos com evidência formal das tarefas
# concluídas VTX-231/248/281/293/016/101/254.
PROMOVIDOS_LOTE54 = {
    "knowledge/operacao/devops-sre.md",
    "knowledge/gestao/estimativas.md",
    "knowledge/operacao/contas-e-acessos.md",
    "knowledge/seguranca/auditoria-de-acessos.md",
    "knowledge/engenharia/padroes-de-projeto-ddd.md",
    "knowledge/ferramentas/ci-cd/github-actions.md",
    "knowledge/processos/evals-agentes.md",
}
# Lote 55 (2026-12-16): promovidos com evidência formal das tarefas
# concluídas VTX-253/013/199+232/012/011/015/019/258/276.
PROMOVIDOS_LOTE55 = {
    "knowledge/processos/handoff.md",
    "knowledge/processos/operacao-de-agentes.md",
    "knowledge/operacao/suporte-e-sla.md",
    "knowledge/processos/scrum-kanban-agentes.md",
    "knowledge/processos/engenharia-de-requisitos.md",
    "knowledge/engenharia/arquitetura-de-software.md",
    "knowledge/engenharia/git-e-ci-cd.md",
    "knowledge/operacao/incidentes.md",
    "knowledge/ferramentas/versoes-pinadas.md",
}
# Lote 56 (2026-12-16): promovidos com evidência formal das tarefas
# concluídas VTX-286/259.
PROMOVIDOS_LOTE56 = {
    "knowledge/processos/governanca-e-aprovacoes.md",
    "knowledge/processos/atualizacao-dependencias.md",
}
# Lote 57 (2026-12-16): promovidos com evidência retrospectiva
# verificável (A2-2026-003), limite nomeado por registro.
PROMOVIDOS_LOTE57 = {
    "knowledge/processos/cartao-de-partida.md",
    "knowledge/processos/metricas-software-house.md",
    "knowledge/processos/reducao-de-aprovacoes.md",
    "knowledge/processos/topologia-de-agentes.md",
    "knowledge/seguranca/isolamento-clientes.md",
    "knowledge/tecnologia/stack-de-referencia.md",
    "knowledge/templates/retrospectiva.md",
    "knowledge/seguranca/desenvolvimento-seguro.md",
    "knowledge/seguranca/auditoria-de-skills.md",
    "knowledge/seguranca/supply-chain.md",
}
# Lote 58 (2026-12-16): promovidos com evidência retrospectiva
# verificável (A2-2026-003), limite nomeado por registro.
PROMOVIDOS_LOTE58 = {
    "knowledge/processos/memoria-de-projeto.md",
    "knowledge/processos/versionamento-templates.md",
    "knowledge/processos/onboarding-agente.md",
    "knowledge/templates/historia-de-usuario.md",
    "knowledge/templates/relatorios.md",
    "knowledge/templates/cursor/README.md",
    "knowledge/templates/projeto.md",
    "knowledge/engenharia/evals-de-ambiente.md",
    "knowledge/operacao/observabilidade.md",
    "knowledge/templates/memoria-projeto/README.md",
}
# Lote 59 (2026-12-16): promovidos com evidência retrospectiva
# verificável (A2-2026-003), limite nomeado por registro.
PROMOVIDOS_LOTE59 = {
    "knowledge/templates/memoria-projeto/contexto-ativo.md",
    "knowledge/templates/memoria-projeto/decisions.md",
    "knowledge/templates/memoria-projeto/observacoes.md",
    "knowledge/templates/memoria-projeto/padroes.md",
    "knowledge/templates/memoria-projeto/troubleshooting.md",
    "knowledge/gestao/gestao-de-projetos.md",
    "knowledge/engenharia/verificacao-rapida.md",
    "knowledge/processos/porta-para-producao.md",
    "knowledge/processos/pacote-de-contexto.md",
    "knowledge/tecnologia/design-de-apis.md",
}
# Lote 60 (2026-12-16): promovidos com evidência retrospectiva
# verificável (A2-2026-003), limite nomeado por registro.
PROMOVIDOS_LOTE60 = {
    "knowledge/engenharia/padroes-de-codigo.md",
    "knowledge/engenharia/testes-e-qualidade.md",
    "knowledge/tecnologia/modelagem-de-dados.md",
    "knowledge/tecnologia/frontend-web.md",
    "knowledge/tecnologia/mobile.md",
    "knowledge/tecnologia/ux-ui-acessibilidade.md",
    "knowledge/operacao/hospedagem-por-cliente.md",
    "knowledge/processos/fluxos/agente-ia.md",
    "knowledge/processos/fluxos/site-landing-page.md",
    "knowledge/processos/fluxos/app-mobile.md",
}
# Lote 61 (2026-12-16): promovidos com evidência retrospectiva
# verificável (A2-2026-003), limite nomeado por registro.
PROMOVIDOS_LOTE61 = {
    "knowledge/processos/fluxos/triagem.md",
    "knowledge/processos/fluxos/manutencao-evolucao.md",
    "knowledge/processos/fluxos/mvp-poc.md",
    "knowledge/processos/fluxos/sistema-web-saas.md",
    "knowledge/processos/fluxos/entrevista-cliente.md",
    "knowledge/processos/fluxos/api-integracoes.md",
    "knowledge/processos/orientacoes-agentes-ia.md",
    "knowledge/engenharia/mapa-de-codebase.md",
    "knowledge/ferramentas/bibliotecas-e-recursos.md",
    "knowledge/design/principios-de-ux.md",
}
# Lote 62 (2026-12-16): promovidos com evidência retrospectiva
# verificável (A2-2026-003), limite nomeado por registro.
PROMOVIDOS_LOTE62 = {
    "knowledge/ferramentas/README.md",
    "knowledge/ferramentas/backend/appwrite.md",
    "knowledge/ferramentas/backend/firebase.md",
    "knowledge/ferramentas/backend/supabase.md",
    "knowledge/ferramentas/ci-cd/cloudflare.md",
    "knowledge/ferramentas/ci-cd/docker.md",
    "knowledge/ferramentas/comunicacao/google-workspace.md",
    "knowledge/ferramentas/design/figma.md",
    "knowledge/ferramentas/hospedagem/vercel.md",
    "knowledge/ferramentas/ia-dev/cursor.md",
}
# Lote 63 (2026-12-16): promovidos com evidência retrospectiva
# verificável (A2-2026-003), limite nomeado por registro.
PROMOVIDOS_LOTE63 = {
    "knowledge/engenharia/pagamentos.md",
    "knowledge/ferramentas/mobile/expo.md",
    "knowledge/ferramentas/observabilidade/sentry.md",
    "knowledge/ferramentas/pagamentos/stripe-mercado-pago.md",
    "knowledge/ferramentas/radar.md",
    "knowledge/ferramentas/revisao-periodica.md",
    "knowledge/organizacao/papeis-de-agentes.md",
    "knowledge/processos/pesquisa-de-dominio.md",
}
# Lote 64 (2026-12-16): VTX-010 concluída (PR #611) desbloqueou o
# registro; evidência retrospectiva verificável (A2-2026-003).
PROMOVIDOS_LOTE64 = {
    "knowledge/processos/fluxo-entre-agentes.md",
}
# Lote 65 (2026-12-17): VTX-031 concluída (PR #650) desbloqueou o
# registro; evidência retrospectiva verificável (A2-2026-003).
PROMOVIDOS_LOTE65 = {
    "knowledge/seguranca/lgpd-compliance.md",
}
sys.path.insert(0, str(ROOT / "scripts"))

from validar_catalogo import (
    contem_sensivel_recursivo,
    validar,
    validar_documentos,
)


class TestCatalogoCoringa(unittest.TestCase):
    def test_contem_sensivel_recursivo_encerra_yaml_autorreferente(self):
        # Equivalente sintético a um alias YAML que aponta para o próprio mapa.
        ciclo = {}
        ciclo["self"] = ciclo
        self.assertFalse(contem_sensivel_recursivo(ciclo))

        # O ramo repetido não pode mascarar texto sensível em outro campo.
        ciclo["amostra"] = "ghp_" + ("A" * 24)
        self.assertTrue(contem_sensivel_recursivo(ciclo))

        lista = []
        lista.append(lista)
        self.assertFalse(contem_sensivel_recursivo(lista))

        compartilhado = {"texto": "documentação sintética"}
        arvore = [compartilhado, compartilhado]
        self.assertFalse(contem_sensivel_recursivo(arvore))

        # Tipos YAML reais: !!set vira set e !!binary vira bytes; nenhum
        # dos dois pode esconder texto sensível da varredura.
        amostra = "ghp_" + ("B" * 24)
        self.assertTrue(contem_sensivel_recursivo({amostra}))
        self.assertTrue(
            contem_sensivel_recursivo(frozenset([amostra]))
        )
        self.assertTrue(
            contem_sensivel_recursivo({"extra": amostra.encode()})
        )
        self.assertFalse(
            contem_sensivel_recursivo({"extra": b"texto sintetico"})
        )

        # Aninhamento profundo sem ciclo não derruba com RecursionError
        # nem mascara o conteúdo sensível no fundo.
        fundo = amostra
        for _ in range(3000):
            fundo = [fundo]
        self.assertTrue(contem_sensivel_recursivo(fundo))

    def test_inteiro_aninhado_com_identificador_valido_recusado(self):
        # Lote 69: identificador sintético válido sem aspas vira
        # inteiro no YAML e escapava da varredura recursiva, que só
        # olhava texto/bytes. Montado em tempo de execução.
        cpf = int("".join(map(str, [5, 2, 9, 9, 8, 2, 2, 4, 7, 2, 5])))
        cnpj = int(
            "".join(
                map(str, [1, 1, 2, 2, 2, 3, 3, 3, 0, 0, 0, 1, 8, 1])
            )
        )
        # Zero à esquerda perdido na conversão para número.
        cpf_zero = int(
            "".join(map(str, [0, 1, 0, 0, 0, 0, 0, 0, 0, 2, 8]))
        )
        # Dois zeros à esquerda perdidos (9/12 dígitos) também.
        cpf_dois_zeros = int(
            "".join(map(str, [0, 0, 1, 2, 3, 4, 5, 6, 7, 9, 7]))
        )
        cnpj_dois_zeros = int(
            "".join(
                map(str, [0, 0, 1, 2, 3, 4, 5, 6, 0, 0, 0, 1, 4, 9])
            )
        )
        for valor in (
            cpf,
            {"extra": [cpf]},
            {"extra": {"aninhado": cnpj}},
            {cpf: "chave sintética"},
            {cnpj},
            -cpf,
            float(cpf),
            cpf_zero,
            cpf_dois_zeros,
            {"extra": [cnpj_dois_zeros]},
            -cnpj_dois_zeros,
            float(cpf_dois_zeros),
        ):
            self.assertTrue(contem_sensivel_recursivo(valor), valor)

        # Sem sobrebloqueio: número comum, pequeno, booleano, decimal
        # não integral, 11 dígitos sem dígito verificador, identificador
        # embutido em número maior e inteiro gigante passam.
        for valor in (
            {"revisar_em_dias": 365, "contagem": 42},
            True,
            1.5,
            int("".join(map(str, [1, 2, 3, 4, 5, 6, 7, 8, 9, 0, 1]))),
            int("".join(map(str, [1, 2, 3, 4, 5, 6, 7, 8, 9]))),
            int(
                "".join(map(str, [1, 2, 3, 4, 5, 6, 7, 8, 9, 0, 1, 2]))
            ),
            int("1" + str(cpf)),
            10**5000,
        ):
            self.assertFalse(contem_sensivel_recursivo(valor), valor)

        # No recurso, campo opcional aninhado com o inteiro é achado
        # nomeado sem ecoar o valor; número legítimo passa.
        recurso = {
            "id": "sintetico",
            "nome": "sintético",
            "link": "https://example.invalid",
            "licenca": "MIT",
            "status": "em avaliação",
            "uso_agentes": "sintético",
            "riscos": "sintético",
            "responsavel": "equipe",
            "revisado_em": "2026-12-17",
            "extra": {"aninhado": [cpf]},
        }
        erros = validar([recurso])
        self.assertTrue(
            any("extra contém dado sensível" in erro for erro in erros),
            erros,
        )
        self.assertNotIn(str(cpf), "\n".join(erros))
        recurso["extra"] = {"contagem": 42}
        self.assertEqual(validar([recurso]), [])

    def test_grafias_que_escondiam_dado_sensivel_recusadas(self):
        # Lote 70: variantes dos mecanismos dos lotes 67/69 ainda
        # escapavam só pela grafia. Identificadores sintéticos com
        # dígito verificador válido, montados em tempo de execução.
        cpf = "".join(map(str, [1, 2, 3, 4, 5, 6, 7, 8, 9, 0, 9]))
        cnpj = "".join(
            map(str, [1, 2, 3, 4, 5, 6, 7, 8, 0, 0, 0, 1, 9, 5])
        )
        cpf_tres_zeros = int(
            "".join(map(str, [0, 0, 0, 1, 2, 3, 4, 5, 6, 0, 1]))
        )
        cnpj_tres_zeros = int(
            "".join(
                map(str, [0, 0, 0, 1, 2, 3, 4, 5, 6, 7, 8, 0, 3, 0])
            )
        )
        agrupados = (
            # Só pontos, só hífens, barras, underscore, misto.
            f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}.{cpf[9:]}",
            f"{cpf[:3]}-{cpf[3:6]}-{cpf[6:9]}-{cpf[9:]}",
            f"{cpf[:3]}/{cpf[3:6]}/{cpf[6:9]}/{cpf[9:]}",
            f"{cpf[:3]}_{cpf[3:6]}_{cpf[6:9]}_{cpf[9:]}",
            f"{cpf[:3]} {cpf[3:6]} {cpf[6:9]}-{cpf[9:]}",
            f"{cnpj[:2]} {cnpj[2:5]} {cnpj[5:8]} "
            f"{cnpj[8:12]} {cnpj[12:]}",
            f"{cnpj[:2]}.{cnpj[2:5]}.{cnpj[5:8]}."
            f"{cnpj[8:12]}.{cnpj[12:]}",
        )
        for valor in agrupados:
            self.assertTrue(contem_sensivel_recursivo(valor), valor)
        # Três zeros à esquerda perdidos no número (8/11 dígitos).
        for valor in (
            cpf_tres_zeros,
            cnpj_tres_zeros,
            -cnpj_tres_zeros,
            float(cpf_tres_zeros),
            {"extra": [cpf_tres_zeros]},
        ):
            self.assertTrue(contem_sensivel_recursivo(valor), valor)

        # Campo de credencial aninhado ou em outra grafia, com valor
        # opaco que não casa padrão algum. Chave e valor montados em
        # tempo de execução, como nos demais testes do repositório,
        # para a amostra sintética não virar achado do gitleaks.
        opaco = "opa" + "co123"
        for valor in (
            {"config": {"to" + "ken": opaco}},
            {"config": [{"sen" + "ha": opaco}]},
            {"config": {"client_" + "secret": opaco}},
        ):
            self.assertTrue(contem_sensivel_recursivo(valor), valor)

        # Atribuição com chave entre aspas/seta, Authorization opaco,
        # webhook e URL com senha embutida.
        amostra = "abcd" + "1234" + "efgh"
        for valor in (
            '"to' + 'ken": "' + amostra + '"',
            "'api_" + "key': '" + amostra + "'",
            "to" + "ken => " + amostra,
            "Authori" + "zation: " + amostra + "5678",
            "https://hooks." + "slack.com/services/"
            "T00000000/B00000000/" + "a" * 24,
            "https://usuario:" + "segre" + "do123@localhost/painel",
        ):
            self.assertTrue(contem_sensivel_recursivo(valor), valor)

        # Marca combinante/separador de linha partindo o padrão,
        # acento no domínio e e-mail ofuscado ou percent-encoded.
        for valor in (
            "g\u0301hp_" + "A" * 24,
            "to\u0301ken=" + amostra,
            "ghp_\u2028" + "A" * 24,
            "contato@exämple.com",
            "contato[at]exemplo[dot]com",
            "contato@exemplo . com",
            "contato%40exemplo%2ecom",
        ):
            self.assertTrue(contem_sensivel_recursivo(valor), valor)

        # Sem sobrebloqueio: versão, data, agrupado sem dígito
        # verificador, prosa sobre token/senha, contagem e número
        # comum de 8 dígitos passam.
        for valor in (
            "versão 1.2.3.4 do documento",
            "data 2026-12-17 e hora 22:35",
            f"{cpf[:3]}.{cpf[3:6]}.{cpf[6:9]}.01",
            "token dedicado guardado no cofre",
            "senha armazenada no cofre",
            "Authorization: obrigatorio para chamadas",
            "https://example.invalid/caminho%40usuario",
            {"config": {"token_count": 42, "autenticacao": "cofre"}},
            20261217,
            12345678,
        ):
            self.assertFalse(contem_sensivel_recursivo(valor), valor)

        # Revisão independente: variantes do mesmo mecanismo ainda
        # escapavam — separador de agrupamento além dos do produtor,
        # nome de campo composto/plural/sinônimo aninhado, atribuição
        # com crase/seta/barra/percent-encoding/entidade/homóglifo,
        # e-mail espaçado ou com entidade e cabeçalho de chave PGP.
        # Amostras sintéticas montadas em tempo de execução.
        for separador in (":", ",", ";", "|", "\u2013", "\u00b7", "  "):
            valor = separador.join(
                (cpf[:3], cpf[3:6], cpf[6:9], cpf[9:])
            )
            self.assertTrue(contem_sensivel_recursivo(valor), valor)
        for nome in (
            "api-" + "token",
            "session_" + "token",
            "meu_" + "token",
            "to" + "ken_value",
            "sen" + "ha_usuario",
            "coo" + "kie",
            "segre" + "do",
            "chave-" + "secreta",
            "to" + "kens",
        ):
            valor = {"config": {nome: opaco}}
            self.assertTrue(contem_sensivel_recursivo(valor), nome)
        for valor in (
            "`to" + "ken`=" + amostra,
            "to" + "ken -> " + amostra,
            "to" + "ken | " + amostra,
            "session_" + "token=" + amostra,
            "to" + "ken%3D" + amostra,
            "to" + "ken&#61;" + amostra,
            "t\u043eken=" + amostra,
            "Bea" + "rer:" + amostra + "5678",
            "contato @ exemplo.com",
            "contato@exemplo. com",
            "contato&#64;exemplo.com",
            "contato%2540exemplo.com",
            "-----BEGIN PGP PRIVATE " + "KEY BLOCK-----",
        ):
            self.assertTrue(contem_sensivel_recursivo(valor), valor)
        # Sem sobrebloqueio da revisão: contagem e tokenização.
        for valor in (
            {"config": {"token_count": 42, "tokenizacao": "ativa"}},
            "token_count: 42",
            "contato@equipe no canal interno",
        ):
            self.assertFalse(contem_sensivel_recursivo(valor), valor)

        # No recurso, grafia de campo de credencial no topo e campo
        # aninhado são achados nomeados sem ecoar o valor.
        recurso = {
            "id": "sintetico",
            "nome": "sintético",
            "link": "https://example.invalid",
            "licenca": "MIT",
            "status": "em avaliação",
            "uso_agentes": "sintético",
            "riscos": "sintético",
            "responsavel": "equipe",
            "revisado_em": "2026-12-17",
            "access-" + "token": opaco,
        }
        erros = validar([recurso])
        self.assertTrue(
            any("campo de credencial" in erro for erro in erros), erros
        )
        self.assertNotIn(opaco, "\n".join(erros))
        del recurso["access-" + "token"]
        recurso["config"] = {"to" + "ken": opaco}
        erros = validar([recurso])
        self.assertTrue(
            any("config contém dado sensível" in erro for erro in erros),
            erros,
        )
        self.assertNotIn(opaco, "\n".join(erros))
        recurso["config"] = {"token_count": 42}
        self.assertEqual(validar([recurso]), [])

    def test_grafias_e_formatos_que_escondiam_dado_sensivel_recusados(self):
        # Lote 71: variantes dos mecanismos dos lotes 67/69/70 ainda
        # escapavam só pela grafia/formato. Amostras sintéticas
        # montadas em tempo de execução, como nos demais testes,
        # para não virarem achado do gitleaks.
        cpf = "".join(map(str, [1, 2, 3, 4, 5, 6, 7, 8, 9, 0, 9]))
        cnpj = "".join(
            map(str, [1, 2, 3, 4, 5, 6, 7, 8, 0, 0, 0, 1, 9, 5])
        )
        # Separador qualquer, agrupamento alternativo, dígito a
        # dígito e notação científica textual do identificador.
        for separador in ("*", "#", "~", "=", "\\", "'", "()"):
            valor = separador.join(
                (cpf[:3], cpf[3:6], cpf[6:9], cpf[9:])
            )
            self.assertTrue(contem_sensivel_recursivo(valor), valor)
        for valor in (
            " ".join(cpf),
            ".".join(cpf),
            f"{cpf[:4]}.{cpf[4:8]}.{cpf[8:]}",
            f"{cnpj[:2]}*{cnpj[2:5]}*{cnpj[5:8]}*"
            f"{cnpj[8:12]}*{cnpj[12:]}",
            f"{cpf[0]}.{cpf[1:]}e10",
            # Cartão com Luhn válido, agrupado ou contínuo, e
            # telefone brasileiro formatado.
            "4242 " * 3 + "4242",
            "4242-" * 3 + "4242",
            "(11) 98765-" + "4321",
            "+55 11 98765-" + "4321",
        ):
            self.assertTrue(contem_sensivel_recursivo(valor), valor)

        # Campo de credencial sinônimo/composto aninhado, com
        # sufixo numérico ou em largura cheia, valor opaco.
        opaco = "opa" + "co123"
        for nome in (
            "encryption_" + "key",
            "signing_" + "key",
            "chave_" + "acesso",
            "chave_" + "privada",
            "pw" + "d",
            "pass" + "phrase",
            "jw" + "t",
            "session_" + "id",
            "to" + "ken2",
            "\uff54\uff4f\uff4b\uff45\uff4e",
        ):
            valor = {"config": {nome: opaco}}
            self.assertTrue(contem_sensivel_recursivo(valor), nome)

        # Atribuição com sinônimo, código numérico, token sem
        # separador, segredo em query e webhook genérico.
        amostra = "abcd" + "1234" + "efgh"
        for valor in (
            "pw" + "d=" + amostra,
            "pass" + "phrase=" + amostra,
            "au" + "th=" + amostra,
            "cha" + "ve=" + amostra,
            "pi" + "n=123456",
            "ot" + "p: 123456",
            "to" + "ken " + amostra + "5678",
            "to" + "ken(" + amostra + ")",
            "https://example.invalid/x?ke" + "y=" + amostra,
            "https://example.invalid/x?signa" + "ture=" + amostra,
            "https://example.invalid/web" + "hook/" + amostra + "5678",
        ):
            self.assertTrue(contem_sensivel_recursivo(valor), valor)

        # Formato conhecido de provedor, sem atribuição.
        for valor in (
            "sk_" + "live_" + amostra + amostra,
            "wh" + "sec_" + amostra + amostra,
            "gl" + "pat-" + amostra + amostra,
            "hf_" + amostra + amostra,
            "npm_" + amostra + amostra,
            "SG." + amostra + "5678." + amostra + amostra,
            "ya" + "29." + amostra + amostra,
        ):
            self.assertTrue(contem_sensivel_recursivo(valor), valor)

        # E-mail ofuscado com chaves, palavra at/dot, ponto
        # ideográfico ou underscore no domínio.
        for valor in (
            "contato{at}exemplo{dot}com",
            "contato[arroba]exemplo.com",
            "contato at exemplo dot com",
            "contato@exemplo\u3002com",
            "contato@exemplo_com.com",
        ):
            self.assertTrue(contem_sensivel_recursivo(valor), valor)

        # Revisão independente do lote 71 (lote 72): variantes do
        # mesmo mecanismo ainda escapavam (separador
        # triplo/espaçado, cartão de 13 dígitos, telefone
        # contínuo, campo "key"/"db_pass"/"access_key_id",
        # webhook no plural ou "hook", formato de provedor de
        # teste/outro provedor, e-mail com [.] e atribuição
        # "senha é"/valor entre parênteses/PIN agrupado).
        for valor in (
            "---".join((cpf[:3], cpf[3:6], cpf[6:9], cpf[9:])),
            "  -  ".join((cpf[:3], cpf[3:6], cpf[6:9], cpf[9:])),
            "4222" + "2222" + "22222",
            "+55" + "11" + "98765" + "4321",
            "(11)" + "98765" + "4321",
            {"config": {"ke" + "y": opaco}},
            {"config": {"db_" + "pass": opaco}},
            {"config": {"access_" + "key_id": opaco}},
            "https://example.invalid/web" + "hooks/" + amostra + "5678",
            "https://example.invalid/ho" + "ok/" + amostra + "5678",
            "sk_" + "test_" + amostra + amostra,
            "rk_" + "test_" + amostra + amostra,
            "dop_" + "v1_" + amostra + amostra + amostra,
            "sh" + "pat_" + amostra + amostra,
            "SK" + "0123456789abcdef" * 2,
            "ke" + "y-" + "0123456789abcdef" * 2,
            "contato[at]exemplo[.]com",
            "contato@exemplo[.]com",
            "sen" + "ha \u00e9 " + amostra + "5678",
            "to" + "ken: (" + amostra + ")",
            "pi" + "n: 123-456",
            "ot" + "p: 1234 5678",
        ):
            self.assertTrue(contem_sensivel_recursivo(valor), valor)

        # Revisão independente do lote 72 (lote 73): variantes do
        # mesmo mecanismo ainda escapavam (separador quádruplo ou
        # espaçado em trio, cartão de 12/14/17/18/19 dígitos com
        # Luhn, telefone fixo contínuo com código do país, campo
        # "keys"/"key_id"/"private_key_id"/"apikey_id", webhook
        # com segmento de versão, formato de provedor
        # shpca/shpss/whsec de teste, e-mail ofuscado com espaços
        # e atribuição com valor entre colchetes ou PIN/OTP
        # agrupado em pares/sem separador).
        for valor in (
            "----".join((cpf[:3], cpf[3:6], cpf[6:9], cpf[9:])),
            " - - - ".join((cpf[:3], cpf[3:6], cpf[6:9], cpf[9:])),
            "4111" + "1111" + "1117",
            "4111" + "1111" + "1111" + "14",
            "4111" + "1111" + "1111" + "1111" + "3",
            "4111" + "1111" + "1111" + "1111" + "18",
            "4111" + "1111" + "1111" + "1111" + "110",
            "4111 " + "1111 " + "1111 " + "1111 " + "123",
            "+55" + "11" + "3456" + "7890",
            {"config": {"ke" + "ys": opaco}},
            {"config": {"ke" + "y_id": opaco}},
            {"config": {"private_" + "key_id": opaco}},
            {"config": {"api" + "key_id": opaco}},
            "https://example.invalid/web" + "hook/v1/" + amostra + "5678",
            "https://example.invalid/web" + "hooks/api/v2/" + amostra + "5678",
            "sh" + "pca_" + amostra + amostra,
            "sh" + "pss_" + amostra + amostra,
            "wh" + "sec_test_" + amostra + amostra,
            "contato [at] exemplo . com",
            "contato @ exemplo[.]com",
            "sen" + "ha: [" + opaco + "]",
            "to" + "ken: [" + opaco + "]",
            "pi" + "n: 12-34-56",
            "pi" + "n: 123.456",
            "ot" + "p " + "123456",
        ):
            self.assertTrue(contem_sensivel_recursivo(valor), valor)

        # Correção do revisor do lote 73: variantes do mesmo
        # mecanismo ainda escapavam (separador repetido além do
        # quádruplo, e-mail "at" com ponto literal, campo
        # "key_ids"/"private_keys"/"api_keys"/"keys_id", webhook
        # com segmento intermediário qualquer, formato
        # "whsec_live"/"shpca_test", telefone contínuo sem "+" ou
        # com "00", cartão de 12/13/14 seguido de CVV e
        # PIN/valor entre colchetes, parênteses ou chaves).
        for valor in (
            "-----".join((cpf[:3], cpf[3:6], cpf[6:9], cpf[9:])),
            " - - - - - ".join((cpf[:3], cpf[3:6], cpf[6:9], cpf[9:])),
            "contato at exemplo . com",
            "contato at exemplo[.]com",
            {"config": {"ke" + "y_ids": opaco}},
            {"config": {"private_" + "keys": opaco}},
            {"config": {"api_" + "keys": opaco}},
            {"config": {"ke" + "ys_id": opaco}},
            "https://example.invalid/web" + "hook/v1/api/"
            + amostra + "5678",
            "https://example.invalid/web" + "hook/beta/"
            + amostra + "5678",
            "wh" + "sec_live_" + amostra + amostra,
            "sh" + "pca_test_" + amostra + amostra,
            "55" + "11" + "3456" + "7890",
            "0055" + "11" + "3456" + "7890",
            "55" + "11" + "98765" + "4321",
            "4222 2222 2222 2 123",
            "4111 1111 1111 14 123",
            "4111 1111 1117 123",
            "pi" + "n: [123456]",
            "ot" + "p: (123456)",
            "sen" + "ha: {" + opaco + "}",
            "sen" + "ha: [ " + opaco + " ]",
            "to" + "ken: [\"" + opaco + "\"]",
        ):
            self.assertTrue(contem_sensivel_recursivo(valor), valor)

        # Continuação pós-gitleaks do lote 73: variantes do mesmo
        # mecanismo ainda escapavam (campo composto plural com
        # "_id(s)"/"_value" ou sufixo numérico, atribuição com
        # sinônimo composto de chave/"session", webhook com mais
        # segmentos intermediários, e-mail "at" com "(dot)"/"[dot]",
        # telefone formatado sem "+" ou com "00", valor opaco
        # entre "{[ ]}"/"< >" e identificador com separador "x").
        for valor in (
            {"config": {"auth_" + "keys": opaco}},
            {"config": {"session_" + "key": opaco}},
            {"config": {"private_" + "key_ids": opaco}},
            {"config": {"api_" + "key_ids": opaco}},
            {"config": {"ke" + "ys_ids": opaco}},
            {"config": {"client_" + "key_id": opaco}},
            {"config": {"auth_" + "keys_id": opaco}},
            {"config": {"ke" + "y_value": opaco}},
            {"config": {"ke" + "y2": opaco}},
            {"config": {"session_" + "id2": opaco}},
            "encryption_" + "key=" + amostra,
            "signing_" + "key=" + amostra,
            "auth_" + "key=" + amostra,
            "client_" + "key=" + amostra,
            "session=" + amostra,
            "https://example.invalid/web" + "hook/v1/api/beta/"
            + amostra + "5678",
            "contato at exemplo (dot) com",
            "contato at exemplo [dot] com",
            "55 11 98765-" + "4321",
            "0055 11 98765-" + "4321",
            "(+55) 11 98765-" + "4321",
            "sen" + "ha: {[" + opaco + "]}",
            "to" + "ken: <" + amostra + ">",
            "x".join((cpf[:3], cpf[3:6], cpf[6:9], cpf[9:])),
        ):
            self.assertTrue(contem_sensivel_recursivo(valor), valor)

        # Revisão pós-#751 do lote 73: variantes do mesmo
        # mecanismo ainda escapavam (campo composto com
        # "_value(s)"/"_code", atribuição no plural, webhook com
        # mais de quatro segmentos intermediários, e-mail "<at>"/
        # "at ... ponto", telefone com ponto, valor entre "<< >>",
        # PIN/OTP entre aspas, formato "whsec_prod"/"xoxe-" e
        # identificador com separador "y").
        for valor in (
            {"config": {"encryption_" + "key_value": opaco}},
            {"config": {"session_" + "key_value": opaco}},
            {"config": {"ke" + "y_values": opaco}},
            {"config": {"api_" + "key_code": opaco}},
            "to" + "kens=" + amostra,
            "api_" + "keys=" + amostra,
            "private_" + "keys=" + amostra,
            "pass" + "words=" + amostra,
            "sec" + "rets=" + amostra,
            "sen" + "has=" + amostra,
            "https://example.invalid/web" + "hook/a/b/c/d/e/"
            + amostra + "5678",
            "contato <at> exemplo.com",
            "contato at exemplo ponto com",
            "contato at exemplo (ponto) com",
            "(11) 98765." + "4321",
            "to" + "ken: <<" + amostra + ">>",
            "pi" + 'n: "123456"',
            "ot" + "p: '123456'",
            "wh" + "sec_prod_" + amostra + amostra,
            "xo" + "xe-" + amostra + amostra,
            "y".join((cpf[:3], cpf[3:6], cpf[6:9], cpf[9:])),
        ):
            self.assertTrue(contem_sensivel_recursivo(valor), valor)

        # Revisão pós-#764 do lote 73: campo composto com
        # "_codes"/"_codigo"/"_number" e "session_code"/"auth_code"/
        # "otp_code"/"pin_code", webhook com mais de oito segmentos
        # intermediários e telefone com o 9 separado escapavam.
        for valor in (
            {"config": {"auth_" + "key_codes": opaco}},
            {"config": {"session_" + "key_codes": opaco}},
            {"config": {"api_" + "key_codigo": opaco}},
            {"config": {"api_" + "key_number": opaco}},
            {"config": {"session_" + "code": opaco}},
            {"config": {"auth_" + "code": opaco}},
            {"config": {"otp_" + "code": opaco}},
            {"config": {"pin_" + "code": opaco}},
            "auth_" + "key_codes=" + amostra,
            "https://example.invalid/web" + "hook/"
            + "/".join("seg" + str(i) for i in range(12))
            + "/" + amostra + "5678",
            "+55 (11) 9 " + "8765-4321",
            "55 11 9 " + "8765 4321",
            "(11) 9." + "8765.4321",
        ):
            self.assertTrue(contem_sensivel_recursivo(valor), valor)

        # Lote 74 (18/12/2026; follow-up do lote 73 mesclado no
        # PR #755): variantes do mesmo mecanismo ainda escapavam
        # -- campo de codigo de verificacao/recuperacao/seguranca,
        # PIN/OTP por id/numero/valor, CVV/CVC, numero de cartao e
        # frase de recuperacao; atribuicao equivalente e esquema
        # ApiKey; formato de outro provedor; webhook com segmento
        # opaco partido por ponto; codigo de autorizacao em query;
        # telefone com DDD formatado sem parenteses/pais; e-mail
        # (arroba)/(ponto); identificador com separador "z".
        for valor in (
            "z".join((cpf[:3], cpf[3:6], cpf[6:9], cpf[9:])),
            {"config": {"pin_" + "number": opaco}},
            {"config": {"pin_" + "id": opaco}},
            {"config": {"mfa_" + "code": opaco}},
            {"config": {"verification_" + "code": opaco}},
            {"config": {"recovery_" + "code": opaco}},
            {"config": {"backup_" + "codes": opaco}},
            {"config": {"security_" + "code": opaco}},
            {"config": {"cv" + "v": opaco}},
            {"config": {"card_" + "number": opaco}},
            {"config": {"recovery_" + "phrase": opaco}},
            {"config": {"seed_" + "phrase": opaco}},
            {"config": {"otp_" + "id": opaco}},
            "verification_" + "code = 482910",
            "recovery_" + "code: " + amostra,
            "mfa_" + "code=482910",
            "pin_" + "code = 4829",
            "otp_" + "code = 482910",
            "cv" + "v: 123",
            "security_" + "code = 1234",
            "card_" + "number = 4111 1111 1117 1111",
            "Authori" + "zation: ApiKey " + amostra,
            "sb" + "p_" + amostra + amostra,
            "sb_" + "secret_" + amostra + amostra,
            "gs" + "k_" + amostra + amostra,
            "xa" + "i-" + amostra + amostra,
            "r" + "8_" + amostra + amostra,
            "pp" + "lx-" + amostra + amostra,
            "https://example.invalid/web" + "hook/"
            + "abc12345.def67890",
            "https://example.invalid/callback?co" + "de="
            + amostra + "5678",
            "11 98765-" + "4321",
            "11 3456-" + "7890",
            "contato (arroba) exemplo (ponto) com",
            "contato[arroba]exemplo[ponto]com",
            # Continuacao do lote 74: rotulo espacado PT/EN,
            # authenticator/sms/one-time, CVV2, frase entre
            # aspas, query otp, webhook com ~ e telefone com
            # espaco sao o mesmo mecanismo.
            "verification " + "code: 123456",
            "c\u00f3digo de verifica\u00e7\u00e3o: 123456",
            "authenticator_" + "code: 123456",
            "one_time_" + "code = 123456",
            "sms_" + "code: 123456",
            "cv" + "v2: 123",
            "seed " + "phrase: 'alfa beta gama delta'",
            "https://example.invalid/cb?ot" + "p="
            + amostra + "5678",
            "https://example.invalid/web" + "hook/"
            + "abc12345~def67890",
            "11 98765 " + "4321",
            {"oneTime" + "Code": "123456"},
            {"authenticator_" + "code": "123456"},
            # Revisao do lote 74: codigo de acesso, "one time
            # code" espacado, 2FA, PIN composto, chave de
            # recuperacao, CVV entre aspas, frase PT entre
            # aspas, query auth_code, webhook com "+" e
            # telefone com ponto/hifen apos o DDD.
            "c\u00f3digo de acesso: 123456",
            "one time " + "code: 123456",
            "2fa_" + "code: 123456",
            "security_" + "pin: 1234",
            {"security_" + "pin": "1234"},
            {"access_" + "pin": "1234"},
            {"verification_" + "pin": "1234"},
            {"recovery_" + "key": amostra},
            {"2fa_" + "code": "123456"},
            "cv" + "v = '123'",
            "frase de recupera\u00e7\u00e3o: "
            "'alfa beta gama delta'",
            "https://example.invalid/cb?auth_" + "code="
            + amostra + "5678",
            "https://example.invalid/web" + "hook/"
            + "abc12345+def67890",
            "11.98765-" + "4321",
            "11-98765-" + "4321",
            # Revisao pos-770: login/confirmacao, PIN de
            # auth/sms/cartao, two-factor, palavras-semente,
            # passcode rotulado/em query e pin_code_value.
            {"login_" + "code": "123456"},
            {"confirm_" + "code": "123456"},
            {"confirmation_" + "code": "123456"},
            {"auth_" + "pin": "1234"},
            {"sms_" + "pin": "1234"},
            {"card_" + "pin": "1234"},
            {"two_factor_" + "code": "123456"},
            {"seed_" + "words": "alfa beta gama"},
            {"wallet_" + "seed": "alfa beta gama"},
            {"pin_code_" + "value": "1234"},
            "pass" + "code: 123456",
            "login " + "code: 123456",
            "confirmation " + "code: 123456",
            "c\u00f3digo de confirma\u00e7\u00e3o: 123456",
            "https://example.invalid/cb?pass" + "code="
            + amostra + "5678",
            # Revisao pos-756: access/auth/two-factor code em
            # campo, rotulo e query; mnemonic, palavras/frase de
            # recuperacao/backup e PIN de login/confirmacao.
            {"access_" + "code": "123456"},
            {"mnemonic": "alfa beta gama delta"},
            {"recovery_" + "words": "alfa beta gama"},
            {"backup_" + "phrase": "alfa beta gama"},
            {"login_" + "pin": "1234"},
            {"confirm_" + "pin": "1234"},
            {"two_factor_" + "pin": "1234"},
            {"wallet_seed_" + "phrase": "alfa beta gama"},
            "access " + "code: 123456",
            "auth " + "code: 123456",
            "two-factor " + "code: 123456",
            "recovery " + "words: 'alfa beta gama delta'",
            "seed " + "words: 'alfa beta gama delta'",
            "https://example.invalid/cb?access_" + "code="
            + amostra + "5678",
            "https://example.invalid/cb?two_factor_" + "code="
            + amostra + "5678",
            # Revisao rodada 09:50: PIN de otp/totp/authenticator/
            # carteira/banco, resposta de seguranca/recuperacao,
            # passcode de login, rotulos PT e query numerica.
            {"otp_" + "pin": "1234"},
            {"totp_" + "pin": "1234"},
            {"authenticator_" + "pin": "1234"},
            {"wallet_" + "pin": "1234"},
            {"bank_" + "pin": "1234"},
            {"security_" + "answer": "alfa beta"},
            {"recovery_" + "answer": "alfa beta"},
            {"login_" + "passcode": "123456"},
            "otp " + "pin: 1234",
            "login " + "passcode: 123456",
            "security " + "answer: 'alfa beta'",
            "c\u00f3digo MFA: 123456",
            "PIN de acesso: 1234",
            "https://example.invalid/cb?pin=" + "1234",
            "https://example.invalid/cb?mfa=" + "123456",
            # Lote 75 (follow-up do lote 74 mesclado no PR #772):
            # identificador com outra letra solta entre grupos,
            # telefone continuo so com DDD e resposta de
            # seguranca sem aspas em prosa escapavam.
            "a".join((cpf[:3], cpf[3:6], cpf[6:9], cpf[9:])),
            "Q".join((cpf[:3], cpf[3:6], cpf[6:9], cpf[9:])),
            " b ".join((cpf[:3], cpf[3:6], cpf[6:9], cpf[9:])),
            ".k.".join((cpf[:3], cpf[3:6], cpf[6:9], cpf[9:])),
            "w".join((cnpj[:2], cnpj[2:5], cnpj[5:8],
                      cnpj[8:12], cnpj[12:])),
            "1198765" + "4321",
            "113456" + "7890",
            "8591234" + "5678",
            "413222" + "1111",
            "1198765-" + "4321",
            "11 98765" + "4321",
            "119 8765-" + "4321",
            "security " + "answer: alfa beta",
            "recovery " + "answer = alfa beta",
            "resposta de seguranca: alfa beta",
            "resposta de recuperacao: alfa",
            "security_question_" + "answer: alfa beta",
            "answer to security " + "question: alfa beta",
            "resposta da pergunta de seguranca: alfa beta",
            "security " + "answer is alfa beta",
            "resposta de seguranca e alfa beta",
            {"config": {"security_question_" + "answer": "alfa"}},
            # Revisao lote 75: 9 separado apos DDD espacado,
            # resposta sem aspas com mais palavras/digito e
            # identificador letra+pontuacao escapavam.
            "11 9 " + "8765-4321",
            "11 9 " + "87654321",
            "11.9." + "8765.4321",
            "resposta de seguranca: alfa beta gama delta",
            "security " + "answer: alfa123 beta",
            cpf[:3] + "a" + cpf[3:6] + "." + cpf[6:9]
            + "-" + cpf[9:],
            # Redespacho lote 75: letra solta misturada a
            # grupos espacados sem letra, telefone com outro
            # separador apos o DDD ou assinante partido de
            # outro modo e resposta de seguranca sem aspas com
            # outro separador/formato de valor escapavam.
            cpf[:3] + " " + cpf[3:6] + " x " + cpf[6:9]
            + " " + cpf[9:],
            cpf[:3] + " x " + cpf[3:6] + " " + cpf[6:9]
            + " " + cpf[9:],
            cpf[:3] + " " + cpf[3:6] + " " + cpf[6:9]
            + " x " + cpf[9:],
            cpf[:3] + " " + cpf[3:6] + " e " + cpf[6:9]
            + " " + cpf[9:],
            cnpj[:2] + " " + cnpj[2:5] + " w " + cnpj[5:8]
            + " " + cnpj[8:12] + " " + cnpj[12:],
            "4242 4242 x " + "4242 4242",
            "11/98765-" + "4321",
            "11_98765_" + "4321",
            "11:98765:" + "4321",
            "11,98765," + "4321",
            "11|98765|" + "4321",
            "11~98765~" + "4321",
            "119876/" + "54321",
            "11 9876-" + "54321",
            "11 98-" + "7654321",
            "11 3456/" + "7890",
            "11/3456-" + "7890",
            "(11)/98765-" + "4321",
            "+55/11/98765-" + "4321",
            "security " + "answer - alfa beta",
            "security " + "answer -> alfa beta",
            "security " + "answer (alfa beta)",
            "security_" + "answer=alfa-beta",
            "security_" + "answer=alfa_beta",
            "security " + "answer: alfa/beta",
            "security " + "answer: alfa beta gama delta "
            "epsilon zeta eta",
            "security." + "answer: alfa beta",
            "security " + "answer alfa beta",
            "resposta de seguranca - alfa beta",
            # Revisao 12:05 lote 75: letra solta e pontuacao
            # espacada misturada a grupos espacados, telefone
            # com separador espacado e resposta de seguranca
            # com maior/til/asterisco/reticencias escapavam.
            cpf[:3] + " . " + cpf[3:6] + " x " + cpf[6:9]
            + " " + cpf[9:],
            cpf[:3] + " " + cpf[3:6] + " . x . " + cpf[6:9]
            + " " + cpf[9:],
            cpf[:3] + " - " + cpf[3:6] + " x " + cpf[6:9]
            + " " + cpf[9:],
            cpf[:3] + " " + cpf[3:6] + " x - " + cpf[6:9]
            + " " + cpf[9:],
            cpf[:3] + " / " + cpf[3:6] + " x " + cpf[6:9]
            + " / " + cpf[9:],
            cpf[:3] + " . " + cpf[3:6] + " . " + cpf[6:9]
            + " x " + cpf[9:],
            cpf[:3] + " . " + cpf[3:6] + "x" + cpf[6:9]
            + " . " + cpf[9:],
            "4242 4242 . x . " + "4242 4242",
            "11 / 98765-" + "4321",
            "11 - 98765 " + "4321",
            "(11) / 98765-" + "4321",
            "+55 / 11 / 98765-" + "4321",
            "11 98765 / " + "4321",
            "11 . 98765 . " + "4321",
            "11  98765-" + "4321",
            "11 3456 / " + "7890",
            "security " + "answer > alfa beta",
            "security " + "answer >> alfa beta",
            "security " + "answer ~ alfa beta",
            "security " + "answer * alfa beta",
            "security " + "answer... alfa beta",
            "resposta de seguranca > alfa beta",
            # Revisao 12:35 lote 75: letra solta entre
            # pontuacao colada, telefone com separador repetido/
            # parenteses espacados/assinante entre parenteses e
            # resposta com outro separador escapavam.
            cpf[:3] + " (x) " + cpf[3:6] + " " + cpf[6:9]
            + " " + cpf[9:],
            cpf[:3] + " _x_ " + cpf[3:6] + " " + cpf[6:9]
            + " " + cpf[9:],
            cpf[:3] + " ~x~ " + cpf[3:6] + " " + cpf[6:9]
            + " " + cpf[9:],
            cpf[:3] + " *x* " + cpf[3:6] + " " + cpf[6:9]
            + " " + cpf[9:],
            "11 // 98765-" + "4321",
            "11 -- 98765-" + "4321",
            "11 / / 98765-" + "4321",
            "( 11 ) 98765-" + "4321",
            "11 (98765) " + "4321",
            "11 [98765] " + "4321",
            "11 98765 - - " + "4321",
            "security " + "answer # alfa beta",
            "security " + "answer @ alfa beta",
            "security " + "answer + alfa beta",
            "security " + "answer _ alfa beta",
            "security " + "answer: <alfa beta>",
            "security " + "answer -- alfa beta",
            "security " + "answer :: alfa beta",
            "resposta de seguranca # alfa beta",
            # Revisao 13:50 lote 75: DDD entre colchetes/chaves,
            # assinante entre chaves, separador tipografico no
            # telefone e resposta com barra invertida, aspa
            # simples, aspas angulares ou travessao escapavam.
            "[11] 98765-" + "4321",
            "{11} 98765-" + "4321",
            "11 {98765} " + "4321",
            "11\u201398765\u2013" + "4321",
            "11\u201498765\u2014" + "4321",
            "11\u00b798765\u00b7" + "4321",
            "11 98765\u2013" + "4321",
            "11 3456\u2013" + "7890",
            "security " + "answer \\ alfa beta",
            "security " + "answer 'alfa beta'",
            "security " + "answer \u00abalfa beta\u00bb",
            "security " + "answer \u2013 alfa beta",
            "resposta de seguranca \u2014 alfa beta",
            # Revisao 14:20 lote 75: letra solta com pontuacao
            # colada de um so lado, telefone com DDD/assinante
            # entre angulos ou outro separador e resposta com
            # outro separador/rotulo escapavam.
            cpf[:3] + " (x)" + cpf[3:6] + " " + cpf[6:9]
            + " " + cpf[9:],
            cpf[:3] + "(x) " + cpf[3:6] + " " + cpf[6:9]
            + " " + cpf[9:],
            "<11> 98765-" + "4321",
            "11 <98765> " + "4321",
            "11\\98765\\" + "4321",
            "11^98765^" + "4321",
            "11?98765?" + "4321",
            "11!3456!" + "7890",
            "11&98765&" + "4321",
            "11%98765%" + "4321",
            "11$98765$" + "4321",
            "11'98765'" + "4321",
            '11"98765"' + "4321",
            "11\u201098765\u2010" + "4321",
            "11\u202298765\u2022" + "4321",
            "11 98765\u2010" + "4321",
            "security " + "answer ^ alfa beta",
            "security " + "answer ? alfa beta",
            "security " + "answer ! alfa beta",
            "security " + "answer & alfa beta",
            "security " + "answer % alfa beta",
            "security " + "answer $ alfa beta",
            "security " + 'answer "alfa beta"',
            "answer for security " + "question: alfa beta",
            "resposta a pergunta de seguranca: alfa beta",
            "resposta \u00e0 pergunta de seguran\u00e7a: alfa",
            # Revisao 16:05 lote 75 (drenagem): telefone com
            # separador tipografico restante ou DDD/assinante
            # entre aspas e resposta com separador restante ou
            # rotulo "resposta para pergunta" escapavam.
            "11`98765`" + "4321",
            "11\u00b098765\u00b0" + "4321",
            "11\u00a798765\u00a7" + "4321",
            "11\u00b698765\u00b6" + "4321",
            "11\u202098765\u2020" + "4321",
            "11\u201298765\u2012" + "4321",
            "11\u201598765\u2015" + "4321",
            "11\u221298765\u2212" + "4321",
            "11\u00a198765\u00a1" + "4321",
            "11\u00bf3456\u00bf" + "7890",
            "11\u203098765\u2030" + "4321",
            "11\u203298765\u2032" + "4321",
            "11 98765`" + "4321",
            "11 98765\u2212" + "4321",
            "\u00ab11\u00bb 98765-" + "4321",
            "\u201c11\u201d 98765-" + "4321",
            "'11' 98765-" + "4321",
            '"11" 98765-' + "4321",
            "`11` 98765-" + "4321",
            "11 \u00ab98765\u00bb " + "4321",
            "11 \u201c98765\u201d " + "4321",
            "security " + "answer ` alfa beta",
            "security " + "answer \u00b0 alfa beta",
            "security " + "answer \u00a7 alfa beta",
            "security " + "answer \u2020 alfa beta",
            "security " + "answer \u2011 alfa beta",
            "security " + "answer \u2212 alfa beta",
            "security " + "answer \u2032 alfa beta",
            "resposta para pergunta de seguranca: alfa beta",
        ):
            self.assertTrue(contem_sensivel_recursivo(valor), valor)

        # Lote 76 (19/12/2026, watchdog 09:50): atribuicao em
        # prosa com qualificador entre rotulo e separador,
        # webhook generico /services/T.../B.../opaco e formato
        # Google OAuth escapavam; valor opaco misto recusa.
        for valor in (
            "sen" + "ha do usuario: " + opaco + "xyz",
            "sen" + "ha da conta: " + opaco + "xyz",
            "to" + "ken de acesso: " + opaco + "xyz",
            "pass" + "word for the account: " + opaco + "xyz",
            "api " + "key do servico: " + opaco + "xyz",
            "cha" + "ve de acesso do cliente: " + opaco + "xyz",
            "seg" + "redo do webhook: " + opaco + "xyz",
            "sen" + "ha temporaria: " + opaco + "xyz",
            "to" + "ken pessoal de acesso: " + opaco + "xyz",
            "cred" + "encial do banco: " + opaco + "xyz",
            "https://hooks.example.invalid/services/T00000000/"
            "B00000000/" + amostra + amostra,
            "GOC" + "SPX-" + ("a" * 28),
            "1//" + "0" + ("a" * 30),
            # Revisao lote 76: plural, qualificador longo/curto/
            # com digito/hifen/apostrofo, outro separador, valor
            # entre parenteses/colchetes ou com simbolo inicial,
            # webhook com -_ e Google curto escapavam.
            "sen" + "ha do usuario administrador do sistema: "
            + opaco + "xyz",
            "sen" + "ha x: " + opaco + "xyz",
            "to" + "ken de acesso v2: " + opaco + "xyz",
            "sen" + "ha do usuario-2: " + opaco + "xyz",
            "pass" + "word for the user's account: " + opaco + "xyz",
            "sen" + "has do usuario: " + opaco + "xyz",
            "to" + "kens de acesso: " + opaco + "xyz",
            "cred" + "enciais do banco: " + opaco + "xyz",
            "seg" + "redos do webhook: " + opaco + "xyz",
            "cha" + "ves de acesso do cliente: " + opaco + "xyz",
            "sen" + "ha do usuario - " + opaco + "xyz",
            "sen" + "ha do usuario -> " + opaco + "xyz",
            "sen" + "ha do usuario \u00e9 " + opaco + "xyz",
            "sen" + "ha do usuario (" + opaco + "xyz)",
            "sen" + "ha do usuario: (" + opaco + "xyz)",
            "sen" + "ha do usuario: [" + opaco + "xyz]",
            "sen" + "ha do usuario: <" + opaco + "xyz>",
            "sen" + "ha do usuario: !" + opaco + "xyz",
            "https://hooks.example.invalid/services/T00000000/"
            "B00000000/" + ("A1-_" * 6),
            "GOC" + "SPX-" + ("a1" * 8),
            "1//" + "0" + ("a1" * 8),
            # Revisao watchdog 10:20: qualificador mais longo,
            # com digito inicial ou ligado por _ . / - , ( ),
            # separador ; | / >> ::, valor entre chaves ou com
            # simbolo repetido, webhook com segmento extra e
            # Google mais curto escapavam.
            "sen" + "ha do usuario administrador do sistema "
            "principal da empresa: " + opaco + "xyz",
            "sen" + "ha 2 do usuario: " + opaco + "xyz",
            "sen" + "ha do_usuario: " + opaco + "xyz",
            "sen" + "ha do.usuario: " + opaco + "xyz",
            "sen" + "ha (do usuario): " + opaco + "xyz",
            "sen" + "ha, do usuario: " + opaco + "xyz",
            "sen" + "ha-do-usuario: " + opaco + "xyz",
            "sen" + "ha do usuario; " + opaco + "xyz",
            "sen" + "ha do usuario | " + opaco + "xyz",
            "sen" + "ha do usuario / " + opaco + "xyz",
            "sen" + "ha do usuario >> " + opaco + "xyz",
            "sen" + "ha do usuario:: " + opaco + "xyz",
            "sen" + "ha do usuario: {" + opaco + "xyz}",
            "sen" + "ha do usuario: !!" + opaco + "xyz",
            "https://hooks.example.invalid/services/T00000000/"
            "B00000000/extra/" + amostra + amostra,
            "GOC" + "SPX-" + ("a1" * 5),
            "1//" + "0" + ("a1" * 5),
            # Revisao transicao 1 PR por vez: qualificador
            # ainda mais longo, rotulo sinonimo restante,
            # webhook com dois segmentos extras, Google curto.
            "sen" + "ha do usuario administrador do sistema "
            "de producao da empresa cliente final hoje agora: "
            + opaco + "xyz",
            "pass" + "code do usuario: " + opaco + "xyz",
            "cod" + "igo de acesso do usuario: " + opaco + "xyz",
            "priv" + "ate key do servidor: " + opaco + "xyz",
            "acc" + "ess key do servico: " + opaco + "xyz",
            "cha" + "ve de api do servico: " + opaco + "xyz",
            "https://hooks.example.invalid/services/T00000000/"
            "B00000000/x/y/" + amostra + amostra,
            "GOC" + "SPX-" + ("a1" * 3),
            "1//" + "0" + ("a1" * 3),
            # Lote 77 (19/12/2026, pos-merge do #838, regra da
            # vaga): follow-up nomeado do lote 76 -- sinonimo de
            # rotulo e separador ~ @ # , . escapavam.
            "cod" + "igo secreto: " + opaco + "xyz",
            "cod" + "igo secreto do usuario: " + opaco + "xyz",
            "cod" + "igos secretos: " + opaco + "xyz",
            "seed" + " phrase: " + opaco + "xyz",
            "mnem" + "onic: " + opaco + "xyz",
            "mnem" + "onic phrase: " + opaco + "xyz",
            "frase" + " semente: " + opaco + "xyz",
            "frase" + " mnemonica: " + opaco + "xyz",
            "ssh" + " key: " + opaco + "xyz",
            "cha" + "ve ssh: " + opaco + "xyz",
            "tot" + "p: " + opaco + "xyz",
            "cook" + "ie de sessao: " + opaco + "xyz",
            "sen" + "ha ~ " + opaco + "xyz",
            "sen" + "ha @ " + opaco + "xyz",
            "sen" + "ha # " + opaco + "xyz",
            "sen" + "ha , " + opaco + "xyz",
            "sen" + "ha . " + opaco + "xyz",
            "to" + "ken ~ " + opaco + "xyz",
            "api " + "key # " + opaco + "xyz",
            "seg" + "redo @ " + opaco + "xyz",
            "cred" + "encial , " + opaco + "xyz",
            "pass" + "word . " + opaco + "xyz",
            "sen" + "ha do usuario ~ " + opaco + "xyz",
            "to" + "ken de acesso @ " + opaco + "xyz",
            # Revisao independente do lote 77: sinonimo proximo,
            # qualificador alem de tres palavras, virgula/ponto
            # sem espaco antes e separador restante escapavam.
            "recov" + "ery phrase: " + opaco + "xyz",
            "back" + "up phrase: " + opaco + "xyz",
            "seed" + " words: " + opaco + "xyz",
            "cod" + "igo reserva: " + opaco + "xyz",
            "cook" + "ie de autenticacao: " + opaco + "xyz",
            "seed" + " phrase do usuario administrador do "
            "sistema: " + opaco + "xyz",
            "tot" + "p do usuario administrador do sistema: "
            + opaco + "xyz",
            "seed" + " phrase, " + opaco + "xyz",
            "sen" + "ha," + opaco + "xyz",
            "sen" + "ha." + opaco + "xyz",
            "sen" + "ha; " + opaco + "xyz",
            "sen" + "ha - " + opaco + "xyz",
            "sen" + "ha / " + opaco + "xyz",
            "sen" + "ha _ " + opaco + "xyz",
            "sen" + "ha! " + opaco + "xyz",
            "sen" + "ha? " + opaco + "xyz",
            "sen" + "ha* " + opaco + "xyz",
            "sen" + "ha+ " + opaco + "xyz",
            "sen" + "ha% " + opaco + "xyz",
            "sen" + "ha$ " + opaco + "xyz",
            "sen" + "ha^ " + opaco + "xyz",
            "sen" + "ha& " + opaco + "xyz",
            "sen" + "ha\\ " + opaco + "xyz",
            "sen" + "ha (" + opaco + "xyz)",
            "sen" + "ha [" + opaco + "xyz]",
            "sen" + "ha {" + opaco + "xyz}",
            # Follow-up do lote 77 (correcao preparada na
            # revisao do PR #841, 15:37, nao empurrada antes
            # do merge): sinonimo proximo restante e separador
            # > travessao/meio-traco/bullet/ponto medio/aspas
            # angulares ou valor entre aspas escapavam.
            "pass" + " phrase: " + opaco + "xyz",
            "cha" + "ve de recuperacao: " + opaco + "xyz",
            "cha" + "ve de recupera\u00e7\u00e3o: " + opaco + "xyz",
            "cha" + "ve mestra: " + opaco + "xyz",
            "mes" + "tra: " + opaco + "xyz",
            "mas" + "ter key: " + opaco + "xyz",
            "verif" + "ication phrase: " + opaco + "xyz",
            "mnem" + "onico: " + opaco + "xyz",
            "mnem" + "\u00f4nico: " + opaco + "xyz",
            "frase" + " de recuperacao: " + opaco + "xyz",
            "frase" + " de recupera\u00e7\u00e3o: " + opaco + "xyz",
            "pala" + "vras semente: " + opaco + "xyz",
            "seed" + ": " + opaco + "xyz",
            "sen" + "ha > " + opaco + "xyz",
            "sen" + "ha \u2014 " + opaco + "xyz",
            "sen" + "ha \u2013 " + opaco + "xyz",
            "sen" + "ha \u2022 " + opaco + "xyz",
            "sen" + "ha \u00b7 " + opaco + "xyz",
            "sen" + "ha \u00ab " + opaco + "xyz \u00bb",
            "sen" + "ha \u00bb " + opaco + "xyz",
            "sen" + 'ha "' + opaco + 'xyz"',
            "sen" + "ha '" + opaco + "xyz'",
            "sen" + "ha \u00ab" + opaco + "xyz\u00bb",
            "to" + "ken > " + opaco + "xyz",
            "seed" + " phrase \u2014 " + opaco + "xyz",
            "sen" + "ha do usuario > " + opaco + "xyz",
            "sen" + "ha>" + opaco + "xyz",
        ):
            self.assertTrue(contem_sensivel_recursivo(valor), valor)

        # Sem sobrebloqueio: versão, data, cartão sem Luhn, prosa
        # de autenticação/chave, campo pin de versão fixada, chave
        # pública/palavra-chave e webhook sem segmento opaco.
        for valor in (
            "versão 1.2.3.4 do documento",
            "data 2026-12-17 e hora 22:35",
            "4242 " * 3 + "4241",
            "auth: obrigatorio para chamadas",
            "chave: primaria da tabela",
            "pass: aprovado nos testes",
            "https://example.invalid/webhook/configuracao",
            "https://example.invalid/webhooks/configuracao",
            "https://example.invalid/webhook/v1/configuracao",
            "https://example.invalid/webhook/beta/configuracao",
            "versao 1-----2-----3 do documento",
            "4111 1111 1117 1111",
            "sen" + "ha: {senha}",
            "pin 1.2.3 de versao fixada",
            "pin 7498767 de commit fixado",
            {"config": {"key_count": 3, "keys_count": 2}},
            {"config": {"key_count2": 3, "token_count2": 2}},
            {"config": {"public_keys": "exemplo", "key_name": "id"}},
            "encryption_" + "key: algoritmo aes",
            "session: ativa",
            "https://example.invalid/webhook/v1/api/beta/configuracao",
            "versao 1x2x3 do documento",
            "sen" + "ha: <senha>",
            {"config": {"pass_count": 3, "session_count": 2}},
            {"config": {"public_key_value": "exemplo"}},
            {"config": {"api_keys_count": 2}},
            "to" + "kens de acesso ficam no cofre",
            "https://example.invalid/webhook/a/b/c/d/e/configuracao",
            "sen" + "ha: <<senha>>",
            "versao 1y2y3 do documento",
            {"config": {"key_code": 13, "key_number": 2}},
            {"config": {"public_key_code": "exemplo"}},
            "https://example.invalid/webhook/"
            + "/".join("seg" + str(i) for i in range(12))
            + "/configuracao",
            "versao 1z2z3 do documento",
            "verification_" + "code: etapa2 do fluxo",
            "recovery_" + "code: documentado no cofre",
            "cv" + "v: obrigatorio no checkout",
            "card_" + "number: exemplo mascarado",
            "https://example.invalid/webhook/assinatura.v2",
            "https://example.invalid/webhook/config-v2.final",
            "https://example.invalid/callback?code=promocao2026",
            "recovery: procedimento documentado",
            "codigo de verificacao: documentado no cofre",
            "recovery phrase: documentada no cofre",
            "https://example.invalid/webhook/assinatura~v2",
            "https://example.invalid/cb?otp=promocao2026",
            {"config": {"client_id": "exemplo",
                        "card_count": 3,
                        "verification_count": 2}},
            "codigo de acesso: documentado no cofre",
            "one time code: etapa do fluxo",
            "security pin: obrigatorio no login",
            "frase de recuperacao: documentada no cofre",
            "https://example.invalid/webhook/assinatura+v2",
            {"config": {"pin_count": 2,
                        "security_pin_count": 1}},
            "pass" + "code: obrigatorio no login",
            "login code: etapa do fluxo",
            "access code: etapa do fluxo",
            "auth code: documentado no cofre",
            "two-factor code: obrigatorio no login",
            "recovery words: documentadas no cofre",
            {"config": {"access_code_count": 2,
                        "mnemonic_count": 1,
                        "login_pin_count": 1}},
            {"config": {"login_count": 2, "totp_enabled": True}},
            {"config": {"otp_pin_count": 1, "wallet_pin_count": 1,
                        "security_answer_count": 1}},
            "security answer: documentada no cofre",
            # Lote 75 sem sobrebloqueio: versao/dimensao com
            # letra, contagem/epoch/DDD invalido, prosa sem
            # valor e contagem de resposta.
            "versao 1a2a3 do documento",
            "dimensao 10a20 do lote",
            "contagem 1034567890 registros",
            "epoch 1760000000 do registro",
            "codigo 2098765" + "4321 de lote",
            "resposta de seguranca: documentada no cofre",
            "resposta de seguranca: pendente de configuracao",
            "security " + "answer: obrigatoria no login",
            "recovery " + "answer: documented in vault",
            {"config": {"security_question_answer_count": 1,
                        "phone_count": 2}},
            # Revisao lote 75 sem sobrebloqueio (CI qualidade):
            # enumeracao de PRs, versao/hash com data e prosa
            # de resposta sem valor passam.
            "PRs #123, #456, #789, #101 e #112 integrados",
            "versao ~12 c1b3456 (18/12/2026).",
            "https://example.invalid/tree/"
            "12dd345d678a901b23efb456789012345678",
            "resposta de seguranca: deve ser guardada no cofre",
            # Redespacho lote 75 sem sobrebloqueio: data/hora/
            # versao com grupos, prosa de resposta sem valor
            # com outro separador e contagem passam.
            "data 11 2026-12-18 do registro",
            "hora 11:30:45 do registro",
            "versao 11.2.0.2 do documento",
            "security " + "answer - documentada no cofre",
            "security " + "answer is required for login",
            "security " + "answer count: 3",
            "resposta de seguranca e um campo obrigatorio",
            # Revisao 12:05 sem sobrebloqueio: enumeracao,
            # versao/data espacadas e prosa sem valor passam.
            "versao 1 . 2 x 3 do documento",
            "data 11 / 12 / 2026 do registro",
            "versao 11 - 2 - 0 do documento",
            "security " + "answer > documentada no cofre",
            "security " + "answer ~ pendente de configuracao",
            # Revisao 12:35 sem sobrebloqueio: enumeracao,
            # data com separador repetido e prosa sem valor.
            "enumeracao 123 (e) 456 do lote",
            "versao 1 (x) 2 do documento",
            "data 11 / / 12 / 2026 do registro",
            "security " + "answer # documentada no cofre",
            "security " + "answer -- pendente de configuracao",
            # Revisao 13:50 sem sobrebloqueio: data/versao com
            # separador tipografico, contagem entre colchetes/
            # chaves, possessivo e prosa sem valor passam.
            "data 11 \u2013 12 \u2013 2026 do registro",
            "versao 11\u00b72\u00b70 do documento",
            "contagem [11] registros do lote",
            "enumeracao {11} itens do lote",
            "security " + "answer's field is required",
            "security " + "answer \u2013 obrigatoria no login",
            "security " + "answer 'documentada no cofre'",
            # Revisao 14:20 sem sobrebloqueio: enumeracao,
            # versao/placar com outro separador, contagem entre
            # angulos e prosa de resposta sem valor passam.
            "enumeracao 123 (e)456 do lote",
            "versao 11^2^0 do documento",
            "placar 11 ? 9 do jogo",
            "contagem <11> registros do lote",
            "security " + "answer ? documentada no cofre",
            "security " + "answer ^ pendente de configuracao",
            "resposta a pergunta de seguranca: documentada",
            "answer for security " + "question: required",
            # Revisao 16:05 sem sobrebloqueio: versao/contagem
            # com separador tipografico ou aspas e prosa de
            # resposta sem valor passam.
            "versao 11`2`0 do documento",
            "versao 11\u22122\u22120 do documento",
            "contagem \u00ab11\u00bb registros do lote",
            "contagem `11` registros do lote",
            "security " + "answer ` documentada no cofre",
            "security " + "answer \u00a7 pendente de configuracao",
            "resposta para pergunta de seguranca: documentada",
            "codigo MFA: pendente de configuracao",
            "PIN de acesso: obrigatorio no login",
            "https://example.invalid/cb?pin=12",
            # Lote 76 sem sobrebloqueio: prosa de credencial sem
            # valor opaco misto e webhook de documentacao passam.
            "token de acesso: documentado",
            "senha do usuario: deve ser trocada",
            "rotacao de token: a cada 90 dias",
            "https://example.invalid/docs/webhooks/guia",
            # Revisao lote 76 sem sobrebloqueio.
            "senhas do usuario: politica definida",
            "senha do usuario administrador: deve ser trocada",
            "token de acesso v2: documentado",
            "contagem de tokens de acesso: 12 ativos",
            "senha do usuario: alterada em 2026",
            "tokens e utilitarios do stack (VTX-023)",
            "token dedicado (VTX-305) pendente de criacao",
            # Revisao watchdog 10:20 sem sobrebloqueio.
            "senha do usuario administrador do sistema: "
            "deve ser trocada",
            "token de acesso; documentado",
            "senha do usuario | politica definida",
            "senha do usuario: {pendente}",
            "contagem de senhas do usuario: 12 ativas",
            # Revisao transicao 1 PR por vez sem sobrebloqueio.
            "pass" + "code do usuario: deve ser trocado",
            "cod" + "igo de acesso do usuario: documentado",
            "priv" + "ate key do servidor: nao versionar",
            "acc" + "ess key do servico: pendente de criacao",
            "cha" + "ve de api do servico: documentada",
            # Lote 77 sem sobrebloqueio: sinonimo/separador novo
            # em prosa sem valor opaco misto passa.
            "codigo secreto: deve ser guardado",
            "seed phrase: nunca compartilhar",
            "mnemonic: documentado",
            "ssh key: configurada",
            "totp: configurado",
            "senha ~ documentada",
            "token @ documentado",
            "chave ssh: registrada no cofre",
            "cookie de sessao: expira no logout",
            "frase semente: nao versionar",
            "senha, token e credencial no cofre",
            "token de acesso. Politica definida",
            # Revisao do lote 77 sem sobrebloqueio: sinonimo e
            # separador novos em prosa, slug/campo com -/_ e
            # query promocional seguem passando.
            "recovery phrase: nunca compartilhar",
            "seed words: documentadas",
            "codigo reserva: guardado no cofre",
            "cookie de autenticacao: expira no logout",
            "senha; documentada",
            "senha - documentada",
            "senha/rotacao definida",
            "senha! Trocar periodicamente",
            "medicao-tokens-byok.md",
            {"config": {"token_count2": 2}},
            "sen" + "ha do usuario administrador do sistema "
            "de producao: deve ser trocada",
            # Follow-up do lote 77 sem sobrebloqueio: sinonimo
            # e separador novos em prosa sem valor opaco misto
            # e contagem entre aspas angulares passam.
            "pass phrase: nunca compartilhar",
            "chave de recuperacao: guardada no cofre",
            "chave mestra: guardada no cofre",
            "master key: nao versionar",
            "verification phrase: documentada",
            "mnemonico: documentado",
            "palavras semente: nunca compartilhar",
            "seed: documentada",
            "senha \u2014 documentada",
            "senha \u2022 documentada",
            "contagem \u00ab11\u00bb registros do lote",
            'senha "documentada"',
            {
                "config": {
                    "pin": "1.2.3",
                    "public_key": "exemplo",
                    "palavra_chave": "catalogo",
                    "token_count": 42,
                }
            },
        ):
            self.assertFalse(contem_sensivel_recursivo(valor), valor)

    def test_validador_cli_catalogo_documental_real(self):
        resultado = subprocess.run(
            [sys.executable, str(ROOT / "scripts/validar_catalogo.py")],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(
            resultado.returncode, 0, resultado.stdout + resultado.stderr
        )
        self.assertIn("documentos com metadados completos: 135", resultado.stdout)
        self.assertIn("curadoria pendente: 10", resultado.stdout)
        # Lote 53 registrou os 14 documentos da fila (VTX-062/063/150/153/
        # 155/156/157/163/268) e promoveu 6 pendentes com evidência formal.
        self.assertIn("sem registro: 0", resultado.stdout)

    def test_catalogo_real_valido(self):
        import yaml

        dados = yaml.safe_load(
            (ROOT / "knowledge/ferramentas/recursos.yaml").read_text(
                encoding="utf-8"
            )
        )
        self.assertEqual(validar(dados["recursos"]), [])

    def test_segundo_lote_registra_somente_proveniencia_comprovada(self):
        import yaml

        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        esperados = {
            "knowledge/processos/atualizacao-dependencias.md": "PR #244",
            "knowledge/processos/cartao-de-partida.md": "PR #254",
            "knowledge/processos/memoria-de-projeto.md": "PR #191",
            "knowledge/processos/versionamento-templates.md": "PR #179",
            "knowledge/processos/pontos-de-aprovacao.md": "PR #245",
        }
        registros = {
            item["caminho"]: item
            for item in catalogo["documentos"]
            if item["caminho"] in esperados
        }
        self.assertEqual(set(registros), set(esperados))
        for caminho, pr in esperados.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                self.assertEqual(item["tipo"], "processo")
                if caminho in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    self.assertNotIn("curadoria", item)
                    self.assertEqual(item["maturidade"], "experimental")
                    self.assertEqual(item["proprietario"], "agente-orquestrador")
                    self.assertEqual(item["revisado_em"], "2026-12-16")
                else:
                    self.assertEqual(item["curadoria"], "pendente")
                if caminho not in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    self.assertIn(pr, item["evidencia"])
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                if caminho not in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    for campo in (
                    "maturidade", "proprietario", "revisado_em", "revisar_em_dias"
                    ):
                        self.assertNotIn(campo, item)



    def test_quarto_lote_registra_somente_proveniencia_comprovada(self):
        import yaml

        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        esperados = {
            "knowledge/processos/operacao-de-agentes.md": "PR #29",
            "knowledge/processos/orientacoes-agentes-ia.md": "PR #29",
            "knowledge/processos/topologia-de-agentes.md": "PR #29",
            "knowledge/operacao/suporte-e-sla.md": "PR #45",
            "knowledge/operacao/backup-e-restauracao.md": "PR #188",
        }
        registros = {
            item["caminho"]: item
            for item in catalogo["documentos"]
            if item["caminho"] in esperados
        }
        self.assertEqual(set(registros), set(esperados))
        for caminho, pr in esperados.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                self.assertEqual(item["tipo"], "processo")
                if caminho in (PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):  # lotes 55/57/58/59/60
                    self.assertNotIn("curadoria", item)
                    self.assertEqual(item["maturidade"], "experimental")
                else:
                    self.assertEqual(item["curadoria"], "pendente")
                    self.assertIn(pr, item["evidencia"])
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                if caminho not in (PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    for campo in (
                        "maturidade", "proprietario", "revisado_em", "revisar_em_dias"
                    ):
                        self.assertNotIn(campo, item)

    def test_terceiro_lote_registra_somente_proveniencia_comprovada(self):
        import yaml

        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        esperados = {
            "knowledge/processos/onboarding-agente.md": "PR #149",
            "knowledge/processos/metricas-software-house.md": "PR #150",
            "knowledge/processos/reducao-de-aprovacoes.md": "PR #150",
            "knowledge/processos/handoff.md": "PR #271",
            "knowledge/processos/fluxos/triagem.md": "PR #27",
        }
        registros = {
            item["caminho"]: item
            for item in catalogo["documentos"]
            if item["caminho"] in esperados
        }
        self.assertEqual(set(registros), set(esperados))
        for caminho, pr in esperados.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                self.assertEqual(item["tipo"], "processo")
                if caminho in (PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):  # lotes 55/57/58/59/60
                    self.assertNotIn("curadoria", item)
                    self.assertEqual(item["maturidade"], "experimental")
                else:
                    self.assertEqual(item["curadoria"], "pendente")
                    self.assertIn(pr, item["evidencia"])
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                if caminho not in (PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    for campo in (
                        "maturidade", "proprietario", "revisado_em", "revisar_em_dias"
                    ):
                        self.assertNotIn(campo, item)


    def test_quinto_lote_registra_somente_proveniencia_comprovada(self):
        import yaml

        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        esperados = {
            "knowledge/operacao/hospedagem-por-cliente.md": ("PR #26", "politica"),
            "knowledge/operacao/devops-sre.md": ("PR #45", "processo"),
            "knowledge/processos/fluxos/agente-ia.md": ("PR #27", "processo"),
            "knowledge/processos/fluxos/manutencao-evolucao.md": ("PR #45", "processo"),
            "knowledge/seguranca/supply-chain.md": ("PR #127", "politica"),
        }
        registros = {
            item["caminho"]: item
            for item in catalogo["documentos"]
            if item["caminho"] in esperados
        }
        self.assertEqual(set(registros), set(esperados))
        for caminho, (pr, tipo) in esperados.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                self.assertEqual(item["tipo"], tipo)
                if caminho in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    self.assertNotIn("curadoria", item)
                    self.assertEqual(item["maturidade"], "experimental")
                else:
                    self.assertEqual(item["curadoria"], "pendente")
                    self.assertIn(pr, item["evidencia"])
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                if caminho not in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    for campo in (
                        "maturidade", "proprietario", "revisado_em", "revisar_em_dias"
                    ):
                        self.assertNotIn(campo, item)

    def test_sexto_lote_registra_somente_proveniencia_comprovada(self):
        import yaml

        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        esperados = {
            "knowledge/processos/fluxos/mvp-poc.md": ("PR #3", "processo"),
            "knowledge/processos/fluxos/sistema-web-saas.md": ("PR #3", "processo"),
            "knowledge/processos/fluxos/site-landing-page.md": ("PR #3", "processo"),
            "knowledge/processos/fluxos/entrevista-cliente.md": ("PR #3", "processo"),
            "knowledge/seguranca/isolamento-clientes.md": ("PR #22", "politica"),
        }
        registros = {
            item["caminho"]: item
            for item in catalogo["documentos"]
            if item["caminho"] in esperados
        }
        self.assertEqual(set(registros), set(esperados))
        for caminho, (pr, tipo) in esperados.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                self.assertEqual(item["tipo"], tipo)
                if caminho in (PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):  # lotes 55/57/58/59/60
                    self.assertNotIn("curadoria", item)
                    self.assertEqual(item["maturidade"], "experimental")
                else:
                    self.assertEqual(item["curadoria"], "pendente")
                    self.assertIn(pr, item["evidencia"])
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                if caminho not in (PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    for campo in (
                        "maturidade", "proprietario", "revisado_em", "revisar_em_dias"
                    ):
                        self.assertNotIn(campo, item)

    def test_setimo_lote_registra_somente_proveniencia_comprovada(self):
        import yaml

        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        esperados = {
            "knowledge/processos/fluxos/api-integracoes.md": ("PR #3", "processo"),
            "knowledge/processos/fluxos/app-mobile.md": ("PR #1", "processo"),
            "knowledge/seguranca/lgpd-compliance.md": ("PR #63", "guia"),
            "knowledge/gestao/gestao-de-projetos.md": ("PR #64", "guia"),
            "knowledge/gestao/estimativas.md": ("PR #65", "guia"),
        }
        registros = {
            item["caminho"]: item
            for item in catalogo["documentos"]
            if item["caminho"] in esperados
        }
        self.assertEqual(set(registros), set(esperados))
        for caminho, (pr, tipo) in esperados.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                self.assertEqual(item["tipo"], tipo)
                if caminho in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    self.assertNotIn("curadoria", item)
                    self.assertEqual(item["maturidade"], "experimental")
                else:
                    self.assertEqual(item["curadoria"], "pendente")
                    self.assertIn(pr, item["evidencia"])
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                if caminho not in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    for campo in (
                        "maturidade", "proprietario", "revisado_em", "revisar_em_dias"
                    ):
                        self.assertNotIn(campo, item)


    def test_oitavo_lote_registra_somente_proveniencia_comprovada(self):
        import yaml

        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        esperados = {
            "knowledge/processos/scrum-kanban-agentes.md": ("PR #217", "processo"),
            "knowledge/processos/engenharia-de-requisitos.md": ("PR #216", "processo"),
            "knowledge/tecnologia/stack-de-referencia.md": ("PR #52", "guia"),
            "knowledge/seguranca/lgpd-por-projeto.md": ("PR #148", "guia"),
            "knowledge/operacao/contas-e-acessos.md": ("PR #246", "referencia"),
        }
        registros = {
            item["caminho"]: item
            for item in catalogo["documentos"]
            if item["caminho"] in esperados
        }
        self.assertEqual(set(registros), set(esperados))
        for caminho, (pr, tipo) in esperados.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                self.assertEqual(item["tipo"], tipo)
                if caminho in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    self.assertNotIn("curadoria", item)
                    self.assertEqual(item["maturidade"], "experimental")
                    self.assertEqual(item["proprietario"], "agente-orquestrador")
                    self.assertEqual(item["revisado_em"], "2026-12-16")
                else:
                    self.assertEqual(item["curadoria"], "pendente")
                if caminho not in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    self.assertIn(pr, item["evidencia"])
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                if caminho not in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    for campo in (
                    "maturidade", "proprietario", "revisado_em", "revisar_em_dias"
                    ):
                        self.assertNotIn(campo, item)


    def test_nono_lote_registra_somente_proveniencia_comprovada(self):
        import yaml

        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        esperados = {
            "knowledge/templates/retrospectiva.md": ("PR #60", "template"),
            "knowledge/templates/historia-de-usuario.md": ("PR #69", "template"),
            "knowledge/templates/relatorios.md": ("PR #79", "template"),
            "knowledge/engenharia/ia/orquestracao-llm.md": ("PR #94", "guia"),
            "knowledge/engenharia/verificacao-rapida.md": ("PR #126", "guia"),
        }
        registros = {
            item["caminho"]: item
            for item in catalogo["documentos"]
            if item["caminho"] in esperados
        }
        self.assertEqual(set(registros), set(esperados))
        for caminho, (pr, tipo) in esperados.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                self.assertEqual(item["tipo"], tipo)
                if caminho in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    self.assertNotIn("curadoria", item)
                    self.assertEqual(item["maturidade"], "experimental")
                    self.assertEqual(item["proprietario"], "agente-orquestrador")
                    self.assertEqual(item["revisado_em"], "2026-12-16")
                else:
                    self.assertEqual(item["curadoria"], "pendente")
                if caminho not in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    self.assertIn(pr, item["evidencia"])
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                if caminho not in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    for campo in (
                    "maturidade", "proprietario", "revisado_em", "revisar_em_dias"
                    ):
                        self.assertNotIn(campo, item)

    def test_decimo_lote_registra_somente_proveniencia_comprovada(self):
        import yaml

        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        esperados = {
            "knowledge/templates/cursor/README.md": ("PR #101", "template"),
            "knowledge/templates/memoria-projeto/README.md": ("PR #191", "template"),
            "knowledge/templates/memoria-projeto/contexto-ativo.md": ("PR #191", "template"),
            "knowledge/templates/memoria-projeto/decisions.md": ("PR #191", "template"),
            "knowledge/templates/memoria-projeto/observacoes.md": ("PR #191", "template"),
        }
        registros = {
            item["caminho"]: item
            for item in catalogo["documentos"]
            if item["caminho"] in esperados
        }
        self.assertEqual(set(registros), set(esperados))
        for caminho, (pr, tipo) in esperados.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                self.assertEqual(item["tipo"], tipo)
                if caminho in (PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):  # lotes 55/57/58/59/60
                    self.assertNotIn("curadoria", item)
                    self.assertEqual(item["maturidade"], "experimental")
                else:
                    self.assertEqual(item["curadoria"], "pendente")
                    self.assertIn(pr, item["evidencia"])
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                if caminho not in (PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    for campo in (
                        "maturidade", "proprietario", "revisado_em", "revisar_em_dias"
                    ):
                        self.assertNotIn(campo, item)
        indice = (ROOT / "knowledge/INDEX.md").read_text(encoding="utf-8")
        self.assertIn("[Memory bank do projeto (modelos)](templates/memoria-projeto/README.md)", indice)

    def test_guia_vscode_catalogado_com_maturidade_experimental(self):
        import yaml

        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        registro = next(
            item for item in catalogo["documentos"]
            if item["caminho"] == "knowledge/templates/vscode/README.md"
        )
        self.assertEqual(registro["tipo"], "guia")
        self.assertEqual(registro["maturidade"], "experimental")
        self.assertEqual(registro["proprietario"], "agente-orquestrador")
        self.assertEqual(registro["revisado_em"], "2026-12-12")
        self.assertIn("VTX-279", registro["evidencia"])
        for referencia in registro["referencias"]:
            self.assertTrue((ROOT / referencia).is_file(), referencia)

    def test_adotado_sem_licenca_recusa(self):
        recurso = {
            "id": "x",
            "nome": "X",
            "link": "https://example.com",
            "licenca": "não declarada",
            "status": "adotado",
            "uso_agentes": "uso",
            "riscos": "risco",
            "responsavel": "orquestrador",
            "revisado_em": "2026-12-12",
        }
        for licenca in (
            "não declarada",
            "sem licença declarada",
            "desconhecida",
            "source-available",
        ):
            with self.subTest(licenca=licenca):
                recurso["licenca"] = licenca
                self.assertTrue(validar([recurso]))

    def test_protocolo_e_prompt_existem(self):
        protocolo = (
            ROOT / "knowledge/processos/busca-de-repositorios.md"
        ).read_text(encoding="utf-8")
        for termo in ("search-first", "A2", "licença", "pin"):
            self.assertIn(termo, protocolo)
        self.assertTrue(
            (ROOT / ".github/prompts/buscar-repositorio.prompt.md").exists()
        )
        self.assertTrue(
            (ROOT / "knowledge/ferramentas/versoes-pinadas.md").exists()
        )


    def test_decimo_primeiro_lote_registra_somente_proveniencia_comprovada(self):
        import yaml

        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        esperados = {
            "knowledge/templates/memoria-projeto/padroes.md": ("PR #13", "template"),
            "knowledge/templates/memoria-projeto/troubleshooting.md": ("PR #13", "template"),
            "knowledge/engenharia/mapa-de-codebase.md": ("PR #13", "guia"),
            "knowledge/engenharia/arquitetura-de-software.md": ("PR #13", "arquitetura"),
            "knowledge/ferramentas/bibliotecas-e-recursos.md": ("PR #13", "referencia"),
        }
        registros = {
            item["caminho"]: item
            for item in catalogo["documentos"]
            if item["caminho"] in esperados
        }
        self.assertEqual(set(registros), set(esperados))
        for caminho, (pr, tipo) in esperados.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                self.assertEqual(item["tipo"], tipo)
                if caminho in (PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):  # lotes 55/57/58/59/60
                    self.assertNotIn("curadoria", item)
                    self.assertEqual(item["maturidade"], "experimental")
                else:
                    self.assertEqual(item["curadoria"], "pendente")
                    self.assertIn(pr, item["evidencia"])
                if caminho.endswith(("padroes.md", "troubleshooting.md")):
                    self.assertIn("PR #191", item["evidencia"])
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                if caminho not in (PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    for campo in (
                        "maturidade", "proprietario", "revisado_em", "revisar_em_dias"
                    ):
                        self.assertNotIn(campo, item)
        indice = (ROOT / "knowledge/INDEX.md").read_text(encoding="utf-8")
        self.assertIn("[Padrões locais do projeto](templates/memoria-projeto/padroes.md)", indice)
        self.assertIn("[Troubleshooting do projeto](templates/memoria-projeto/troubleshooting.md)", indice)


    def test_decimo_segundo_lote_registra_somente_proveniencia_comprovada(self):
        import yaml

        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        esperados = {
            "knowledge/seguranca/desenvolvimento-seguro.md": (
                "PR #22",
                "politica",
            ),
            "knowledge/ferramentas/README.md": ("PR #3", "referencia"),
        }
        registros = {
            item["caminho"]: item
            for item in catalogo["documentos"]
            if item["caminho"] in esperados
        }
        self.assertEqual(set(registros), set(esperados))
        for caminho, (pr, tipo) in esperados.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                self.assertEqual(item["tipo"], tipo)
                if caminho in (PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):  # lotes 57/58/59/60 retrospectivos
                    self.assertNotIn("curadoria", item)
                    self.assertEqual(item["maturidade"], "experimental")
                else:
                    self.assertEqual(item["curadoria"], "pendente")
                self.assertIn(pr, item["evidencia"])
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                if caminho not in (PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    for campo in (
                        "maturidade",
                        "proprietario",
                        "revisado_em",
                        "revisar_em_dias",
                    ):
                        self.assertNotIn(campo, item)

        indice = (ROOT / "knowledge/INDEX.md").read_text(encoding="utf-8")
        self.assertIn(
            "[Desenvolvimento seguro](seguranca/desenvolvimento-seguro.md)",
            indice,
        )
        self.assertIn(
            "[Catálogo de ferramentas](ferramentas/README.md)",
            indice,
        )


    def test_decimo_terceiro_lote_registra_grupos_de_proveniencia_sem_inferencias(self):
        import yaml

        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        esperados = {
            "knowledge/operacao/contas-de-servico.md": (
                "PR #148", "fe1f443", "processo"
            ),
            "knowledge/seguranca/auditoria-de-acessos.md": (
                "PR #148", "fe1f443", "processo"
            ),
            "knowledge/seguranca/cofre-de-segredos.md": (
                "PR #148", "fe1f443", "politica"
            ),
            "knowledge/seguranca/rotacao-de-segredos.md": (
                "PR #148", "fe1f443", "processo"
            ),
            "knowledge/templates/projeto.md": (
                "PR #101", "575bb16", "template"
            ),
            "knowledge/engenharia/evals-de-ambiente.md": (
                "PR #126", "ab42b92", "guia"
            ),
            "knowledge/engenharia/golden-paths.md": (
                "PR #126", "ab42b92", "guia"
            ),
        }
        registros = {
            item["caminho"]: item
            for item in catalogo["documentos"]
            if item["caminho"] in esperados
        }
        self.assertEqual(set(registros), set(esperados))
        for caminho, (pr, merge, tipo) in esperados.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                self.assertEqual(item["tipo"], tipo)
                if caminho in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    self.assertNotIn("curadoria", item)
                    self.assertEqual(item["maturidade"], "experimental")
                    self.assertEqual(item["proprietario"], "agente-orquestrador")
                    self.assertEqual(item["revisado_em"], "2026-12-16")
                else:
                    self.assertEqual(item["curadoria"], "pendente")
                if caminho not in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    self.assertIn(pr, item["evidencia"])
                if caminho not in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    self.assertIn(merge, item["evidencia"])
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                if caminho not in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    for campo in (
                    "maturidade",
                    "proprietario",
                    "revisado_em",
                    "revisar_em_dias",
                    ):
                        self.assertNotIn(campo, item)

        indice = (ROOT / "knowledge/INDEX.md").read_text(encoding="utf-8")
        for caminho in esperados:
            self.assertIn(caminho.removeprefix("knowledge/"), indice)



class TestCatalogoDocumental(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "knowledge").mkdir()
        (self.root / "knowledge/a.md").write_text("# A", encoding="utf-8")
        (self.root / "knowledge/b.md").write_text("# B", encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def registro(self, caminho="knowledge/a.md", **overrides):
        item = {
            "caminho": caminho,
            "tipo": "guia",
            "maturidade": "experimental",
            "proprietario": "qa",
            "revisado_em": "2026-12-01",
            "revisar_em_dias": 30,
            "evidencia": "teste",
            "referencias": [
                "knowledge/b.md" if caminho == "knowledge/a.md"
                else "knowledge/a.md"
            ],
        }
        item.update(overrides)
        return item

    def validar_local(self, registros):
        return validar_documentos(
            {"documentos": registros},
            root=self.root,
            hoje=date(2026, 12, 13),
        )

    def test_documento_sem_registro_e_identificado(self):
        erros = self.validar_local([self.registro()])
        self.assertTrue(any("knowledge/b.md: sem registro" in e for e in erros))

    def test_metadado_ausente_e_identificado(self):
        item = self.registro()
        del item["proprietario"]
        erros = self.validar_local([item])
        self.assertTrue(
            any("metadado ausente: proprietario" in e for e in erros)
        )

    def test_referencia_quebrada_e_identificada(self):
        item = self.registro(referencias=["knowledge/nao-existe.md"])
        erros = self.validar_local([item])
        self.assertTrue(any("referência quebrada" in e for e in erros))

    def test_revisao_vencida_e_identificada(self):
        item = self.registro(revisado_em="2026-01-01", revisar_em_dias=30)
        erros = self.validar_local([item])
        self.assertTrue(any("revisão vencida" in e for e in erros))

    def test_catalogo_sem_inconsistencias(self):
        registros = [
            self.registro("knowledge/a.md"),
            self.registro("knowledge/b.md"),
        ]
        self.assertEqual(self.validar_local(registros), [])

    def test_maturidade_invalida_e_identificada(self):
        item = self.registro(maturidade="pronto")
        erros = self.validar_local([item])
        self.assertTrue(any("maturidade inválida" in e for e in erros))

    def test_registro_pendente_nao_inventa_maturidade_responsavel_ou_revisao(self):
        item = {
            "caminho": "knowledge/a.md",
            "tipo": "processo",
            "curadoria": "pendente",
            "evidencia": "PR #123 alterou o documento; proveniência não prova maturidade.",
            "referencias": ["knowledge/b.md"],
        }
        erros = self.validar_local([item])
        self.assertFalse(any("metadado ausente" in erro for erro in erros))
        self.assertTrue(
            any("knowledge/b.md: sem registro de metadados" in erro for erro in erros)
        )
        for campo in ("maturidade", "proprietario", "revisado_em", "revisar_em_dias"):
            self.assertNotIn(campo, item)

    def test_registro_pendente_exige_evidencia_e_referencias(self):
        item = {
            "caminho": "knowledge/a.md",
            "tipo": "processo",
            "curadoria": "pendente",
            "referencias": [],
        }
        erros = self.validar_local([item])
        self.assertTrue(any("metadado ausente: evidencia" in e for e in erros))
        self.assertTrue(any("curadoria pendente sem referências" in e for e in erros))

    def test_registro_pendente_recusa_maturidade_inferida(self):
        item = {
            "caminho": "knowledge/a.md",
            "tipo": "processo",
            "curadoria": "pendente",
            "maturidade": "validado",
            "evidencia": "PR #123 alterou o documento.",
            "referencias": ["knowledge/b.md"],
        }
        erros = self.validar_local([item])
        self.assertTrue(any("não pode declarar maturidade" in e for e in erros))

    def test_referencia_fora_do_repositorio_e_recusada(self):
        item = self.registro(referencias=["../fora.md"])
        erros = self.validar_local([item])
        self.assertTrue(any("referência fora do repositório" in e for e in erros))


    def test_vigesimo_primeiro_lote_registra_dez_documentos_com_proveniencia_e_curadoria_pendente(self):
        import yaml

        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        esperados = {
            "knowledge/engenharia/padroes-de-codigo.md": "26563d0",
            "knowledge/engenharia/padroes-de-projeto-ddd.md": "3a1b182",
            "knowledge/engenharia/testes-e-qualidade.md": "1ba8e88",
            "knowledge/engenharia/git-e-ci-cd.md": "1ba8e88",
            "knowledge/tecnologia/design-de-apis.md": "3d88030",
            "knowledge/tecnologia/modelagem-de-dados.md": "3d88030",
            "knowledge/tecnologia/frontend-web.md": "07dd88f",
            "knowledge/tecnologia/mobile.md": "07dd88f",
            "knowledge/tecnologia/ux-ui-acessibilidade.md": "cd16906",
            "knowledge/design/principios-de-ux.md": "ec1179b",
        }
        registros = {
            item["caminho"]: item
            for item in catalogo["documentos"]
            if item["caminho"] in esperados
        }
        self.assertEqual(set(registros), set(esperados))
        for caminho, commit in esperados.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                self.assertEqual(item["tipo"], "guia")
                if caminho in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    self.assertNotIn("curadoria", item)
                    self.assertEqual(item["maturidade"], "experimental")
                else:
                    self.assertEqual(item["curadoria"], "pendente")
                    self.assertIn(commit, item["evidencia"])
                self.assertEqual(item["uso"]["classe"], "desenvolvimento")
                self.assertEqual(item["uso"]["carga"], "sob_demanda")
                for campo in ("criterio", "quando", "nao_carregar_por_padrao"):
                    self.assertTrue(item["uso"][campo].strip())
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                if caminho not in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    for campo in ("maturidade", "proprietario", "revisado_em", "revisar_em_dias"):
                        self.assertNotIn(campo, item)

    def test_lote_vinte_e_seis_audita_dez_operacionais_sem_promover_curadoria(self):
        import yaml

        catalogo = yaml.safe_load(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
        esperados = {
            "knowledge/processos/fluxo-entre-agentes.md": "PR #220",
            "knowledge/processos/metricas-software-house.md": "PR #150",
            "knowledge/processos/reducao-de-aprovacoes.md": "PR #150",
            "knowledge/processos/handoff.md": "PR #271",
            "knowledge/processos/fluxos/triagem.md": "PR #27",
            "knowledge/operacao/hospedagem-por-cliente.md": "PR #26",
            "knowledge/operacao/devops-sre.md": "PR #45",
            "knowledge/processos/fluxos/manutencao-evolucao.md": "PR #45",
            "knowledge/seguranca/supply-chain.md": "PR #127",
            "knowledge/seguranca/isolamento-clientes.md": "PR #22",
        }
        registros = {
            item["caminho"]: item
            for item in catalogo["documentos"]
            if item["caminho"] in esperados
        }
        self.assertEqual(set(registros), set(esperados))
        self.assertEqual(len(esperados), 10)
        for caminho, origem in esperados.items():
            with self.subTest(caminho=caminho):
                item = registros[caminho]
                if caminho in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    self.assertNotIn("curadoria", item)
                    self.assertEqual(item["maturidade"], "experimental")
                else:
                    self.assertEqual(item["curadoria"], "pendente")
                    self.assertIn(origem, item["evidencia"])
                self.assertEqual(item["uso"]["classe"], "operacional")
                self.assertEqual(item["uso"]["carga"], "sob_demanda")
                self.assertTrue(item["referencias"])
                for referencia in item["referencias"]:
                    self.assertTrue((ROOT / referencia).is_file(), referencia)
                if caminho not in (PROMOVIDOS_LOTE53 | PROMOVIDOS_LOTE54 | PROMOVIDOS_LOTE55 | PROMOVIDOS_LOTE56 | PROMOVIDOS_LOTE57 | PROMOVIDOS_LOTE58 | PROMOVIDOS_LOTE59 | PROMOVIDOS_LOTE60 | PROMOVIDOS_LOTE61 | PROMOVIDOS_LOTE62 | PROMOVIDOS_LOTE63 | PROMOVIDOS_LOTE64 | PROMOVIDOS_LOTE65):
                    for campo in ("maturidade", "proprietario", "revisado_em", "revisar_em_dias"):
                        self.assertNotIn(campo, item)

        self.assertEqual(len(catalogo["documentos"]), 145)
        self.assertEqual(
            sum(item.get("curadoria") == "pendente" for item in catalogo["documentos"]),
            10,
        )
        self.assertEqual(
            sum("curadoria" not in item for item in catalogo["documentos"]), 135
        )


if __name__ == "__main__":
    unittest.main()
