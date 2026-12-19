#!/usr/bin/env python3
"""Auditoria contínua somente-leitura das superfícies públicas (VTX-302).

Inventaria, pela API do GitHub, os nove repositórios públicos do owner
SamAlencar (inventário completo do owner em 2026-12-16, VTX-302):
visibilidade, branch padrão protegida, branches, workflows, releases,
artefatos, runs, Pages e o estado de secret scanning, code scanning e
Dependabot alerts. Com ``--amostra-artefatos``/``--amostra-logs``, baixa os
artefatos mais recentes e a cauda dos logs dos runs mais recentes e conta
padrões sensíveis, sem nunca imprimir nem gravar o valor encontrado: a
saída traz apenas contagens, tipos de alerta e localização (repositório,
artefato, run, job).

Somente leitura: nenhum endpoint de escrita é chamado e nenhuma
visibilidade, permissão ou publicação é alterada. O token, quando
presente, vem de ``GH_TOKEN`` ou ``GITHUB_TOKEN`` e nunca é impresso.
Sem token (ou com token sem alcance nos outros repositórios), os
endpoints inacessíveis viram lacunas nomeadas no relatório, não falha
silenciosa nem alegação de ausência.

Saída 0 = sem achado confirmado; 1 = achado confirmado (alerta de secret
scanning aberto, repositório público fora do inventário ou padrão de
token/chave/CPF/CNPJ/atribuição não mascarada na amostra); 2 = erro de
uso. Lacunas conhecidas (secret scanning/push protection desabilitados
ou não confirmados, branch padrão sem proteção, endpoint de alertas sem
permissão, entrada de artefato não inspecionada) são listadas e não
mudam o código de saída: corrigi-las é decisão administrativa (A2) do
Samuel. Lacuna nunca é ausência: endpoint que respondeu erro aparece em
``lacunas`` mesmo com o run verde. Sem ``--repo``, o inventário público
do owner é conferido contra os nove conhecidos: repositório público novo
é achado (superfície fora da auditoria), nunca silêncio. Tetos estruturais (download, JSON, entradas e bytes
escaneados, nome ecoado, custo dos padrões em corrida longa) e
redirect de artefato/log só para HTTPS do armazenamento do GitHub
fecham a superfície do próprio auditor: excedente vira lacuna
nomeada, nunca truncamento mudo nem leitura local.
"""

from __future__ import annotations

import argparse
import bz2
import gzip
import html
import io
import json
import lzma
import os
import re
import sys
import tarfile
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import zipfile
import zlib

REPOSITORIOS_PADRAO = (
    "SamAlencar/vtx-core",
    "SamAlencar/painel-central",
    "SamAlencar/vtx-acompanhamento",
    "SamAlencar/plataforma-projetos",
    "SamAlencar/4medco-med-hub",
    "SamAlencar/acestep-runpod",
    "SamAlencar/percept-drive",
    "SamAlencar/pub-policy",
    "SamAlencar/tek-token",
)
API = "https://api.github.com"
LIMITE_ENTRADA_BYTES = 5_000_000
LIMITE_GZIP_BYTES = 20_000_000
LINHAS_LOG = 400
# Tetos estruturais (produtor watchdog 18:05): sem eles, artefato/log
# gigante, arquivo com entradas sem fim ou nome ecoado sem teto
# derrubam o auditor por memória/tempo em vez de virar lacuna nomeada.
LIMITE_DOWNLOAD_BYTES = 64_000_000
LIMITE_JSON_BYTES = 10_000_000
LIMITE_ENTRADAS = 5_000
LIMITE_BYTES_ESCANEADOS = 64_000_000
LIMITE_NOME_CARACTERES = 200
AMOSTRA_MAXIMA = 20

PADROES = {
    "token_github": re.compile(
        r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b"
        r"|\bgithub_pat_[A-Za-z0-9_]{20,}\b"
    ),
    "chave_aws": re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b"),
    # Separador por tabulação/quebra de linha (log) é a mesma chave.
    "chave_privada": re.compile(
        # Separador ponto/hifen e a mesma grafia do cabecalho
        # (BEGIN-PRIVATE-KEY, BEGIN.OPENSSH.PRIVATE.KEY; produtor
        # rodada 09:50). BEGIN PUBLIC KEY segue livre.
        # Separador +/~/: e 3+ hifens sao a mesma grafia
        # (BEGIN+PRIVATE+KEY, BEGIN/PRIVATE/KEY,
        # BEGIN::PRIVATE::KEY; revisor PR #798). BEGIN PUBLIC
        # KEY segue livre porque PRIVATE e exigido.
        # Outra pontuacao colada e cerca de asterisco/igual sao a
        # mesma grafia (BEGIN*PRIVATE*KEY, BEGIN|PRIVATE|KEY,
        # *****BEGIN PRIVATE KEY*****; revisor rodada 12:35).
        # Cerca de sublinhado/mais/barra e a mesma grafia
        # (___BEGIN PRIVATE KEY___, +++BEGIN PRIVATE KEY+++,
        # ///BEGIN PRIVATE KEY///; revisor rodada 13:50).
        # Cerca de ponto/dois-pontos/barra vertical/aroba e a
        # mesma grafia (...BEGIN PRIVATE KEY...,
        # :::BEGIN PRIVATE KEY:::, |||BEGIN PRIVATE KEY|||,
        # @@@BEGIN PRIVATE KEY@@@; revisor rodada 14:20).
        # Cerca de circunflexo/cifrao/porcento/exclamacao/
        # interrogacao e a mesma grafia (^^^BEGIN PRIVATE
        # KEY^^^, $$$BEGIN PRIVATE KEY$$$; revisor drenagem
        # pos-805). O circunflexo normaliza para o separador
        # simbolo ja conhecido, que entra na cerca. BEGIN
        # PUBLIC KEY segue livre.
        # Cerca de ponto-e-virgula/virgula/barra invertida/
        # aspas/parenteses/colchetes/chaves/maior-menor e a
        # mesma grafia (;;;BEGIN PRIVATE KEY;;;,
        # (((BEGIN PRIVATE KEY))); revisor drenagem 16:05).
        r"(?i)[-*=#~_+/.:|@^$%!?§;,&\\\'\"()\[\]{}<>]{3,}BEGIN[\s_.+/~:*#@%!|;,=&\\?^$()\[\]{}<>§-]+"
        r"[A-Z\s_.+/~:*#@%!|;,=&\\?^$()\[\]{}<>§-]*PRIVATE"
        r"[\s_.+/~:*#@%!|;,=&\\?^$()\[\]{}<>§-]+KEY"
        r"(?:[\s_.+/~:*#@%!|;,=&\\?^$()\[\]{}<>§-]+BLOCK)?"
        r"[-*=#~_+/.:|@^$%!?§;,&\\\'\"()\[\]{}<>]{3,}"
    ),
    # Bearer/Basic/token capturam o valor: conta com 16+ ou com 12+
    # contendo dígito, para "bearer/basic authentication" (prosa) não
    # virar achado e credencial curta opaca não passar (revisor).
    "bearer": re.compile(r"(?i)\bbearer\s+([A-Za-z0-9._~+/=-]{12,})"),
    "basic": re.compile(
        r"(?i)(?:\bbasic\s+([A-Za-z0-9+/]{12,}={0,2})\b"
        r"|\bauthorization:\s*token\s+([A-Za-z0-9._~+/=-]{12,}))"
    ),
    "jwt": re.compile(
        r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b"
    ),
    "token_servico": re.compile(
        r"\b(?:xox[baprs]-[A-Za-z0-9-]{10,}|sk_(?:live|test)_[A-Za-z0-9]{16,}"
        r"|glpat-[A-Za-z0-9_-]{16,}|npm_[A-Za-z0-9]{20,}"
        r"|AIza[A-Za-z0-9_-]{35}|sk-proj-[A-Za-z0-9_-]{20,})\b"
    ),
    # Candidatos a documento com ou sem formatação/agrupamento; só
    # conta quem passa no dígito verificador (ver contar_padroes),
    # para identificador comum de 11/14 dígitos não virar achado.
    "cpf": re.compile(
        r"(?<!\d)\(?\d{3}\)?[.\s/_\u2013\u2014-]?\d{3}"
        r"[.\s/_\u2013\u2014-]?\d{3}[-\s/_\u2013\u2014]?\d{2}(?!\d)"
    ),
    "cnpj": re.compile(
        r"(?<!\d)\d{2}[.\s/_\u2013\u2014-]?\d{3}"
        r"[.\s/_\u2013\u2014-]?\d{3}[/\s_\u2013\u2014-]?"
        r"\d{4}[-\s/_\u2013\u2014]?\d{2}(?!\d)"
    ),
    "email": re.compile(
        # Local/rotulo com teto (RFC 5321/1035) e lookbehind: corrida
        # longa sem espacos tentava o padrao em cada posicao e o custo
        # era quadratico (200 mil caracteres nao terminavam).
        r"(?i)(?<![A-Z0-9._%+-])[A-Z0-9._%+-]{1,64}\s*"
        r"(?:@|[\[({]\s*(?:at|arroba)\s*[\])}]"
        r"|\s+(?:at|arroba)\s+)\s*"
        r"[A-Z0-9-]{1,63}(?:\s*(?:\.|[\[({]\s*(?:dot|ponto)\s*[\])}]"
        r")\s*|\s+(?:dot|ponto)\s+)"
        r"[A-Z]{2,24}"
    ),
    # Telefone brasileiro formatado é dado pessoal (achado); exige DDD
    # e agrupamento, para id/data não virar achado (revisor).
    "telefone": re.compile(
        r"(?<!\d)(?:\+55[\s-]?)?(?:\(\d{2}\)\s?|\d{2}\s)"
        r"9\d{4}[- ]\d{4}(?!\d)"
        r"|(?<!\d)\(\d{2}\)\s?\d{4}[- ]\d{4}(?!\d)"
        # Contínuo com código do país (log/CSV): +55/DDD/assinante sem
        # separador é o mesmo telefone; sem o 55, 11 dígitos contínuos
        # é ambíguo com CPF/id e não conta só por isso (revisor).
        r"|(?<!\d)(?:\+55|55)[1-9]\d9\d{8}(?!\d)"
        r"|(?<!\d)(?:\+55|55)[1-9]\d[2-5]\d{7}(?!\d)"
        r"|(?<!\d)\+55[\s-]\d{2}[\s-]9\d{8}(?!\d)"
    ),
    # Credencial embutida em URL (https://usuario:senha@host): a senha
    # capturada só conta se não for placeholder/referencia/mascara.
    # Senha gulosa até o último @ antes da barra: @ percent-encoded
    # na senha é decodificado na normalização e não pode partir a
    # captura em fragmento curto que escapava da contagem.
    "credencial_url": re.compile(
        # Esquema com teto e fronteira: corrida a-a-a tentava o
        # esquema em cada posicao (quadratico).
        r"(?i)(?<![a-z0-9+.-])[a-z][a-z0-9+.-]{0,31}://[^\s/@:]*:([^\s/]+)@"
    ),
}
# Atribuição chave=valor / "chave": "valor" (JSON, YAML, env): a chave é
# classificada por segmento, então ``client_secret``, ``access_token`` e
# ``api_token`` contam — antes só a palavra isolada casava e a forma
# composta, a mais comum em log/config, passava sem contagem.
ATRIBUICAO = re.compile(
    r"""(?ix)
    # Chave com teto por segmento e lookbehind de fronteira: corrida
    # longa sem espacos (base64/minificado) tentava a chave em cada
    # posicao e o custo era quadratico; chave real cabe em 128 por
    # segmento e --api-key segue alcancado pela alternativa --.
    ["']?(?:(?<![A-Za-z0-9_@$&/,-])|(?<=--))
    (\$?[A-Za-z][A-Za-z0-9_@$\\&/,-]{0,127}
     (?:[ .][A-Za-z][A-Za-z0-9_@$\\&/,-]{0,127}){0,15})["']?
    (\s*(?:<==>|<=>|!==|==>|-+>>|=>>|<<|>>|<=|>=|<>|=~|~~|:::|::=|::|\.\.\.|\.\.|<->|<--|=:|=>|:=|===|==|!=|\+=|\?\?=|\|\|=|&&=|-+>|<-|[\u2192\u21d2\u27f6\u279c\u21a6\u2254\u27f9\u2794\u27f8\u2b05\u2248\u225c~\u21e2\u279d\u2243]
          |\u2014|\u2013|[\u2022\u00b7\u25b8]|[:=;|]
          |[\u00a1-\u00bf\u2000-\u2bff\U0001f000-\U0001faff])\s*
     |\s+(?:--?|\.\.\.)\s+|\s+)
    ( (?:\"\"\"[^\"\n]*\"\"\"|'''[^'\n]*'''
        |\"[^\"\n]*\"|'[^'\n]*'|`[^`\n]*`)
      (?:[ \t]*(?:/\*(?:[^*]|\*(?!/))*\*/
                    |<!--(?:[^-]|-(?!->))*-->
                    |//[^\n]*\n|\#[^\n]*\n|--[^\n]*\n)?
         [ \t]*\\?\s*(?:\+|\|\||\.)?\s*
         (?:(?:/\*(?:[^*]|\*(?!/))*\*/
              |<!--(?:[^-]|-(?!->))*-->
              |//[^\n]*\n|\#[^\n]*\n|--[^\n]*\n)\s*)?
         (?:\"[^\"\n]*\"|'[^'\n]*'|`[^`\n]*`))*
    | \S+ )
    """
)
# Atribuição em XML (<password>valor</password>) não tem := e passava.
ATRIBUICAO_XML = re.compile(
    r"<(?:[A-Za-z][A-Za-z0-9_-]{0,63}:)?([A-Za-z][A-Za-z0-9_.-]{0,127})[^>]{0,1024}>"
    r"([^<]{1,65536})</(?:[A-Za-z][A-Za-z0-9_-]{0,63}:)?\1>"
)
_SEGMENTOS_SEGREDO = frozenset(
    {"secret", "token", "senha", "password", "passwd", "credencial",
     "credential", "credentials", "authorization", "autorizacao",
     "cookie", "session", "sessao", "apikey", "chave", "passphrase",
     "pwd", "passcode", "pin", "otp", "totp",
     # Sinônimo em português e esquema como chave de atribuição
     # (bearer=valor, basic=valor) são o mesmo mecanismo (revisor).
     "segredo", "segredos", "secreto", "secreta", "credenciais", "cred",
     "autenticacao", "bearer", "basic", "auth",
     # Assinatura/assertion e mnemonico sao a propria credencial
     # (x-signature, hmac_signature, client_assertion; produtor).
     "signature", "assinatura", "assertion", "mnemonic", "mnemonico"}
)
# ``key`` sozinho é genérico (primary_key de banco); só conta com
# qualificador de credencial (api/access/encryption/signing/...).
_QUALIFICADORES_KEY = frozenset(
    {"api", "access", "private", "secret", "encryption", "signing",
     "master", "auth", "client", "session", "ssh", "gpg", "pgp",
     # Chave de licenca/servico/conta e a mesma credencial
     # (license_key, service_key, account_key; revisor 06:50).
     "license", "licenca", "product", "produto", "activation",
     "ativacao", "service", "servico", "account", "conta", "storage",
     "shared", "compartilhada", "consumer", "developer", "app",
     "application", "aplicacao", "decryption", "descriptografia",
     # Assinatura/webhook/banco e a mesma credencial qualificada
     # (hmac_key, jwt_key, webhook_key, database_key; revisor 07:20).
     "hmac", "jwt", "webhook", "database", "db", "tenant", "customer",
     "partner", "system", "server", "device", "project", "integration",
     # Cofre/KMS/raiz/admin/backup e a mesma chave qualificada
     # (vault_key, kms_key, root_key, backup_key; produtor).
     "vault", "kms", "data", "dados", "root", "raiz", "admin", "user",
     "mac", "authenticator", "totp", "otp",
     "usuario", "backup", "recovery", "recuperacao",
     # TLS/SSL/certificado/formato/carteira/keystore e a mesma chave
     # qualificada (tls_key, cert_key, pem_key, wallet_key; revisor
     # rodada 09:50, pacote retido do produtor).
     "tls", "ssl", "cert", "certificate", "certificado", "pem", "der",
     "wallet", "carteira", "keystore", "truststore"}
)
_CHAVES_SEGREDO = frozenset(
    {"apikey", "api_key", "api-key", "access_key", "access-key",
     "private_key", "private-key", "auth"}
)
# Chave que fala do segredo sem contê-lo: contagem, tipo, política, nome.
_SEGMENTOS_NAO_SEGREDO = frozenset(
    {"count", "total", "tipo", "type", "status", "policy", "politica",
     "url", "name", "nome", "id", "scanning", "protection", "enabled",
     "disabled", "display", "length", "size", "expira", "expires",
     # Metadado sobre o segredo (validade, versão, rotação, escopo,
     # emissor, algoritmo, campo/arquivo/referência) não contém o
     # valor: contá-lo sobrebloqueava prosa/config legítima (revisor).
     "expiry", "expiration", "expiracao", "issued", "created",
     "updated", "changed", "version", "versao", "rotation",
     "rotacao", "required", "obrigatoria", "algorithm", "algoritmo",
     "scope", "scopes", "escopo", "issuer", "emissor", "audience",
     "provider", "provedor", "source", "fonte", "field", "campo",
     "header", "cabecalho", "prefix", "prefixo", "suffix", "sufixo",
     "hint", "dica", "description", "descricao", "label", "rotulo",
     "category", "categoria", "kind", "mode", "modo", "method",
     "metodo", "scheme", "esquema", "flow", "fluxo", "lifetime",
     "ttl", "age", "idade", "attempts", "tentativas", "history",
     "historico", "format", "formato", "encoding", "location",
     "local", "path", "caminho", "file", "arquivo", "env",
     "variable", "variavel", "reference", "referencia", "at",
     "date", "data", "time", "hora", "days", "dias",
     "fingerprint", "digest", "hash", "last4"}
)
# Padrões que, na amostra, são achado confirmado (e-mail pode ser público
# por origem, como metadado de mantenedor em SBOM: só conta).
PADROES_ACHADO = (
    "token_github",
    "chave_aws",
    "chave_privada",
    "bearer",
    "basic",
    "jwt",
    "token_servico",
    "cpf",
    "cnpj",
    "telefone",
    "credencial_url",
    "atribuicao_nao_mascarada",
)
# Valores de atribuição que não são segredo: referência a segredo/variável,
# placeholder documentado ou literal vazio/booleano. Qualquer outro valor
# com 8+ caracteres conta como atribuição não mascarada (achado).
# Placeholder só mascara como valor inteiro ou prefixo delimitado: marca
# embutida num valor maior (``abc-true-xyz``, ``minhaexamplechave``) não
# esconde atribuição real (correção do revisor, fail-closed).
_PLACEHOLDER_PREFIXO = re.compile(
    r"^(?:example|exemplo|placeholder|redacted|masked|mascarado|changeme|"
    r"x{4,})(?:[^a-z0-9]|$)"
)
_LITERAIS_MASCARADOS = frozenset(
    {"null", "none", "false", "true", "authentication"}
)
_REFERENCIA = re.compile(r"^\$(?:\{\{?)?[A-Z_][A-Z0-9_.]*\}?$|^\$\{\{$")
# Máscara só como valor inteiro (``***``, ``****1234``): ``***`` embutido
# num valor maior não mascara. Referência ``secrets.NOME`` só com nome de
# variável; ``secrets.valor-real`` é valor, não referência. ``<…>`` só
# mascara com palavra de placeholder dentro, não qualquer valor entre <>.
_MASCARA = re.compile(r"^\*{3,}[A-Za-z0-9]{0,4}$")
_REFERENCIA_SECRETS = re.compile(r"^secrets\.[A-Z_][A-Z0-9_]*$")
_PLACEHOLDER_ANGULO = frozenset(
    {"token", "secret", "senha", "password", "exemplo", "example",
     "placeholder", "redacted", "masked", "mascarado", "changeme",
     "sua", "seu", "your", "insert", "insira", "coloque", "here",
     "aqui", "api", "key", "chave", "de", "acesso"}
)
# Placeholder instrucional inteiro ("your-api-key-here",
# "insert-token-here", "sua-senha-aqui") e literal de ausência
# ("undefined", "not-set") não são valor; a mesma marca embutida
# num valor maior não mascara (âncoras nas duas pontas, revisor).
_PLACEHOLDER_INSTRUCAO = re.compile(
    # Meio so com palavra de placeholder: "insert-<valor>-here" com
    # valor maior no meio nao mascara (revisor, fail-closed).
    r"^(?:your|insert|insira|coloque|cole|ponha|sua|seu)"
    r"(?:[-_ ](?:your|sua|seu|o|a|api|key|token|secret|password|senha"
    r"|chave|de|acesso|the))*[-_ ](?:here|aqui)$"
    r"|^(?:digite|preencha|informe|insira|coloque|cole|ponha)"
    r"(?:[-_ ](?:com|o|a|your|sua|seu|api|key|token|secret|password"
    r"|senha|chave|de|acesso|the))+$"
    r"|^(?:your[-_ ])?(?:api[-_ ]?key|token|secret|password|senha"
    r"|chave)[-_ ]goes[-_ ]here$"
    r"|^replace[-_ ]with[-_ ]your[-_ ](?:api[-_ ]?key|token|secret"
    r"|password)$"
    r"|^substitua[-_ ](?:pelo|pela)[-_ ](?:seu|sua)[-_ ]"
    r"(?:token|senha|chave|api[-_ ]?key)$"
    r"|^(?:enter|paste|add|fill|type|put|set|configure|defina|inserir)"
    r"(?:[-_ ](?:in|your|sua|seu|o|a|api|key|token|secret|password"
    r"|senha|chave|de|acesso|the))+(?:[-_ ](?:here|aqui))?$"
    r"|^(?:insira|coloque|cole|ponha|digite|preencha|informe|substitua"
    r"|replace|change|insert)[-_ ](?:here|aqui)$"
    r"|^(?:seu|sua)[-_ ](?:token|senha|chave|api[-_ ]?key)[-_ ]aqui$"
    r"|^(?:token|senha|chave)[-_ ]aqui$"
    r"|^(?:your[-_ ](?:api[-_ ]?key|token|secret|password)"
    r"|sua-senha|seu-token|replace[-_ ]?me|change[-_ ]?me"
    r"|undefined|not[-_ ]?set|unset|empty"
    r"|vazio|nenhum|n/?a|todo|tbd)$"
)
# Referencia a variavel de ambiente como valor nao e o valor.
_REFERENCIA_ENV = re.compile(
    r"^(?:(?:process\.env|os\.environ|ENV|env)(?:\.[A-Z_][A-Z0-9_]*"
    r"|\[[\"'][A-Z_][A-Z0-9_]*[\"']\])"
    r"|(?:os\.getenv|getenv)\([\"'][A-Z_][A-Z0-9_]*[\"']\)"
    r"|(?:vault|secretmanager|kms):[A-Za-z0-9_./-]+)$"
)
_REFERENCIA_TEMPLATE = re.compile(
    r"^\$?\{\{\s*secrets\.[A-Z_][A-Z0-9_]*\s*\}\}$"
)
# Referencia por chamada/indice/atributo sem literal nao e o valor
# (Deno.env.get("API_KEY"), Bun.env.API_KEY, import.meta.env.API_KEY,
# System.getenv("API_KEY"), ENV.fetch("API_KEY"), config.get("api_key"),
# settings.API_KEY, environ["API_KEY"], getSecret("api_key")): contar
# sobrebloqueava config legitima. O argumento precisa parecer nome de
# chave; decode("valor") com literal opaco nao mascara (produtor).
_NOME_CHAVE_REF = (
    r"(?:[A-Z][A-Z0-9_]{2,}"
    r"|(?:[a-z0-9]+[_.-])*(?:api[_.-]?key|secret|token|password"
    r"|senha|credential|auth)(?:[_.-][a-z0-9]+)*)"
)
_REFERENCIA_CHAMADA = re.compile(
    r"^[A-Za-z_][A-Za-z0-9_.]*\([\"']" + _NOME_CHAVE_REF + r"[\"']?,?$"
    r"|^[A-Za-z_][A-Za-z0-9_.]*\([\"']" + _NOME_CHAVE_REF + r"[\"']\)$"
    r"|^[A-Za-z_][A-Za-z0-9_.]*\[[\"']" + _NOME_CHAVE_REF + r"[\"']\]$"
    # Atributo com o nome exato da chave tambem e referencia
    # (settings.api_key, config.secret, self.token, settings.apiKey):
    # contar sobrebloqueava config legitima (revisor 08:05).
    r"|^(?:[A-Za-z][A-Za-z0-9]*\??\.)+(?:[A-Z][A-Z0-9_]{2,}"
    r"|api_key|apiKey|client_secret|clientSecret|access_token"
    r"|accessToken|auth_token|authToken|secret|token|password"
    r"|senha|credential|auth"
    r"|[a-z][a-z0-9_]*"
    r"(?:api_key|secret|token|password|senha|credential|auth)"
    r"[a-z0-9_]*)$"
)
PROFUNDIDADE_MAXIMA = 3
# Plural conhecido e a mesma chave (api_keys, access_tokens,
# backup_codes, senhas, chaves_privadas): normaliza so o segmento
# conhecido, sem afrouxar public_keys/verification_keys/key_values
# nem contagem (token_counts; produtor rodada 09:50).
_PLURAIS = {
    "keys": "key", "tokens": "token", "secrets": "secret",
    "passwords": "password", "senhas": "senha", "passcodes": "passcode",
    "codes": "code", "codigos": "codigo", "phrases": "phrase",
    "frases": "frase", "passes": "pass", "cookies": "cookie",
    "sessions": "session", "sessoes": "sessao", "chaves": "chave",
    "privadas": "privada", "publicas": "publica", "publicos": "publico",
    "counts": "count", "values": "value", "valores": "valor",
    "materials": "material", "seeds": "seed",
    "signatures": "signature", "assinaturas": "assinatura",
    "mnemonics": "mnemonic", "assertions": "assertion",
    "authorizations": "authorization",
    # Plural restante da mesma chave (hmac_digests, pins,
    # passphrases, apikeys; revisor rodada 12:35).
    "digests": "digest", "pins": "pin",
    "passphrases": "passphrase", "apikeys": "apikey",
    # Plural de codigo de uso unico e a mesma credencial
    # (totps, otps; revisor rodada 13:50).
    "totps": "totp", "otps": "otp",
    # Plural abreviado e a mesma credencial (pwds, creds,
    # auths, bearers; revisor rodada 14:20).
    "pwds": "pwd", "creds": "cred", "auths": "auth",
    "bearers": "bearer",
    # Plural em portugues e a mesma credencial
    # (autorizacoes; revisor drenagem 16:05).
    "autorizacoes": "autorizacao",
    "autenticacoes": "autenticacao",
}


def _normalizar_segmentos(segmentos: list[str]) -> list[str]:
    return [_PLURAIS.get(seg, seg) for seg in segmentos]


def _chave_de_segredo(chave: str) -> bool:
    # Leet com @/$ (p@ssw0rd, s3nh@, client_$ecret) é o mesmo disfarce:
    # a chave capturada inclui esses caracteres e a tradução leet abaixo
    # os converte; $ inicial de variável ($TOKEN) também classifica pelo
    # restante, sem afrouxar token_count/public_key (revisor).
    if chave.startswith("$") and _chave_de_segredo(chave[1:]):
        return True
    baixo = chave.lower()
    if baixo in _CHAVES_SEGREDO:
        return True
    # camelCase/PascalCase é a forma composta comum em JSON de log/config
    # (clientSecret, apiToken, secretKey): segmenta também na transição
    # minúscula->maiúscula, senão a chave inteira não casa segmento algum.
    segmentada = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", chave)
    if segmentada.lower() in _CHAVES_SEGREDO:
        return True
    # Grafia leet da chave (s3nh4, t0k3n) é o mesmo disfarce (revisor).
    leet = str.maketrans({"0": "o", "1": "i", "3": "e", "4": "a",
                          "5": "s", "7": "t", "@": "a", "$": "s"})
    segmentos_brutos = _normalizar_segmentos([
        s
        for s in re.split(r"[_.,\s/\\|;:·•&,-]", segmentada.lower()) if s
    ])
    segmentos = [s.translate(leet) for s in segmentos_brutos]
    # Copula da prosa ("api_key e valor") nao e parte da chave.
    if segmentos and segmentos[-1] in {"\u00e9", "e", "eh", "is"}:
        segmentos = segmentos[:-1]
    if not segmentos:
        return False
    # Frase/seed/material e o proprio valor, nao metadado
    # (seed_phrase, recovery_phrase, pass_phrase, private_seed,
    # key_material, secret_material; produtor). Seed/frase/material
    # sozinhos seguem genericos (prosa/contagem).
    if segmentos[-1] in {"phrase", "frase"} and any(
        seg in {"seed", "recovery", "recuperacao", "pass", "backup",
                "mnemonic", "mnemonico", "wallet", "carteira",
                # Frase privada/de assinatura/mestra/de chave e o
                # proprio valor (private_phrase, signing_phrase,
                # master_phrase, key_phrase; catch_phrase segue
                # generico, revisor rodada 09:50).
                "private", "privada", "signing", "assinatura", "master",
                "mestra", "key", "chave", "secret", "segredo", "auth",
                "encryption", "access", "acesso"}
        for seg in segmentos[:-1]
    ):
        return True
    if "seed" in segmentos and any(
        seg in {"private", "privada", "recovery", "recuperacao",
                "backup", "master", "mnemonic", "mnemonico",
                "wallet", "carteira", "auth", "key",
                # Seed de assinatura/segredo e o proprio valor
                # (signing_seed; revisor rodada 09:50).
                "signing", "assinatura", "secret", "segredo",
                "encryption", "access", "acesso"}
        for seg in segmentos
    ):
        return True
    if segmentos[-1] == "material" and any(
        seg in _SEGMENTOS_SEGREDO or seg in {"key", "signing",
                "encryption", "auth", "credential", "wallet"}
        for seg in segmentos[:-1]
    ):
        return True
    # Digest de HMAC/assinatura e o valor da assinatura, nao
    # metadado publico (hmac_digest, signature_digest; revisor).
    if segmentos[-1] == "digest" and any(
        seg in {"hmac", "signature", "assinatura", "mac", "auth"}
        for seg in segmentos[:-1]
    ):
        return True
    if segmentos[-1] in _SEGMENTOS_NAO_SEGREDO:
        return False
    if any(s in {"public", "publica", "publico"} for s in segmentos):
        return False
    # chave_primaria/estrangeira é conceito de banco, não credencial.
    if "chave" in segmentos and any(
        s in {"primaria", "primary", "estrangeira", "foreign"}
        for s in segmentos
    ):
        return False
    if any(segmento in _SEGMENTOS_SEGREDO for segmento in segmentos):
        return True
    # api_key_value/access_key_valor: par qualificado + valor e o
    # proprio valor, nao metadado (revisor rodada 06:05).
    if segmentos[-1] in {"value", "valor"} and any(
        segmentos[i + 1] == "key"
        and segmentos[i] in _QUALIFICADORES_KEY
        for i in range(len(segmentos) - 2)
    ):
        return True
    # Valor de HMAC/MAC/seed/frase/material e o proprio valor
    # (hmac_value, mac_value, seed_value, phrase_value,
    # material_value; key_value/hash_value genericos seguem livres,
    # revisor rodada 09:50).
    if segmentos[-1] in {"value", "valor"} and len(segmentos) >= 2 and (
        segmentos[-2] in {"hmac", "mac", "seed", "material"}
        or segmentos == ["phrase", "value"]
        or segmentos == ["frase", "valor"]
    ):
        return True
    # Codigo de autenticacao (auth_code, verification_code,
    # access_code, mfa_code) e credencial; code sozinho e generico.
    # Codigo com qualificador em qualquer posicao e a mesma
    # credencial (codigos_de_recuperacao, recovery_codes;
    # codigo_de_barras/status_code seguem genericos porque o
    # qualificador nao e de credencial; revisor PR #798).
    if any(seg in {"code", "codigo"} for seg in segmentos) and any(
        seg in {"auth", "verification", "verificacao", "access",
                "acesso", "mfa", "otp", "totp", "security", "seguranca",
                "recovery", "recuperacao", "backup", "login", "pin",
                "sms", "confirmation", "confirmacao", "reset",
                "activation", "ativacao", "license", "licenca",
                "authentication", "autenticacao", "authorization",
                "autorizacao", "device", "dispositivo", "pairing",
                "pareamento",
                "invite", "convite", "factor", "fator", "one", "2fa",
                # pass_code e o mesmo passcode segmentado (revisor
                # rodada 09:50).
                "pass", "time"}
        for seg in segmentos
    ):
        return True
    # pass qualificado (db_pass, admin_pass) e a senha abreviada;
    # pass sozinho segue generico (status/prosa; revisor 07:20).
    if segmentos[-1] == "pass" and any(
        s in {"db", "database", "user", "usuario", "admin", "login",
              "system", "sistema", "root", "service", "servico",
              "account", "conta", "ftp", "ssh", "mail", "email",
              # pass de keystore/truststore/carteira/cofre/chave/
              # certificado/TLS e a mesma senha abreviada (revisor
              # rodada 09:50).
              "smtp", "proxy", "keystore", "truststore", "wallet",
              "carteira", "vault", "cofre", "key", "chave", "cert",
              "certificate", "certificado", "tls", "ssl"}
        for s in segmentos[:-1]
    ):
        return True
    if segmentos[-1] == "key" and any(
        s in _QUALIFICADORES_KEY for s in segmentos[:-1]
    ):
        return True
    # Sufixo de rotacao apos chave qualificada e a mesma chave
    # (api_key_1, api_key_v2, private_key_old, signing_key_2026);
    # key_1/primary_key_1/verification_key_1 seguem livres
    # (produtor rodada 09:50).
    # Sufixo de ambiente/backup/letra unica e rotacao encadeada
    # sao a mesma chave (api_key_backup, api_key_prod,
    # api_key_live, api_key_a, api_key_v2_old; revisor PR #798).
    _rotacao = {
        "old", "new", "primary", "secondary", "previous",
        "current", "next", "antiga", "nova", "atual", "anterior",
        "backup", "prod", "production", "live", "dev", "test",
        "staging", "homologacao", "producao",
        # Regiao/cor de deploy/ordinal/ambiente restante e a
        # mesma rotacao (api_key_eu, api_key_blue, api_key_first,
        # api_key_sandbox, api_key_fallback; revisor rodada 12:35).
        "eu", "us", "br", "blue", "green", "alpha", "beta",
        "sandbox", "qa", "hml", "fallback", "legacy", "main",
        "first", "second", "temp", "temporary", "alt",
        "alternate", "azul", "verde", "principal", "reserva",
        # Cor/ordinal/direcao/implantacao restantes sao a mesma
        # rotacao (api_key_red, api_key_third, api_key_canary,
        # api_key_shadow, api_key_north; revisor rodada 13:50).
        "red", "black", "white", "third", "fourth", "canary",
        "shadow", "north", "south", "east", "west",
        # Cor/ordinal/ambiente/estado restantes sao a mesma
        # rotacao (api_key_yellow, api_key_fifth,
        # api_key_preview, api_key_standby, api_key_vault;
        # revisor rodada 14:20).
        "yellow", "purple", "orange", "pink", "gray", "grey",
        "fifth", "tenth", "preview", "trial", "demo", "internal",
        "external", "standby", "mirror", "replica", "vault",
        "hot", "cold", "warm", "dead",
        # Cor/ordinal/direcao composta/estado/escopo restantes
        # sao a mesma rotacao (api_key_brown, api_key_sixth,
        # api_key_northeast, api_key_active, api_key_failover,
        # api_key_central, api_key_marrom, api_key_sexta;
        # revisor drenagem pos-805).
        "brown", "cyan", "magenta", "teal", "olive", "maroon",
        "navy", "lime", "aqua", "silver", "gold", "beige",
        "violet", "indigo", "turquoise", "sixth", "seventh",
        "eighth", "ninth", "eleventh", "twelfth", "northeast",
        "southeast", "southwest", "northwest", "active",
        "inactive", "retired", "deprecated", "archived",
        "expired", "failover", "recovery", "spare", "extra",
        "fresh", "stale", "central", "global", "regional",
        "remote", "online", "offline", "marrom", "cinza",
        "roxo", "laranja", "rosa", "preto", "branco",
        "vermelho", "sexta", "setima", "oitava", "nona",
        "decima", "ativo", "inativo", "arquivado", "expirado",
        "contingencia", "recuperacao",
        # Ordinal/estado/direcao em portugues restantes sao a
        # mesma rotacao (api_key_thirteenth, api_key_primeira,
        # api_key_pending, api_key_revoked, api_key_latest,
        # api_key_shared, api_key_norte, api_key_nordeste;
        # revisor drenagem 16:05).
        "thirteenth", "fourteenth", "fifteenth", "sixteenth",
        "seventeenth", "eighteenth", "nineteenth", "twentieth",
        "primeira", "segunda", "terceira", "quarta", "quinta",
        "pending", "revoked", "latest", "shared", "norte",
        "sul", "leste", "oeste", "nordeste", "noroeste",
        "sudeste", "sudoeste",
        # Ordinal/cor/estado/escopo restantes sao a mesma
        # rotacao (api_key_twentyfirst, api_key_amarela,
        # api_key_expirada, api_key_system; revisor drenagem
        # 16:35). Sufixo palavra+numero tambem e rotacao
        # (api_key_alpha2, api_key_central2).
        "twentyfirst", "twentysecond", "twenty", "vigesima",
        "amarela", "vermelha", "preta", "branca", "roxa",
        "dourada", "prateada", "expirada", "suspensa",
        "temporaria", "permanente", "secundaria",
        "alternativa", "interna", "externa", "nacional",
        "gamma", "delta", "omega", "one", "two", "three",
        "uno", "dos", "primaria", "system", "service", "app",
        "web", "mobile", "desktop", "uat", "real", "official",
    }
    for i in range(len(segmentos) - 2):
        if segmentos[i] in _QUALIFICADORES_KEY and (
            segmentos[i + 1] == "key"
        ):
            resto = segmentos[i + 2:]
            resto_bruto = segmentos_brutos[i + 2:]
            if resto and all(
                seg not in _SEGMENTOS_NAO_SEGREDO
                and bruto not in _SEGMENTOS_NAO_SEGREDO
                and (
                    seg in _rotacao
                    or (len(seg) == 1 and seg.isalpha())
                    or bruto.isdigit()
                    or re.fullmatch(
                        r"(?:v\d+|\d{4}|[a-z]+\d+)[a-z]?", bruto
                    )
                    is not None
                )
                for seg, bruto in zip(resto, resto_bruto)
            ):
                return True
    return False


def _chave_metadado_de_segredo(chave: str) -> bool:
    """Chave de metadado sobre segredo (token_expiry, api_key_hint)."""
    segmentada = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", "_", chave)
    segmentos = _normalizar_segmentos([
        seg
        for seg in re.split(r"[_.,\s/\\|;:·•&,-]", segmentada.lower())
        if seg
    ])
    # Info/meta/detalhes de chave qualificada mascara igual
    # (api_key_info, signing_key_info; revisor 08:05).
    if len(segmentos) < 2 or segmentos[-1] not in (
        _SEGMENTOS_NAO_SEGREDO
        | {"info", "meta", "metadata", "metadados", "details",
           "detail", "detalhes", "config", "settings", "options",
           "properties", "attributes", "summary", "resumo",
           # Formato apos chave qualificada nao mascara valor opaco
           # (private_key_pem, api_key_txt; public_key_pem e
           # verification_key_pem seguem livres porque o
           # qualificador nao e de credencial, revisor rodada 09:50).
           "pem", "der", "txt", "text", "texto", "json", "yaml", "yml",
           "xml", "ini", "b64", "base64", "hex"}
    ):
        return False
    anteriores = segmentos[:-1]
    if anteriores == ["key"]:
        return True
    return any(seg in _SEGMENTOS_SEGREDO for seg in anteriores) or any(
        anteriores[i + 1] == "key"
        and anteriores[i] in _QUALIFICADORES_KEY
        for i in range(len(anteriores) - 1)
    )


def _valor_mascarado(limpo: str) -> bool:
    baixo = limpo.lower()
    # Prefixo placeholder com resto longo e digito e valor maior
    # mascarado pela marca ("redacted-<valor>"), nao placeholder
    # inteiro: nao mascara (revisor, fail-closed). Resto curto de
    # exemplo ("example-token-123") segue mascarado.
    prefixo = _PLACEHOLDER_PREFIXO.match(baixo)
    if prefixo:
        resto = baixo[prefixo.end():]
        if len(resto) >= 12 and any(c.isdigit() for c in resto):
            return False
    # "[redacted]" / "(masked)" é o mesmo placeholder entre colchetes.
    if len(limpo) > 2 and limpo[0] in "[({" and limpo[-1] in "])}":
        return _valor_mascarado(limpo[1:-1].strip())
    return bool(
        _MASCARA.match(limpo)
        or baixo in _LITERAIS_MASCARADOS
        or _REFERENCIA_SECRETS.match(limpo)
        or _REFERENCIA_TEMPLATE.match(limpo)
        or _PLACEHOLDER_PREFIXO.match(baixo)
        or _PLACEHOLDER_INSTRUCAO.match(baixo)
        or _REFERENCIA_ENV.match(limpo)
        or _REFERENCIA_CHAMADA.match(limpo)
        or _REFERENCIA.match(limpo)
        or (
            limpo.startswith("<")
            and limpo.endswith(">")
            and limpo[1:-1].strip()
            and all(
                parte in _PLACEHOLDER_ANGULO
                for parte in re.split(r"[-_ ]+", limpo[1:-1].lower())
                if parte
            )
        )
    )


# Homóglifos cirílicos/gregos comuns em chave disfarçada (revisor).
_HOMOGLIFOS = str.maketrans({
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
    "\u0441": "c", "\u0445": "x", "\u0443": "y", "\u0456": "i",
    "\u0458": "j", "\u0455": "s", "\u04bb": "h", "\u043c": "m",
    "\u0442": "t", "\u043a": "k", "\u043d": "h", "\u0432": "b",
    "\u0410": "A", "\u0412": "B", "\u0415": "E", "\u041a": "K",
    "\u041c": "M", "\u041d": "H", "\u041e": "O", "\u0420": "P",
    "\u0421": "C", "\u0422": "T", "\u0425": "X",
    "\u03b1": "a", "\u03bf": "o", "\u03c1": "p", "\u03b5": "e",
    "\u03b9": "i", "\u03ba": "k", "\u03bd": "v", "\u03c4": "t",
    "\u03c7": "x", "\u03c5": "u",
})
_ANSI = re.compile(
    r"\x1b\[[0-9;?]*[ -/]*[@-~]"
    r"|\x1b\][^\x07\x1b]*(?:\x07|\x1b\\)"
    r"|\x1b[@-Z\\-_]"
)


def _normalizar(texto: str) -> str:
    """Texto de detecção sem disfarce de grafia.

    Padrão partido por invisível (zero-width, seletor de variação),
    código ANSI de log colorido, controle ou grafia fullwidth/
    decomposta contava zero: a amostra parecia limpa com o segredo
    dentro. Normalizar só para detectar; nada é ecoado.
    """
    # ℀ (account of) é o mesmo @ ofuscado; o NFKD o viraria "a/c".
    texto = texto.replace("\u2100", "@")
    # Separador simbolo fraco fora das faixas do padrao (circunflexo,
    # crase, multiplicacao/divisao) e simbolo/numero de apresentacao
    # que o NFKD dobra em letra/digito (circulado, sobrescrito, romano,
    # ligadura, grau Celsius, fracao) sao o mesmo separador: por
    # categoria/dobra, sem enumerar glifo, viram o separador fraco ja
    # conhecido, que so conta com valor que parece credencial (prosa
    # e enumeracao seguem livres; revisor rodada 09:50). Operadores
    # ASCII com papel proprio ($ + < = > | ~) ficam.
    def _separador_simbolo(caractere: str) -> str:
        if caractere in "$+<=>|~" or (
            ord(caractere) < 128
            and (caractere.isalnum() or caractere in " \t\n\r")
        ):
            return caractere
        categoria = unicodedata.category(caractere)
        dobra = unicodedata.normalize("NFKD", caractere)
        if categoria[0] == "S" or categoria in ("No", "Nl"):
            return "\u00a7"
        if (
            not caractere.isascii()
            and dobra.isascii()
            and dobra.isalnum()
            and (
                len(dobra) >= 2
                or categoria not in ("Ll", "Lu", "Lt", "Nd")
            )
        ):
            return "\u00a7"
        return caractere

    texto = "".join(_separador_simbolo(c) for c in texto)
    sem_ansi = _ANSI.sub("", texto)
    # Entidade HTML, percent-encoding, escape JSON (\uXXXX/\xXX),
    # CDATA e homóglifo cirílico/grego são o mesmo disfarce de grafia
    # (revisor): decodifica só para detectar, nada é ecoado.
    # Codificacoes empilhadas (percent/HTML/escape JSON) sao comuns em
    # logs e URLs repassados por mais de uma camada. Uma passada deixava
    # %25253D, &amp;amp;#x3D; e \\u005cu003d ainda codificados; decodificar
    # em rodadas limitadas fecha a mesma evasao sem loop ilimitado. O
    # NFKD dentro do laco (revisor) dobra antes da decodificacao o
    # sinal de percentual/e-comercial/digito em largura cheia, que so
    # no fim viraria ASCII tarde demais para decodificar.
    for _ in range(8):
        anterior = sem_ansi
        sem_ansi = unicodedata.normalize("NFKD", sem_ansi)
        sem_ansi = re.sub(
            r"<!\[CDATA\[(.*?)\]\]>", r"\1", sem_ansi, flags=re.DOTALL
        )
        sem_ansi = html.unescape(sem_ansi)
        sem_ansi = re.sub(
            r"%([0-9A-Fa-f]{2})",
            lambda m: (
                chr(int(m.group(1), 16))
                if 32 <= int(m.group(1), 16) < 127
                else m.group(0)
            ),
            sem_ansi,
        )
        sem_ansi = re.sub(
            r"\\u([0-9A-Fa-f]{4})",
            lambda m: chr(int(m.group(1), 16)),
            sem_ansi,
        )
        sem_ansi = re.sub(
            r"\\x([0-9A-Fa-f]{2})",
            lambda m: chr(int(m.group(1), 16)),
            sem_ansi,
        )
        if sem_ansi == anterior:
            break
    decomposto = unicodedata.normalize("NFKD", sem_ansi)
    decomposto = decomposto.translate(_HOMOGLIFOS)
    limpo = "".join(
        caractere
        for caractere in decomposto
        if unicodedata.category(caractere) not in ("Mn", "Cf")
        and (
            unicodedata.category(caractere) != "Cc"
            or caractere in "\n\t\r"
        )
    )
    return unicodedata.normalize("NFC", limpo)


def _documento_valido(candidato: str, tamanho: int) -> bool:
    """CPF/CNPJ só com dígito verificador válido e não repetido."""
    digitos = [int(c) for c in candidato if c.isdigit()]
    if len(digitos) != tamanho or len(set(digitos)) == 1:
        return False
    if tamanho == 11:
        pesos = (
            (10, 9, 8, 7, 6, 5, 4, 3, 2),
            (11, 10, 9, 8, 7, 6, 5, 4, 3, 2),
        )
    else:
        pesos = (
            (5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2),
            (6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2),
        )
    for peso in pesos:
        resto = sum(d * p for d, p in zip(digitos, peso)) % 11
        esperado = 0 if resto < 2 else 11 - resto
        if digitos[len(peso)] != esperado:
            return False
    return True


def contar_padroes(texto: str) -> dict[str, int]:
    """Conta padrões sensíveis sem devolver nenhum trecho do texto."""
    texto = _normalizar(texto)
    contagens = {
        nome: len(padrao.findall(texto)) for nome, padrao in PADROES.items()
    }
    contagens["cpf"] = sum(
        1
        for candidato in PADROES["cpf"].findall(texto)
        if _documento_valido(candidato, 11)
    )
    contagens["cnpj"] = sum(
        1
        for candidato in PADROES["cnpj"].findall(texto)
        if _documento_valido(candidato, 14)
    )
    contagens["credencial_url"] = sum(
        1
        for senha in PADROES["credencial_url"].findall(texto)
        if not _valor_mascarado(senha.strip("\"',;"))
        and senha.lower()
        not in {"pass", "password", "senha", "secret", "token"}
        and len(senha) >= 4
    )
    # Token opaco como usuário da URL (https://<token>@host), sem
    # senha: usuário longo com dígito e separador não é login comum.
    contagens["credencial_url"] += sum(
        1
        for usuario in re.findall(
            r"(?i)(?<![a-z0-9+.-])[a-z][a-z0-9+.-]{0,31}://([^\s/@:]{20,})@", texto
        )
        if not _valor_mascarado(usuario)
        and any(c.isdigit() for c in usuario)
        and any(c in "-_" for c in usuario)
    )
    for nome in ("bearer", "basic"):
        valores = [
            v
            for grupos in PADROES[nome].findall(texto)
            for v in (grupos if isinstance(grupos, tuple) else (grupos,))
            if v
        ]
        contagens[nome] = sum(
            1
            for v in valores
            if len(v) >= 16
            or any(c.isdigit() for c in v)
            or (sum(c.isupper() for c in v) >= 2
                and sum(c.islower() for c in v) >= 2)
        )
    contagens["atribuicao_mascarada"] = 0
    contagens["atribuicao_nao_mascarada"] = 0

    def _parece_credencial(valor: str) -> bool:
        limpo = valor.strip().strip("\"',;")
        return len(limpo) >= 8 and (
            any(c.isdigit() for c in limpo)
            or any(c in "-_" for c in limpo)
            or (
                sum(c.isupper() for c in limpo) >= 2
                and sum(c.islower() for c in limpo) >= 2
            )
        )

    atribuicoes = [
        (chave, valor)
        for chave, separador, valor in ATRIBUICAO.findall(texto)
        # Tabela Markdown, ponto e vírgula e separador só de espaço/
        # quebra (CLI --api-key valor, log "senha valor") só contam
        # com valor que parece credencial, para prosa não virar
        # achado (revisor).
        if (
            not (
                len(separador.strip()) == 1
                and (
                    0x00A1 <= ord(separador.strip()) <= 0x00BF
                    or 0x2000 <= ord(separador.strip()) <= 0x2BFF
                    or 0x1F000 <= ord(separador.strip()) <= 0x1FAFF
                )
            )
            and separador.strip()
            not in ("|", ";", "-", "--", "<-", "\u2192", "\u21d2", "\u27f6",
                    "\u279c", "\u21a6", "\u2014", "\u2013", "\u2022",
                    "\u00b7", "\u25b8", "\u27f9", "\u2794", "\u27f8",
                    "\u2b05", "\u2248", "\u225c", "~", "\u21e2",
                    "\u279d", "\u2243", "...", "==", "===", "!=",
                    "+=", "??=", "||=", "&&=", "<==>", "<=>", "!==",
                    "==>", "->>", "=>>", "<<", ">>", "<=", ">=", "<>",
                    "=~", "~~", ":::", "::", "..", "<->", "<--", "=:")

            and not separador.isspace()
        )
        or _parece_credencial(valor)
    ]
    atribuicoes += ATRIBUICAO_XML.findall(texto)
    # Atribuição por ambiente/índice e esquema ApiKey são o mesmo
    # mecanismo sem a forma chave=valor ($env:API_KEY=, os.environ[
    # "API_KEY"]=, getenv com padrão, Authorization: ApiKey valor).
    atribuicoes += [
        (grupo1 or grupo2, valor)
        for grupo1, grupo2, valor in re.findall(
            r"(?i)(?:\[\s*[\"']([A-Za-z][A-Za-z0-9_.-]*)[\"']\s*\]"
            r"|env:([A-Za-z][A-Za-z0-9_.-]*))\s*=\s*"
            r"(\"[^\"\n]*\"|'[^'\n]*'|`[^`\n]*`|\S+)",
            texto,
        )
    ]
    # Padrao literal como segundo argumento de leitura generica
    # (getenv/environ.get/setenv/.get/.fetch/getSecret/config.get).
    atribuicoes += re.findall(
        # Nome da funcao com teto e lookbehind: corrida longa tentava
        # o padrao em cada posicao (quadratico, como a chave acima).
        r"(?i)(?<![A-Za-z0-9_.])[A-Za-z_][A-Za-z0-9_.]{0,127}"
        r"\(\s*[\"']"
        r"([A-Za-z][A-Za-z0-9_.-]{0,127})[\"']\s*,\s*"
        r"(?:[A-Za-z_][A-Za-z0-9_]*\s*=\s*)?"
        r"(\"[^\"\n]*\"|'[^'\n]*'|`[^`\n]*`)",
        texto,
    )
    # Esquema generico: Authorization: <esquema> <valor> com valor
    # que parece credencial e a mesma atribuicao qualquer que seja o
    # nome do esquema (X-Token, Signed, Secret, futuro); esquema
    # descrito em prosa (valor sem cara de credencial) nao conta.
    # Separador colado dos dois lados (Bearer=valor, Bearer,valor,
    # Bearer;valor, Bearer|valor) ja e contado pela atribuicao comum
    # como valor do Authorization; o generico so alcanca separador
    # com espaco de um lado, sem duplicar (revisor rodada 09:50).
    # Digest/MAC/Hawk tem padrao de parametro proprio abaixo e
    # parametro direto (signature=/token=/mac=/hash=) ja conta pela
    # atribuicao comum: fora do generico, sem duplicar.
    atribuicoes += [
        ("authorization", valor)
        for esquema, valor in re.findall(
            r"(?i)\bauthorization\s*:\s*"
            r"([A-Za-z][A-Za-z0-9._+-]*)"
            r"(?:\s+[:=,;|]?\s*|\s*[:=,;|]\s+)"
            r"(?:response\s*=\s*)?(\S+)",
            texto,
        )
        if esquema.lower() not in {"digest", "mac", "hawk"}
        and not re.match(r"(?i)(?:signature|token|mac|hash)=", valor)
        and _parece_credencial(valor)
    ]
    # MAC/Hawk levam o valor no parametro mac=, nao logo apos o
    # esquema (o id= curto nao pode mascarar; revisor 07:20).
    atribuicoes += [
        ("authorization", valor)
        for valor in re.findall(
            r"(?i)\bauthorization\s*:\s*"
            r"(?:mac|hawk)\b[^\n]{0,1024}?"
            r"\b(?:mac|hash)\s*=\s*"
            r"\"?([^\"\s,]+)",
            texto,
        )
        if _parece_credencial(valor)
    ]
    # Digest com parametros antes de response= (username=..., o
    # generico acima so alcanca response= logo apos o esquema).
    # Parametros separados por espaco sao o mesmo Digest
    # (username=exemplo response=valor, sem virgula; revisor rodada
    # 09:50). Parametro de assinatura/token direto ja conta pela
    # atribuicao comum, sem duplicar aqui.
    atribuicoes += [
        ("authorization", valor)
        for valor in re.findall(
            # Separador ;/|/& colado entre parametros e o mesmo
            # Digest (username=exemplo;response=valor; produtor
            # rodada 09:50).
            # Separador /#/+/: colado e o mesmo Digest
            # (username=exemplo/response=valor; revisor PR #798).
            # Separador \~/*/%/!/?/./$ colado e o mesmo Digest
            # (username=exemplo\response=valor; revisor 12:35).
            r"(?i)\bauthorization\s*:\s*digest\b[^\n]{0,1024}?"
            # Separador _/-/= e colchete/parentese colado e o
            # mesmo Digest (username=exemplo_response=valor,
            # username=exemplo<response=valor; revisor 13:50).
            r"[\s,;|&/+#:\\~*%!?.^$§_\-=<>()\[\]{}@\"]"
            r"response\s*=\s*\"?([^\"\s,]+)",
            texto,
        )
        if _parece_credencial(valor)
    ]
    # Digest opaco sem parametro (Digest valor) e a mesma atribuicao.
    atribuicoes += [
        ("authorization", valor)
        for valor in re.findall(
            r"(?i)\bauthorization\s*:\s*digest\s+(\S+)",
            texto,
        )
        if "=" not in valor and _parece_credencial(valor)
    ]
    # Padrao literal apos leitura de referencia (getenv(...) or
    # "valor", process.env.CHAVE ?? "valor", Deno.env.get("CHAVE") ??
    # "valor", import.meta.env.CHAVE || "valor", config["api_key"] or
    # "valor", cadeia env A || env B || "valor" pelo ultimo elo) e a
    # mesma atribuicao: a referencia nao mascara o literal final, e o
    # nome referenciado classifica (HOST/PORT nao contam; produtor).
    _fallback_vistos = set()
    for _m in re.finditer(
        # Fronteira e tetos: corrida longa tentava o padrao em cada
        # posicao (quadratico); referencia real cabe nos tetos.
        r"(?i)(?<![A-Za-z0-9_.])(?:[A-Za-z_][A-Za-z0-9_.]{0,127}\(\s*[\"'`§]"
        r"([A-Za-z][A-Za-z0-9_.-]{0,127})[\"'`§]\s*\)"
        r"|[A-Za-z_][A-Za-z0-9_.]{0,127}(?:\?\.)?\[\s*[\"'`§]"
        r"([A-Za-z][A-Za-z0-9_.-]{0,127})[\"'`§]\s*\]"
        # Encadeamento opcional e a mesma referencia
        # (config?.['api_key'] ?? literal; revisor PR #798).
        # (config?.api_key ?? literal; produtor rodada 09:50).
        r"|(?:[A-Za-z_][A-Za-z0-9_]{0,63}\??\.){1,16}"
        r"([A-Za-z][A-Za-z0-9_.-]{0,127}))"
        # Referencia entre parenteses e a mesma referencia
        # ((config?.api_key) ?? literal; revisor rodada 12:35).
        # Parenteses duplos e segmento opcional apos a chave sao
        # a mesma referencia (((config?.api_key)) ?? literal,
        # config?.api_key?.valor ?? literal; revisor 13:50).
        r"(?:\?\.(?:[A-Za-z][A-Za-z0-9_.-]{0,127}|\[\d{1,9}\]))?\)?\)?"
        r"\s*(?:\|\||\?\?|\?:|\bor\b)\s*"
        r"(\"[^\"]*\"|'[^']*'|`[^`]*`|§[^§]*§)",
        texto,
    ):
        _nome = _m.group(1) or _m.group(2) or _m.group(3)
        if _nome.lower().endswith(("_key", "-key", ".key")) and not (
            _nome.lower().startswith(
                ("public", "publica", "verification", "verify",
                 "primary", "foreign")
            )
        ):
            _nome = "api_key"
        elif not _chave_de_segredo(_nome):
            # Segmento secreto intermediario com sufixo opcional
            # generico e a mesma referencia
            # (config?.api_key?.valor ?? literal; revisor 13:50);
            # host/public_key intermediarios seguem livres.
            _prefixo = _m.group(0)[: _m.start(4) - _m.start(0)]
            if any(
                _chave_de_segredo(_seg)
                for _seg in re.findall(
                    r"[A-Za-z][A-Za-z0-9_]*", _prefixo
                )
            ):
                _nome = "api_key"
        _fallback_vistos.add((_m.end(), _m.group(4)))
        atribuicoes.append((_nome, _m.group(4)))
    # Cadeia env A || env B || "valor": classifica pelo primeiro elo
    # (o ultimo pode ser nome generico); mesmo literal final do
    # generico acima nao duplica (produtor).
    for _m in re.finditer(
        r"(?i)(?:(?:process\.env|os\.environ)\."
        r"([A-Za-z][A-Za-z0-9_.-]*)"
        r"|(?:os\.)?(?:getenv|environ\.get)\(\s*[\"']"
        r"([A-Za-z][A-Za-z0-9_.-]*)[\"']\s*\))"
        r"(?:\s*(?:\|\||\?\?|\bor\b)\s*"
        r"(?:(?:process\.env|os\.environ)\.[A-Za-z][A-Za-z0-9_.-]*"
        r"|(?:os\.)?(?:getenv|environ\.get)\(\s*[\"']"
        r"[A-Za-z][A-Za-z0-9_.-]*[\"']\s*\)))+"
        r"\s*(?:\|\||\?\?|\bor\b)\s*"
        r"(\"[^\"]*\"|'[^']*'|`[^`]*`)",
        texto,
    ):
        if (_m.end(), _m.group(3)) in _fallback_vistos and (
            _chave_de_segredo(_m.group(1) or _m.group(2))
        ):
            # Generico ja contou pelo ultimo elo; so acrescenta se
            # ele nao classificava (nome generico) e o primeiro sim.
            _ultimo = [
                nome
                for nome, valor in atribuicoes
                if valor == _m.group(3)
            ]
            if any(_chave_de_segredo(nome) for nome in _ultimo):
                continue
        atribuicoes.append((_m.group(1) or _m.group(2), _m.group(3)))
    atribuicoes += re.findall(
        r"[?&#;]([A-Za-z][A-Za-z0-9_.-]*)=([^\s&#\"']+)", texto
    )
    # Ternario com referencia generica por indice/atributo/chamada
    # (config['api_key'] if cond else 'valor', settings.api_key if
    # cond else 'valor') e ternario invertido (chave = cond ? 'valor'
    # : referencia) sao a mesma atribuicao; referencia sem literal
    # segue livre (revisor rodada 09:50).
    for _m in re.finditer(
        r"(?i)(?<![A-Za-z0-9_.])(?:[A-Za-z_][A-Za-z0-9_.]{0,127}(?:\?\.)?\[\s*[\"'`§]"
        r"([A-Za-z][A-Za-z0-9_.-]{0,127})[\"'`§]\s*\]"
        r"|(?:[A-Za-z_][A-Za-z0-9_]{0,63}\??\.){1,16}"
        r"([A-Za-z][A-Za-z0-9_.-]{0,127})"
        r"|[A-Za-z_][A-Za-z0-9_.]{0,127}\(\s*[\"']"
        r"([A-Za-z][A-Za-z0-9_.-]{0,127})[\"']\s*\))"
        r"\s+if\s+[^\n]{0,512}?\belse\s+"
        r"(\"[^\"]*\"|'[^']*'|`[^`]*`)",
        texto,
    ):
        _nome = _m.group(1) or _m.group(2) or _m.group(3)
        if _nome.lower().endswith(("_key", "-key", ".key")) and not (
            _nome.lower().startswith(
                ("public", "publica", "verification", "verify",
                 "primary", "foreign")
            )
        ):
            _nome = "api_key"
        if (_m.end(), _m.group(4)) in _fallback_vistos:
            continue
        _fallback_vistos.add((_m.end(), _m.group(4)))
        atribuicoes.append((_nome, _m.group(4)))
    atribuicoes += [
        (m.group(1), m.group(2))
        for m in re.finditer(
            r"(?i)\b([A-Za-z][A-Za-z0-9_.-]{0,127})\s*=\s*"
            r"[^\n;?]{0,512}\?\s*"
            r"(\"[^\"]*\"|'[^']*'|`[^`]*`)\s*:\s*"
            r"(?:[A-Za-z_][A-Za-z0-9_.]*(?:\[[^\]]*\])?|\S+)",
            texto,
        )
        if _chave_de_segredo(m.group(1))
    ]
    # Fallback ternario e a mesma atribuicao; o Elvis generico
    # acima ja alcanca getenv(...) ?: literal, sem duplicar.
    atribuicoes += [
        (m.group(1), m.group(2))
        for m in re.finditer(
            r"(?i)(?:getenv|environ\.get)\(\s*[\"']"
            r"([A-Za-z][A-Za-z0-9_.-]*)[\"']\s*\)"
            r"\s*(?:if\s+[^\n]{0,512}?\belse\b|\?:)\s*"
            r"(\"[^\"]*\"|'[^']*'|`[^`]*`)",
            texto,
        )
        if (m.end(), m.group(2)) not in _fallback_vistos
    ]
    # Chave composta com separador fraco interno e a mesma chave
    # (api·key=, backup•codes=, db|pass=, private:key=): a atribuicao
    # comum so alcancava o segundo segmento generico. Primeiro
    # segmento qualificador e segundo generico, sem duplicar
    # x|token/secret|token nem host|key/public·key (produtor
    # rodada 09:50).
    # Separador fraco ~/\*/+/#/@ e a mesma chave composta
    # (api~key=, backup~codes=, db~pass=; revisor PR #798).
    # Separador !/?/%/^/$/\ restante e a mesma chave composta
    # (api!key=, api$key=, backup%codes=; revisor rodada 12:35).
    atribuicoes += [
        (re.sub(r"[·•|:;~*+#@!?%^$§<>()\[\]{}']", "_", chave), valor)
        for chave, valor in re.findall(
            r"(?i)\b((?:api|private|access|signing|client|secret|auth"
            r"|backup|recovery|seed|db|admin|master|encryption|session"
            r"|tls|ssl|cert|wallet|keystore|vault)"
            # Separador colchete/parentese/chave/aspa e a mesma
            # chave composta (api<key=, api[key=, api'key=;
            # revisor rodada 13:50).
            r"[·•|:;~*+#@!?%^$§<>()\[\]{}']"
            r"(?:key|keys|code|codes|phrase|phrases"
            r"|pass|passes))"
            r"\s*[:=]\s*(\S+)",
            texto,
        )
    ]
    # Chave comecando por digito (2fa_code) nao casa a atribuicao
    # comum, cuja chave comeca por letra para numero de linha nao
    # engolir a chave seguinte (produtor).
    atribuicoes += re.findall(
        r"(?i)\b(\d+[a-z]+(?:[_-][a-z]+)+)\s*[:=]\s*(\S+)", texto
    )
    # ''.join([...]) e concatenacao do mesmo valor (revisor 06:05);
    # gerador/map sobre literais e a mesma concatenacao
    # (''.join(x for x in (...)), ''.join(map(str, (...))); revisor
    # rodada 09:50).
    atribuicoes += re.findall(
        r"(?<![A-Za-z0-9_.-])([A-Za-z][A-Za-z0-9_.-]{0,127})\s*=\s*"
        r"(?:''|\"\"|'[^'\n]{0,3}'|\"[^\"\n]{0,3}\")\.join"
        r"\(\s*(?:[A-Za-z_][A-Za-z0-9_]*\s+for\s+"
        r"[A-Za-z_][A-Za-z0-9_]*\s+in\s+"
        r"|map\(\s*(?:[A-Za-z_][A-Za-z0-9_.]*|lambda[^,()]*),\s*)?"
        r"[\[(]([^\])]*)[\])]\)",
        texto,
    )
    for chave, valor in atribuicoes:
        # Concatenação de literais ("syn" + "thetic") é um valor só.
        fragmentos = re.findall(r"\"([^\"]*)\"|'([^']*)'|`([^`]*)`", valor)
        if len(fragmentos) > 1:
            limpo = "".join(
                parte for grupo in fragmentos for parte in grupo if parte
            )
        else:
            limpo = valor.strip().strip("\"',;`")
        if not _chave_de_segredo(chave):
            # Metadado (expiry/hint/path) nao mascara valor com cara
            # de credencial (longo, com digito e separador/caixa
            # mista, fora de data): o sufixo nao pode esconder o
            # valor. Data, versao, caminho e dica sem digito seguem
            # sem achado.
            if (
                _chave_metadado_de_segredo(chave)
                and not _valor_mascarado(limpo)
                and len(limpo) >= 12
                and any(c.isdigit() for c in limpo)
                and (
                    # Valor longo letra+digito sem separador tambem
                    # tem cara de credencial (token_version/secret_
                    # file com valor opaco); data/versao curta,
                    # caminho sem digito e hash curto seguem livres.
                    # Fingerprint/digest sao identificador publico:
                    # fora desta regra nova (produtor).
                    (
                        len(limpo) >= 14
                        and any(c.isalpha() for c in limpo)
                        and "/" not in limpo
                        and not chave.lower().endswith(
                            ("fingerprint", "digest", "_id", "-id", ".id")
                        )
                    )
                    or any(c in "-_" for c in limpo)
                    or (
                        any(c.isupper() for c in limpo)
                        and any(c.islower() for c in limpo)
                    )
                )
                and not re.fullmatch(
                    r"\d{4}-\d{2}-\d{2}([T ].*)?", limpo
                )
                # Caminho de arquivo com digito/hifen e metadado
                # legitimo, nao valor opaco (revisor 08:05).
                and not (
                    limpo.startswith(("/", "./", "../", "~/"))
                    or (
                        "/" in limpo
                        and re.search(r"\.[A-Za-z]{2,4}$", limpo)
                    )
                )
            ):
                contagens["atribuicao_nao_mascarada"] += 1
            continue
        if _valor_mascarado(limpo):
            contagens["atribuicao_mascarada"] += 1
        elif len(limpo) >= 8 or (
            # Senha curta forte (6-7, quatro classes) é credencial;
            # palavra curta comum não vira achado por isso.
            len(limpo) >= 6
            and any(c.isdigit() for c in limpo)
            and any(c.isupper() for c in limpo)
            and any(c.islower() for c in limpo)
            and any(not c.isalnum() for c in limpo)
        ):
            contagens["atribuicao_nao_mascarada"] += 1
    return contagens


def _somar(destino: dict[str, int], origem: dict[str, int]) -> None:
    for chave, valor in origem.items():
        destino[chave] = destino.get(chave, 0) + valor


def _eh_arquivo_aninhado(nome: str) -> bool:
    baixo = nome.lower().strip()
    return baixo.endswith(
        (".zip", ".tar", ".tar.gz", ".tgz", ".gz", ".bz2", ".xz",
         ".tar.bz2", ".tbz2", ".tar.xz", ".txz", ".7z", ".rar",
         ".zst", ".tar.zst")
    )


def _formato_por_assinatura(conteudo: bytes) -> str | None:
    """Formato comprimido pela assinatura, sem confiar na extensão.

    Arquivo aninhado renomeado (``payload``, ``payload.bin``,
    ``interno.zip `` com espaço) era escaneado como texto bruto: o
    conteúdo comprimido contava zero e nenhuma lacuna era gerada.
    """
    if conteudo[:4] in (b"PK\x03\x04", b"PK\x05\x06", b"PK\x07\x08"):
        return "zip"
    if conteudo[:2] == b"\x1f\x8b":
        return "gzip"
    if conteudo[:3] == b"BZh" and conteudo[3:4].isdigit():
        return "bz2"
    if conteudo[:6] == b"\xfd7zXZ\x00":
        return "xz"
    if conteudo[:6] == b"7z\xbc\xaf'\x1c":
        return "7z"
    if conteudo[:7] == b"Rar!\x1a\x07\x00" or conteudo[:8] == b"Rar!\x1a\x07\x01\x00":
        return "rar"
    if conteudo[:4] == b"\x28\xb5\x2f\xfd":
        return "zstd"
    if len(conteudo) > 262 and conteudo[257:262] == b"ustar":
        return "tar"
    return None


def _decodificar(conteudo: bytes) -> str:
    """Texto da amostra, inclusive UTF-16/32 (log de Windows).

    Decodificar UTF-16 como UTF-8 com ``ignore`` quebra cada padrão
    com NUL e conta zero: o segredo some sem lacuna.
    """
    if conteudo.startswith((b"\xff\xfe\x00\x00", b"\x00\x00\xfe\xff")):
        return conteudo.decode("utf-32", "ignore")
    if conteudo.startswith((b"\xff\xfe", b"\xfe\xff")):
        return conteudo.decode("utf-16", "ignore")
    if conteudo:
        amostra = conteudo[:4096]
        if len(amostra) >= 8 and amostra.count(b"\x00") > len(amostra) // 2:
            # UTF-32 sem BOM: três NUL a cada quatro bytes; decodificar
            # como UTF-16 deixaria NUL entre os caracteres e contaria zero.
            quartos = [amostra[i::4].count(0) for i in range(4)]
            codificacao = (
                "utf-32-be" if quartos[0] >= quartos[3] else "utf-32-le"
            )
            return conteudo.decode(codificacao, "ignore")
        if amostra.count(b"\x00") > len(amostra) // 8:
            pares = amostra[0::2].count(0)
            impares = amostra[1::2].count(0)
            codificacao = "utf-16-be" if pares > impares else "utf-16-le"
            return conteudo.decode(codificacao, "ignore")
    return conteudo.decode("utf-8", "ignore")


def _nome_seguro(nome: str, contagens: dict[str, int]) -> str:
    """Nome de entrada sem ecoar padrão sensível contido nele.

    O relatório lista nomes de entradas e lacunas com o nome: padrão
    no nome do arquivo vazaria pelo próprio relatório do auditor.
    Conta o padrão e devolve marcador no lugar do nome.
    """
    do_nome = contar_padroes(nome)
    # E-mail no nome também é dado pessoal ecoado pelo relatório,
    # embora no conteúdo ele só conte (pode ser público por origem).
    if do_nome.get("email") or any(
        do_nome.get(padrao) for padrao in PADROES_ACHADO
    ):
        _somar(contagens, do_nome)
        return "(nome com padrão sensível, não exibido)"
    # Controle/ANSI/quebra de linha/bidi/invisível ou nome sem teto
    # ecoado no relatório forja linha de achado e polui o terminal:
    # vira marcador, sem ecoar o nome (produtor watchdog 18:05).
    if len(nome) > LIMITE_NOME_CARACTERES or any(
        unicodedata.category(caractere)
        in ("Cc", "Cf", "Cn", "Co", "Cs", "Zl", "Zp")
        for caractere in nome
    ):
        return "(nome com controle/invisível ou longo demais, não exibido)"
    return nome


def _escanear_conteudo(
    nome: str, conteudo: bytes, profundidade: int
) -> tuple[list[str], dict[str, int], list[str]]:
    """Escaneia um conteúdo, descendo em arquivos aninhados com teto.

    A decisão de abrir é pela assinatura (e pela extensão, para
    formato declarado ilegível virar lacuna). Entrada não
    inspecionada (teto de profundidade, formato sem leitor na
    biblioteca padrão, ilegível) vira lacuna nomeada, nunca ausência
    alegada.
    """
    formato = _formato_por_assinatura(conteudo)
    if formato is None and not _eh_arquivo_aninhado(nome):
        return [], contar_padroes(_decodificar(conteudo)), []
    if profundidade >= PROFUNDIDADE_MAXIMA:
        return [], {}, [f"{nome}: arquivo aninhado além do teto de profundidade"]
    if formato in ("7z", "rar", "zstd"):
        return [], {}, [
            f"{nome}: arquivo {formato} sem leitor na biblioteca padrão, "
            "conteúdo não inspecionado"
        ]
    if formato == "zip" or (formato is None and nome.lower().strip().endswith(".zip")):
        try:
            return escanear_zip(conteudo, profundidade + 1)
        except (zipfile.BadZipFile, EOFError, OSError, zlib.error):
            return [], {}, [f"{nome}: zip aninhado ilegível"]
    if formato == "gzip":
        return _escanear_gzip(conteudo, profundidade + 1)
    if formato == "bz2":
        return _escanear_comprimido(conteudo, profundidade + 1, "bz2")
    if formato == "xz":
        return _escanear_comprimido(conteudo, profundidade + 1, "xz")
    baixo = nome.lower().strip()
    if formato is None and baixo.endswith((".gz", ".bz2", ".xz")):
        # Extensão comprimida sem assinatura: ilegível, não texto limpo.
        return [], {}, [f"{nome}: arquivo comprimido ilegível"]
    if formato is None and baixo.endswith((".7z", ".rar", ".zst")):
        return [], {}, [
            f"{nome}: arquivo sem leitor na biblioteca padrão, "
            "conteúdo não inspecionado"
        ]
    return _escanear_tar(conteudo, profundidade + 1)


def _escanear_comprimido(
    dados: bytes, profundidade: int, formato: str
) -> tuple[list[str], dict[str, int], list[str]]:
    """bz2/xz com teto; o conteúdo pode ser tar/zip/texto aninhado."""
    lacunas: list[str] = []
    try:
        if formato == "bz2":
            with bz2.BZ2File(io.BytesIO(dados)) as arquivo:
                conteudo = arquivo.read(LIMITE_GZIP_BYTES + 1)
        else:
            with lzma.LZMAFile(io.BytesIO(dados)) as arquivo:
                conteudo = arquivo.read(LIMITE_GZIP_BYTES + 1)
    except (EOFError, OSError, lzma.LZMAError):
        return [f"({formato})"], {}, [f"{formato} ilegível ou truncado"]
    if len(conteudo) > LIMITE_GZIP_BYTES:
        lacunas.append(
            f"{formato} acima de {LIMITE_GZIP_BYTES} bytes: "
            "cauda não inspecionada"
        )
        conteudo = conteudo[:LIMITE_GZIP_BYTES]
    nomes, contagens, internas = _escanear_conteudo(
        f"({formato})", conteudo, profundidade
    )
    return [f"({formato})", *nomes], contagens, [*lacunas, *internas]


def _escanear_gzip(
    dados: bytes, profundidade: int = 0
) -> tuple[list[str], dict[str, int], list[str]]:
    lacunas: list[str] = []
    try:
        with gzip.GzipFile(fileobj=io.BytesIO(dados)) as arquivo_gz:
            conteudo = arquivo_gz.read(LIMITE_GZIP_BYTES + 1)
    except (EOFError, OSError, zlib.error):
        return ["(gzip)"], {}, ["gzip ilegível ou truncado"]
    if len(conteudo) > LIMITE_GZIP_BYTES:
        lacunas.append(
            f"gzip acima de {LIMITE_GZIP_BYTES} bytes: cauda não inspecionada"
        )
        conteudo = conteudo[:LIMITE_GZIP_BYTES]
    # O conteúdo descomprimido pode ser tar sem nome (.dockerbuild),
    # zip ou outro comprimido: a assinatura decide, sem dupla
    # contagem do texto bruto.
    nomes, contagens, internas = _escanear_conteudo(
        "(gzip)", conteudo, profundidade
    )
    return ["(gzip)", *nomes], contagens, [*lacunas, *internas]


def escanear_zip(
    dados: bytes, profundidade: int = 0
) -> tuple[list[str], dict[str, int], list[str]]:
    """Nomes das entradas, contagens de padrões e lacunas da inspeção.

    Artefato que não é ZIP mas é gzip (ex.: ``.dockerbuild`` do
    acestep-runpod, VTX-302) é descomprimido com teto e escaneado.
    Entrada duplicada é lida pelo ``ZipInfo`` (ler pelo nome devolveria
    só a última e esconderia a primeira), arquivo aninhado é aberto
    pela assinatura ou extensão com teto de profundidade, nome de
    entrada com padrão sensível é contado sem ser ecoado, e entrada
    acima do teto ou ilegível vira lacuna nomeada. Outro formato
    levanta ``zipfile.BadZipFile`` e vira lacuna nomeada no chamador,
    nunca ausência alegada.
    """
    formato = _formato_por_assinatura(dados)
    if formato == "gzip":
        return _escanear_gzip(dados, profundidade)
    if formato in ("bz2", "xz"):
        return _escanear_comprimido(dados, profundidade, formato)
    if formato == "tar":
        return _escanear_tar(dados, profundidade)
    nomes: list[str] = []
    contagens: dict[str, int] = {}
    lacunas: list[str] = []
    bytes_escaneados = 0
    with zipfile.ZipFile(io.BytesIO(dados)) as arquivo:
        entradas = arquivo.infolist()
        if len(entradas) > LIMITE_ENTRADAS:
            lacunas.append(
                f"{len(entradas)} entradas acima do teto de "
                f"{LIMITE_ENTRADAS}: excedente não inspecionado"
            )
            entradas = entradas[:LIMITE_ENTRADAS]
        for info in entradas:
            nome = _nome_seguro(info.filename, contagens)
            nomes.append(nome)
            if info.is_dir():
                continue
            if bytes_escaneados + info.file_size > LIMITE_BYTES_ESCANEADOS:
                lacunas.append(
                    f"{nome}: teto de {LIMITE_BYTES_ESCANEADOS} bytes "
                    "escaneados atingido, conteúdo não inspecionado"
                )
                continue
            bytes_escaneados += info.file_size
            if info.file_size > LIMITE_ENTRADA_BYTES:
                lacunas.append(
                    f"{nome}: {info.file_size} bytes acima do teto "
                    f"de {LIMITE_ENTRADA_BYTES}, conteúdo não inspecionado"
                )
                continue
            try:
                conteudo = arquivo.read(info)
            except (
                zipfile.BadZipFile,
                EOFError,
                OSError,
                RuntimeError,
                NotImplementedError,
                zlib.error,
            ):
                lacunas.append(f"{nome}: entrada ilegível")
                continue
            nomes_int, contagens_int, lacunas_int = _escanear_conteudo(
                nome, conteudo, profundidade
            )
            nomes.extend(nomes_int)
            _somar(contagens, contagens_int)
            lacunas.extend(lacunas_int)
    return nomes, contagens, lacunas


def _escanear_tar(
    dados: bytes, profundidade: int = 0
) -> tuple[list[str], dict[str, int], list[str]]:
    nomes: list[str] = []
    contagens: dict[str, int] = {}
    lacunas: list[str] = []
    try:
        with tarfile.open(fileobj=io.BytesIO(dados), mode="r:*") as arquivo:
            membros = arquivo.getmembers()
            if len(membros) > LIMITE_ENTRADAS:
                lacunas.append(
                    f"{len(membros)} membros acima do teto de "
                    f"{LIMITE_ENTRADAS}: excedente não inspecionado"
                )
                membros = membros[:LIMITE_ENTRADAS]
            bytes_escaneados = 0
            for membro in membros:
                nome = _nome_seguro(membro.name, contagens)
                nomes.append(nome)
                if membro.issym() or membro.islnk():
                    lacunas.append(
                        f"{nome}: membro link, alvo não inspecionado"
                    )
                    continue
                if not membro.isfile():
                    continue
                if membro.size > LIMITE_ENTRADA_BYTES:
                    lacunas.append(
                        f"{nome}: {membro.size} bytes acima do teto "
                        f"de {LIMITE_ENTRADA_BYTES}, conteúdo não inspecionado"
                    )
                    continue
                if bytes_escaneados + membro.size > LIMITE_BYTES_ESCANEADOS:
                    lacunas.append(
                        f"{nome}: teto de {LIMITE_BYTES_ESCANEADOS} bytes "
                        "escaneados atingido, conteúdo não inspecionado"
                    )
                    continue
                bytes_escaneados += membro.size
                extraido = arquivo.extractfile(membro)
                if extraido is None:
                    lacunas.append(f"{nome}: membro ilegível")
                    continue
                nomes_int, contagens_int, lacunas_int = _escanear_conteudo(
                    nome, extraido.read(), profundidade
                )
                nomes.extend(nomes_int)
                _somar(contagens, contagens_int)
                lacunas.extend(lacunas_int)
    except (tarfile.TarError, EOFError, OSError, zlib.error):
        lacunas.append("tar ilegível ou truncado: só contagem textual bruta")
        _somar(contagens, contar_padroes(_decodificar(dados)))
    return nomes, contagens, lacunas


_HOSTS_REDIRECT = ("api.github.com", "github.com")
_SUFIXOS_REDIRECT = (".githubusercontent.com", ".blob.core.windows.net")


def _redirect_seguro(url: str) -> bool:
    """Redirect de artefato/log só para armazenamento do GitHub.

    Sem validar, ``Location: file:///caminho`` ou host interno era
    seguido pelo urlopen (leitura local/SSRF a partir de resposta
    forjada); o download legítimo é HTTPS assinado do GitHub/Azure.
    """
    try:
        partes = urllib.parse.urlsplit(url)
        porta = partes.port
    except ValueError:
        return False
    host = (partes.hostname or "").lower()
    return (
        partes.scheme == "https"
        and not partes.username
        and not partes.password
        and porta in (None, 443)
        and (
            host in _HOSTS_REDIRECT
            or host.endswith(_SUFIXOS_REDIRECT)
        )
    )


def _ler_com_teto(resposta: object, limite: int) -> bytes | None:
    """Corpo até o teto; acima dele é lacuna, nunca truncamento mudo."""
    dados = resposta.read(limite + 1)  # type: ignore[attr-defined]
    return dados if len(dados) <= limite else None


class ClienteGitHub:
    """Cliente somente-leitura da API; o token nunca aparece na saída."""

    def __init__(self, token: str | None = None) -> None:
        self._token = token

    def _requisicao(self, url: str) -> urllib.request.Request:
        pedido = urllib.request.Request(url, method="GET")
        pedido.add_header("Accept", "application/vnd.github+json")
        pedido.add_header("X-GitHub-Api-Version", "2022-11-28")
        if self._token:
            pedido.add_header("Authorization", f"Bearer {self._token}")
        return pedido

    def get(self, caminho: str) -> tuple[int, object]:
        try:
            with urllib.request.urlopen(
                self._requisicao(f"{API}{caminho}"), timeout=60
            ) as resposta:
                corpo = _ler_com_teto(resposta, LIMITE_JSON_BYTES)
                if corpo is None:
                    return 0, {}
                return resposta.status, json.loads(corpo or b"{}")
        except urllib.error.HTTPError as erro:
            return erro.code, {}
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
            return 0, {}

    def paged(self, caminho: str, chave: str | None = None) -> tuple[int, list]:
        itens: list = []
        pagina = 1
        total_visto: int | None = None
        while pagina <= 20:
            separador = "&" if "?" in caminho else "?"
            status, dados = self.get(
                f"{caminho}{separador}per_page=100&page={pagina}"
            )
            if status != 200:
                return status, itens
            if chave and not (isinstance(dados, dict) and chave in dados):
                # Resposta sem a chave esperada não é lista vazia: sem
                # isto, workflows/artifacts malformados saíam como zero.
                return 0, itens
            lote = dados[chave] if chave else dados
            total = dados.get("total_count") if chave else None
            if chave and total is not None and (
                type(total) is not int or total < 0
            ):
                return 0, itens
            if total is not None:
                if total_visto is not None and total != total_visto:
                    return 0, itens
                total_visto = total
            if not isinstance(lote, list):
                # Resposta malformada não é lista vazia: status 0 vira
                # lacuna nomeada no chamador, nunca ausência alegada.
                return 0, itens
            itens.extend(lote)
            if total is not None and len(itens) > total:
                return 0, itens
            if len(lote) < 100:
                if total is not None and len(itens) != total:
                    # total_count divergente da lista: truncamento
                    # silencioso não sai como total.
                    return 0, itens
                return 200, itens
            pagina += 1
        # Teto de páginas atingido com lote cheio: contagem truncada
        # não pode sair como total; status 0 vira lacuna nomeada.
        return 0, itens

    def get_bytes(self, caminho: str) -> tuple[int, bytes]:
        """Baixa bytes (zip de artefato/log); redirect sem o token."""
        class _SemRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, *args: object) -> None:
                return None

        try:
            with urllib.request.build_opener(_SemRedirect()).open(
                self._requisicao(f"{API}{caminho}"), timeout=60
            ) as resposta:
                dados = _ler_com_teto(resposta, LIMITE_DOWNLOAD_BYTES)
                return (resposta.status, dados) if dados is not None else (0, b"")
        except urllib.error.HTTPError as erro:
            local = erro.headers.get("Location") if erro.headers else None
            if (
                erro.code in (301, 302, 303, 307, 308)
                and local
                and _redirect_seguro(local)
            ):
                try:
                    # Sem token no redirect e sem seguir o próximo:
                    # cadeia de redirect também é validada uma a uma
                    # pelo mesmo teto de host (aqui, um salto só).
                    with urllib.request.build_opener(_SemRedirect()).open(
                        local, timeout=60
                    ) as resposta:
                        dados = _ler_com_teto(
                            resposta, LIMITE_DOWNLOAD_BYTES
                        )
                        return (
                            (resposta.status, dados)
                            if dados is not None
                            else (0, b"")
                        )
                except (urllib.error.URLError, TimeoutError):
                    return 0, b""
            return erro.code, b""
        except (urllib.error.URLError, TimeoutError):
            return 0, b""


def _alertas(cliente: ClienteGitHub, base: str, rota: str) -> dict:
    """Contagem/tipos de alertas abertos; valor de segredo nunca sai."""
    status, alertas = cliente.paged(f"{base}{rota}?state=open")
    resultado: dict = {
        "status": status,
        "abertos": len(alertas) if status == 200 else None,
    }
    if status == 200 and "secret-scanning" in rota:
        contagens_tipo: dict[str, int] = {}
        resultado["tipos"] = sorted(
            {
                _nome_seguro(str(tipo), contagens_tipo)
                for a in alertas
                if isinstance(a, dict)
                for tipo in [
                    a.get("secret_type_display_name") or a.get("secret_type")
                ]
                if isinstance(tipo, str) and tipo
            }
        )
        # Padrão no tipo não é ecoado nem some: vira contagem/achado.
        resultado["padrao_no_tipo"] = sum(
            contagens_tipo.get(padrao, 0) for padrao in PADROES_ACHADO
        ) + contagens_tipo.get("email", 0)
    return resultado


def _status_analise(analise: dict, chave: str) -> object:
    valor = analise.get(chave)
    status = valor.get("status") if isinstance(valor, dict) else None
    # Só enum conhecido é ecoado; texto livre da API não vai ao relatório.
    return status if status in ("enabled", "disabled") else None


def _dicts(itens: object) -> list[dict]:
    """Só itens dict da API; item malformado não derruba o auditor."""
    if not isinstance(itens, list):
        return []
    return [item for item in itens if isinstance(item, dict)]


def verificar_inventario_owner(
    cliente: ClienteGitHub, esperados: tuple[str, ...] = REPOSITORIOS_PADRAO
) -> dict:
    """Confere os públicos do owner contra o inventário conhecido.

    Repositório público novo é superfície fora da auditoria (achado,
    reprova o run); conhecido que sumiu da lista pública ou endpoint
    inacessível é lacuna nomeada. Só leitura, sem descrição/homepage.
    """
    owner = esperados[0].split("/", 1)[0] if esperados else ""
    status, repos = cliente.paged(f"/users/{owner}/repos?type=owner")
    if status != 200:
        return {
            "publicos": None,
            "lacunas": [
                f"inventário do owner não consultável (HTTP {status})"
            ],
            "achados": [],
        }
    malformados = sum(
        1
        for repo in repos
        if not isinstance(repo, dict)
        or not isinstance(repo.get("full_name"), str)
        or not isinstance(repo.get("private"), bool)
    )
    publicos = sorted(
        str(repo["full_name"])
        for repo in _dicts(repos)
        if repo.get("full_name") and repo.get("private") is False
    )
    lacunas = (
        [
            f"inventário do owner com {malformados} item(ns) malformado(s) "
            "não classificável(is), sem ecoar conteúdo"
        ]
        if malformados
        else []
    )
    lacunas += [
        f"{nome}: conhecido fora da lista pública do owner "
        "(visibilidade mudou? confirmar intenção, A2)"
        for nome in esperados
        if nome not in publicos
    ]
    achados = [
        f"{_nome_seguro(nome, {})}: repositório público fora do "
        "inventário auditado; classificar e registrar intenção "
        "(dono: Samuel, A2)"
        for nome in publicos
        if nome not in esperados
    ]
    return {
        "publicos": [_nome_seguro(nome, {}) for nome in publicos],
        "lacunas": lacunas,
        "achados": achados,
    }


def auditar_repositorio(
    cliente: ClienteGitHub,
    repositorio: str,
    amostra_artefatos: int = 1,
    amostra_logs: int = 1,
) -> dict:
    base = f"/repos/{repositorio}"
    lacunas: list[str] = []
    achados: list[str] = []

    status, repo = cliente.get(base)
    if status != 200 or not isinstance(repo, dict):
        return {
            "repositorio": repositorio,
            "lacunas": [f"repositório inacessível (HTTP {status})"],
            "achados": [],
        }
    analise = repo.get("security_and_analysis")
    if not isinstance(analise, dict):
        analise = {}
    contagens_branch: dict[str, int] = {}
    branch_padrao = (
        _nome_seguro(repo["default_branch"], contagens_branch)
        if isinstance(repo.get("default_branch"), str)
        else None
    )
    _registrar_padroes(
        contagens_branch, f"{repositorio} branch padrão", achados
    )
    resultado: dict = {
        "repositorio": repositorio,
        # Só enum conhecido é ecoado; texto livre não vai ao relatório.
        "visibilidade": (
            repo.get("visibility")
            if repo.get("visibility") in ("public", "private", "internal")
            else None
        ),
        "branch_padrao": branch_padrao,
        "pages": (
            repo.get("has_pages")
            if isinstance(repo.get("has_pages"), bool)
            else None
        ),
        "secret_scanning": _status_analise(analise, "secret_scanning"),
        "push_protection": _status_analise(
            analise, "secret_scanning_push_protection"
        ),
    }

    status, branches = cliente.paged(f"{base}/branches")
    status_branches = status
    resultado["branches"] = len(branches) if status == 200 else None
    if status != 200:
        lacunas.append(f"branches inacessíveis (HTTP {status})")
    padrao = next(
        (
            b
            for b in _dicts(branches)
            if b.get("name") == repo.get("default_branch")
        ),
        None,
    )
    resultado["branch_padrao_protegida"] = (
        padrao.get("protected")
        if padrao and isinstance(padrao.get("protected"), bool)
        else None
    )
    if status == 200 and padrao is None:
        lacunas.append("branch padrão ausente da listagem de branches")
    if resultado["pages"] is None:
        lacunas.append(
            f"{repositorio}: has_pages não booleano, Pages não confirmado"
        )

    status, workflows = cliente.paged(f"{base}/actions/workflows", "workflows")
    if status == 200:
        lista_workflows = []
        for w in _dicts(workflows):
            contagens_nome: dict[str, int] = {}
            nome = (
                _nome_seguro(w["name"], contagens_nome)
                if isinstance(w.get("name"), str)
                else None
            )
            caminho = (
                _nome_seguro(w["path"], contagens_nome)
                if isinstance(w.get("path"), str)
                else None
            )
            _registrar_padroes(
                contagens_nome,
                f"{repositorio} nome/caminho de workflow",
                achados,
            )
            lista_workflows.append(
                {
                    "nome": nome,
                    "caminho": caminho,
                    "estado": (
                        w.get("state")
                        if w.get("state")
                        in ("active", "deleted", "disabled_fork",
                            "disabled_inactivity", "disabled_manually")
                        else None
                    ),
                }
            )
        resultado["workflows"] = lista_workflows
        if len(lista_workflows) != len(workflows):
            lacunas.append(
                f"{repositorio}: workflow malformado na listagem, "
                "não classificado"
            )
    else:
        resultado["workflows"] = None
    if status != 200:
        lacunas.append(f"workflows inacessíveis (HTTP {status})")

    status, releases = cliente.paged(f"{base}/releases")
    resultado["releases"] = len(releases) if status == 200 else None
    if status != 200:
        lacunas.append(f"releases inacessíveis (HTTP {status})")

    status_artefatos, artefatos = cliente.paged(
        f"{base}/actions/artifacts", "artifacts"
    )
    if status_artefatos == 200:
        resultado["artefatos"] = {
            "total": len(artefatos),
            "bytes": sum(
                a["size_in_bytes"]
                for a in _dicts(artefatos)
                if type(a.get("size_in_bytes")) is int
                and a["size_in_bytes"] >= 0
            ),
            "expirados": sum(
                1 for a in _dicts(artefatos) if a.get("expired") is True
            ),
        }
    else:
        resultado["artefatos"] = None
        lacunas.append(f"artefatos inacessíveis (HTTP {status_artefatos})")

    status, runs = cliente.get(f"{base}/actions/runs?per_page=100")
    runs_ok = (
        status == 200
        and isinstance(runs, dict)
        and isinstance(runs.get("workflow_runs"), list)
        and type(runs.get("total_count")) is int
        and runs["total_count"] >= 0
        # Página de 100 divergente do total é truncamento silencioso.
        and len(runs["workflow_runs"]) == min(runs["total_count"], 100)
    )
    recentes = _dicts(runs.get("workflow_runs")) if runs_ok else []
    resultado["runs_total"] = runs["total_count"] if runs_ok else None
    if status != 200:
        lacunas.append(f"runs inacessíveis (HTTP {status})")
    elif not runs_ok:
        lacunas.append(
            "runs malformados (sem workflow_runs/total_count válido), "
            "total não confirmado"
        )

    resultado["alertas"] = {
        "secret_scanning": _alertas(cliente, base, "/secret-scanning/alerts"),
        "code_scanning": _alertas(cliente, base, "/code-scanning/alerts"),
        "dependabot": _alertas(cliente, base, "/dependabot/alerts"),
    }
    for tipo, alerta in resultado["alertas"].items():
        if alerta["status"] != 200:
            lacunas.append(
                f"{repositorio}: alertas de {tipo} não consultáveis "
                f"(HTTP {alerta['status']}, abertos=null, não zero)"
            )
        elif tipo != "secret_scanning" and alerta["abertos"]:
            lacunas.append(
                f"{repositorio}: {alerta['abertos']} alerta(s) de {tipo} "
                "aberto(s) aguardando triagem (dono: Samuel)"
            )
    if resultado["alertas"]["secret_scanning"].get("padrao_no_tipo"):
        achados.append(
            f"{repositorio}: padrão sensível em tipo de alerta de "
            "secret scanning, não exibido"
        )
    abertos = resultado["alertas"]["secret_scanning"]["abertos"]
    if abertos:
        achados.append(
            f"{repositorio}: {abertos} alerta(s) de secret scanning aberto(s) "
            f"(tipos: {', '.join(resultado['alertas']['secret_scanning']['tipos'])}); "
            "valor não exibido, escalar para rotação A2"
        )
    if resultado["secret_scanning"] != "enabled":
        lacunas.append(
            f"{repositorio}: secret scanning "
            f"{resultado['secret_scanning']!r}, não confirmado habilitado "
            "(habilitar é A2)"
        )
    if resultado["push_protection"] != "enabled":
        lacunas.append(
            f"{repositorio}: push protection "
            f"{resultado['push_protection']!r}, não confirmada habilitada "
            "(habilitar é A2)"
        )
    if resultado["visibilidade"] != "public":
        lacunas.append(
            f"{repositorio}: visibilidade {resultado['visibilidade']!r} "
            "diferente do inventário público (confirmar intenção, A2)"
        )
    if resultado["branch_padrao_protegida"] is False:
        lacunas.append(
            f"{repositorio}: branch padrão sem proteção (B-09, dono: "
            "Samuel, A2)"
        )
    elif (
        resultado["branch_padrao_protegida"] is None
        and status_branches == 200
        and padrao is not None
    ):
        # protected ausente/não booleano (ex.: "false" texto, que bool()
        # lia como protegido) não confirma proteção: lacuna B-09.
        lacunas.append(
            f"{repositorio}: proteção da branch padrão não confirmada "
            "(B-09, dono: Samuel, A2)"
        )

    resultado["amostra_artefatos"] = _amostrar_artefatos(
        cliente,
        base,
        artefatos if status_artefatos == 200 else [],
        amostra_artefatos,
        repositorio,
        lacunas,
        achados,
    )
    resultado["amostra_logs"] = _amostrar_logs(
        cliente, base, recentes, amostra_logs, repositorio, lacunas, achados
    )
    resultado["lacunas"] = lacunas
    resultado["achados"] = achados
    return resultado


def _registrar_padroes(
    contagens: dict[str, int], local: str, achados: list[str]
) -> None:
    for padrao in PADROES_ACHADO:
        if contagens.get(padrao):
            achados.append(
                f"{local}: {contagens[padrao]} ocorrência(s) de {padrao} "
                "(valor não exibido, escalar para rotação A2)"
            )


def _amostrar_artefatos(
    cliente: ClienteGitHub,
    base: str,
    artefatos: list,
    quantidade: int,
    repositorio: str,
    lacunas: list[str],
    achados: list[str],
) -> list[dict]:
    amostra: list[dict] = []
    vigentes = [
        a
        for a in _dicts(artefatos)
        if a.get("expired") is False and type(a.get("id")) is int
    ]
    if quantidade > 0 and artefatos and not vigentes:
        lacunas.append(
            f"{repositorio}: artefatos sem item vigente identificável, "
            "amostra não inspecionada"
        )
    for artefato in vigentes[: max(quantidade, 0)]:
        status, dados = cliente.get_bytes(
            f"{base}/actions/artifacts/{artefato['id']}/zip"
        )
        if status != 200:
            lacunas.append(
                f"{repositorio}: artefato {artefato['id']} inacessível "
                f"(HTTP {status})"
            )
            continue
        try:
            entradas, contagens, lacunas_amostra = escanear_zip(dados)
        except (zipfile.BadZipFile, EOFError, OSError, zlib.error):
            lacunas.append(
                f"{repositorio}: artefato {artefato['id']} formato "
                "não inspecionado"
            )
            continue
        lacunas.extend(
            f"{repositorio} artefato {artefato['id']}: {lacuna}"
            for lacuna in lacunas_amostra
        )
        nome_artefato = (
            _nome_seguro(artefato["name"], contagens)
            if isinstance(artefato.get("name"), str)
            else None
        )
        local = f"{repositorio} artefato {artefato['id']}"
        _registrar_padroes(contagens, local, achados)
        amostra.append(
            {
                "id": artefato["id"],
                "nome": nome_artefato,
                # Tipo malformado não é ecoado no relatório: texto
                # livre da API em bytes/run_id vazaria pelo auditor.
                "bytes": (
                    artefato["size_in_bytes"]
                    if type(artefato.get("size_in_bytes")) is int
                    and artefato["size_in_bytes"] >= 0
                    else None
                ),
                "run_id": (
                    artefato["workflow_run"]["id"]
                    if isinstance(artefato.get("workflow_run"), dict)
                    and type(artefato["workflow_run"].get("id")) is int
                    else None
                ),
                "entradas": entradas,
                "padroes": contagens,
            }
        )
    return amostra


def _amostrar_logs(
    cliente: ClienteGitHub,
    base: str,
    recentes: list,
    quantidade: int,
    repositorio: str,
    lacunas: list[str],
    achados: list[str],
) -> list[dict]:
    amostra: list[dict] = []
    concluidos = [
        r
        for r in _dicts(recentes)
        if r.get("status") == "completed" and type(r.get("id")) is int
    ]
    for run in concluidos[: max(quantidade, 0)]:
        status, dados = cliente.get(
            f"{base}/actions/runs/{run['id']}/jobs?per_page=100"
        )
        jobs = (
            [
                j
                for j in _dicts(dados.get("jobs"))
                if type(j.get("id")) is int
            ]
            if isinstance(dados, dict)
            else []
        )
        if status != 200 or not jobs:
            lacunas.append(
                f"{repositorio}: jobs do run {run['id']} inacessíveis "
                f"(HTTP {status})"
            )
            continue
        job = jobs[0]
        status, bruto = cliente.get_bytes(f"{base}/actions/jobs/{job['id']}/logs")
        if status != 200:
            lacunas.append(
                f"{repositorio}: log do job {job['id']} inacessível (HTTP {status})"
            )
            continue
        linhas = _decodificar(bruto).splitlines()[-LINHAS_LOG:]
        contagens = contar_padroes("\n".join(linhas))
        nome_job = (
            _nome_seguro(job["name"], contagens)
            if isinstance(job.get("name"), str)
            else None
        )
        local = f"{repositorio} run {run['id']} job {job['id']}"
        _registrar_padroes(contagens, local, achados)
        amostra.append(
            {
                "run_id": run["id"],
                "job_id": job["id"],
                "job": nome_job,
                "linhas": len(linhas),
                "padroes": contagens,
            }
        )
    return amostra


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo", action="append", dest="repositorios",
        help="OWNER/REPO (repetível; padrão: os nove públicos do owner)",
    )
    parser.add_argument("--amostra-artefatos", type=int, default=1)
    parser.add_argument("--amostra-logs", type=int, default=1)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    if args.amostra_artefatos < 0 or args.amostra_logs < 0:
        parser.error("amostras não podem ser negativas")
    if (
        args.amostra_artefatos > AMOSTRA_MAXIMA
        or args.amostra_logs > AMOSTRA_MAXIMA
    ):
        parser.error(f"amostras acima do teto de {AMOSTRA_MAXIMA}")
    for repositorio in args.repositorios or ():
        # Sem validar, --repo com ../ ou controle montava outro
        # caminho da API com o token e ecoava texto livre no relatório.
        if not re.fullmatch(
            r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,38})/"
            r"[A-Za-z0-9._-]{1,100}",
            repositorio,
        ) or repositorio.split("/", 1)[1] in (".", ".."):
            parser.error(f"--repo inválido: {repositorio!r}")

    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    cliente = ClienteGitHub(token)
    relatorios = [
        auditar_repositorio(
            cliente, repo, args.amostra_artefatos, args.amostra_logs
        )
        for repo in (args.repositorios or REPOSITORIOS_PADRAO)
    ]
    inventario = (
        verificar_inventario_owner(cliente)
        if not args.repositorios
        else {"publicos": None, "lacunas": [], "achados": []}
    )
    achados = [a for r in relatorios for a in r.get("achados", [])]
    achados.extend(inventario["achados"])
    if args.json:
        print(json.dumps(
            {
                "repositorios": relatorios,
                "inventario_owner": inventario,
                "achados": achados,
            },
            ensure_ascii=False, indent=2,
        ))
    else:
        for relatorio in relatorios:
            print(
                f"{relatorio['repositorio']}: "
                f"visibilidade={relatorio.get('visibilidade')} "
                f"secret_scanning={relatorio.get('secret_scanning')} "
                f"artefatos={relatorio.get('artefatos')} "
                f"runs={relatorio.get('runs_total')}"
            )
            for lacuna in relatorio.get("lacunas", []):
                print(f"  lacuna: {lacuna}")
        for lacuna in inventario["lacunas"]:
            print(f"  lacuna: {lacuna}")
        for achado in achados:
            print(f"ACHADO: {achado}")
    return 1 if achados else 0


if __name__ == "__main__":
    sys.exit(main())
