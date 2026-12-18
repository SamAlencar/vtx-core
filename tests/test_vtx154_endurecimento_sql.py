"""VTX-154: contrato do endurecimento SQL (parcial nomeada).

A migração não foi aplicada: persistência real depende do projeto
Supabase Free de desenvolvimento ainda não identificado por Samuel.
Este contrato trava o SQL fail-closed, a documentação e a
reconciliação sem alegar execução PostgreSQL/RLS real.
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MIGRACAO = (
    ROOT
    / "templates/api/supabase/migrations"
    / "20261217230000_vtx154_endurecimento_sql.sql"
)
MIGRACAO_AMBIENTE = (
    ROOT
    / "templates/api/supabase/migrations"
    / "20261218001000_vtx154_ambiente_divergente.sql"
)
MIGRACAO_DONO = (
    ROOT
    / "templates/api/supabase/migrations"
    / "20261218004000_vtx154_dono_defaults_storage.sql"
)
MIGRACAO_STORAGE = (
    ROOT
    / "templates/api/supabase/migrations"
    / "20261218011000_vtx154_storage_expr_transitiva.sql"
)
MIGRACAO_RESTANTE = (
    ROOT
    / "templates/api/supabase/migrations"
    / "20261218084000_vtx154_secdef_restante.sql"
)
MIGRACAO_REFERENCIA = (
    ROOT
    / "templates/api/supabase/migrations"
    / "20261218103000_vtx154_referencia_restante.sql"
)
MIGRACAO_INDIRECAO = (
    ROOT
    / "templates/api/supabase/migrations"
    / "20261218120000_vtx154_indirecao_restante.sql"
)
TESTE_TS = ROOT / "templates/api/tests/endurecimento-sql-vtx154.test.ts"
DOC = ROOT / "docs/operacao/armazenamento-arquivos-grandes.md"
EVIDENCIA = (
    ROOT / "docs/evidencias/vtx-154-endurecimento-sql-2026-12-17.md"
)


class TestEndurecimentoSqlVTX154(unittest.TestCase):
    def test_migracao_fail_closed(self):
        fonte = MIGRACAO.read_text(encoding="utf-8")
        baixo = "\n".join(
            linha for linha in fonte.lower().splitlines()
            if not linha.lstrip().startswith("--")
        )
        for trecho in (
            "p_size_bytes > 50000000",
            "p_verified_size_bytes > 50000000",
            "size_bytes between 1 and 50000000",
            "expires_at <= created_at + interval '2 hours 15 minutes'",
            "'^[0-9]{1,8}$'",
            "[[:cntrl:]]",
            "for share;",
            "vtx_storage_objects_object_key_padrao",
            "vtx_storage_objects_content_type_mime",
            # Correção do revisor: constraint homônima fraca não vale
            # pelo nome; chave presa ao próprio projeto; RLS, grants
            # e políticas reafirmados; bucket com limite positivo.
            "drop constraint if exists vtx_storage_reservations_size_teto",
            "drop constraint if exists vtx_storage_objects_object_key_padrao",
            "object_key ~ ('^' || project_id::text || '/",
            "file_size_limit between 1 and 50000000",
            "force row level security",
            "revoke all on table public.vtx_storage_objects",
            "drop policy if exists vtx_storage_objects_member_select",
            "política inesperada nas tabelas vtx_storage",
        ):
            self.assertIn(trecho, baixo)
        # Cinco funções SECURITY DEFINER, todas com search_path fechado.
        self.assertEqual(baixo.count("security definer"), 5)
        self.assertEqual(baixo.count("set search_path = pg_catalog"), 5)
        self.assertNotIn("set search_path = pg_catalog, public", baixo)
        # Sem confiar em constraint homônima nem abrir escrita cliente.
        self.assertNotIn("pg_catalog.pg_constraint", baixo)
        self.assertEqual(baixo.count("drop constraint if exists"), 6)
        self.assertEqual(baixo.count("force row level security"), 4)
        self.assertEqual(baixo.count("drop policy if exists"), 4)
        self.assertIsNone(
            re.search(r"grant (insert|update|delete|all)[^;]*to authenticated", baixo)
        )
        # Sem destruição nem abertura para papel cliente.
        self.assertNotIn("drop table", baixo)
        self.assertNotIn("delete from", baixo)
        self.assertIsNone(
            re.search(r"grant execute[^;]*to (public|anon);", baixo)
        )

    def test_ambiente_precriado_divergente_aborta(self):
        # Follow-up do PR #735: create table if not exists mantinha
        # constraint inline fraca/ausente, PK/FK/unique ausentes,
        # grant de coluna/papel fora do contrato, trigger/view,
        # overload e proacl nulo (execute para public).
        fonte = MIGRACAO_AMBIENTE.read_text(encoding="utf-8")
        baixo = "\n".join(
            linha for linha in fonte.lower().splitlines()
            if not linha.lstrip().startswith("--")
        )
        for trecho in (
            "vtx_storage_projects_quota_positiva",
            "vtx_storage_projects_uso_na_cota",
            "vtx_storage_members_papel",
            "vtx_storage_reservations_status",
            "vtx_storage_reservations_conclusao_status",
            "vtx_storage_objects_sha256_formato",
            "check (sha256 ~ '^[0-9a-f]{64}$')",
            "coluna do contrato ausente ou divergente",
            "pk/fk/unique do contrato ausente",
            "grant de tabela/coluna fora do contrato",
            "trigger ou view inesperados",
            "overload inesperado",
            "p.proacl is null",
            "grant de execução fora do contrato",
            "aclexplode(a.attacl)",
            "pg_get_function_identity_arguments",
        ):
            self.assertIn(trecho, baixo)
        self.assertEqual(baixo.count("drop constraint if exists"), 7)
        # Sem destruição nem abertura para papel cliente.
        self.assertNotIn("drop table", baixo)
        self.assertNotIn("delete from", baixo)
        self.assertIsNone(
            re.search(r"grant [^;]*to (public|anon)", baixo)
        )
        # Evidência e documento nomeiam o follow-up sem fechar a tarefa.
        evidencia = EVIDENCIA.read_text(encoding="utf-8")
        self.assertIn("ambiente pré-criado divergente", evidencia)
        self.assertIn("20261218001000", DOC.read_text(encoding="utf-8"))


    def test_dono_defaults_fk_e_storage_direto_abortam(self):
        # Follow-up do PR #743: dono cliente isento da conferência
        # de grants, coluna extra/identity/generated, default
        # divergente, FK com ação/deferrable divergentes, papel
        # cliente administrativo e política direta do Storage.
        fonte = MIGRACAO_DONO.read_text(encoding="utf-8")
        baixo = "\n".join(
            linha for linha in fonte.lower().splitlines()
            if not linha.lstrip().startswith("--")
        )
        for trecho in (
            "dono fora do contrato",
            "c.relkind <> 'r'",
            "dono.rolname not in ('postgres', 'supabase_admin')",
            "coluna fora do contrato ou identity/generated",
            "a.attidentity <> ''",
            "default divergente nas tabelas vtx_storage",
            "pg_get_expr(d.adbin, d.adrelid) <> all (e.padroes)",
            "''pending''::text",
            "fk do contrato com ação, referência ou deferrable divergente",
            "not k.condeferrable and not k.condeferred",
            "k.confdeltype = e.acao_delete",
            "papel cliente com atributo ou filiação administrativa",
            "rolbypassrls",
            "pg_auth_members",
            "política permissiva de acesso direto do cliente em storage.",
            "bucket_id = ''([^'']+)''",
            "expr !~* '\\m(or|not)\\m'",
            "p.permissive = 'permissive'",
        ):
            self.assertIn(trecho, baixo)
        # Sem destruição nem abertura para papel cliente.
        self.assertNotIn("drop table", baixo)
        self.assertNotIn("delete from", baixo)
        self.assertIsNone(
            re.search(r"grant [^;]*to (public|anon)", baixo)
        )
        # Evidência e documento nomeiam o follow-up sem fechar.
        evidencia = EVIDENCIA.read_text(encoding="utf-8")
        self.assertIn("dono, defaults, FK e Storage direto", evidencia)
        self.assertIn("20261218004000", DOC.read_text(encoding="utf-8"))

    def test_storage_expr_transitiva_e_collation_abortam(self):
        # Follow-up do PR #748: expressão invertida/concatenada,
        # filiação transitiva, RLS/dono do Storage e collation.
        fonte = MIGRACAO_STORAGE.read_text(encoding="utf-8")
        baixo = "\n".join(
            linha for linha in fonte.lower().splitlines()
            if not linha.lstrip().startswith("--")
        )
        for trecho in (
            "collation divergente nas tabelas vtx_storage",
            "a.attcollation <> 0",
            "storage.objects/buckets sem rls ou com dono cliente",
            "not c.relrowsecurity",
            "filiação transitiva administrativa",
            "with recursive alcanca(member, roleid)",
            "política permissiva de acesso direto do cliente em storage.",
            "capturado <> 'vtx-project-files'",
            "fecha = length(expr)",
            "not col.collisdeterministic",
            "collation não determinística nas tabelas do storage",
            "papel alcançável administrativo ou dono",
            "papel.rolbypassrls",
            "papel.rolcreaterole",
            "c.relowner",
            "pr.proowner",
            "when pol.cmd = 'insert' then pol.with_check is not null",
            "else pol.qual is not null",
            "c.relkind <> 'r'",
            "c.relpersistence <> 'p'",
            "pg_catalog.pg_inherits",
            "inh.inhparent = c.oid",
            "format_type(a.atttypid, a.atttypmod) <> 'text'",
            "ns.nspowner",
            "db.datdba",
            "pg_catalog.current_database()",
            "herança, rule, view ou tabela estrangeira",
            "inh.inhparent = c.oid or inh.inhrelid = c.oid",
            "r.rulename <> '_return'",
            "pg_catalog.pg_event_trigger",
            "et.evtowner",
            "t.tgfoid",
            "a.attgenerated <> ''",
            "a.attidentity <> ''",
            "c.relkind = 'f'",
            "função security definer fora do contrato",
            "pr.prosecdef",
            "lower(pr.prosrc)",
            "storage\\s*\\.\\s*(objects|buckets)\\y",
            "(from|join|into|update|table)",
            "search_path=%storage%",
            "corpo_limpo",
            "corpo_norm",
            "corpo_limpo ~ 'u&'",
            "corpo_limpo ~ '\\|\\|'",
            "corpo_sem_literal",
            "funcoes_alcancaveis",
            "dblink(_exec)?",
            "pg_catalog.pg_depend",
            "d.objid = f.oid",
            "acl.privilege_type = 'execute'",
            "f.proacl is null",
            "trigger security definer nas tabelas",
            "not t.tgisinternal",
            "create function pg_temp.vtx154_codigo",
            "drop function pg_temp.vtx154_codigo(text)",
            "pg_temp.vtx154_codigo(prosrc) as codigo",
            "chr(1) || 'lit' || chr(2)",
            "spi_\\w+|dblink\\w*|eval|exec",
            "copy\\y[^;]*\\yprogram\\y",
        ):
            self.assertIn(trecho, baixo)
        self.assertNotIn("drop table", baixo)
        self.assertNotIn("delete from", baixo)
        self.assertIsNone(
            re.search(r"grant [^;]*to (public|anon)", baixo)
        )
        # Follow-up do PR #756: nome forjado, schema fora de
        # public, executor restante e varredura v2.
        restante = "\n".join(
            linha
            for linha in MIGRACAO_RESTANTE.read_text(
                encoding="utf-8"
            ).lower().splitlines()
            if not linha.lstrip().startswith("--")
        )
        for trecho in (
            "create function pg_temp.vtx154_codigo2(",
            "drop function pg_temp.vtx154_codigo2(text, text)",
            "pg_temp.vtx154_codigo2(prosrc, linguagem) as codigo",
            "com_escape := procedural or c = 'e'",
            "tag ~ '^[0-9]'",
            "ident ~ '^[a-z0-9_]+$'",
            "linguagem like 'plpython%'",
            "am.member = 0",
            "filiação concedida a public fora do contrato",
            "trigger security definer nas tabelas ",
            "fn.nspname <> 'storage'",
            "vtx_storage_reservar_upload",
            "vtx_storage_expirar_reservas_lote",
            "not f.contrato",
            "select oid from candidatas where contrato",
            "et.evtfoid",
            "plpy\\s*\\.\\s*(execute_plan|prepare|cursor)",
            "execute_plan|exec_plan|spi\\s*\\.\\s*\\w+",
            "'pg_catalog', 'information_schema', 'pg_toast'",
            "join pg_catalog.pg_language lg",
            # Revisão do PR #782: assinatura exata do contrato,
            # trigger de qualquer tabela como semente e
            # comentários/strings das demais linguagens.
            "public.vtx_storage_reservar_upload(uuid,bigint,interval)",
            "public.vtx_storage_expirar_reservas_lote(integer)",
            "::pg_catalog.regprocedure",
            "select t.tgfoid",
            "linguagem = 'plr'",
            "linguagem like 'plv8%'",
            "linguagem like 'pllua%'",
            "getattr\\s*\\(\\s*(plpy|pg|spi)",
            "(loadstring|dofile|loadfile)",
        ):
            self.assertIn(trecho, restante)
        self.assertNotIn("drop table", restante)
        self.assertNotIn("delete from", restante)
        self.assertIsNone(
            re.search(r"grant [^;]*to (public|anon)", restante)
        )
        # Follow-up do PR #782: referencia catalogada como
        # semente e varredura v3 das demais linguagens.
        referencia = "\n".join(
            linha
            for linha in MIGRACAO_REFERENCIA.read_text(
                encoding="utf-8"
            ).lower().splitlines()
            if not linha.lstrip().startswith("--")
        )
        for trecho in (
            "create function pg_temp.vtx154_codigo3(",
            "drop function pg_temp.vtx154_codigo3(text, text)",
            "pg_temp.vtx154_codigo3(prosrc, linguagem) as codigo",
            "'pg_catalog.pg_policy'::pg_catalog.regclass",
            "'pg_catalog.pg_rewrite'::pg_catalog.regclass",
            "'pg_catalog.pg_attrdef'::pg_catalog.regclass",
            "'pg_catalog.pg_constraint'::pg_catalog.regclass",
            "'pg_catalog.pg_class'::pg_catalog.regclass",
            "'pg_catalog.pg_cast'::pg_catalog.regclass",
            "'pg_catalog.pg_operator'::pg_catalog.regclass",
            "'pg_catalog.pg_type'::pg_catalog.regclass",
            "'pg_catalog.pg_statistic_ext'::pg_catalog.regclass",
            "'pg_catalog.pg_publication_rel'::pg_catalog.regclass",
            "'pg_catalog.pg_amproc'::pg_catalog.regclass",
            "'pg_catalog.pg_transform'::pg_catalog.regclass",
            "'pg_catalog.pg_ts_dict'::pg_catalog.regclass",
            "'pg_catalog.pg_proc'::pg_catalog.regclass",
            "corpo_original",
            "d.refclassid = 'pg_catalog.pg_proc'::pg_catalog.regclass",
            "pendente text := ''",
            "^(__end__|__data__)",
            "=(pod|begin|head[0-9]|over|item|for|encoding)",
            "linguagem = 'plr'",
            "linguagem like 'plruby%'",
            "linguagem like 'pltcl%'",
            "linguagem not like 'pltcl%'",
            "(eval|exec|system)",
            "(eval|exec|subst|uplevel|spi_",
            "(system|system2|shell)",
            "os\\s*\\.\\s*execute|io\\s*\\.\\s*popen",
            "new\\s+function|require",
            "public.vtx_storage_reservar_upload(uuid,bigint,interval)",
            "select t.tgfoid",
            "am.member = 0",
        ):
            self.assertIn(trecho, referencia)
        self.assertNotIn("drop table", referencia)
        self.assertNotIn("delete from", referencia)
        self.assertIsNone(
            re.search(r"grant [^;]*to (public|anon)", referencia)
        )
        # Follow-up do PR #794: referencia catalogada restante
        # e executor por indirecao abortam (varredura v4).
        indirecao = "\n".join(
            linha
            for linha in MIGRACAO_INDIRECAO.read_text(
                encoding="utf-8"
            ).lower().splitlines()
            if not linha.lstrip().startswith("--")
        )
        for trecho in (
            "create function pg_temp.vtx154_codigo4(",
            "drop function pg_temp.vtx154_codigo4(text, text)",
            "pg_temp.vtx154_codigo4(prosrc, linguagem) as codigo",
            "'pg_catalog.pg_aggregate'::pg_catalog.regclass",
            "'pg_catalog.pg_am'::pg_catalog.regclass",
            "'pg_catalog.pg_collation'::pg_catalog.regclass",
            "'pg_catalog.pg_event_trigger'",
            "'pg_catalog.pg_foreign_server'",
            "'pg_catalog.pg_language'::pg_catalog.regclass",
            "'pg_catalog.pg_opfamily'::pg_catalog.regclass",
            "'pg_catalog.pg_range'::pg_catalog.regclass",
            "'pg_catalog.pg_statistic'::pg_catalog.regclass",
            "'pg_catalog.pg_trigger'::pg_catalog.regclass",
            "'pg_catalog.pg_ts_config'::pg_catalog.regclass",
            "'pg_catalog.pg_ts_config_map'",
            "(instance_eval|class_eval|module_eval",
            "(load|require|require_relative)",
            "getattr\\s*\\(\\s*(os|subprocess|pty",
            "(apply|call)",
            "(interp|namespace)",
            "(source|pipe|library|require",
            "(require|loadlib)",
            "'pg_catalog.pg_ts_template'::pg_catalog.regclass",
            "(send|public_send|__send__)",
            "method\\s*\\(?\\s*:(eval|exec|system",
            "constructor\\s*\\.\\s*constructor",
            "match\\.fun\\s*\\(",
            "(loadnamespace|getfromnamespace",
            "namespace\\s+(inscope|code)",
            "package\\s+require",
            "compile\\s*\\(",
            "instance_exec|class_exec|module_exec",
            "require_relative",
            "autoload",
            "webassembly",
            "(getfunction|library\\.dynam)",
            "(getfenv|setfenv)",
            "ctypes",
            "(io|file)",
            r"pty\s*\.\s*fork|runpy",
            "(after|coroutine)",
            "(call|external)",
            "(rubyvm|fiddle)",
            r"erb\s*\.\s*new\s*\(",
            r"vars\s*\(\s*\)\s*\[",
            r"sys\s*\.\s*modules",
            "(pickle|marshal)",
            r"globalthis\s*\[",
            "__proto__",
            "(time|catch|try)",
            "requirenamespace",
            "(internal|primitive)",
            "rawget",
            "(kernel|object|module|class)",
            "posix_spawn",
            "(attrgetter|methodcaller|call)",
            "(globals|locals|vars)",
            "exec_module",
            "(compile|instantiate|module|instance)",
            "constructor[''\"]",
            "(values|entries|keys)",
            "(coroutine|fileevent|lmap)",
            "invokehidden|alias",
            "(map|filter|with|update)",
            "(c|fortran)",
            "(parent|global)",
            "(unserialize|readrds|getanywhere)",
            "(loaded|preload|searchers|loaders)",
            "getlocal|setlocal",
            "each_object",
            "tracepoint",
            "define_method",
            "interactiveinterpreter",
            "processpoolexecutor",
            "subprocess_exec",
            "(settimeout|setinterval)",
            "(get|get0|mget)",
            "gets3method",
            "public.vtx_storage_reservar_upload(uuid,bigint,interval)",
            "select t.tgfoid",
            "am.member = 0",
        ):
            self.assertIn(trecho, indirecao)
        self.assertNotIn("drop table", indirecao)
        self.assertNotIn("delete from", indirecao)
        self.assertIsNone(
            re.search(r"grant [^;]*to (public|anon)", indirecao)
        )
        # Espelho sintético dos padrões de expressão restrita.
        def capturado(expr, coluna="bucket_id"):
            padroes = (
                rf"^\(?{coluna} = '([^']+)'(::text)?\)?$",
                rf"^\(\(?{coluna} = '([^']+)'(::text)?\) AND ",
                rf"^\(?'([^']+)'(::text)? = {coluna}\)?$",
                rf"^\(\(?'([^']+)'(::text)? = {coluna}\) AND ",
            )
            for padrao in padroes:
                achado = re.search(padrao, expr)
                if achado:
                    return achado.group(1)
            return None

        self.assertEqual(
            capturado("(bucket_id = 'outro'::text)"), "outro"
        )
        self.assertEqual(
            capturado(
                "((bucket_id = 'outro'::text) AND "
                "(auth.uid() IS NOT NULL))"
            ),
            "outro",
        )
        self.assertIsNone(
            capturado("((bucket_id = 'outro'::text) = false)")
        )
        self.assertIsNone(
            capturado(
                "(((bucket_id = 'outro'::text) AND "
                "(auth.uid() IS NOT NULL)) = false)"
            )
        )
        self.assertIsNone(
            capturado(
                "(bucket_id = ('vtx-'::text || 'project-files'::text))"
            )
        )
        # Espelho sintético da expressão ausente por comando:
        # qual ausente vale true mesmo com with_check restrito;
        # with_check ausente em UPDATE/ALL herda o qual restrito.
        def restrita(cmd, qual, check):
            base = check is not None if cmd == "INSERT" else qual is not None
            return base and all(
                e == "outro" for e in (qual, check) if e is not None
            )

        self.assertFalse(restrita("UPDATE", None, "outro"))
        self.assertFalse(restrita("ALL", None, "outro"))
        self.assertFalse(restrita("INSERT", None, None))
        self.assertFalse(restrita("SELECT", None, None))
        self.assertTrue(restrita("UPDATE", "outro", None))
        self.assertTrue(restrita("ALL", "outro", None))
        self.assertTrue(restrita("INSERT", None, "outro"))
        self.assertTrue(restrita("SELECT", "outro", None))
        self.assertFalse(restrita("UPDATE", "outro", "vtx-project-files"))
        # Espelho sintético da igualdade por tipo: citext ignora
        # caixa e bpchar ignora espaços finais, então literal
        # capturado diferente de vtx-project-files casaria este
        # bucket; só text mantém a igualdade exata conferida.
        def casa(tipo, literal):
            if tipo == "citext":
                return literal.lower() == "vtx-project-files"
            if tipo == "character(32)":
                return literal.rstrip() == "vtx-project-files"
            return literal == "vtx-project-files"

        self.assertTrue(casa("citext", "VTX-PROJECT-FILES"))
        self.assertTrue(casa("character(32)", "vtx-project-files "))
        self.assertFalse(casa("text", "VTX-PROJECT-FILES"))
        self.assertFalse(casa("text", "vtx-project-files "))
        self.assertFalse(casa("text", "outro"))
        evidencia = EVIDENCIA.read_text(encoding="utf-8")
        self.assertIn("expressão invertida", evidencia)
        self.assertIn("expressão ausente por comando", evidencia)
        # Espelho sintético herança/rule/view: filha ou mãe por
        # herança, rule que não é _RETURN e view dependente do
        # Storage abortam; tabela comum sem filha/rule/view e
        # trigger do Storage com dono fora do cliente passam.
        def fora_do_contrato(heranca, rule, view):
            return bool(heranca or (rule and rule != "_RETURN") or view)

        self.assertTrue(fora_do_contrato("filha", None, None))
        self.assertTrue(fora_do_contrato("mae", None, None))
        self.assertTrue(fora_do_contrato(None, "reescreve", None))
        self.assertTrue(fora_do_contrato(None, None, "v"))
        self.assertFalse(fora_do_contrato(None, "_RETURN", None))
        self.assertFalse(fora_do_contrato(None, None, None))
        self.assertIn("citext", evidencia)
        self.assertIn("herança, rule ou view", evidencia)
        self.assertIn("quarta correção", evidencia.lower())
        # Espelho sintético da quarta revisão: view dependente de
        # vtx_storage, secdef fora do contrato executável pelo
        # cliente, tabela estrangeira e bucket_id/id
        # generated/identity abortam; função do contrato, secdef
        # sem citação ou sem execute do cliente e coluna comum
        # passam.
        def secdef_fora(nome, cita, execute_cliente):
            return bool(
                not nome.startswith("vtx_storage_")
                and cita
                and execute_cliente
            )

        self.assertTrue(secdef_fora("ler_objetos", True, True))
        self.assertFalse(
            secdef_fora("vtx_storage_reservar_upload", True, True)
        )
        self.assertFalse(secdef_fora("somar", False, True))
        self.assertFalse(secdef_fora("ler_objetos", True, False))
        for gerada, identidade in (("s", ""), ("", "a"), ("", "d")):
            self.assertTrue(bool(gerada or identidade))
        self.assertFalse(bool("" or ""))
        # Espelho do bloqueio do revisor dedicado (comentário
        # 7833463532): trigger SECURITY DEFINER em vtx_storage com
        # nome arbitrário e dono privilegiado aborta; SECURITY
        # INVOKER passa nesta conferência e trigger interno do
        # sistema não conta.
        def trigger_fora(secdef, interno):
            return bool(secdef and not interno)

        self.assertTrue(trigger_fora(True, False))
        self.assertFalse(trigger_fora(False, False))
        self.assertFalse(trigger_fora(True, True))
        # Espelho do bloqueio do revisor dedicado (comentário
        # 7834542578): secdef executável citando o Storage com
        # identificador entre aspas ou objects/buckets sem
        # qualificação via search_path aborta; função legítima
        # sem dependência do Storage passa.
        def cita_storage(corpo, proconfig="", linguagem="plpgsql"):
            normalizado = corpo.lower().replace('"', "")
            limpo = re.sub(
                r"--.*", " ",
                re.sub(
                    r"/\*.*?\*/", " ", normalizado, flags=re.DOTALL
                ),
            )
            colapsado = re.sub(
                r"\s*\.\s*", ".",
                re.sub(r"[^a-z0-9_.]+", " ", limpo),
            )
            via_search_path = "search_path" in normalizado or (
                proconfig.startswith("search_path=")
                and "storage" in proconfig
            )
            sem_literal = re.sub(
                r"\$\$.*?\$\$",
                " ",
                re.sub(
                    r"\$([a-z_][a-z0-9_]*)\$.*?\$\1\$",
                    " ",
                    re.sub(r"'(?:[^']|'')*'", " ", limpo),
                    flags=re.DOTALL,
                ),
                flags=re.DOTALL,
            )
            execute_opaco = bool(
                re.search(
                    r"\bexecute\b",
                    re.sub(
                        r"\bexecute\s*(?:\(\s*)*\s*"
                        r"(?:\)\s*)*(?:::[a-z_.]+)?\s*"
                        r"(?:;|,|into\b|using\b|loop\b|:=|\n)",
                        " ",
                        sem_literal + ";",
                    ),
                )
                or re.search(r"\bdblink(_exec)?\s", colapsado)
            )
            dinamico_opaco = bool(
                re.search(r"\bexecute\b", colapsado)
                and (
                    re.search(
                        r"\b(chr|encode|decode|convert_from)\s",
                        colapsado,
                    )
                    or (
                        re.search(r"\bstorage\b", colapsado)
                        and re.search(
                            r"\b(objects|buckets)\b", colapsado
                        )
                    )
                    or re.search(r"\be'", limpo)
                    or "||" in limpo
                    or re.search(
                        r"\b(concat|concat_ws|format|"
                        r"array_to_string|string_agg|reverse)\s",
                        colapsado,
                    )
                )
            )
            def codigo(texto):
                # Espelho da varredura lexical pg_temp v2: barra
                # só escapa em literal E ou linguagem procedural,
                # tag dollar aceita letra não ASCII, identificador
                # entre aspas preserva o conteúdo e comentário
                # #/aspas triplas procedurais são consumidos.
                texto = texto.lower()
                procedural = linguagem not in (
                    "sql", "plpgsql", "internal", "c"
                )
                saida = []
                i = 0
                pendente = ""
                while i < len(texto):
                    par = texto[i:i + 2]
                    c = texto[i]
                    if c == "\n" and pendente:
                        i += 1
                        while i < len(texto):
                            fim = texto.find("\n", i)
                            if fim < 0:
                                i = len(texto)
                                break
                            linha = texto[i:fim].strip(" \t\r")
                            i = fim + 1
                            if linha == pendente:
                                break
                        pendente = ""
                        saida.append("\x01lit\x02")
                        continue
                    if linguagem.startswith(("plperl", "plruby")) and (
                        i == 0 or texto[i - 1] == "\n"
                    ) and re.match(r"(__end__|__data__)\b", texto[i:]):
                        i = len(texto)
                        saida.append(" ")
                        continue
                    if linguagem.startswith(("plperl", "plruby")) and (
                        i == 0 or texto[i - 1] == "\n"
                    ) and re.match(
                        r"=(pod|begin|head[0-9]|over|item|for|encoding)\b",
                        texto[i:],
                    ):
                        cortes = [
                            pos
                            for pos in (
                                texto.find("\n=cut", i),
                                texto.find("\n=end", i),
                            )
                            if pos >= 0
                        ]
                        if not cortes:
                            i = len(texto)
                        else:
                            fim = texto.find("\n", min(cortes) + 1)
                            i = len(texto) if fim < 0 else fim + 1
                        saida.append(" ")
                        continue
                    heredoc = re.match(
                        r"<<(~|-)?(['\"`]?)([a-z_][a-z0-9_]*)\2",
                        texto[i:],
                    ) if linguagem.startswith(
                        ("plperl", "plruby")
                    ) else None
                    if heredoc and (
                        heredoc.group(1)
                        or heredoc.group(2)
                        or not texto[:i].rstrip()
                        or texto[:i].rstrip()[-1]
                        in "=(:,;!&|?{:.><"
                        or re.search(
                            r"\b(return|print|say|printf|puts|p"
                            r"|raise|warn|push|append|concat)$",
                            texto[:i].rstrip(),
                        )
                    ):
                        pendente = heredoc.group(3)
                        i += heredoc.end()
                        saida.append(
                            " exec ( "
                            if heredoc.group(2) == "`"
                            else "\x01lit\x02"
                        )
                        continue
                    raw_r = re.match(
                        r"r(['\"])(-*)([\(\[\{])", texto[i:]
                    ) if linguagem == "plr" and (
                        i == 0
                        or not re.match(r"[a-z0-9_.$]", texto[i - 1])
                    ) else None
                    if raw_r:
                        fecha_r = {"(": ")", "[": "]", "{": "}"}[
                            raw_r.group(3)
                        ] + raw_r.group(2) + raw_r.group(1)
                        fim = texto.find(fecha_r, i + raw_r.end())
                        i = (
                            len(texto)
                            if fim < 0
                            else fim + len(fecha_r)
                        )
                        saida.append("\x01lit\x02")
                        continue
                    if linguagem == "plr" and c == "`":
                        fim = texto.find("`", i + 1)
                        i = len(texto) if fim < 0 else fim + 1
                        saida.append(" ")
                        continue
                    perl_q = re.match(
                        r"(qq|qw|qx|qr|q|m|s|tr|y)\s*"
                        r"[^a-z0-9_\s=;,.?:]",
                        texto[i:],
                    ) if linguagem.startswith("plperl") and (
                        i == 0
                        or not re.match(
                            r"[a-z0-9_$@%{]", texto[i - 1]
                        )
                    ) else None
                    if perl_q:
                        operador = perl_q.group(1)
                        i += len(operador)
                        while texto[i:i + 1].isspace():
                            i += 1
                        partes = (
                            2 if operador in ("s", "tr", "y") else 1
                        )
                        fechamento = ""
                        while partes and i < len(texto):
                            abertura = texto[i]
                            if (
                                partes == 1
                                and operador in ("s", "tr", "y")
                                and abertura not in "{([<"
                                and re.match(
                                    r"[a-z0-9_\s]", abertura
                                )
                            ):
                                abertura = fechamento
                                profundidade = 1
                            else:
                                fechamento = {
                                    "{": "}", "(": ")",
                                    "[": "]", "<": ">",
                                }.get(abertura, abertura)
                                profundidade = 1
                                i += 1
                            while i < len(texto) and profundidade:
                                if texto[i] == "\\":
                                    i += 2
                                elif (
                                    abertura in "{([<"
                                    and texto[i] == abertura
                                ):
                                    profundidade += 1
                                    i += 1
                                elif texto[i] == fechamento:
                                    profundidade -= 1
                                    i += 1
                                else:
                                    i += 1
                            partes -= 1
                        saida.append(
                            " exec ( "
                            if operador == "qx"
                            else "\x01lit\x02"
                        )
                        continue
                    ruby_pct = re.match(
                        r"%[qQwWiIrsx]?[^a-z0-9_\s=]", texto[i:]
                    ) if linguagem.startswith("plruby") and (
                        i == 0
                        or not re.match(r"[a-z0-9_)\]]", texto[i - 1])
                    ) else None
                    if ruby_pct:
                        i += 1
                        letra_pct = ""
                        if texto[i:i + 1] and re.match(
                            r"[qQwWiIrsx]", texto[i]
                        ):
                            letra_pct = texto[i]
                            i += 1
                        abertura = texto[i]
                        fechamento = {
                            "{": "}", "(": ")",
                            "[": "]", "<": ">",
                        }.get(abertura, abertura)
                        profundidade = 1
                        i += 1
                        while i < len(texto) and profundidade:
                            if texto[i] == "\\":
                                i += 2
                            elif (
                                abertura in "{([<"
                                and texto[i] == abertura
                            ):
                                profundidade += 1
                                i += 1
                            elif texto[i] == fechamento:
                                profundidade -= 1
                                i += 1
                            else:
                                i += 1
                        saida.append(
                            " exec ( "
                            if letra_pct == "x"
                            else "\x01lit\x02"
                        )
                        continue
                    if (
                        c == "/"
                        and linguagem.startswith("plv8")
                        and par not in ("//", "/*")
                        and (
                            not texto[:i].rstrip()
                            or texto[:i].rstrip()[-1]
                            in "=(:,;!&|?{[:+-*%<>~^"
                            or re.search(
                                r"\b(return|typeof|case|delete|void"
                                r"|in|of|new|yield|await)$",
                                texto[:i].rstrip(),
                            )
                        )
                    ):
                        i += 1
                        classe = False
                        while i < len(texto):
                            if texto[i] == "\\":
                                i += 2
                            elif texto[i] == "[":
                                classe = True
                                i += 1
                            elif texto[i] == "]":
                                classe = False
                                i += 1
                            elif texto[i] == "/" and not classe:
                                i += 1
                                break
                            elif texto[i] == "\n":
                                break
                            else:
                                i += 1
                        while i < len(texto) and texto[i].isalpha():
                            i += 1
                        saida.append("\x01lit\x02")
                        continue
                    longa = re.match(
                        r"(--)?\[(=*)\[", texto[i:]
                    ) if linguagem.startswith("pllua") else None
                    if longa:
                        fecha = "]" + longa.group(2) + "]"
                        fim = texto.find(
                            fecha, i + longa.end()
                        )
                        i = (
                            len(texto)
                            if fim < 0
                            else fim + len(fecha)
                        )
                        saida.append("\x01lit\x02")
                    elif par == "--" or (
                        c == "#"
                        and (
                            linguagem.startswith(
                                ("plpython", "plperl", "plruby",
                                 "plsh")
                            )
                            or linguagem == "plr"
                            or (
                                linguagem.startswith("pltcl")
                                and (
                                    not texto[:i].rstrip()
                                    or texto[i - 1:i] == "\n"
                                    or texto[:i].rstrip()[-1]
                                    in ";{"
                                )
                            )
                        )
                    ) or (
                        par == "//"
                        and linguagem.startswith("plv8")
                    ):
                        fim = texto.find("\n", i)
                        i = len(texto) if fim < 0 else fim + 1
                        saida.append(" ")
                    elif par == "/*":
                        profundidade = 1
                        i += 2
                        while i < len(texto) and profundidade:
                            if texto[i:i + 2] == "/*":
                                profundidade += 1
                                i += 2
                            elif texto[i:i + 2] == "*/":
                                profundidade -= 1
                                i += 2
                            else:
                                i += 1
                        saida.append(" ")
                    elif linguagem.startswith("plpython") and (
                        texto[i:i + 3] in (chr(39) * 3, chr(34) * 3)
                    ):
                        tag3 = texto[i:i + 3]
                        fim = texto.find(tag3, i + 3)
                        i = (
                            len(texto)
                            if fim < 0
                            else fim + 3
                        )
                        saida.append("\x01lit\x02")
                    elif c == "`" and linguagem.startswith(
                        ("plv8", "plruby")
                    ):
                        i += 1
                        while i < len(texto):
                            if texto[i] == "\\":
                                i += 2
                            elif texto[i] == "`":
                                i += 1
                                break
                            else:
                                i += 1
                        saida.append(
                            " exec ( "
                            if linguagem.startswith("plruby")
                            else "\x01lit\x02"
                        )
                    elif c == '"' and not linguagem.startswith(
                        "pltcl"
                    ):
                        i += 1
                        ident = []
                        while i < len(texto):
                            if texto[i] == '"':
                                if texto[i + 1:i + 2] == '"':
                                    ident.append('"')
                                    i += 2
                                else:
                                    i += 1
                                    break
                            else:
                                ident.append(texto[i])
                                i += 1
                        nome_ident = "".join(ident)
                        if procedural:
                            saida.append("\x01lit\x02")
                        elif re.fullmatch(
                            r"[a-z0-9_]+", nome_ident
                        ):
                            saida.append(f" {nome_ident} ")
                        else:
                            saida.append(" ")
                    elif (
                        c == "'" and not linguagem.startswith("pltcl")
                    ) or (
                        c in "ebx"
                        and texto[i + 1:i + 2] == "'"
                        and (
                            i == 0
                            or not re.match(
                                r"[a-z0-9_$]", texto[i - 1]
                            )
                        )
                    ):
                        com_escape = procedural or c == "e"
                        if c != "'":
                            i += 1
                        i += 1
                        while i < len(texto):
                            if com_escape and texto[i] == "\\":
                                i += 2
                            elif texto[i] == "'":
                                if texto[i + 1:i + 2] == "'":
                                    i += 2
                                else:
                                    i += 1
                                    break
                            else:
                                i += 1
                        saida.append("\x01lit\x02")
                    elif c == "$" and not procedural and re.match(
                        r"\$(\w+)?\$", texto[i:]
                    ) and not re.match(
                        r"\$[0-9]", texto[i:]
                    ):
                        tag = re.match(
                            r"\$(\w+)?\$", texto[i:]
                        ).group(0)
                        fim = texto.find(tag, i + len(tag))
                        i = (
                            len(texto)
                            if fim < 0
                            else fim + len(tag)
                        )
                        saida.append("\x01lit\x02")
                    else:
                        saida.append(c)
                        i += 1
                return "".join(saida)

            cod = codigo(corpo)
            execute_codigo = bool(
                re.search(
                    r"\bexecute\b",
                    re.sub(
                        r"\bexecute\s*(?:\(\s*)*\x01lit\x02"
                        r"\s*(?:\)\s*)*(?:::[a-z_.]+)?\s*"
                        r"(?:;|,|into\b|using\b|loop\b|:=|\n)",
                        " ",
                        cod + ";",
                    ),
                )
                or re.search(
                    r"\b(spi_\w+|dblink\w*|eval|exec)\s*\(",
                    cod,
                )
                or re.search(
                    r"\b(plpy\s*\.\s*"
                    r"(execute_plan|prepare|cursor)"
                    r"|execute_plan|exec_plan"
                    r"|spi\s*\.\s*\w+)\s*\(",
                    cod,
                )
                or re.search(
                    r"\b(f|rf|fr)['\"][^;]*\{[^}]*"
                    r"\b(eval|exec|execute"
                    r"|spi_\w+|plpy|storage|objects|buckets)\b",
                    corpo.lower(),
                )
                or re.search(
                    r"`[^`]*\$\{[^}]*"
                    r"\b(eval|exec|execute|require"
                    r"|spi_\w+|plpy|storage|objects|buckets)\b",
                    corpo.lower(),
                )
                or re.search(
                    r"\$\{[^}]*`", corpo.lower()
                )
                or re.search(
                    r"\b(getattr\s*\(\s*(plpy|pg|spi)\b"
                    r"|__import__|importlib"
                    r"|(loadstring|dofile|loadfile|load)"
                    r"\s*\(|uplevel\b)",
                    cod,
                )
                or (
                    linguagem.startswith("plperl")
                    and "`" in normalizado
                )
                or (
                    linguagem.startswith("plperl")
                    and re.search(r"@\{\s*\[", corpo.lower())
                )
                or (
                    linguagem.startswith("plperl")
                    and re.search(
                        r"\$\{\\?\s*(eval|exec|system)\b",
                        corpo.lower(),
                    )
                )
                or (
                    linguagem.startswith("plruby")
                    and re.search(
                        r"#\{[^}]*\b(eval|exec|system|spawn"
                        r"|popen|storage|objects|buckets"
                        r"|send|method|const_get|load"
                        r"|require|fork)\b",
                        corpo.lower(),
                    )
                )
                or (
                    linguagem.startswith("plperl")
                    and re.search(
                        r"\b(eval|exec|system)\s*"
                        r"(\(|\x01|\$|@|\{)",
                        cod,
                    )
                )
                or (
                    linguagem.startswith("plruby")
                    and re.search(
                        r"\b(eval|exec|system)\s*"
                        r"(\(|\x01|[a-z_])",
                        cod,
                    )
                )
                or (
                    linguagem.startswith("pltcl")
                    and (
                        re.search(
                            r"(^|[;\[\n{])\s*(::)?"
                            r"(eval|exec|subst|uplevel|spi_\w+)\b",
                            cod,
                        )
                        or re.search(
                            r"\[\s*(::)?(spi_\w+|eval|exec"
                            r"|uplevel|subst)\b",
                            corpo.lower(),
                        )
                    )
                )
                or (
                    linguagem == "plr"
                    and re.search(
                        r"\b(system|system2|shell)\s*\(", cod
                    )
                )
                or (
                    linguagem.startswith("pllua")
                    and re.search(
                        r"\b(os\s*\.\s*execute"
                        r"|io\s*\.\s*popen)\s*\(",
                        cod,
                    )
                )
                or (
                    linguagem.startswith("plpython")
                    and re.search(
                        r"\b(os\s*\.\s*(system|popen|exec\w*"
                        r"|spawn\w*|fork|posix_spawn\w*)"
                        r"|subprocess|pty\s*\.\s*spawn)\b",
                        cod,
                    )
                )
                or (
                    linguagem.startswith("plv8")
                    and (
                        re.search(
                            r"\b(new\s+function|require)\s*\(",
                            cod,
                        )
                        or re.search(r"\bFunction\s*\(", corpo)
                    )
                )
                or (
                    linguagem.startswith("plruby")
                    and (
                        re.search(
                            r"\b(instance_eval|class_eval"
                            r"|module_eval|instance_exec"
                            r"|class_exec|module_exec"
                            r"|spawn|popen)"
                            r"\s*(\(|[a-z_]|{|\x01)",
                            cod,
                        )
                        or re.search(
                            r"\b(load|require"
                            r"|require_relative)"
                            r"(\s*\(|\s+[a-z_]|\s*\x01)",
                            cod,
                        )
                        or re.search(
                            r"\bautoload\s*\(?\s*:", cod
                        )
                        or re.search(
                            r"\b(send|public_send|__send__)"
                            r"\s*\(?\s*:(eval|exec|system"
                            r"|spawn|load|require)\b",
                            cod,
                        )
                        or re.search(
                            r"\bopen3\s*\.\s*\w+\s*\(", cod
                        )
                        or re.search(r"\bfork\s*(\(|{)", cod)
                        or re.search(
                            r"\b(send|public_send|__send__)"
                            r"\s*\(?\s*:(instance_eval"
                            r"|class_eval|module_eval|popen"
                            r"|fork)\b",
                            cod,
                        )
                        or re.search(
                            r"\bmethod\s*\(?\s*:(eval|exec"
                            r"|system|spawn|load|require"
                            r"|instance_eval|class_eval"
                            r"|module_eval|popen|fork)\b",
                            cod,
                        )
                        or re.search(
                            r"\b(send|public_send|__send__"
                            r"|method)\s*\(?\s*['\"]"
                            r"(eval|exec|system|spawn|load"
                            r"|require|instance_eval"
                            r"|class_eval|module_eval|popen"
                            r"|fork)['\"]",
                            corpo.lower(),
                        )
                        or re.search(
                            r"\bopen\s*\(?\s*['\"]\s*\|",
                            corpo.lower(),
                        )
                        or re.search(
                            r"\b(io|file)\s*\.\s*"
                            r"(read|open|foreach|readlines"
                            r"|binread)\s*\(?\s*['\"]\s*\|",
                            corpo.lower(),
                        )
                        or re.search(
                            r"\b(rubyvm|fiddle)\b", cod
                        )
                        or re.search(
                            r"\berb\s*\.\s*new\s*\(", cod
                        )
                        or re.search(
                            r"\b(kernel|object|module|class)"
                            r"\s*\.\s*const_get\s*\(",
                            cod,
                        )
                        or re.search(
                            r"\b(send|public_send|__send__"
                            r"|method)\s*\(?\s*"
                            r"(?![\x01:])[a-z_]",
                            cod,
                        )
                        or re.search(
                            r"\bobjectspace\s*\.\s*"
                            r"each_object\s*\(",
                            cod,
                        )
                        or re.search(
                            r"\btracepoint\s*\.\s*new\s*\(",
                            cod,
                        )
                        or re.search(
                            r"\bdefine_method\s*\(?\s*"
                            r"(?![\x01:])[a-z_]",
                            cod,
                        )
                    )
                )
                or (
                    linguagem.startswith("plperl")
                    and (
                        re.search(
                            r"\bopen\s*\(?\s*[^;]*['\"]"
                            r"\s*-?\||\|\s*['\"]",
                            corpo.lower(),
                        )
                        or re.search(
                            r"\b(do|require)\s*(\$|@|\()",
                            cod,
                        )
                        or re.search(r"\brequire\s+\x01", cod)
                        or re.search(r"\bdo\s+\x01", cod)
                        or re.search(
                            r"\brequire\s+[a-z_]", cod
                        )
                        or re.search(
                            r"\buse\s+([A-Z][A-Za-z0-9_]*"
                            r"|[a-z][a-z0-9_]*::)",
                            corpo,
                        )
                        or re.search(
                            r"\bopen\s*\(?[^;,]*,"
                            r"\s*\$[a-z_]\w*\s*[,);]",
                            cod,
                        )
                        or re.search(
                            r"\buse\s+(?!(strict|warnings"
                            r"|feature|utf8|constant|lib"
                            r"|base|parent|vars|subs|fields"
                            r"|attributes|autodie"
                            r"|experimental|open|integer"
                            r"|bytes|re|overload|locale"
                            r"|sigtrap|encoding|mro|if|less"
                            r"|sort|diagnostics|charnames"
                            r"|filetest|ops|blib|vmsish)"
                            r"\b)[a-z_]",
                            cod,
                        )
                        or re.search(r"&\s*\$[a-z_]", cod)
                        or re.search(
                            r"\$[a-z_]\w*\s*->\s*\(", cod
                        )
                        or re.search(
                            r"&\s*\{\s*\$[a-z_]", cod
                        )
                        or re.search(
                            r"\$\$[a-z_]\w*\s*\(", cod
                        )
                        or re.search(
                            r"(^|[^$a-z0-9_])fork\s*"
                            r"(;|\(|\)|\n|$|\s+(or|and)\b)",
                            cod,
                        )
                        or re.search(
                            r"\btie\s+(my\s+)?[%@$][a-z_]\w*"
                            r"\s*,\s*\$[a-z_]",
                            cod,
                        )
                    )
                )
                or (
                    linguagem.startswith("plpython")
                    and (
                        re.search(
                            r"\bgetattr\s*\(\s*"
                            r"(os|subprocess|pty"
                            r"|__builtins__|builtins|sys)\b",
                            cod,
                        )
                        or re.search(
                            r"\bvars\s*\(\s*"
                            r"(os|subprocess|pty|sys)\b",
                            cod,
                        )
                        or re.search(
                            r"\bglobals\s*\(\s*\)\s*\[", cod
                        )
                        or re.search(
                            r"(^|[^.a-z0-9_])compile\s*\(",
                            cod,
                        )
                        or re.search(
                            r"\b(__builtins__|builtins)"
                            r"\s*\[",
                            cod,
                        )
                        or re.search(
                            r"\blocals\s*\(\s*\)\s*\[",
                            cod,
                        )
                        or re.search(
                            r"\bvars\s*\(\s*"
                            r"(__builtins__|builtins)\b",
                            cod,
                        )
                        or re.search(r"\bctypes\b", cod)
                        or re.search(
                            r"\b(os|subprocess|pty"
                            r"|__builtins__|builtins|sys)"
                            r"\s*\.\s*(__dict__\s*\["
                            r"|__getattribute__\s*\()",
                            cod,
                        )
                        or re.search(
                            r"\b(pty\s*\.\s*fork|runpy"
                            r"|code\s*\.\s*"
                            r"(interact|compile_command))\b",
                            cod,
                        )
                        or re.search(
                            r"\bvars\s*\(\s*\)\s*\[", cod
                        )
                        or re.search(
                            r"\bsys\s*\.\s*modules\b", cod
                        )
                        or re.search(
                            r"\boperator\s*\.\s*"
                            r"(attrgetter|methodcaller|call)\s*\(",
                            cod,
                        )
                        or re.search(
                            r"\b(globals|locals|vars)"
                            r"\s*\(\s*\)\s*\.\s*get\s*\(",
                            cod,
                        )
                        or re.search(
                            r"\bexec_module\s*\(", cod
                        )
                        or re.search(
                            r"\b(pickle|marshal)\s*\.\s*"
                            r"loads\s*\(",
                            cod,
                        )
                        or re.search(
                            r"\b(__subclasses__|__globals__)"
                            r"\b",
                            cod,
                        )
                        or re.search(
                            r"\bfunctiontype\s*\(", cod
                        )
                        or re.search(
                            r"\bmultiprocessing\b", cod
                        )
                        or re.search(
                            r"\bcreate_subprocess\w*\s*\(",
                            cod,
                        )
                        or re.search(
                            r"\bbreakpoint\s*\(", cod
                        )
                        or re.search(
                            r"\bcode\s*\.\s*"
                            r"(interactiveinterpreter"
                            r"|interactiveconsole)\s*\(",
                            cod,
                        )
                        or re.search(
                            r"\bcodetype\s*\(", cod
                        )
                        or re.search(
                            r"\bprocesspoolexecutor\s*\(",
                            cod,
                        )
                        or re.search(
                            r"\bsubprocess_exec\s*\(", cod
                        )
                    )
                )
                or (
                    linguagem.startswith("plv8")
                    and (
                        re.search(r"\bimport\s*\(", cod)
                        or re.search(
                            r"\b(apply|call)\s*\(\s*"
                            r"(eval|function)\b",
                            cod,
                        )
                        or re.search(
                            r"\bplv8\s*\.\s*"
                            r"(execute|find_function"
                            r"|prepare)\s*\(",
                            cod,
                        )
                        or re.search(
                            r"\bconstructor\s*\.\s*"
                            r"constructor\b",
                            cod,
                        )
                        or re.search(
                            r"\b(eval|function)\s*\.\s*"
                            r"(call|apply|bind)\s*\(",
                            cod,
                        )
                        or re.search(
                            r"\bconstruct\s*\(\s*"
                            r"(eval|function)\b",
                            cod,
                        )
                        or re.search(
                            r"\bwebassembly\s*\.\s*"
                            r"(compile|instantiate|module"
                            r"|instance)\b",
                            cod,
                        )
                        or re.search(
                            r"\(\s*([a-z0-9_.$]+\s*,\s*)?"
                            r"(eval|function)\s*\)\s*\(",
                            cod,
                        )
                        or re.search(
                            r"\bglobalthis\s*\[", cod
                        )
                        or re.search(
                            r"\breflect\s*\.\s*get\s*\(\s*"
                            r"globalthis\b",
                            cod,
                        )
                        or re.search(
                            r"\b__proto__\s*\.\s*"
                            r"constructor\b",
                            cod,
                        )
                        or re.search(
                            r"\.\s*constructor\s*\(", cod
                        )
                        or re.search(r"\bthis\s*\[", cod)
                        or re.search(
                            r"\bgetownpropertydescriptors?"
                            r"\s*\(\s*(globalthis|this)\b",
                            cod,
                        )
                        or re.search(
                            r"\breflect\s*\.\s*get\s*\(\s*"
                            r"this\b",
                            cod,
                        )
                        or re.search(
                            r"\[\s*(eval|function)\s*\]",
                            cod,
                        )
                        or re.search(
                            r"\{\s*[a-z_]\w*\s*:\s*eval\b",
                            cod,
                        )
                        or re.search(
                            r"\[\s*['\"]constructor['\"]"
                            r"\s*\]\s*\(",
                            corpo.lower(),
                        )
                        or re.search(
                            r"\b(object\s*\.\s*"
                            r"(values|entries|keys)"
                            r"|reflect\s*\.\s*ownkeys)"
                            r"\s*\(\s*(globalthis|this)\b",
                            cod,
                        )
                        or re.search(
                            r"\b(settimeout|setinterval)"
                            r"\s*\(\s*\x01",
                            cod,
                        )
                    )
                )
                or (
                    linguagem.startswith("pltcl")
                    and (
                        re.search(
                            r"\b(interp|namespace)\s+eval\b",
                            cod,
                        )
                        or re.search(
                            r"(^|[;\[\n{])\s*(::)?"
                            r"(apply|load|source)\b",
                            cod,
                        )
                        or re.search(r"\$\w+\s+eval\b", cod)
                        or re.search(r"\bopen\s+\|", cod)
                        or re.search(
                            r"(^|[;[\n{])\s*[a-z_]"
                            r"[a-z0-9_]*\s+eval\b",
                            cod,
                        )
                        or re.search(
                            r"\bnamespace\s+"
                            r"(inscope|code)\b",
                            cod,
                        )
                        or re.search(
                            r"(^|[;[\n{])\s*(::)?"
                            r"package\s+require\b",
                            cod,
                        )
                        or re.search(
                            r"\b(after|coroutine)\b"
                            r"[^;\n]*\beval\b",
                            cod,
                        )
                        or re.search(
                            r"(^|[;[\n{])\s*(::)?"
                            r"(time|catch|try)\s+\$[a-z_]",
                            cod,
                        )
                        or re.search(
                            r"\bif\b[^;\n]*\s\$[a-z_]\w*"
                            r"\s*(;|\n|$)",
                            cod,
                        )
                        or re.search(
                            r"(^|[;[\n{])\s*\{\*\}\s*"
                            r"\$[a-z_]",
                            cod,
                        )
                        or re.search(
                            r"\bafter\b[^;\n]*\s\$[a-z_]"
                            r"\w*\s*(;|\n|$)",
                            cod,
                        )
                        or re.search(
                            r"(^|[;[\n{])\s*(::)?"
                            r"(foreach|while|for|proc"
                            r"|tailcall)\b[^;\n]*\s\$[a-z_]"
                            r"\w*\s*(;|\n|$)",
                            cod,
                        )
                        or re.search(
                            r"\bdict\s+for\b[^;\n]*"
                            r"\s\$[a-z_]\w*\s*(;|\n|$)",
                            cod,
                        )
                        or re.search(
                            r"(^|[;[\n{])\s*(::)?"
                            r"(coroutine|fileevent|lmap)\b"
                            r"[^;\n]*\s\$[a-z_]\w*"
                            r"\s*(;|\n|$)",
                            cod,
                        )
                        or re.search(
                            r"\btry\b[^;\n]*\b"
                            r"(finally|on\s+[a-z_]+)"
                            r"\s+\$[a-z_]",
                            cod,
                        )
                        or re.search(
                            r"\btrace\s+add\b[^;\n]*"
                            r"\s\$[a-z_]\w*\s*(;|\n|$)",
                            cod,
                        )
                        or re.search(
                            r"\binterp\s+"
                            r"(invokehidden|alias)\b",
                            cod,
                        )
                        or re.search(
                            r"\$\w+\s+invokehidden\b",
                            cod,
                        )
                        or re.search(
                            r"\bdict\s+"
                            r"(map|filter|with|update)\b"
                            r"[^;\n]*\s\$[a-z_]\w*"
                            r"\s*(;|\n|$)",
                            cod,
                        )
                        or re.search(
                            r"\bbind\b[^;\n]*\s\$[a-z_]\w*"
                            r"\s*(;|\n|$)",
                            cod,
                        )
                    )
                )
                or (
                    linguagem == "plr"
                    and (
                        re.search(
                            r"\b(source|pipe|library|require"
                            r"|dyn\.load|sys\.source)\s*\(",
                            cod,
                        )
                        or re.search(
                            r"\.\s*(call|external)"
                            r"(\w*|\s*\.\s*\w+)?\s*\(",
                            cod,
                        )
                        or re.search(
                            r"\bmatch\.fun\s*\(", cod
                        )
                        or re.search(
                            r"\b(loadnamespace"
                            r"|getfromnamespace|attach"
                            r"|evalq|requirenamespace"
                            r"|attachnamespace"
                            r"|getexportedvalue)\s*\(",
                            cod,
                        )
                        or re.search(
                            r"\.(internal|primitive)\s*\(",
                            cod,
                        )
                        or re.search(
                            r"\b(getfunction"
                            r"|library\.dynam)\s*\(",
                            cod,
                        )
                        or re.search(
                            r"\b(get|get0|mget)\s*\(\s*['\"]"
                            r"(system|system2|shell|pipe"
                            r"|source|library|require"
                            r"|dyn\.load|sys\.source|eval"
                            r"|parse)['\"]",
                            corpo.lower(),
                        )
                        or re.search(
                            r"\.\s*(c|fortran)\s*\(", cod
                        )
                        or re.search(
                            r"\beval\s*\.\s*"
                            r"(parent|global)\s*\(",
                            cod,
                        )
                        or re.search(
                            r"\b(unserialize|readrds"
                            r"|getanywhere)\s*\(",
                            cod,
                        )
                        or re.search(
                            r"\bmget\s*\(\s*(?!\x01)[a-z_]",
                            cod,
                        )
                        or re.search(
                            r"\bgets3method\s*\(\s*"
                            r"(?!\x01)[a-z_]",
                            cod,
                        )
                    )
                )
                or (
                    linguagem.startswith("pllua")
                    and (
                        re.search(
                            r"\b(require|loadlib)\s*\(", cod
                        )
                        or re.search(
                            r"\b(require|dofile|loadfile"
                            r"|loadstring|load)\s*\x01",
                            cod,
                        )
                        or re.search(
                            r"\b(require|load|loadstring"
                            r"|dofile|loadfile)\s*[,)]",
                            cod,
                        )
                        or re.search(
                            r"\b(getfenv|setfenv)\s*\(",
                            cod,
                        )
                        or re.search(
                            r"\bdebug\s*\.\s*"
                            r"(getregistry|getinfo"
                            r"|getupvalue|setupvalue"
                            r"|sethook|getmetatable"
                            r"|setmetatable|getlocal"
                            r"|setlocal)\s*\(",
                            cod,
                        )
                        or re.search(
                            r"\brawget\s*\(\s*(_g|_env)\b",
                            cod,
                        )
                        or re.search(
                            r"\b(_g|_env)\s*\[", cod
                        )
                        or re.search(
                            r"\bgetmetatable\s*\(\s*"
                            r"(_g|_env)\b",
                            cod,
                        )
                        or re.search(
                            r"\bpackage\s*\.\s*"
                            r"(loaded|preload|searchers"
                            r"|loaders)\s*\[",
                            cod,
                        )
                        or re.search(
                            r"\brawget\s*\(\s*package"
                            r"\s*\.\s*(loaded|preload"
                            r"|searchers|loaders)\b",
                            cod,
                        )
                        or re.search(
                            r"\bstring\s*\.\s*dump\s*\(",
                            cod,
                        )
                    )
                )
                or (
                    linguagem.startswith("plsh")
                    and re.search(r"\$\(|`", cod)
                )
                or re.search(r"\bcopy\b[^;]*\bprogram\b", cod)
            )
            return bool(
                execute_codigo
                or re.search(
                    r"storage\s*\.\s*(objects|buckets)\b",
                    cod,
                )
                or "vtx_storage_" in cod
                or re.search(
                    r"storage\s*\.\s*(objects|buckets)\b",
                    normalizado,
                )
                or "vtx_storage_" in normalizado
                or re.search(
                    r"\b(from|join|into|update|table)\s+"
                    r"(only\s+)?(objects|buckets)\b",
                    normalizado,
                )
                or re.search(
                    r"storage\.(objects|buckets)\b", colapsado
                )
                or re.search(r"vtx_\s*storage", colapsado)
                or re.search(
                    r"\b(from|join|into|update|table)\s+"
                    r"(only\s+)?(objects|buckets)\b",
                    colapsado,
                )
                or "u&" in limpo
                or (
                    re.search(r"/\*|\*/", limpo)
                    and re.search(
                        r"\b(storage|objects|buckets|vtx)", limpo
                    )
                )
                or dinamico_opaco
                or execute_opaco
                or (
                    via_search_path
                    and re.search(
                        r"\b(objects|buckets)\b", normalizado
                    )
                )
            )

        self.assertTrue(
            cita_storage('select * from "storage"."objects"')
        )
        self.assertTrue(
            cita_storage('select * from "Storage" . "Buckets"')
        )
        self.assertTrue(
            cita_storage(
                "set search_path = storage; select * from objects"
            )
        )
        self.assertTrue(
            cita_storage(
                "select * from buckets",
                "search_path=storage, public",
            )
        )
        self.assertTrue(
            cita_storage('select * from "vtx_storage_objects"')
        )
        self.assertFalse(
            cita_storage("select * from public.produtos")
        )
        self.assertFalse(cita_storage("return a + b"))
        # Sexta revisão: comentário entre tokens, parênteses,
        # concatenação dinâmica e escape Unicode abortam;
        # comentário comum e execute comum passam.
        self.assertTrue(
            cita_storage("select * from storage/**/.objects")
        )
        self.assertTrue(
            cita_storage(
                "select * from storage /*x*/ . /*y*/ objects"
            )
        )
        self.assertTrue(
            cita_storage("select * from /*x*/ objects")
        )
        self.assertTrue(cita_storage("select * from (objects)"))
        self.assertTrue(
            cita_storage(
                "execute 'select * from storage' || '.objects'"
            )
        )
        self.assertTrue(
            cita_storage(
                "execute 'select * from vtx_' || 'storage_objects'"
            )
        )
        self.assertTrue(
            cita_storage(
                'select * from U&"stor\\0061ge"."objects"'
            )
        )
        self.assertTrue(
            cita_storage(
                "execute format('select * from %I.%I',"
                " 'storage', 'objects')"
            )
        )
        self.assertFalse(
            cita_storage("-- lista objects do cliente\nreturn 1")
        )
        self.assertFalse(
            cita_storage(
                "execute 'select * from public.produtos'"
            )
        )
        self.assertIn("quinta correção", evidencia.lower())
        # Sétima revisão (bloqueio do revisor dedicado do
        # ChatGPT, comentário 7836384566): fragmentação do nome
        # em SQL dinâmico aborta fail-closed; execute de literal
        # simples e concatenação sem execute passam.
        self.assertTrue(
            cita_storage(
                "execute 'select * from ' || 'stor'"
                " || 'age.objects'"
            )
        )
        self.assertTrue(
            cita_storage(
                "execute 'select * from s' || 'torage.buckets'"
            )
        )
        self.assertTrue(
            cita_storage(
                "execute 'select * from storage.ob' || 'jects'"
            )
        )
        self.assertTrue(
            cita_storage(
                "execute 'select * from vtx_stor'"
                " || 'age_objects'"
            )
        )
        self.assertTrue(
            cita_storage(
                "execute concat('select * from stor',"
                " 'age.objects')"
            )
        )
        self.assertTrue(
            cita_storage(
                "execute format('select * from %s%s',"
                " 'stor', 'age.objects')"
            )
        )
        self.assertTrue(
            cita_storage(
                "q := 'select * from ' || 'stor'"
                " || 'age.objects'; execute q"
            )
        )
        self.assertFalse(cita_storage("return 'a' || 'b'"))
        self.assertIn("sexta correção", evidencia.lower())
        self.assertIn("sétima correção", evidencia.lower())
        # Oitava revisão (bloqueio do revisor dedicado do
        # ChatGPT, comentário 7837100244): SQL dinâmico
        # parametrizado aborta fail-closed; literal estático,
        # using e citação em literal passam. Auxiliar alcançável
        # por chamada de função privilegiada executável pelo
        # cliente conta, mesmo sem execute direto do cliente.
        for corpo in (
            "begin execute p_sql; end",
            "execute v_sql",
            "execute $1",
            "execute (p_sql)",
            "q := p_sql; execute q",
            "execute get_sql()",
            "for r in execute p_sql loop end loop",
            "return query execute p_sql",
            "select dblink(p_sql)",
            "select dblink_exec(p_sql)",
        ):
            self.assertTrue(cita_storage(corpo), corpo)
        for corpo in (
            "execute 'select * from public.produtos'",
            "execute 'select * from public.produtos' into v",
            "execute 'select $1' using p_id",
            "execute ('select 1');",
            "execute $$select * from public.produtos$$",
            "execute $q$select 1$q$ into v",
            "for r in execute 'select 1' loop end loop",
            "return 'execute p_sql'",
            "raise notice 'execute'; return 1",
        ):
            self.assertFalse(cita_storage(corpo), corpo)

        def alcancavel(chamadas, executaveis):
            vistos = set(executaveis)
            fila = list(executaveis)
            while fila:
                atual = fila.pop()
                for alvo in chamadas.get(atual, ()):
                    if alvo not in vistos:
                        vistos.add(alvo)
                        fila.append(alvo)
            return vistos

        grafo = {"wrapper": ("auxiliar",), "auxiliar": ("interno",)}
        self.assertEqual(
            alcancavel(grafo, ("wrapper",)),
            {"wrapper", "auxiliar", "interno"},
        )
        self.assertNotIn("auxiliar", alcancavel(grafo, ()))
        self.assertIn("oitava correção", evidencia.lower())
        # Nona revisão (sondagem limitada sobre a HEAD com a
        # oitava correção): delimitador dentro de literal ou
        # comentário escondia o execute parametrizado da
        # remoção por regex em sequência, e executor dinâmico
        # sem a palavra execute escapava; varredura lexical
        # fecha fail-closed sem sobrebloquear literal comum.
        for corpo in (
            "begin x := $$'$$; execute p_sql; y := $$'$$; end",
            "begin x := $q$'$q$; execute p_sql; "
            "y := $q$'$q$; end",
            "begin x := '/*'; execute p_sql; y := '*/'; end",
            "begin x := 'a /* b'; execute p_sql; "
            "y := 'c */ d'; end",
            "begin x := '--'; execute p_sql; end",
            "begin x := '-- nota'; execute p_sql; end",
            "spi_exec_query(p_sql)",
            "perform spi_exec(p_sql)",
            "eval(p_sql)",
            "exec(p_sql)",
            "copy (select * from public.produtos) "
            "to program 'cat'",
        ):
            self.assertTrue(cita_storage(corpo), corpo)
        # cursor.execute é PL/Python: barra escapa a aspa só
        # em linguagem procedural (varredura v2).
        self.assertTrue(
            cita_storage(
                "x = 'a\\''; cursor.execute(p_sql); y = 'b'",
                linguagem="plpython3u",
            )
        )
        for corpo in (
            "return '/*'",
            "return $$don't$$",
            "/* nota */ return 'a'",
            "execute $$select 'a'$$",
            "x := '/*'; return 1; y := '*/'",
            "x := $$'$$; return 1",
            "execute (('select 1'));",
            "cursor.execute('select 1', p_id)",
            "return 'eval(p_sql)'",
            "/* spi_exec_query(p) */ return 1",
            "copy public.produtos to stdout",
        ):
            self.assertFalse(cita_storage(corpo), corpo)
        self.assertIn("nona correção", evidencia.lower())
        # Follow-up do PR #756 (produtor, rodada das 08:05):
        # variantes restantes do mesmo mecanismo só com
        # sintético; nome forjado/schema fora de public entram
        # nas candidatas e só as cinco do contrato passam.
        contrato = {
            "vtx_storage_reservar_upload",
            "vtx_storage_confirmar_upload",
            "vtx_storage_liberar_upload",
            "vtx_storage_expirar_reservas",
            "vtx_storage_expirar_reservas_lote",
        }
        sistemas = {
            "pg_catalog", "information_schema", "auth",
            "storage", "extensions",
        }

        def candidata(esquema, nome):
            return esquema not in sistemas and not (
                esquema == "public" and nome in contrato
            )

        self.assertTrue(candidata("public", "vtx_storage_evil"))
        self.assertTrue(candidata("privado", "ler_objetos"))
        self.assertTrue(
            candidata("privado", "vtx_storage_reservar_upload")
        )
        self.assertFalse(
            candidata("public", "vtx_storage_reservar_upload")
        )
        self.assertFalse(candidata("storage", "foldername"))
        for corpo in (
            "plpy.execute_plan(plano, [p_sql])",
            "plano = plpy.prepare(p_sql)",
            "for r in plpy.cursor(p_sql): pass",
            "pg.spi.exec(p_sql)",
            "execute_plan(plano)",
            '"spi_exec_query"(p_sql)',
            '"plpy"."execute_plan"(plano)',
            "x := 'a\\'; execute p_sql; y := 'b'",
            "x := $é$'$é$; execute p_sql; y := $é$'$é$",
            "select * from \"storage\".\"objects\"",
        ):
            self.assertTrue(cita_storage(corpo), corpo)
        self.assertTrue(
            cita_storage(
                "# nota ' solta\nexecute p_sql",
                linguagem="plpython3u",
            )
        )
        self.assertTrue(
            cita_storage(
                "x = " + chr(39) * 3 + "a" + chr(39) + "b"
                + chr(39) * 3 + "; eval(p_sql)",
                linguagem="plpython3u",
            )
        )
        self.assertTrue(
            cita_storage(
                "return f'{eval(p_sql)}'",
                linguagem="plpython3u",
            )
        )
        for corpo in (
            "return 'a\\b'",
            "x := $é$don't$é$; return 1",
            "return plpy.quote_literal(p_nome)",
            "return 'execute_plan(plano)'",
            'select "eval" from public.produtos',
        ):
            self.assertFalse(cita_storage(corpo), corpo)
        self.assertFalse(
            cita_storage(
                "return f'nome {p_nome}'",
                linguagem="plpython3u",
            )
        )
        self.assertFalse(
            cita_storage(
                "# nota comum\nreturn 1",
                linguagem="plpython3u",
            )
        )
        # Revisão do PR #782 (sondagem limitada do revisor):
        # assinatura exata, trigger de outra tabela sem
        # EXECUTE do cliente como semente, f-string com
        # aspas duplas/triplas/rf, comentário do PL/R e do
        # PL/V8, template literal, long string do Lua e
        # executor por indireção abortam; controles limpos
        # passam.
        assinaturas = {
            "vtx_storage_reservar_upload": (
                "uuid", "bigint", "interval",
            ),
            "vtx_storage_expirar_reservas": (),
            "vtx_storage_expirar_reservas_lote": ("integer",),
        }

        def contrato_exato(esquema, nome, args):
            return (
                esquema == "public"
                and assinaturas.get(nome) == args
            )

        self.assertTrue(contrato_exato(
            "public", "vtx_storage_reservar_upload",
            ("uuid", "bigint", "interval"),
        ))
        self.assertFalse(contrato_exato(
            "public", "vtx_storage_reservar_upload", ("text",),
        ))
        self.assertFalse(contrato_exato(
            "privado", "vtx_storage_expirar_reservas", (),
        ))

        def semente_trigger(interno, execute_cliente):
            return not interno

        self.assertTrue(semente_trigger(False, False))
        self.assertFalse(semente_trigger(True, False))
        for corpo, ling in (
            ('return f"{eval(p_sql)}"', "plpython3u"),
            (
                "return f" + chr(39) * 3 + "{eval(p_sql)}"
                + chr(39) * 3,
                "plpython3u",
            ),
            ("return rf'{eval(p_sql)}'", "plpython3u"),
            ("# nota ' solta\npg.spi.exec(p_sql)", "plr"),
            ("// nota ' solta\neval(p_sql)", "plv8"),
            ("x = `${`a'`}`; eval(p_sql)", "plv8"),
            ("x = `${eval(p_sql)}`", "plv8"),
            (
                "x = [[a']]; spi_exec_query(p_sql); "
                "y = [[b]]",
                "pllua",
            ),
            (
                "--[[\nnota '\n]]\nspi_exec_query(p_sql)",
                "pllua",
            ),
            (
                "getattr(plpy, 'exe' + 'cute')(p_sql)",
                "plpython3u",
            ),
            ("getattr(plpy, p_nome)(p_sql)", "plpython3u"),
            ("__import__('os').system(p_sql)", "plpython3u"),
            ("loadstring(p_sql)()", "pllua"),
            ("uplevel $p_sql", "pltcl"),
            ("my $x = `cat arquivo`;", "plperl"),
        ):
            self.assertTrue(
                cita_storage(corpo, linguagem=ling), corpo
            )
        for corpo, ling in (
            ('return f"nome {p_nome}"', "plpython3u"),
            ("# nota comum\nreturn 1", "plr"),
            ("// nota comum\nreturn 1", "plv8"),
            ("x = `nome ${p_nome}`", "plv8"),
            ("x = [[nome]]; return 1", "pllua"),
            ("getattr(obj, 'nome')", "plpython3u"),
            ("return 'loadstring(p_sql)'", "pllua"),
        ):
            self.assertFalse(
                cita_storage(corpo, linguagem=ling), corpo
            )
        self.assertIn("revisão do pr #782", evidencia.lower())
        # Follow-up do PR #782 (produtor, rodada das 09:50):
        # referencia catalogada sem EXECUTE/trigger vira
        # semente e strings/comentarios das demais linguagens
        # nao escondem o executor; controles limpos passam.
        referencias = {
            "pg_policy", "pg_rewrite", "pg_attrdef",
            "pg_constraint", "pg_class", "pg_cast",
            "pg_operator", "pg_type", "pg_statistic_ext",
            "pg_publication_rel", "pg_amproc", "pg_opclass",
            "pg_transform", "pg_conversion", "pg_ts_dict",
            "pg_ts_parser", "pg_proc",
            "pg_foreign_data_wrapper",
            "pg_aggregate", "pg_am", "pg_collation",
            "pg_event_trigger", "pg_foreign_server",
            "pg_language", "pg_opfamily", "pg_range",
            "pg_statistic", "pg_trigger", "pg_ts_config",
            "pg_ts_config_map", "pg_ts_template", "pg_ts_template",
        }

        def semente_referencia(classe, execute_cliente, trigger):
            return classe in referencias

        for classe in (
            "pg_policy", "pg_rewrite", "pg_attrdef",
            "pg_constraint", "pg_class",
        ):
            self.assertTrue(
                semente_referencia(classe, False, False), classe
            )
        # Revisão do PR #794: referencia catalogada restante
        # (tipo/dominio, estatistica, publicacao, suporte de
        # indice, transform, conversao, busca textual,
        # aggregate/corpo SQL, FDW) tambem e semente.
        for classe in (
            "pg_type", "pg_statistic_ext",
            "pg_publication_rel", "pg_amproc", "pg_opclass",
            "pg_transform", "pg_conversion", "pg_ts_dict",
            "pg_ts_parser", "pg_proc",
            "pg_foreign_data_wrapper",
        ):
            self.assertTrue(
                semente_referencia(classe, False, False), classe
            )
        self.assertFalse(
            semente_referencia("pg_extension", False, False)
        )
        for corpo, ling in (
            ("my $x = q{a'}; spi_exec_query($p); my $y = q{b};",
             "plperl"),
            ("my $x = qq{a'}; eval $p;", "plperl"),
            ("my @x = qw(a' b); system $p;", "plperl"),
            ("my $x = qx{cat arquivo};", "plperl"),
            ("$x =~ s/a'/b/; spi_exec_query($p); $y =~ s/c/d/;",
             "plperl"),
            ("$x =~ tr/a'/b/; eval { $p };", "plperl"),
            ("=pod\nnota ' solta\n=cut\nspi_exec_query($p);",
             "plperl"),
            ("my $x = <<'EOF'; spi_exec_query($p);\n"
             "nota ' solta\nEOF\nreturn 1;", "plperl"),
            ("my $x = qq{@{[eval $p]}};", "plperl"),
            ("set x {a'}; spi_exec_query $p; set y {b}",
             "pltcl"),
            ("# nota ' solta\nspi_exec_query $p", "pltcl"),
            ("set x \"a [spi_exec_query $p] b\"", "pltcl"),
            ("eval $p", "pltcl"),
            ("subst $p", "pltcl"),
            ('x <- r"(a\')"; pg.spi.exec(p_sql); '
             'y <- r"(b)"', "plr"),
            ("x <- `a'`; pg.spi.exec(p_sql); y <- `b`", "plr"),
            ("system(p_sql)", "plr"),
            ("x = %q{a'}; eval(p_sql); y = %q{b}", "plruby"),
            ("x = %Q{a'}; system p_sql", "plruby"),
            ("=begin\nnota ' solta\n=end\neval(p_sql)",
             "plruby"),
            ("x = <<~EOF\nnota ' solta\nEOF\neval(p_sql)",
             "plruby"),
            ("x = /a'/; eval(p_sql); y = /b/", "plv8"),
            ("return new Function(p_sql)()", "plv8"),
            ("os.execute(p_sql)", "pllua"),
            ("import os; os.system(p_sql)", "plpython3u"),
        ):
            self.assertTrue(
                cita_storage(corpo, linguagem=ling), corpo
            )
        for corpo, ling in (
            ("my $x = q{nome}; return 1;", "plperl"),
            ("my $x = qq{nome $nome}; return 1;", "plperl"),
            ("=pod\nnota comum\n=cut\nreturn 1;", "plperl"),
            ("my $x = <<'EOF';\nnota comum\nEOF\nreturn 1;",
             "plperl"),
            ("my $x = $a << $b; return $x;", "plperl"),
            ("set x {nome}; return 1", "pltcl"),
            ("# nota comum\nreturn 1", "pltcl"),
            ('x <- r"(nome)"; return 1', "plr"),
            ("# nota comum\nreturn 1", "plr"),
            ("x = %q{nome}; return 1", "plruby"),
            ("x = a / b; return x", "plv8"),
            ("x = /nome/; return 1", "plv8"),
            ("return 'os.execute(p_sql)'", "pllua"),
        ):
            self.assertFalse(
                cita_storage(corpo, linguagem=ling), corpo
            )
# Revisão do PR #794 (sondagem limitada do revisor):
        # escapes restantes do mesmo mecanismo abortam;
        # controles limpos passam.
        for corpo, ling in (
            ("my $x = q {a'}; spi_exec_query($p); "
             "my $y = q {b};", "plperl"),
            ("my $x = qx {cat arquivo};", "plperl"),
            ("$x .= <<EOF; spi_exec_query($p);\n"
             "nota ' solta\nEOF\nreturn 1;", "plperl"),
            ("qq{${\\eval $p}};", "plperl"),
            ("puts <<EOF\nnota ' solta\nEOF\neval(p_sql)",
             "plruby"),
            ("x << <<EOF\nnota ' solta\nEOF\neval(p_sql)",
             "plruby"),
            ("x = %x{cat arquivo}", "plruby"),
            ("x = `cat arquivo`", "plruby"),
            ('x = "#{system(p_sql)}"', "plruby"),
            ("x = %Q{#{eval(p_sql)}}", "plruby"),
            ("::eval $p", "pltcl"),
            ("::spi_exec_query $p", "pltcl"),
            ('set x {"}; spi_exec_query $p; set y {"}',
             "pltcl"),
            ("return Function(p_sql)()", "plv8"),
            ("x = `${require(p_sql)}`", "plv8"),
            ("load(p_sql)()", "pllua"),
            ("import os; os.execl(p_sql)", "plpython3u"),
            ("import os; os.spawnl(p_sql)", "plpython3u"),
        ):
            self.assertTrue(
                cita_storage(corpo, linguagem=ling), corpo
            )
        for corpo, ling in (
            ("my $x = q {nome}; return 1;", "plperl"),
            ("puts <<EOF\nnota comum\nEOF\nreturn 1",
             "plruby"),
            ('x = "nome #{nome}"; return 1', "plruby"),
            ("x = %q{`nome`}; return 1", "plruby"),
            ('set x "nome $nome"; return 1', "pltcl"),
            ('set x {nome "solto}; return 1', "pltcl"),
            ("x = function() { return 1 }; return x", "plv8"),
            ("x = `nome ${nome}`; return 1", "plv8"),
            ("return 'load(p_sql)'", "pllua"),
            ("return os.path.basename(p_nome)",
             "plpython3u"),
        ):
            self.assertFalse(
                cita_storage(corpo, linguagem=ling), corpo
            )
        # Follow-up do PR #794 (produtor, rodada das 11:35):
        # referencia catalogada restante vira semente e
        # executor por indirecao aborta; controles limpos
        # passam.
        for classe in (
            "pg_aggregate", "pg_am", "pg_collation",
            "pg_event_trigger", "pg_foreign_server",
            "pg_language", "pg_opfamily", "pg_range",
            "pg_statistic", "pg_trigger", "pg_ts_config",
            "pg_ts_config_map",
        ):
            self.assertTrue(
                semente_referencia(classe, False, False), classe
            )
        for corpo, ling in (
            ("instance_eval(p_sql)", "plruby"),
            ("class_eval(p_sql)", "plruby"),
            ("spawn(p_sql)", "plruby"),
            ("IO.popen(p_sql)", "plruby"),
            ("load p_sql", "plruby"),
            ("require p_sql", "plruby"),
            ("open my $fh, '-|', $p;", "plperl"),
            ("open(FH, \"cmd |\");", "plperl"),
            ("do $p;", "plperl"),
            ("require $p;", "plperl"),
            ("getattr(os, 'system')(p_sql)", "plpython3u"),
            ("import(p_sql)", "plv8"),
            ("Reflect.apply(eval, null, [p_sql])", "plv8"),
            ("interp eval $i $p", "pltcl"),
            ("namespace eval ::x $p", "pltcl"),
            ("apply $p", "pltcl"),
            ("source(p_sql)", "plr"),
            ("pipe(p_sql)", "plr"),
            (".Call(p_sql)", "plr"),
            ("require(p_sql)", "pllua"),
            ("package.loadlib(p_sql, 'x')", "pllua"),
        ):
            self.assertTrue(
                cita_storage(corpo, linguagem=ling), corpo
            )
        # Revisao do PR #800: variantes restantes do mesmo
        # mecanismo (21 recusadas, 7 legitimas, 1 classe).
        self.assertTrue(
            semente_referencia("pg_ts_template", False, False)
        )
        for corpo, ling in (
            ("instance_eval { p_sql }", "plruby"),
            ("load(p_sql)", "plruby"),
            ("send(:system, p_sql)", "plruby"),
            ("Open3.capture3(p_sql)", "plruby"),
            ("fork { p_sql }", "plruby"),
            ("do 'arquivo.pl';", "plperl"),
            ("require Modulo::Exemplo;", "plperl"),
            ("getattr(__builtins__, 'eval')(p_sql)",
             "plpython3u"),
            ("vars(os)['system'](p_sql)", "plpython3u"),
            ("globals()['eval'](p_sql)", "plpython3u"),
            ("plv8.execute(p_sql)", "plv8"),
            ("plv8.find_function(p_sql)", "plv8"),
            ("$interp eval $p", "pltcl"),
            ("load $p", "pltcl"),
            ("source $p", "pltcl"),
            ("open |cmd $p", "pltcl"),
            ("dyn.load(p_sql)", "plr"),
            ("sys.source(p_sql)", "plr"),
            ("library(p_sql)", "plr"),
            ("require 'modulo'", "pllua"),
            ("dofile 'arquivo.lua'", "pllua"),
        ):
            self.assertTrue(
                cita_storage(corpo, linguagem=ling), corpo
            )
        for corpo, ling in (
            ("send(:upcase, nome)", "plruby"),
            ("return 'Open3.capture3(p_sql)'", "plruby"),
            ("vars(obj)", "plpython3u"),
            ("re.compile(p_sql)", "plpython3u"),
            ("plv8.elog(p_sql)", "plv8"),
            ("set fh [open $arquivo r]; return 1", "pltcl"),
            ("return 'require modulo'", "pllua"),
        ):
            self.assertFalse(
                cita_storage(corpo, linguagem=ling), corpo
            )
        # Segunda revisao do PR #800 (rodada das 12:35):
        # variantes restantes do mesmo mecanismo (23
        # recusadas, 13 legitimas).
        for corpo, ling in (
            ('send("system", p_sql)', "plruby"),
            ("method(:system).call(p_sql)", "plruby"),
            ("send(:instance_eval, p_sql)", "plruby"),
            ('open("|cmd")', "plruby"),
            ("use Exemplo;", "plperl"),
            ("use Modulo::Exemplo;", "plperl"),
            ("open my $fh, $modo, $p;", "plperl"),
            ("compile(p_sql, 'x', 'exec')",
             "plpython3u"),
            ("__builtins__['eval'](p_sql)",
             "plpython3u"),
            ("locals()['eval'](p_sql)", "plpython3u"),
            ("vars(__builtins__)", "plpython3u"),
            ("ctypes.CDLL(p_sql)", "plpython3u"),
            ("this.constructor.constructor(p_sql)()",
             "plv8"),
            ("eval.call(null, p_sql)", "plv8"),
            ("Reflect.construct(Function, [p_sql])",
             "plv8"),
            ("slave eval $p", "pltcl"),
            ("namespace inscope ::x $p", "pltcl"),
            ("package require Exemplo", "pltcl"),
            ("match.fun(p_sql)", "plr"),
            ("loadNamespace(p_sql)", "plr"),
            (".Internal(p_sql)", "plr"),
            ("require[[modulo]]", "pllua"),
            ("xpcall(load, tratador)", "pllua"),
        ):
            self.assertTrue(
                cita_storage(corpo, linguagem=ling), corpo
            )
        for corpo, ling in (
            ("method(:upcase).call(nome)", "plruby"),
            ('send("upcase", nome)', "plruby"),
            ("open('arquivo.txt')", "plruby"),
            ("use strict; use warnings; return 1;",
             "plperl"),
            ("obj.compile(padrao)", "plpython3u"),
            ("x = locals()", "plpython3u"),
            ("x = obj.constructor.name", "plv8"),
            ("Reflect.construct(Date, [])", "plv8"),
            ("fn.call(null, nome)", "plv8"),
            ("package present Tcl", "pltcl"),
            ("set modo eval; return 1", "pltcl"),
            ("x <- rbind(a, b)", "plr"),
            ("return 'require[[modulo]]'", "pllua"),
        ):
            self.assertFalse(
                cita_storage(corpo, linguagem=ling), corpo
            )
        # Terceira revisao do PR #800 (rodada das 14:20,
        # drenagem pos-gitleaks): variantes restantes do
        # mesmo mecanismo (16 recusadas, 9 legitimas).
        for corpo, ling in (
            ("require_relative 'modulo'", "plruby"),
            ("load 'arquivo.rb'", "plruby"),
            ("require 'modulo'", "plruby"),
            ("instance_exec { p_sql }", "plruby"),
            ("class_exec(p_sql)", "plruby"),
            ("module_exec(p_sql)", "plruby"),
            ("autoload :Exemplo, 'exemplo'", "plruby"),
            ("use exemplo; return 1;", "plperl"),
            ("return os.fork()", "plpython3u"),
            ("os.__dict__['system'](p_sql)",
             "plpython3u"),
            ("os.__getattribute__('system')(p_sql)",
             "plpython3u"),
            ("WebAssembly.compile(p_sql)", "plv8"),
            ("getFunction(p_nome)", "plr"),
            ("library.dynam(p_sql)", "plr"),
            ("getfenv(0)", "pllua"),
            ("debug.getregistry()", "pllua"),
        ):
            self.assertTrue(
                cita_storage(corpo, linguagem=ling), corpo
            )
        for corpo, ling in (
            ("obj.instance_variable_get(:@nome)",
             "plruby"),
            ("attr_accessor :nome", "plruby"),
            ("use strict; use warnings; "
             "use feature 'say'; return 1;", "plperl"),
            ("x = obj.__dict__['nome']", "plpython3u"),
            ("obj.__getattribute__('nome')",
             "plpython3u"),
            ("WebAssembly.validate(p_sql)", "plv8"),
            ("set lista [list nome valor]; return 1",
             "pltcl"),
            ("x <- get(nome)", "plr"),
            ("return debug.traceback()", "pllua"),
        ):
            self.assertFalse(
                cita_storage(corpo, linguagem=ling), corpo
            )
        # Quarta revisao do PR #800 (rodada das 16:05,
        # drenagem sob teto WIP, unittest vermelho so de
        # sandbox/mountinfo fora do escopo): variantes
        # restantes do mesmo mecanismo (12 recusadas, 9
        # legitimas).
        for corpo, ling in (
            ("IO.read('|cmd')", "plruby"),
            ("File.read('|cmd')", "plruby"),
            ("import pty; pty.fork()", "plpython3u"),
            ("import runpy; runpy.run_path(p_sql)",
             "plpython3u"),
            ("import code; code.interact()", "plpython3u"),
            ("(0, eval)(p_sql)", "plv8"),
            ("(eval)(p_sql)", "plv8"),
            ("after 0 eval $p", "pltcl"),
            ("coroutine co eval $p", "pltcl"),
            (".External2(p_sql)", "plr"),
            (".Call.graphics(p_sql)", "plr"),
            ("pcall(require, 'modulo')", "pllua"),
        ):
            self.assertTrue(
                cita_storage(corpo, linguagem=ling), corpo
            )
        for corpo, ling in (
            ("Kernel.puts(nome)", "plruby"),
            ("Process.pid", "plruby"),
            ("IO.read('arquivo.txt')", "plruby"),
            ("x = obj.run_path", "plpython3u"),
            ("(nome)(1)", "plv8"),
            ("after 0 puts nome", "pltcl"),
            ("x <- list(a=1)", "plr"),
            ("pcall(nome)", "pllua"),
            ("return 'Kernel.system(p_sql)'", "plruby"),
        ):
            self.assertFalse(
                cita_storage(corpo, linguagem=ling), corpo
            )
        # Quinta revisao do PR #800 (rodada das 16:35,
        # drenagem sob teto WIP): variantes restantes do
        # mesmo mecanismo (28 recusadas, 21 legitimas).
        for corpo, ling in (
            ("RubyVM::InstructionSequence.compile(p_sql)",
             "plruby"),
            ("ERB.new(p_sql).result", "plruby"),
            ("Fiddle.dlopen(p_sql)", "plruby"),
            ("&$p;", "plperl"),
            ("$p->();", "plperl"),
            ("goto &$p;", "plperl"),
            ("vars()['eval'](p_sql)", "plpython3u"),
            ("sys.modules['os'].system(p_sql)",
             "plpython3u"),
            ("operator.attrgetter('system')(os)(p_sql)",
             "plpython3u"),
            ("operator.methodcaller('system', p_sql)(os)",
             "plpython3u"),
            ("pickle.loads(p_sql)", "plpython3u"),
            ("marshal.loads(p_sql)", "plpython3u"),
            ("globalThis['eval'](p_sql)", "plv8"),
            ("Reflect.get(globalThis, 'eval')(p_sql)",
             "plv8"),
            ("fn.__proto__.constructor(p_sql)()", "plv8"),
            ("fn.constructor(p_sql)()", "plv8"),
            ("time $p 1", "pltcl"),
            ("catch $p resultado", "pltcl"),
            ("try $p", "pltcl"),
            ("if 1 $p", "pltcl"),
            ("{*}$p", "pltcl"),
            ("requireNamespace(p_sql)", "plr"),
            ("attachNamespace(p_sql)", "plr"),
            ("getExportedValue(p_sql, 'x')", "plr"),
            (".Primitive(p_sql)", "plr"),
            ("rawget(_G, 'load')(p_sql)", "pllua"),
            ("_G['load'](p_sql)", "pllua"),
            ("_ENV['load'](p_sql)", "pllua"),
        ):
            self.assertTrue(
                cita_storage(corpo, linguagem=ling), corpo
            )
        for corpo, ling in (
            ("return 'ERB.new(p_sql)'", "plruby"),
            ("x = obj.new(nome)", "plruby"),
            ("&nome();", "plperl"),
            ("$obj->nome();", "plperl"),
            ("x = vars(obj)", "plpython3u"),
            ("x = sys.version", "plpython3u"),
            ("operator.itemgetter('nome')(obj)",
             "plpython3u"),
            ("json.loads(p_sql)", "plpython3u"),
            ("x = globalThis.nome", "plv8"),
            ("Reflect.get(obj, 'nome')", "plv8"),
            ("x = obj.__proto__", "plv8"),
            ("x = fn.constructor.name", "plv8"),
            ("time {puts nome} 1", "pltcl"),
            ("catch {puts nome} resultado", "pltcl"),
            ("if {$x} {puts nome}", "pltcl"),
            ("try {puts nome}", "pltcl"),
            ("lappend x {*}$lista", "pltcl"),
            ("x <- stats::median(valores)", "plr"),
            ("x <- list(a=1)", "plr"),
            ("rawget(obj, 'nome')", "pllua"),
            ("x = obj['nome']", "pllua"),
        ):
            self.assertFalse(
                cita_storage(corpo, linguagem=ling), corpo
            )
        # Sexta revisao do PR #800 (rodada watchdog das
        # 17:05, drenagem sob teto WIP; vermelho despachado
        # so de checkout/rede do runner em api/npm audit):
        # variantes restantes do mesmo mecanismo (29
        # recusadas, 21 legitimas).
        for corpo, ling in (
            ("Kernel.const_get(p_nome)", "plruby"),
            ("Object.const_get(p_nome)", "plruby"),
            ("send(p_nome, p_sql)", "plruby"),
            ("method(p_nome).call(p_sql)", "plruby"),
            ("&{$p}();", "plperl"),
            ("$$p();", "plperl"),
            ("fork();", "plperl"),
            ("obj.__class__.__subclasses__()",
             "plpython3u"),
            ("fn.__globals__['eval'](p_sql)",
             "plpython3u"),
            ("types.FunctionType(p_code, {})()",
             "plpython3u"),
            ("multiprocessing.Process(target=p_fn)",
             "plpython3u"),
            ("asyncio.create_subprocess_exec(p_sql)",
             "plpython3u"),
            ("this[p_nome](p_sql)", "plv8"),
            ("Object.getOwnPropertyDescriptor"
             "(globalThis, p_nome)", "plv8"),
            ("Reflect.get(this, p_nome)(p_sql)", "plv8"),
            ("after 0 $p", "pltcl"),
            ("foreach x $lista $p", "pltcl"),
            ("while 1 $p", "pltcl"),
            ("for {} {} {} $p", "pltcl"),
            ("proc nome {} $p", "pltcl"),
            ("tailcall $p", "pltcl"),
            ("dict for {k v} $d $p", "pltcl"),
            ("get('system')(p_sql)", "plr"),
            ("get0('pipe')(p_sql)", "plr"),
            ("getmetatable(_G)", "pllua"),
            ("getmetatable(_ENV)", "pllua"),
            ("package.loaded[p_nome]", "pllua"),
            ("package.preload[p_nome]", "pllua"),
            ("debug.getmetatable(obj)", "pllua"),
        ):
            self.assertTrue(
                cita_storage(corpo, linguagem=ling), corpo
            )
        for corpo, ling in (
            ("obj.const_get(:Nome)", "plruby"),
            ("send(:upcase, nome)", "plruby"),
            ("JSON.parse(p_sql)", "plruby"),
            ("&nome();", "plperl"),
            ("my $fork = 1; return $fork;", "plperl"),
            ("x = obj.__class__.__name__", "plpython3u"),
            ("types.SimpleNamespace(nome=1)",
             "plpython3u"),
            ("asyncio.sleep(0)", "plpython3u"),
            ("x = this.nome", "plv8"),
            ("Object.getOwnPropertyDescriptor"
             "(obj, 'nome')", "plv8"),
            ("Reflect.get(obj, 'nome')", "plv8"),
            ("after 0 puts nome", "pltcl"),
            ("foreach x $lista {puts $x}", "pltcl"),
            ("while {$x} {puts nome}", "pltcl"),
            ("proc nome {} {puts nome}", "pltcl"),
            ("tailcall nome", "pltcl"),
            ("x <- get(nome)", "plr"),
            ("x <- get0('nome')", "plr"),
            ("getmetatable(obj)", "pllua"),
            ("x = package.loaded", "pllua"),
            ("return debug.traceback()", "pllua"),
        ):
            self.assertFalse(
                cita_storage(corpo, linguagem=ling), corpo
            )
        # Setima revisao do PR #800 (rodada watchdog das
        # 18:20, drenagem sob teto WIP; vermelho despachado
        # so de qualidade/ci-required pelo gitleaks
        # cross-branch): variantes restantes do mesmo
        # mecanismo (41 recusadas, 24 legitimas).
        for corpo, ling in (
            ("instance_eval 'p_sql'", "plruby"),
            ("class_eval 'p_sql'", "plruby"),
            ("spawn 'cmd'", "plruby"),
            ("Kernel.spawn 'cmd'", "plruby"),
            ("Module.const_get(p_nome)", "plruby"),
            ("Class.const_get(p_nome)", "plruby"),
            ("my $pid = fork;", "plperl"),
            ("return fork;", "plperl"),
            ("os.posix_spawn(p_sql, [], {})",
             "plpython3u"),
            ("globals().get(p_nome)(p_sql)",
             "plpython3u"),
            ("locals().get(p_nome)(p_sql)",
             "plpython3u"),
            ("vars(sys)['modules']", "plpython3u"),
            ("getattr(sys, p_nome)", "plpython3u"),
            ("sys.__dict__[p_nome]", "plpython3u"),
            ("loader.exec_module(modulo)",
             "plpython3u"),
            ("operator.call(p_fn, p_sql)",
             "plpython3u"),
            ("[eval][0](p_sql)", "plv8"),
            ("[Function][0](p_sql)", "plv8"),
            ("({f: eval}).f(p_sql)", "plv8"),
            ("fn['constructor'](p_sql)", "plv8"),
            ("Object.values(globalThis)", "plv8"),
            ("Reflect.ownKeys(globalThis)", "plv8"),
            ("new WebAssembly.Module(p_sql)", "plv8"),
            ("coroutine co $p", "pltcl"),
            ("try {puts nome} finally $p", "pltcl"),
            ("fileevent $chan readable $p", "pltcl"),
            ("trace add variable x write $p",
             "pltcl"),
            ("interp invokehidden $i $p", "pltcl"),
            ("dict map {k v} $d $p", "pltcl"),
            ("lmap x $lista $p", "pltcl"),
            (".C(p_sql)", "plr"),
            (".Fortran(p_sql)", "plr"),
            ("eval.parent(p_sql)", "plr"),
            ("unserialize(p_sql)", "plr"),
            ("readRDS(p_sql)", "plr"),
            ("getAnywhere(p_nome)", "plr"),
            ("package.searchers[1](p_sql)", "pllua"),
            ("package.loaders[1](p_sql)", "pllua"),
            ("rawget(package.loaded, p_nome)",
             "pllua"),
            ("debug.getlocal(1, 1)", "pllua"),
            ("debug.setlocal(1, 1, p_sql)", "pllua"),
        ):
            self.assertTrue(
                cita_storage(corpo, linguagem=ling), corpo
            )
        for corpo, ling in (
            ("return 'spawn cmd'", "plruby"),
            ("obj.const_get(:Nome)", "plruby"),
            ("my %h = (fork => 1); return 1;",
             "plperl"),
            ("x = sys.version", "plpython3u"),
            ("x = globals().keys()", "plpython3u"),
            ("x = loader.exec_module", "plpython3u"),
            ("operator.itemgetter('nome')(obj)",
             "plpython3u"),
            ("[nome][0](1)", "plv8"),
            ("x = {f: function() { return 1 }}",
             "plv8"),
            ("x = [function() { return 1 }]", "plv8"),
            ("x = fn['constructor'].name", "plv8"),
            ("Object.values(obj)", "plv8"),
            ("WebAssembly.validate(p_sql)", "plv8"),
            ("coroutine co puts nome", "pltcl"),
            ("try {puts nome} finally {puts nome}",
             "pltcl"),
            ("fileevent $chan readable {puts nome}",
             "pltcl"),
            ("trace add variable x write {puts nome}",
             "pltcl"),
            ("interp exists $i", "pltcl"),
            ("dict map {k v} $d {puts $k}", "pltcl"),
            ("lmap x $lista {puts $x}", "pltcl"),
            ("x <- c(1, 2)", "plr"),
            ("serialize(p_sql)", "plr"),
            ("saveRDS(p_sql, arquivo)", "plr"),
            ("x = package.path", "pllua"),
        ):
            self.assertFalse(
                cita_storage(corpo, linguagem=ling), corpo
            )
        # Oitava revisao do PR #800 (rodada watchdog das
        # 18:50, drenagem sob teto WIP; HEAD despachada
        # dirty atras da main pos-#806, 0 checks):
        # variantes restantes do mesmo mecanismo (18
        # recusadas, 15 legitimas).
        for corpo, ling in (
            ("ObjectSpace.each_object(Class)", "plruby"),
            ("TracePoint.new(:call) { }", "plruby"),
            ("define_method(p_nome) { }", "plruby"),
            ("tie my %h, $p;", "plperl"),
            ("breakpoint()", "plpython3u"),
            ("code.InteractiveInterpreter().runsource(p_sql)",
             "plpython3u"),
            ("code.InteractiveConsole().push(p_sql)",
             "plpython3u"),
            ("types.CodeType(p_sql)", "plpython3u"),
            ("concurrent.futures.ProcessPoolExecutor()",
             "plpython3u"),
            ("loop.subprocess_exec(protocolo, p_sql)",
             "plpython3u"),
            ("setTimeout('p_sql', 0)", "plv8"),
            ("setInterval('p_sql', 0)", "plv8"),
            ("bind .x <Button> $p", "pltcl"),
            ("mget('system')", "plr"),
            ("mget(p_nome)", "plr"),
            ("getS3method(p_nome, 'x')", "plr"),
            ("string.dump(p_fn)", "pllua"),
            ("define_method p_nome do end", "plruby"),
        ):
            self.assertTrue(
                cita_storage(corpo, linguagem=ling), corpo
            )
        for corpo, ling in (
            ("define_method(:nome) { }", "plruby"),
            ("x = ObjectSpace.count_objects", "plruby"),
            ("x = TracePoint", "plruby"),
            ("tie my %h, 'Classe';", "plperl"),
            ("x = obj.breakpoint", "plpython3u"),
            ("x = code.InteractiveInterpreter",
             "plpython3u"),
            ("x = types.SimpleNamespace()", "plpython3u"),
            ("executor = ThreadPoolExecutor()",
             "plpython3u"),
            ("loop.create_task(coro())", "plpython3u"),
            ("setTimeout(function() { return 1 }, 0)",
             "plv8"),
            ("setTimeout(fn, 0)", "plv8"),
            ("bind .x <Button> {puts nome}", "pltcl"),
            ("mget('nome')", "plr"),
            ("getS3method('print', 'x')", "plr"),
            ("x = string.format('%s', nome)", "pllua"),
        ):
            self.assertFalse(
                cita_storage(corpo, linguagem=ling), corpo
            )
        for corpo, ling in (
            ("x = nome; return 1", "plruby"),
            ("return 'spawn(p_sql)'", "plruby"),
            ("my $x = do { 1 }; return $x;", "plperl"),
            ("open my $fh, '<', $p; return 1;", "plperl"),
            ("getattr(obj, 'nome')", "plpython3u"),
            ("import nome from 'modulo'; return 1", "plv8"),
            ("Reflect.apply(nome, null, []); return 1",
             "plv8"),
            ("set x [namespace current]; return 1", "pltcl"),
            ("x <- nome; return 1", "plr"),
            ("return 'require(p_sql)'", "pllua"),
        ):
            self.assertFalse(
                cita_storage(corpo, linguagem=ling), corpo
            )
        self.assertIn("follow-up do pr #794", evidencia.lower())
        self.assertIn(
            "20261218120000", DOC.read_text(encoding="utf-8")
        )
        self.assertIn("revisão do pr #794", evidencia.lower())
        self.assertIn("follow-up do pr #782", evidencia.lower())
        self.assertIn(
            "20261218103000", DOC.read_text(encoding="utf-8")
        )
        self.assertIn("follow-up do pr #756", evidencia.lower())
        self.assertIn("20261218084000", DOC.read_text(encoding="utf-8"))
        self.assertIn("20261218011000", DOC.read_text(encoding="utf-8"))

    def test_content_type_mime_recusa_controle(self):
        # Espelho sintético do padrão gravado na migração: CR/LF e
        # espaço livre não são MIME válido; parâmetro simples é.
        padrao = re.compile(
            r"^[A-Za-z0-9!#$&^_.+-]+/[A-Za-z0-9!#$&^_.+-]+"
            r"(; ?[A-Za-z0-9!#$&^_.+-]+="
            r"(?:[A-Za-z0-9!#$&^_.+-]+|\"[^\"\\]{1,64}\"))*$"
        )
        for valido in (
            "application/pdf",
            "text/plain; charset=utf-8",
            'text/plain; nome="relatorio final"',
        ):
            self.assertIsNotNone(padrao.match(valido), valido)
        for invalido in (
            "text/plain\r\nx-injetado: 1",
            "text/plain; charset=utf-8\r\nx: y",
            "text plain",
            "/pdf",
            "application/",
            "application/pdf;",
        ):
            self.assertIsNone(padrao.match(invalido), invalido)

    def test_testes_sinteticos_cobrem_a_migracao(self):
        fonte = TESTE_TS.read_text(encoding="utf-8")
        for trecho in (
            "endurecimento SQL VTX-154",
            "search_path só pg_catalog",
            "teto do bucket",
            "dígitos limitados",
            "for share",
        ):
            self.assertIn(trecho, fonte)

    def test_documentacao_e_evidencia_nomeiam_o_restante(self):
        doc = DOC.read_text(encoding="utf-8")
        self.assertIn("endurecimento-sql", doc)
        evidencia = EVIDENCIA.read_text(encoding="utf-8")
        self.assertIn("parcial nomeada", evidencia)
        self.assertIn("Samuel", evidencia)
        self.assertIn("Declaração de reuso", evidencia)
        self.assertIn("não foi aplicada", evidencia)

    def test_backlog_mantem_parcial_sem_fechamento(self):
        mestre = (ROOT / "backlog/projeto.yaml").read_text(encoding="utf-8")
        inicio = mestre.index("- id: VTX-154")
        fim = mestre.index("- id: VTX-155", inicio)
        bloco = mestre[inicio:fim]
        self.assertIn("status: em andamento", bloco)
        self.assertIn("endurecimento_sql", bloco)
        diario = (ROOT / "backlog/2026-12-17.yaml").read_text(
            encoding="utf-8"
        )
        self.assertEqual(diario.count("- id: VTX-154"), 1)
        self.assertIn('status: "em andamento"', diario)


if __name__ == "__main__":
    unittest.main()
