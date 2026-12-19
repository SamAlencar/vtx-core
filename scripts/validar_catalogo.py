"""Valida recursos externos e metadados de maturidade da knowledge.

Uso: python scripts/validar_catalogo.py
"""
import re
import unicodedata
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OBRIGATORIOS = [
    "id", "nome", "link", "licenca", "status", "uso_agentes",
    "riscos", "responsavel", "revisado_em",
]
DOC_FIELDS = (
    "tipo", "maturidade", "proprietario", "revisado_em",
    "revisar_em_dias", "evidencia",
)
MATURIDADES = {"rascunho", "experimental", "validado", "obsoleto"}
TIPOS = {
    "processo", "politica", "guia", "referencia", "template",
    "ferramenta", "arquitetura", "relatorio",
}

CLASSES_USO = {"operacional", "desenvolvimento", "historico"}
CARGAS_USO = {"prioritaria_enxuta", "sob_demanda"}

# Revisão pelo menos anual: intervalo maior esconde revisão vencida.
REVISAR_EM_DIAS_MAXIMO = 365
DATA_CANONICA = re.compile(r"\d{4}-\d{2}-\d{2}")
# Só o índice e o roadmap da raiz são estruturais; homônimos em
# subdiretório são documentos comuns e precisam de registro.
ESTRUTURAIS = {"knowledge/INDEX.md", "knowledge/ROADMAP.md"}
EXTENSOES_DOCUMENTO = {".md", ".markdown", ".mdx", ".mdown"}
CAMPOS_DOCUMENTO = {
    "caminho", "tipo", "maturidade", "proprietario", "revisado_em",
    "revisar_em_dias", "evidencia", "referencias", "curadoria", "uso",
}
CAMPOS_USO = {"classe", "carga", "criterio", "quando", "nao_carregar_por_padrao"}
STATUS_RECURSO = {"adotado", "adotado com restrições", "em avaliação", "descartado"}
CAMPOS_CREDENCIAL = {
    "token", "secret", "senha", "password", "passwd", "credencial",
    "credential", "credentials", "api_key", "apikey", "api-key",
    "secret_key", "secretkey", "access_token", "accesstoken",
    "private_key", "privatekey", "chave_api",
}
# Forma normalizada (sem acento, caixa ou separador) do nome do campo:
# "access-token", "api key", " client_secret " e "credenciais" são o
# mesmo campo de credencial que "access_token", inclusive aninhado em
# campo opcional de recurso, onde o nome não passava pela allowlist.
CAMPOS_CREDENCIAL_NORMALIZADOS = {
    "token", "tokens", "secret", "secrets", "senha", "senhas",
    "password", "passwords", "passwd", "credencial",
    "credenciais", "credential", "credentials", "apikey",
    "xapikey", "secretkey", "accesstoken", "privatekey", "chaveapi",
    "clientsecret", "authtoken", "refreshtoken", "accesskey",
    "apitoken", "bearertoken", "sessiontoken", "privatetoken",
    "cookie", "cookies", "authorization", "segredo", "segredos",
    "secreta", "secreto",
    # Sinônimos e compostos que nomeiam o mesmo valor opaco:
    # "encryption_key", "chave_acesso", "pwd", "jwt" e "session_id"
    # escapavam porque só a lista acima era conferida.
    "pwd", "pass", "passphrase", "otp", "totp", "jwt",
    "bearer", "auth", "authheader", "authkey", "session",
    "sessionid", "chave", "chaveacesso", "chaveprivada",
    "encryptionkey", "signingkey", "masterkey", "sshkey",
    "consumerkey", "pgpkey", "gpgkey", "clientkey",
    # Revisão do lote 71: "key" sozinho, "db_pass" e
    # "access_key_id" nomeiam o mesmo valor/identificador.
    # Revisão do lote 72: plural e "_id" idem ("keys", "key_id",
    # "private_key_id", "apikey_id").
    "key", "keys", "keyid", "accesskeyid", "privatekeyid",
    "apikeyid",
    # Correção do revisor do lote 73: plural de "key" composto e
    # "key_ids"/"keys_id" nomeiam o mesmo valor/identificador.
    "keyids", "keysid", "privatekeys", "apikeys", "accesskeys",
    "clientkeys", "consumerkeys", "encryptionkeys", "signingkeys",
    "masterkeys", "sshkeys", "pgpkeys", "gpgkeys",
    # Continuação pós-gitleaks do lote 73: plural de composto com
    # "_id"/"_ids"/"_value" e "auth/session/jwt_key(s)" nomeiam o
    # mesmo valor/identificador; "public_keys"/"key_name" não.
    "authkeyid", "authkeyids", "authkeys", "sessionkey",
    "sessionkeys", "jwtkey", "jwtkeys", "privatekeyids",
    "apikeyids", "accesskeyids", "keysids", "clientkeyid",
    "clientkeyids", "clientkeysid", "consumerkeyid",
    "consumerkeyids", "signingkeyid", "signingkeyids",
    "encryptionkeyid", "encryptionkeyids", "masterkeyid",
    "masterkeyids", "sshkeyid", "sshkeyids", "pgpkeyid",
    "gpgkeyid", "keyvalue", "keysvalue", "privatekeyvalue",
    "apikeyvalue", "accesskeyvalue", "authkeysid",
    "sessionkeyid", "sessionkeyids", "jwtkeyid", "privatekeysid",
    "apikeysid", "accesskeysid",
    # Revisão pós-#751 do lote 73: composto de chave com "_code"
    # nomeia o mesmo identificador ("api_key_code"); "key_code"
    # sozinho (código de tecla) não entra.
    "apikeycode", "apikeycodes", "privatekeycode", "accesskeycode",
    "authkeycode", "sessionkeycode", "encryptionkeycode",
    "signingkeycode", "masterkeycode", "clientkeycode",
    "consumerkeycode", "sshkeycode", "pgpkeycode", "gpgkeycode",
    "jwtkeycode",
    # Lote 74: codigo de verificacao/recuperacao/seguranca,
    # PIN/OTP por id/numero/valor, CVV/CVC, numero de cartao e
    # frase de recuperacao nomeiam o mesmo valor de credencial;
    # contagem ("verification_count", "card_count") nao entra.
    "pinid", "pinids", "pinnumber", "pinvalue", "otpid",
    "authid", "authids", "mfacode", "mfacodes",
    "verificationcode", "verificationcodes",
    "recoverycode", "recoverycodes",
    "backupcode", "backupcodes",
    "securitycode", "securitycodes",
    "codigoverificacao", "codigorecuperacao",
    "codigoseguranca", "cvv", "cvc",
    "cardnumber", "creditcard", "creditcardnumber",
    "mnemonicphrase", "recoveryphrase", "seedphrase",
    "onetimecode", "onetimecodes", "authenticatorcode",
    "smscode", "emailcode",
    # Revisao do lote 74: PIN composto, chave/frase de
    # recuperacao por "key", codigo 2FA e codigo de acesso
    # nomeiam o mesmo valor; contagem com "_count" nao entra.
    "securitypin", "accesspin", "verificationpin", "mfapin",
    "backuppin", "recoverykey", "recoverykeys",
    "2facode", "2facodes", "codigoacesso",
    # Revisao pos-770 do lote 74: codigo de login/confirmacao,
    # PIN de auth/sms/cartao, two-factor e palavras-semente
    # nomeiam o mesmo valor; contagem nao entra.
    "logincode", "logincodes", "confirmcode", "confirmcodes",
    "confirmationcode", "confirmationcodes", "authpin",
    "smspin", "cardpin", "twofactorcode", "twofactorcodes",
    "seedwords", "walletseed",
    # Revisao pos-756 do lote 74: codigo de acesso em ingles,
    # mnemonic/palavras de recuperacao, frase de backup, PIN de
    # login/confirmacao/two-factor e frase-semente da carteira
    # nomeiam o mesmo valor; contagem nao entra.
    "accesscode", "accesscodes", "mnemonic", "mnemonics",
    "recoverywords", "backupphrase", "loginpin", "confirmpin",
    "confirmationpin", "twofactorpin", "walletseedphrase",
    # Revisao rodada 09:50 do lote 74: PIN de otp/totp/
    # authenticator/carteira/banco, resposta de seguranca/
    # recuperacao e passcode de login nomeiam o mesmo valor;
    # contagem nao entra.
    "otppin", "totppin", "authenticatorpin", "walletpin",
    "bankpin", "securityanswer", "recoveryanswer",
    "respostaseguranca", "respostarecuperacao", "loginpasscode",
    "accesspasscode", "securitypasscode",
    # Lote 75: resposta a pergunta de seguranca/recuperacao
    # nomeia o mesmo valor; contagem nao entra.
    "securityquestionanswer", "recoveryquestionanswer",
    "respostaperguntaseguranca", "respostaperguntarecuperacao",
}
# Parte do nome (separada por separador ou camelCase) que já nomeia a
# credencial: "session_token", "meu-token", "tokenValue" e
# "senha_usuario" são o mesmo campo, embora a forma inteira não
# estivesse na lista. Metadado de contagem ("token_count") não é
# valor de credencial e segue permitido.
PARTES_CREDENCIAL = {
    "token", "tokens", "secret", "secrets", "senha", "senhas",
    "password", "passwords", "passwd", "credencial", "credenciais",
    "credential", "credentials", "segredo", "segredos", "secreta", "secreto",
    "cookie",
    "cookies", "authorization", "pwd", "passphrase", "bearer",
    "chave", "pass", "cvv", "cvc",
}
CAMPOS_METADADO_CREDENCIAL = {
    "tokencount", "secretcount", "keycount", "passcount",
    "chavecount", "sessioncount",
    # "key_code"/"key_number" sozinhos são código/número de tecla;
    # composto ("api_key_codes", "api_key_number") é credencial.
    "keycode", "keycodes", "keycodigo", "keycodigos",
    "keynumber", "keynumbers", "keynumero", "keynumeros",
    # Chave pública, palavra-chave e chave de banco não são valor
    # de credencial; sem a exceção, a parte "chave" as recusaria.
    "publickey", "chavepublica", "palavrachave", "palavraschave",
    "chaveprimaria", "chaveestrangeira",
}
# Homóglifo cirílico/grego na palavra-chave é a mesma grafia escondida
# que a marca combinante: a detecção traduz para a letra latina.
HOMOGLIFOS = str.maketrans({
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
    "\u0441": "c", "\u0445": "x", "\u0443": "y", "\u0456": "i",
    "\u0410": "A", "\u0412": "B", "\u0415": "E", "\u041a": "K",
    "\u041c": "M", "\u041d": "H", "\u041e": "O", "\u0420": "P",
    "\u0421": "C", "\u0422": "T", "\u0425": "X",
    "\u03b1": "a", "\u03b5": "e", "\u03b9": "i", "\u03bf": "o",
    "\u03c1": "p", "\u03c4": "t", "\u03c5": "u", "\u03c7": "x",
})


def _campo_credencial(nome):
    """True se o nome do campo é de credencial, em qualquer grafia."""
    if isinstance(nome, (bytes, bytearray)):
        nome = bytes(nome).decode("utf-8", "ignore")
    if isinstance(nome, (tuple, list, set, frozenset)):
        return any(_campo_credencial(parte) for parte in nome)
    if not isinstance(nome, str):
        return False
    # Largura cheia e letra matemática são a mesma grafia do
    # nome; sem NFKC elas viravam separador e escapavam.
    nome = unicodedata.normalize("NFKC", nome)
    separado = re.sub(
        r"(?<=[a-z0-9])(?=[A-Z])", " ", nome.translate(HOMOGLIFOS)
    )
    partes = [
        "".join(
            c
            for c in unicodedata.normalize("NFKD", parte.lower())
            if c.isascii() and c.isalnum()
        )
        for parte in re.split(r"[^0-9A-Za-z\u00c0-\u00ff]+", separado)
    ]
    partes = [parte for parte in partes if parte]
    normalizado = "".join(partes)
    # Sufixo numérico não muda o campo: "token2", "key2" e
    # "session_id2" são o mesmo campo; "token_count2" continua
    # metadado de contagem, como "token_count".
    base = normalizado.rstrip("0123456789")
    if base in CAMPOS_METADADO_CREDENCIAL:
        return False
    # Sufixo "_value(s)"/"_valor(es)" não muda o campo:
    # "encryption_key_value", "session_key_value" e "key_values"
    # são o mesmo valor; "public_key_value" continua metadado.
    sem_valor = re.sub(r"(?:values?|valores?)$", "", base)
    if sem_valor in CAMPOS_METADADO_CREDENCIAL:
        return False
    # Sufixo "_code(s)"/"_codigo(s)"/"_number(s)"/"_numero(s)" idem:
    # "auth_key_codes", "api_key_codigo", "api_key_number",
    # "session_code", "auth_code", "otp_code" e "pin_code" nomeiam
    # o mesmo identificador/código; "key_code" sozinho (tecla) e
    # "public_key_code" continuam metadado, como acima.
    sem_codigo = re.sub(
        r"(?:codes?|codigos?|numbers?|numeros?)$", "", sem_valor
    )
    if sem_valor in ("pincode", "pincodes", "pincodigo", "pincodigos"):
        return True
    return (
        base in CAMPOS_CREDENCIAL_NORMALIZADOS
        or sem_valor in CAMPOS_CREDENCIAL_NORMALIZADOS
        or sem_codigo in CAMPOS_CREDENCIAL_NORMALIZADOS
    ) or any(
        parte.rstrip("0123456789") in PARTES_CREDENCIAL
        for parte in partes
    )


# Metadado é registro versionado e achado é saída de CI: segredo, dado
# pessoal ou controle em campo livre não pode passar nem ser ecoado.
PADROES_SENSIVEIS = [
    re.compile(padrao)
    for padrao in (
        r"gh[pousr]_[A-Za-z0-9]{20,}",
        r"github_pat_[A-Za-z0-9_]{20,}",
        r"sk-(?:proj-)?[A-Za-z0-9_-]{20,}",
        # Formatos conhecidos sem hífen ou de outro provedor: o
        # prefixo já nomeia o segredo, sem depender de atribuição.
        r"(?:sk|rk)_(?:live|test)_[A-Za-z0-9]{16,}",
        r"dop_v1_[A-Za-z0-9]{32,}",
        r"shp(?:at|ca|ss)_(?:(?:test|live|prod)_)?[A-Za-z0-9]{16,}",
        r"SK[0-9a-f]{32}",
        r"key-[0-9a-f]{32}",
        r"whsec_(?:(?:test|live|prod)_)?[A-Za-z0-9]{16,}",
        r"glpat-[A-Za-z0-9_-]{16,}",
        r"hf_[A-Za-z0-9]{20,}",
        r"npm_[A-Za-z0-9]{20,}",
        r"pypi-[A-Za-z0-9_-]{20,}",
        r"SG\.[A-Za-z0-9_-]{16,}\.[A-Za-z0-9_-]{16,}",
        r"ya29\.[A-Za-z0-9_-]{20,}",
        r"dckr_pat_[A-Za-z0-9_-]{16,}",
        r"xapp-[A-Za-z0-9-]{16,}",
        # Lote 76 (19/12/2026, watchdog 09:50): formato Google
        # OAuth (segredo de cliente e refresh token) e webhook
        # generico no formato /services/T.../B.../opaco, sem
        # depender de host conhecido, nomeiam o mesmo segredo.
        r"(?i)GOCSPX-[A-Za-z0-9_-]{6,}",
        r"1//0[A-Za-z0-9_-]{6,}",
        r"/services/T[A-Z0-9]{6,}/B[A-Z0-9]{6,}/"
        r"(?:[A-Za-z0-9_-]+/){0,2}[A-Za-z0-9_-]{16,}",
        # Lote 76: atribuicao em prosa com qualificador entre o
        # rotulo e o separador ("senha do usuario: ...", "token
        # de acesso: ...", "password for the account: ...") e o
        # mesmo segredo rotulado; so recusa com valor opaco misto
        # (letra e digito), prosa sem valor passa. Revisao do
        # lote 76: rotulo no plural, qualificador longo/curto/
        # com digito/hifen/apostrofo e separador seta/traco/e
        # ou valor entre parenteses/colchetes e o mesmo mecanismo.
        # Revisao watchdog 10:20: qualificador ainda mais longo,
        # comecando com digito ou ligado por _ . / - , ( ),
        # separador ; | / >> ::, valor entre chaves ou com
        # simbolo repetido, webhook com segmento extra e
        # Google ainda mais curto idem. Revisao transicao 1 PR
        # por vez: qualificador ainda mais longo, rotulo
        # passcode/codigo de acesso/private key/access key/
        # chave de api, webhook com dois segmentos extras e
        # Google ainda mais curto idem.
        r"(?i)\b(?:senhas?|passwords?|passwd|pwd|passphrases?|"
        r"tokens?|segredos?|secrets?|credencia(?:l|is)|"
        r"credentials?|api[ _-]?keys?|"
        r"chaves?[ _-](?:de[ _-])?(?:acesso|privadas?|secretas?)|"
        r"chaves?[ _-]api|access[ _-]?tokens?|"
        r"refresh[ _-]?tokens?|client[ _-]?secrets?|"
        r"passcodes?|c[o\u00f3]digos?[ _-](?:de[ _-])?acesso|"
        r"private[ _-]?keys?|access[ _-]?keys?|"
        r"chaves?[ _-]de[ _-]api)"
        r"(?:(?:\s*,\s+|\s+\(|[\s_./-]+)"
        r"(?!(?:\u00e9|e|eh|is)\b)[a-z\u00e0-\u00ff0-9]"
        r"[a-z\u00e0-\u00ff0-9'\u2019-]*){1,16}"
        r"(?:\)?\s*(?:[:=]{1,2}|[;|])\s*|"
        r"\s+(?:->|=>|>>|[/\-\u2013\u2014]|"
        r"\u00e9|e|eh|is)\s+|\s+(?=[(\[<]))"
        r"[\"'`(<\[{]*\s*[!@#$%*]*(?!(?i:vtx)-\d+\b)"
        r"(?=[A-Za-z0-9._~+/=-]*\d)(?=[A-Za-z0-9._~+/=-]*[A-Za-z])"
        r"[A-Za-z0-9._~+/=-]{6,}",
        # Lote 77 (19/12/2026, pos-merge do #838, regra da
        # vaga): follow-up nomeado do lote 76 -- sinonimo de
        # rotulo (codigo secreto, seed phrase, mnemonic, frase
        # semente/mnemonica, ssh key/chave ssh, totp sozinho,
        # cookie de sessao) e separador ~ @ # , . entre rotulo
        # e valor escapavam; mesmo valor opaco misto recusa,
        # prosa sem valor passa.
        r"(?i)\b(?:senhas?|passwords?|passwd|pwd|passphrases?|"
        r"tokens?|segredos?|secrets?|credencia(?:l|is)|"
        r"credentials?|api[ _-]?keys?|"
        r"chaves?[ _-](?:de[ _-])?(?:acesso|privadas?|secretas?)|"
        r"chaves?[ _-]api|access[ _-]?tokens?|"
        r"refresh[ _-]?tokens?|client[ _-]?secrets?|"
        r"passcodes?|c[o\u00f3]digos?[ _-](?:de[ _-])?acesso|"
        r"private[ _-]?keys?|access[ _-]?keys?|"
        r"chaves?[ _-]de[ _-]api|"
        r"c[o\u00f3]digos?[ _-]secretos?|seed[ _-]?phrases?|"
        r"mnemonics?(?:[ _-]?phrases?)?|"
        r"frases?[ _-](?:semente|mnem[o\u00f4]nica)|"
        r"ssh[ _-]?keys?|chaves?[ _-]ssh|totp|"
        r"cookies?[ _-]de[ _-](?:sess[a\u00e3]o|"
        r"autentica[\u00e7c][a\u00e3]o)|"
        # Revisao independente do lote 77: sinonimo proximo
        # (recovery/backup phrase, seed words, codigo reserva),
        # qualificador alem de tres palavras, virgula/ponto sem
        # espaco antes e separador restante ; - / ! ? * + % $
        # ^ & \\ _ ou valor entre parenteses/colchetes/chaves
        # escapavam do mesmo mecanismo; fechados aqui, prosa
        # sem valor opaco misto segue passando.
        r"(?:recovery|backup)[ _-]?phrases?|"
        r"seed[ _-]?words?|"
        r"c[o\u00f3]digos?[ _-]reserva|"
        # Follow-up do lote 77 (correcao preparada na revisao
        # do PR #841, estado das frentes 15:37, nao empurrada
        # antes do merge): sinonimo proximo restante (pass
        # phrase, chave de recuperacao/mestra, master key,
        # verification phrase, mnemonico, frase de
        # recuperacao, palavras semente, seed sozinho) e
        # separador restante > travessao/meio-traco/bullet/
        # ponto medio/aspas angulares ou valor entre aspas
        # direto apos o rotulo escapavam do mesmo mecanismo;
        # fechados aqui, prosa sem valor opaco misto passa.
        r"pass[ _-]?phrases?|"
        r"chaves?[ _-]de[ _-]recupera[\u00e7c][a\u00e3]o|"
        r"chaves?[ _-]mestras?|mestras?|"
        r"master[ _-]?keys?|"
        r"verification[ _-]?phrases?|"
        r"mnem[o\u00f4]nicos?|"
        r"frases?[ _-]de[ _-]recupera[\u00e7c][a\u00e3]o|"
        r"palavras?[ _-]semente|seed)"
        r"(?:(?:[ \t]+(?!(?:\u00e9|e|eh|is)\b)"
        r"[a-z\u00e0-\u00ff0-9][a-z\u00e0-\u00ff0-9'-]*){0,3}?"
        r"(?:\s*[:=~@#;,|.!?*+%$^&\\\\>"
        r"\u2014\u2013\u2022\u00b7\u00ab\u00bb]\s*|"
        r"\s+[-/_]\s+|\s+(?=[(<\[{\"\'\u00ab]))|"
        r"(?:[ \t]+(?!(?:\u00e9|e|eh|is)\b)"
        r"[a-z\u00e0-\u00ff0-9][a-z\u00e0-\u00ff0-9'-]*){4,16}?"
        r"(?:\s*[:=~@#;|>\u2014\u2013\u2022\u00b7"
        r"\u00ab\u00bb]\s*|\s+(?=[(<\[{\"\'\u00ab])))"
        r"[\"\'`(<\[{\u00ab*\s*[!@#$%*]*(?!(?i:vtx)-\d+\b)"
        r"(?=[A-Za-z0-9._~+/=-]*\d)(?=[A-Za-z0-9._~+/=-]*[A-Za-z])"
        r"[A-Za-z0-9._~+/=-]{6,}",
        # Lote 74: formato conhecido de outro provedor, sem
        # atribuicao, e o mesmo segredo rotulado pelo prefixo.
        r"sbp_[A-Za-z0-9]{20,}",
        r"sb_secret_[A-Za-z0-9_-]{16,}",
        r"gsk_[A-Za-z0-9]{20,}",
        r"xai-[A-Za-z0-9_-]{20,}",
        r"r8_[A-Za-z0-9]{20,}",
        r"pplx-[A-Za-z0-9_-]{20,}",
        r"(?:AKIA|ASIA)[0-9A-Z]{16}",
        r"AIza[0-9A-Za-z_-]{20,}",
        r"xox[baprse]-[A-Za-z0-9-]{10,}",
        r"eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}",
        r"(?i)-----BEGIN [A-Z ]*PRIVATE KEY(?: BLOCK)?-----",
        r"(?i)\b(?:bearer|basic)(?:\s+|\s*[:=]\s*)"
        r"[A-Za-z0-9._~+/=-]{8,}",
        r"(?i)\bauthorization\s*:\s*token\s+[A-Za-z0-9._~+/=-]{8,}",
        # Authorization com valor opaco, sem bearer/basic/token.
        r"(?i)\bauthorization\s*[:=]\s*[\"']?"
        r"[A-Za-z0-9._~+/=-]{12,}",
        # Lote 74: esquema ApiKey e o mesmo Authorization opaco;
        # codigo de verificacao/recuperacao/seguranca/MFA/PIN/OTP
        # rotulado com valor numerico ou opaco misto longo idem
        # (prosa sem digito ou valor curto de etapa passa), CVV/CVC
        # rotulado e numero de cartao rotulado idem (placeholder
        # sem digito passa).
        r"(?i)\bauthorization\s*:\s*(?:api[_-]?key)\s+"
        r"[A-Za-z0-9._~+/=-]{8,}",
        r"(?i)\b(?:verification|recovery|backup|security|mfa|access|auth|two[ _-]?factor|"
        r"pin|otp|totp|authenticator|one[ _-]?time|sms|email|2fa|login|confirm(?:ation)?)"
        r"[ _-]?codes?\s*[:=]\s*[\[({\"'`]?\s*"
        r"(?:\d{4,8}|(?=[A-Za-z0-9._~+/=-]*\d)"
        r"(?=[A-Za-z0-9._~+/=-]*[A-Za-z])"
        r"[A-Za-z0-9._~+/=-]{8,})\b",
        r"(?i)\b(?:cvv|cvc)2?\s*[:=]\s*[\"']?\d{3,4}\b",
        r"(?i)\bpasscode\s*[:=]\s*[\"']?\d{4,8}\b",
        r"(?i)\b(?:card|credit[_-]?card)[_-]?number\s*[:=]\s*"
        r"(?:\d[ .-]?){11,18}\d\b",
        # Continuacao do lote 74: rotulo espacado em portugues,
        # CVV2/CVC2 e frase de recuperacao entre aspas sao o
        # mesmo valor rotulado; prosa sem aspas/digito passa.
        r"(?i)\bc[o\u00f3]digo\s+de\s+(?:acesso|verifica[c\u00e7][a\u00e3]o|"
        r"recupera[c\u00e7][a\u00e3]o|seguran[c\u00e7]a|confirma[c\u00e7][a\u00e3]o)\s*[:=]\s*"
        r"(?:\d{4,8}|(?=[A-Za-z0-9._~+/=-]*\d)"
        r"(?=[A-Za-z0-9._~+/=-]*[A-Za-z])"
        r"[A-Za-z0-9._~+/=-]{8,})\b",
        r"(?i)\b(?:cvv|cvc)2\s*[:=]\s*\d{3,4}\b",
        r"(?i)\b(?:(?:seed|recovery|mnemonic|backup)[ _-](?:phrase|words)|"
        r"frase\s+de\s+recupera[c\u00e7][a\u00e3]o)\s*[:=]\s*"
        r"[\"'][a-z]+(?:\s+[a-z]+){2,}[\"']",
        # Revisao do lote 74: PIN composto rotulado e o mesmo
        # valor numerico; prosa sem digito passa.
        r"(?i)\b(?:security|access|verification|mfa|backup|otp|totp|"
        r"authenticator|wallet|bank)"
        r"[ _-]?pin\s*[:=]\s*[\"']?\d{4,8}\b",
        # Revisao rodada 09:50: passcode composto, resposta de
        # seguranca/recuperacao entre aspas, codigo MFA/TOTP/2FA
        # em portugues e PIN de acesso/seguranca/login idem;
        # prosa sem valor/aspas passa.
        r"(?i)\b(?:login|access|security)[ _-]?passcode\s*[:=]\s*"
        r"[\"']?\d{4,8}\b",
        r"(?i)\b(?:security|recovery)[ _-]answer\s*[:=]\s*"
        r"[\"'][a-z]+(?:\s+[a-z]+)+[\"']",
        # Lote 75: resposta de seguranca/recuperacao sem aspas,
        # em prosa ou atribuicao, e o mesmo valor; prosa sem
        # valor (documentada/pendente/obrigatoria/campo) passa.
        r"(?i)\b(?:(?:security|recovery)(?:[ _\-./]?question)?"
        r"[ _\-./]?answer|answer\s+(?:to|for)\s+(?:the\s+)?"
        r"(?:security|recovery)\s+question|resposta\s+"
        r"(?:de|da\s+pergunta\s+de|a\s+pergunta\s+de|para\s+(?:a\s+)?pergunta\s+de)\s+"
        r"(?:seguranca|recuperacao)|resposta[ _\-./]"
        r"(?:seguranca|recuperacao)|resposta\s+"
        r"(?:seguranca|recuperacao))"
        # Redespacho lote 75: outro separador entre rotulo e
        # valor (seta, barra, ponto e virgula, virgula, hifen,
        # parenteses/colchetes, "is:" ou nenhum) e o mesmo
        # valor sem aspas; prosa sem valor abaixo passa.
        # Revisao 12:35: separador repetido ou com cerquilha/
        # Revisao 13:50: barra invertida, aspa simples, aspas
        # angulares e travessao/meia-risca idem; prosa sem
        # valor abaixo passa.
        # arroba/mais/sublinhado e valor entre angulos idem.
        # Revisao 14:20: circunflexo/interrogacao/exclamacao/
        # comercial/porcento/cifrao/aspas duplas idem.
        r"(?:\s*(?:->|=>|>>|>|\.{2,}|'(?![sS]\b)|[:=|;,/\-\[({~*#@+_\\\u2013\u2014\u00ab\u00bb^?!&%$\u00b0\u00a7\u00b6\u2020\u2010\u2011\u2012\u2015\u2212\u00a1\u00bf\u2030\u2032`\"]+|\bis\b\s*:?|\beh\b|\be\b)"
        r"\s*[\[(<\{\"'`]?\s*|\s+)"
        r"(?!(?:documentad[ao]s?|obrigatori[ao]s?|pendentes?|"
        r"configurad[ao]s?|registrad[ao]s?|definid[ao]s?|"
        r"documented|required|mandatory|pending|configured|"
        r"campo|field|pergunta|question|valor|value|etapa|"
        r"procedimento|procedure|deve|devem|precisa|precisam|"
        r"sera|foi|foram|esta|estao|nao|nunca|sempre|guardad[ao]s?|"
        r"armazenad[ao]s?|must|should|will|stored|kept|count|"
        r"contagem|total|quantidade|policy|politica|regra|fluxo|"
        r"processo|protegid[ao]s?|criptografad[ao]s?|mascarad[ao]s?|"
        r"ocult[ao]s?|ausentes?|inexistentes?|nul[ao]s?|vazi[ao]s?|"
        r"cadastrad[ao]s?|informad[ao]s?|preenchid[ao]s?|"
        r"exigid[ao]s?|solicitad[ao]s?|validad[ao]s?|"
        r"verificad[ao]s?|um|uma|o|a|the|an|is|eh|e)\b)"
        # Revisao lote 75: valor com mais palavras ou digito e o
        # mesmo valor sem aspas; redespacho: valor partido por
        # hifen/sublinhado/ponto/barra/arroba ou mais longo idem,
        # prosa sem valor acima passa.
        r"[a-z0-9]+(?:[ \t_\-./!@+~][a-z0-9]+){0,11}\b",
        r"(?i)\bc[o\u00f3]digo\s+(?:mfa|totp|2fa|otp)\s*[:=]\s*"
        r"(?:\d{4,8}|(?=[A-Za-z0-9._~+/=-]*\d)"
        r"(?=[A-Za-z0-9._~+/=-]*[A-Za-z])"
        r"[A-Za-z0-9._~+/=-]{8,})\b",
        r"(?i)\bpin\s+de\s+(?:acesso|seguran[c\u00e7]a|login|"
        r"confirma[c\u00e7][a\u00e3]o)\s*[:=]\s*[\"']?\d{4,8}\b",
        # Atribuição em grafia JSON/YAML com chave entre aspas ou
        # seta é o mesmo segredo rotulado que a forma com igual.
        # Prefixo/sufixo no nome ("session_token", "token_value"),
        # chave em crase e separador seta/barra idem; sufixo de
        # contagem é metadado, não valor.
        r"(?i)\b(?:[a-z0-9]+[_-])?(?:token|secret|senha|password|pwd|passphrase|jwt|"
        r"passwd|segredo|cookie|api[_-]?key|chave[_-]?api|"
        r"client[_-]?secret|access[_-]?key|secret[_-]?key|"
        r"access[_-]?token|auth[_-]?token|refresh[_-]?token|"
        r"private[_-]?key)s?(?:[_-](?!count\b)[a-z0-9]+)?"
        r"[\"'`]?\s*(?::=|=>|->|[:=|])\s*[\"'`(\[]*\s*[\"'`]?"
        r"(?![<{*$])[A-Za-z0-9._~+/=-]{4,}",
        # Valor entre chaves/colchetes/ângulos com opaco misto é
        # o mesmo segredo ("{[valor]}", "<valor>"); placeholder
        # de template sem dígito ("{senha}", "<senha>") passa.
        r"(?i)\b(?:token|secret|senha|password|passwd|segredo|"
        r"api[_-]?key|access[_-]?token|private[_-]?key)"
        r"[\"'`]?\s*(?::=|=>|->|[:=|])\s*[{<]+\s*[\[({<\"'`]*\s*"
        r"(?=[A-Za-z0-9._~+/=-]*\d)(?=[A-Za-z0-9._~+/=-]*[A-Za-z])"
        r"[A-Za-z0-9._~+/=-]{8,}",
        r"(?i)\b[a-z]*(?:Token|Secret|Password|Passwd)s?"
        r"(?!Count\b)[\"'`]?\s*(?::=|=>|->|[:=|])\s*[\"'`]?"
        r"(?![<{*$])[A-Za-z0-9._~+/=-]{4,}",
        r"(?i)\b(?:secretKey|accessToken|authToken|refreshToken|"
        r"privateKey|apiKey)s?[\"'`]?\s*(?::=|=>|->|[:=|])\s*"
        r"[\"'`]?(?![<{*$])[A-Za-z0-9._~+/=-]{4,}",
        # "auth"/"chave"/"pass" só com valor opaco misto (letra e
        # dígito): "auth: obrigatorio" e "chave: primaria" são
        # metadado legítimo e passam. PIN/OTP é o código numérico.
        r"(?i)\b(?:auth|pass|chave(?:[_-]?(?:acesso|privada|secreta))?)"
        r"[\"'`]?\s*(?::=|=>|->|[:=|])\s*[\"'`]?"
        r"(?=[A-Za-z0-9._~+/=-]*\d)(?=[A-Za-z0-9._~+/=-]*[A-Za-z])"
        r"[A-Za-z0-9._~+/=-]{6,}",
        # Sinônimo composto de chave e "session" só com valor
        # opaco misto longo: "encryption_key: algoritmo" e
        # "session: ativa" são metadado legítimo e passam.
        r"(?i)\b(?:(?:encryption|signing|master|ssh|auth|client|"
        r"consumer|pgp|gpg|session|jwt)[_-]?keys?"
        r"(?:[_-](?:codes?|codigos?|ids?|values?|numbers?|"
        r"numeros?))?|session(?:[_-](?:code|codigo))?)"
        r"[\"'`]?\s*(?::=|=>|->|[:=|])\s*[\"'`(\[]*\s*[\"'`]?"
        r"(?=[A-Za-z0-9._~+/=-]*\d)(?=[A-Za-z0-9._~+/=-]*[A-Za-z])"
        r"[A-Za-z0-9._~+/=-]{8,}",
        # PIN/OTP agrupado em pares/trios ou com ponto é o mesmo
        # código, e OTP sem separador idem; "pin" sem separador
        # é pinagem de versão/commit no catálogo e passa, como
        # versão fixada ("pin 1.2.3", grupos de um dígito).
        r"(?i)(?:\bpin\s*[:=]\s*|\b(?:otp|totp)(?:\s*[:=]\s*|\s+))"
        r"[\[({\"'`]?\s*"
        r"(?:\d{4,8}|\d{2,4}[- .]\d{2,4}(?:[- .]\d{2,4})?)\b",
        # Token sem separador de atribuição, com valor opaco longo
        # misto ou entre parênteses; prosa sobre token no cofre,
        # sem dígito no valor, passa.
        r"(?i)\b(?:token|secret|senha|password)\s+"
        r"(?=[A-Za-z0-9._~+/=-]*\d)(?=[A-Za-z0-9._~+/=-]*[A-Za-z])"
        r"[A-Za-z0-9._~+/=-]{12,}",
        r"(?i)\b(?:token|secret|senha|password)\s+(?:e|eh|is)\s+"
        r"(?=[A-Za-z0-9._~+/=-]*\d)(?=[A-Za-z0-9._~+/=-]*[A-Za-z])"
        r"[A-Za-z0-9._~+/=-]{8,}",
        r"(?i)\b(?:token|secret|senha|password)\s*\(\s*"
        r"[A-Za-z0-9._~+/=-]{8,}\s*\)",
        # Segredo em query/fragmento com nome genérico e webhook
        # genérico com segmento opaco misto no caminho.
        r"(?i)[?&](?:key|signature|sig|auth|access)="
        r"[A-Za-z0-9._~+/=-]{8,}",
        # Lote 74: codigo de autorizacao opaco misto longo em
        # query e o mesmo segredo em transito; codigo curto ou
        # promocional sem mistura longa passa.
        r"(?i)[?&](?:code|otp|pin|totp|mfa|auth_code|"
        r"verification_code|recovery_code|security_code|"
        r"backup_code|passcode|login_code|confirm_code|access_code|two_factor_code|authcode)="
        r"(?=[A-Za-z0-9._~+/=-]*\d)"
        r"(?=[A-Za-z0-9._~+/=-]*[A-Za-z])"
        r"[A-Za-z0-9._~+/=-]{16,}",
        # Revisao rodada 09:50: codigo numerico de PIN/MFA/OTP/
        # TOTP/passcode em query e o mesmo segredo em transito;
        # valor curto de etapa (menos de 4 digitos) passa.
        r"(?i)[?&](?:pin|mfa|otp|totp|passcode)=\d{4,8}(?![0-9A-Za-z])",
        # Segmento intermediário antes do opaco ("webhook/v1/...",
        # "webhook/beta/...", quantos forem) não muda o webhook com
        # segredo no caminho; sem opaco misto, configuração passa.
        r"(?i)/(?:webhooks?|hooks?)/"
        r"(?:[A-Za-z0-9][A-Za-z0-9_-]*/)*"
        r"(?=[A-Za-z0-9_-]*\d)(?=[A-Za-z0-9_-]*[A-Za-z])"
        r"[A-Za-z0-9_-]{16,}",
        # Lote 74: segmento opaco partido por ponto, com as duas
        # partes mistas, e o mesmo segredo no caminho; slug de
        # configuracao com versao ("assinatura.v2") passa.
        r"(?i)/(?:webhooks?|hooks?)/"
        r"(?:[A-Za-z0-9][A-Za-z0-9_-]*/)*"
        r"(?=[A-Za-z0-9_-]*\d)(?=[A-Za-z0-9_-]*[A-Za-z])"
        r"[A-Za-z0-9_-]{6,}[.~+]"
        r"(?=[A-Za-z0-9_-]*\d)(?=[A-Za-z0-9_-]*[A-Za-z])"
        r"[A-Za-z0-9_-]{6,}",
        # Telefone brasileiro formatado é dado pessoal: DDD entre
        # parênteses ou código do país, com hífen/espaço.
        r"(?:\+55[\s.-]?)?\(\d{2}\)\s*\d{4,5}[-.\s]\d{4}\b",
        r"\+55\s*\d{2}\s*9?\d{4}[-.\s]\d{4}\b",
        # Formatado sem "+" ou com "00"/parênteses no código do
        # país é o mesmo telefone.
        r"(?:\(\+55\)|0055|(?<!\d)55)[\s.-]?\(?\d{2}\)?\s*"
        r"9?\d{4}[-.\s]\d{4}\b",
        # Contínuo com código do país ou DDD entre parênteses é o
        # mesmo telefone, sem hífen/espaço para separar.
        r"(?:\+55|0055|(?<!\d)55)\d{2}9\d{8}\b",
        # Fixo contínuo com código do país idem, inclusive sem
        # "+" ou com prefixo internacional "00".
        r"(?:\+55|0055|(?<!\d)55)\d{2}[2-9]\d{7}\b",
        # Celular com o 9 separado do restante é o mesmo telefone.
        r"(?:\(\+55\)|\+55|0055|(?<!\d)55)[\s.-]?\(?\d{2}\)?\s*"
        r"9[\s.-]\d{4}[-.\s]\d{4}\b",
        r"\(\d{2}\)\s*9[\s.-]\d{4}[-.\s]\d{4}\b",
        r"\(\d{2}\)\s*9?\d{4}-?\d{4}\b",
        # Lote 74: DDD formatado sem parenteses nem codigo do
        # pais e o mesmo telefone brasileiro.
        r"(?<!\d)\d{2}[ .-]9\d{4}[-. ]\d{4}\b",
        r"(?<!\d)\d{2}[ .-][2-9]\d{3}[-. ]\d{4}\b",
        # Lote 75: continuo so com DDD valido (celular 9 ou fixo
        # 2-5) e o mesmo telefone; contagem/epoch/versao e DDD
        # invalido passam. Assinante continuo apos o DDD ou
        # partido so no ultimo grupo idem.
        r"(?<!\d)(?:1[1-9]|2[12478]|3[1-578]|4[1-9]|5[1345]|"
        r"6[1-9]|7[134579]|8[1-9]|9[1-9])(?:9\d{8}|[2-5]\d{7})(?!\d)",
        r"(?<!\d)(?:1[1-9]|2[12478]|3[1-578]|4[1-9]|5[1345]|"
        r"6[1-9]|7[134579]|8[1-9]|9[1-9])[ .-](?:9\d{8}|[2-5]\d{7})(?!\d)",
        r"(?<!\d)(?:1[1-9]|2[12478]|3[1-578]|4[1-9]|5[1345]|"
        r"6[1-9]|7[134579]|8[1-9]|9[1-9])(?:9\d{4}|[2-5]\d{3})[-. ]\d{4}\b",
        r"(?<!\d)(?:1[1-9]|2[12478]|3[1-578]|4[1-9]|5[1345]|"
        r"6[1-9]|7[134579]|8[1-9]|9[1-9])9[ .-]\d{4}[-. ]\d{4}\b",
        # Revisao lote 75: 9 separado apos DDD espacado/pontuado
        # idem, inclusive assinante continuo.
        r"(?<!\d)(?:1[1-9]|2[12478]|3[1-578]|4[1-9]|5[1345]|"
        r"6[1-9]|7[134579]|8[1-9]|9[1-9])[ .-]9[ .-]"
        r"(?:\d{4}[-. ]\d{4}|\d{8})(?!\d)",
        # Redespacho lote 75: outro separador apos o DDD
        # (barra, sublinhado, dois-pontos, virgula, ponto e
        # virgula, barra vertical, til, asterisco, cerquilha,
        # mais, igual) e assinante partido de outro modo
        # (um corte em qualquer posicao, canonico ou digito a
        # digito) sao o mesmo telefone; DDD valido e o portao
        # no continuo/partido, data/hora/versao com mais
        # grupos e DDD invalido continuo passam. Com
        # separador apos o DDD e assinante canonico, qualquer
        # DDD idem (precedente do lote 74).
        r"(?<!\d)(?:1[1-9]|2[12478]|3[1-578]|4[1-9]|5[1345]|6[1-9]|7[13457"
        r"9]|8[1-9]|9[1-9])[ ./\-_:;,|~*#+=]??(?:9\d{8}|[2-5]\d{7}|9\d{0}["
        r" ./\-_:;,|~*#+=]\d{8}|9\d{1}[ ./\-_:;,|~*#+=]\d{7}|9\d{2}[ ./\-_"
        r":;,|~*#+=]\d{6}|9\d{3}[ ./\-_:;,|~*#+=]\d{5}|9\d{4}[ ./\-_:;,|~*"
        r"#+=]\d{4}|9\d{5}[ ./\-_:;,|~*#+=]\d{3}|9\d{6}[ ./\-_:;,|~*#+=]\d"
        r"{2}|9\d{7}[ ./\-_:;,|~*#+=]\d{1}|[2-5]\d{0}[ ./\-_:;,|~*#+=]\d{7"
        r"}|[2-5]\d{1}[ ./\-_:;,|~*#+=]\d{6}|[2-5]\d{2}[ ./\-_:;,|~*#+=]\d"
        r"{5}|[2-5]\d{3}[ ./\-_:;,|~*#+=]\d{4}|[2-5]\d{4}[ ./\-_:;,|~*#+=]"
        r"\d{3}|[2-5]\d{5}[ ./\-_:;,|~*#+=]\d{2}|[2-5]\d{6}[ ./\-_:;,|~*#+"
        r"=]\d{1}|9[ ./\-_:;,|~*#+=]\d{4}[ ./\-_:;,|~*#+=]\d{4}|9[ ./\-_:;"
        r",|~*#+=](?:\d[ ./\-_:;,|~*#+=]){7}\d|[2-5][ ./\-_:;,|~*#+=](?:\d"
        r"[ ./\-_:;,|~*#+=]){6}\d)(?!\d|[ ./\-_:;,|~*#+=]\d)",
        r"(?<!\d)\d{2}[ ./\-_:;,|~*#+=](?:9\d{4}|[2-5]\d{3})[ ./\-_:;,|~*#"
        r"+=]\d{4}(?!\d|[ ./\-_:;,|~*#+=]\d)",
        r"(?:\(\+55\)|\+55|0055|(?<!\d)55)[ ./\-_:;,|~*#+=]??\(?\d{2}\)?[ "
        r"./\-_:;,|~*#+=]??(?:9\d{8}|[2-5]\d{7}|9\d{0}[ ./\-_:;,|~*#+=]\d{"
        r"8}|9\d{1}[ ./\-_:;,|~*#+=]\d{7}|9\d{2}[ ./\-_:;,|~*#+=]\d{6}|9\d"
        r"{3}[ ./\-_:;,|~*#+=]\d{5}|9\d{4}[ ./\-_:;,|~*#+=]\d{4}|9\d{5}[ ."
        r"/\-_:;,|~*#+=]\d{3}|9\d{6}[ ./\-_:;,|~*#+=]\d{2}|9\d{7}[ ./\-_:;"
        r",|~*#+=]\d{1}|[2-5]\d{0}[ ./\-_:;,|~*#+=]\d{7}|[2-5]\d{1}[ ./\-_"
        r":;,|~*#+=]\d{6}|[2-5]\d{2}[ ./\-_:;,|~*#+=]\d{5}|[2-5]\d{3}[ ./"
        r"\-_:;,|~*#+=]\d{4}|[2-5]\d{4}[ ./\-_:;,|~*#+=]\d{3}|[2-5]\d{5}[ "
        r"./\-_:;,|~*#+=]\d{2}|[2-5]\d{6}[ ./\-_:;,|~*#+=]\d{1}|9[ ./\-_:;"
        r",|~*#+=]\d{4}[ ./\-_:;,|~*#+=]\d{4}|9[ ./\-_:;,|~*#+=](?:\d[ ./"
        r"\-_:;,|~*#+=]){7}\d|[2-5][ ./\-_:;,|~*#+=](?:\d[ ./\-_:;,|~*#+=]"
        r"){6}\d)(?!\d|[ ./\-_:;,|~*#+=]\d)",
        r"\(\d{2}\)[ ./\-_:;,|~*#+=](?:9\d{8}|[2-5]\d{7}|9\d{0}[ ./\-_:;,|"
        r"~*#+=]\d{8}|9\d{1}[ ./\-_:;,|~*#+=]\d{7}|9\d{2}[ ./\-_:;,|~*#+=]"
        r"\d{6}|9\d{3}[ ./\-_:;,|~*#+=]\d{5}|9\d{4}[ ./\-_:;,|~*#+=]\d{4}|"
        r"9\d{5}[ ./\-_:;,|~*#+=]\d{3}|9\d{6}[ ./\-_:;,|~*#+=]\d{2}|9\d{7}"
        r"[ ./\-_:;,|~*#+=]\d{1}|[2-5]\d{0}[ ./\-_:;,|~*#+=]\d{7}|[2-5]\d{"
        r"1}[ ./\-_:;,|~*#+=]\d{6}|[2-5]\d{2}[ ./\-_:;,|~*#+=]\d{5}|[2-5]"
        r"\d{3}[ ./\-_:;,|~*#+=]\d{4}|[2-5]\d{4}[ ./\-_:;,|~*#+=]\d{3}|[2-"
        r"5]\d{5}[ ./\-_:;,|~*#+=]\d{2}|[2-5]\d{6}[ ./\-_:;,|~*#+=]\d{1}|9"
        r"[ ./\-_:;,|~*#+=]\d{4}[ ./\-_:;,|~*#+=]\d{4}|9[ ./\-_:;,|~*#+=]("
        r"?:\d[ ./\-_:;,|~*#+=]){7}\d|[2-5][ ./\-_:;,|~*#+=](?:\d[ ./\-_:;"
        r",|~*#+=]){6}\d)(?!\d|[ ./\-_:;,|~*#+=]\d)",
        # Revisao 12:05 lote 75: separador espacado apos o DDD
        # ou no assinante, e espaco duplo apos o DDD, sao o
        # mesmo telefone; DDD valido no continuo e assinante
        # canonico com separador sao o portao, data/hora/
        # versao e DDD invalido continuo passam.
        r"(?<!\d)(?:1[1-9]|2[12478]|3[1-578]|4[1-9]|5[1345]|"
        r"6[1-9]|7[134579]|8[1-9]|9[1-9])"
        r"(?:[ \t]*[./\-_:;,|~*#+=][ \t]*|[ \t]{2,})"
        r"(?:9\d{8}|[2-5]\d{7}|9\d{4}[ \t]*[./\-_:;,|~*#+=]"
        r"[ \t]*\d{4}|[2-5]\d{3}[ \t]*[./\-_:;,|~*#+=][ \t]*"
        r"\d{4}|9\d{4}[ \t]\d{4}|[2-5]\d{3}[ \t]\d{4})(?!\d)",
        r"(?<!\d)\d{2}[ \t]*[./\-_:;,|~*#+=][ \t]*"
        r"(?:9\d{4}|[2-5]\d{3})[ \t]*[./\-_:;,|~*#+=][ \t]*"
        r"\d{4}(?!\d)",
        r"(?:\(\+55\)|\+55|0055|(?<!\d)55)[ \t]*"
        r"[./\-_:;,|~*#+=]?[ \t]*\(?\d{2}\)?[ \t]*"
        r"[./\-_:;,|~*#+=][ \t]*"
        r"(?:9\d{8}|[2-5]\d{7}|9\d{4}[ \t]*[./\-_:;,|~*#+=]"
        r"[ \t]*\d{4}|[2-5]\d{3}[ \t]*[./\-_:;,|~*#+=][ \t]*"
        r"\d{4})(?!\d)",
        r"\(\d{2}\)[ \t]*[./\-_:;,|~*#+=][ \t]*"
        r"(?:9\d{8}|[2-5]\d{7}|9\d{4}[ \t]*[./\-_:;,|~*#+=]"
        r"[ \t]*\d{4}|[2-5]\d{3}[ \t]*[./\-_:;,|~*#+=][ \t]*"
        r"\d{4})(?!\d)",
        r"(?<!\d)(?:1[1-9]|2[12478]|3[1-578]|4[1-9]|5[1345]|"
        r"6[1-9]|7[134579]|8[1-9]|9[1-9])[ \t]"
        r"(?:9\d{4}|[2-5]\d{3})[ \t]*[./\-_:;,|~*#+=][ \t]*"
        r"\d{4}(?!\d)",
        # Revisao 12:35 lote 75: separador repetido (colado ou
        # espacado) apos o DDD ou no assinante, DDD entre
        # parenteses espacados e assinante entre parenteses/
        # colchetes sao o mesmo telefone; DDD valido no
        # continuo e assinante canonico sao o portao, data/
        # hora/versao e DDD invalido continuo passam.
        r"(?<!\d)(?:1[1-9]|2[12478]|3[1-578]|4[1-9]|5[1345]|"
        r"6[1-9]|7[134579]|8[1-9]|9[1-9])"
        r"(?:[ \t]*[./\-_:;,|~*#+=][ \t]*){2,}"
        r"(?:9\d{8}|[2-5]\d{7}|9\d{4}(?:[ \t]*[./\-_:;,|~*#+=]"
        r"[ \t]*){1,}\d{4}|[2-5]\d{3}(?:[ \t]*[./\-_:;,|~*#+=]"
        r"[ \t]*){1,}\d{4})(?!\d)",
        r"(?<!\d)(?:1[1-9]|2[12478]|3[1-578]|4[1-9]|5[1345]|"
        r"6[1-9]|7[134579]|8[1-9]|9[1-9])"
        r"(?:[ \t]|(?:[ \t]*[./\-_:;,|~*#+=][ \t]*){1,})"
        r"(?:9\d{4}|[2-5]\d{3})(?:[ \t]*[./\-_:;,|~*#+=][ \t]*){2,}"
        r"\d{4}(?!\d)",
        r"\(\s*\d{2}\s*\)[ \t]*(?:[./\-_:;,|~*#+=][ \t]*)?"
        r"(?:9\d{8}|[2-5]\d{7}|9\d{4}[ \t]*[./\-_:;,|~*#+=]"
        r"[ \t]*\d{4}|[2-5]\d{3}[ \t]*[./\-_:;,|~*#+=][ \t]*"
        r"\d{4})(?!\d)",
        r"(?<!\d)(?:1[1-9]|2[12478]|3[1-578]|4[1-9]|5[1345]|"
        r"6[1-9]|7[134579]|8[1-9]|9[1-9])[ \t]*"
        r"(?:[./\-_:;,|~*#+=][ \t]*)?[\[({](?:9\d{4}|[2-5]\d{3})"
        r"[\])}][ \t]*(?:[./\-_:;,|~*#+=][ \t]*)?\d{4}(?!\d)",
        # Revisao 13:50 lote 75: DDD entre colchetes/chaves e
        # separador tipografico (travessao, meia-risca, ponto
        # medio) apos o DDD ou no assinante sao o mesmo
        # telefone; DDD valido no continuo e assinante
        # canonico sao o portao, data/versao passam.
        r"[\[{]\s*\d{2}\s*[\]}][ \t]*(?:[./\-_:;,|~*#+=][ \t]*)?"
        r"(?:9\d{8}|[2-5]\d{7}|9\d{4}[ \t]*[./\-_:;,|~*#+=]"
        r"[ \t]*\d{4}|[2-5]\d{3}[ \t]*[./\-_:;,|~*#+=][ \t]*"
        r"\d{4})(?!\d)",
        r"(?<!\d)(?:1[1-9]|2[12478]|3[1-578]|4[1-9]|5[1345]|"
        r"6[1-9]|7[134579]|8[1-9]|9[1-9])"
        r"(?:[\u2013\u2014\u00b7](?:9\d{8}|[2-5]\d{7}|"
        r"9\d{4}[\u2013\u2014\u00b7\-]\d{4}|"
        r"[2-5]\d{3}[\u2013\u2014\u00b7\-]\d{4})|"
        r"[ \t](?:9\d{4}|[2-5]\d{3})[\u2013\u2014\u00b7]\d{4})"
        r"(?!\d)",
        # Revisao 14:20 lote 75: DDD entre angulos, assinante
        # entre angulos e outro separador (barra invertida,
        # circunflexo, interrogacao, exclamacao, comercial,
        # porcento, cifrao, aspas, hifen tipografico, marcador)
        # apos o DDD ou no assinante sao o mesmo telefone; DDD
        # valido no continuo e assinante canonico sao o portao,
        # data/versao/placar passam.
        r"<\s*\d{2}\s*>[ \t]*(?:[./\-_:;,|~*#+=][ \t]*)?"
        r"(?:9\d{8}|[2-5]\d{7}|9\d{4}[ \t]*[./\-_:;,|~*#+=]"
        r"[ \t]*\d{4}|[2-5]\d{3}[ \t]*[./\-_:;,|~*#+=][ \t]*"
        r"\d{4})(?!\d)",
        r"(?<!\d)(?:1[1-9]|2[12478]|3[1-578]|4[1-9]|5[1345]|"
        r"6[1-9]|7[134579]|8[1-9]|9[1-9])[ \t]*"
        r"(?:[./\-_:;,|~*#+=][ \t]*)?<(?:9\d{4}|[2-5]\d{3})"
        r">[ \t]*(?:[./\-_:;,|~*#+=][ \t]*)?\d{4}(?!\d)",
        r"(?<!\d)(?:1[1-9]|2[12478]|3[1-578]|4[1-9]|5[1345]|"
        r"6[1-9]|7[134579]|8[1-9]|9[1-9])"
        r"(?:[\\^?!&%$'\"\u2010\u2022](?:9\d{8}|[2-5]\d{7}|"
        r"9\d{4}[\\^?!&%$'\"\u2010\u2022\-]\d{4}|"
        r"[2-5]\d{3}[\\^?!&%$'\"\u2010\u2022\-]\d{4})|"
        r"[ \t](?:9\d{4}|[2-5]\d{3})"
        r"[\\^?!&%$'\"\u2010\u2022]\d{4})(?!\d)",
        # Revisao 16:05 lote 75 (drenagem): outro separador
        # tipografico (crase, grau, secao, paragrafo, adaga,
        # figura/barra longa, menos, invertidos, permil, primo)
        # apos o DDD ou no assinante, DDD/assinante entre aspas
        # angulares/tipograficas/simples/duplas/crase sao o
        # mesmo telefone; DDD valido e assinante canonico sao
        # o portao, versao/placar/contagem passam.
        r"[\u00ab\u201c'\"`]\s*\d{2}\s*[\u00bb\u201d'\"`][ \t]*"
        r"(?:[./\-_:;,|~*#+=][ \t]*)?"
        r"(?:9\d{8}|[2-5]\d{7}|9\d{4}[ \t]*[./\-_:;,|~*#+=]"
        r"[ \t]*\d{4}|[2-5]\d{3}[ \t]*[./\-_:;,|~*#+=][ \t]*"
        r"\d{4})(?!\d)",
        r"(?<!\d)(?:1[1-9]|2[12478]|3[1-578]|4[1-9]|5[1345]|"
        r"6[1-9]|7[134579]|8[1-9]|9[1-9])[ \t]*"
        r"(?:[./\-_:;,|~*#+=][ \t]*)?[\u00ab\u201c'\"`]"
        r"(?:9\d{4}|[2-5]\d{3})[\u00bb\u201d'\"`][ \t]*"
        r"(?:[./\-_:;,|~*#+=][ \t]*)?\d{4}(?!\d)",
        r"(?<!\d)(?:1[1-9]|2[12478]|3[1-578]|4[1-9]|5[1345]|"
        r"6[1-9]|7[134579]|8[1-9]|9[1-9])"
        r"(?:[`\u00b0\u00a7\u00b6\u2020\u2012\u2015\u2212"
        r"\u00a1\u00bf\u2030\u2032](?:9\d{8}|[2-5]\d{7}|"
        r"9\d{4}[`\u00b0\u00a7\u00b6\u2020\u2012\u2015\u2212"
        r"\u00a1\u00bf\u2030\u2032\-]\d{4}|"
        r"[2-5]\d{3}[`\u00b0\u00a7\u00b6\u2020\u2012\u2015"
        r"\u2212\u00a1\u00bf\u2030\u2032\-]\d{4})|"
        r"[ \t](?:9\d{4}|[2-5]\d{3})"
        r"[`\u00b0\u00a7\u00b6\u2020\u2012\u2015\u2212"
        r"\u00a1\u00bf\u2030\u2032]\d{4})(?!\d)",
        # URL com senha embutida e webhook com segredo no caminho.
        r"://[^/\s:@]+:[^/\s@]+@",
        r"(?i)hooks\.slack\.com/services/[A-Za-z0-9/]{10,}",
        r"(?i)discord(?:app)?\.com/api/webhooks/\d+/[A-Za-z0-9._-]{10,}",
        r"(?i)api\.telegram\.org/bot\d+:[A-Za-z0-9_-]{10,}",
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9._-]+\.[A-Za-z]{2,}",
        # Espaço ao redor do @ ou depois do ponto é o mesmo e-mail.
        r"[A-Za-z0-9._%+-]+\s*@\s*[A-Za-z0-9-]+"
        r"(?:\s*\.\s*[A-Za-z0-9-]+)*\s*\.\s*[A-Za-z]{2,}",
        # Ponto espaçado no domínio continua sendo o mesmo e-mail.
        r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+"
        r"(?:\s*\.\s*[A-Za-z0-9-]+)*\s+\.\s*[A-Za-z]{2,}",
        r"(?i)[A-Za-z0-9._%+-]+\s*"
        r"(?:\[at\]|\(at\)|\{at\}|<at>|\[arroba\]|\(arroba\)|"
        r"\{arroba\}|<arroba>|\barroba\b)\s*"
        r"[A-Za-z0-9.-]+?\s*(?:\.|\[\.\]|\(\.\)|\{\.\})\s*"
        r"[A-Za-z]{2,}",
        r"[A-Za-z0-9._%+-]+\s*@\s*[A-Za-z0-9-]+\s*"
        r"(?:\[\.\]|\(\.\)|\{\.\})\s*[A-Za-z]{2,}",
        # "pessoa at exemplo dot com" é o mesmo e-mail ofuscado,
        # e "pessoa at exemplo . com" idem.
        r"(?i)[A-Za-z0-9._%+-]+\s+at\s+[A-Za-z0-9-]+"
        r"(?:\s+(?:dot|ponto)\s+|"
        r"\s*[\[({<]\s*(?:dot|ponto)\s*[\])}>]\s*|"
        r"\s*\.\s*|\s*[\[({]\. [\])}]\s*|"
        r"\s*[\[({]\.[\])}]\s*)[A-Za-z]{2,}",
        # Ofuscação com [dot]/(dot)/ponto no lugar do ponto final.
        r"(?i)[A-Za-z0-9._%+-]+\s*"
        r"(?:\[at\]|\(at\)|\{at\}|<at>|\[arroba\]|\(arroba\)|"
        r"\{arroba\}|<arroba>|\barroba\b|@)\s*"
        r"[A-Za-z0-9-]+\s*"
        r"(?:\[dot\]|\(dot\)|\{dot\}|<dot>|\bdot\b|"
        r"\[ponto\]|\(ponto\)|\{ponto\}|<ponto>|\bponto\b)\s*"
        r"[A-Za-z]{2,}",
        r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b",
        r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b",
    )
]
NOME_SENSIVEL = re.compile(
    r"(?i)(^|/)(\.env(\..*)?|.*secret.*|.*credential.*|id_rsa.*|"
    r".*\.(pem|key|p12|pfx))$"
)


def _documento_valido(digitos, pesos):
    """Dígitos verificadores de CPF/CNPJ; só documento real dispara."""
    if len(set(digitos)) == 1:
        return False
    for pesos_dv in pesos:
        soma = sum(int(d) * peso for d, peso in zip(digitos, pesos_dv))
        resto = soma % 11
        esperado = 0 if resto < 2 else 11 - resto
        if int(digitos[len(pesos_dv)]) != esperado:
            return False
    return True


def _luhn_valido(digitos):
    """Cartão de 12 a 19 dígitos; só número com Luhn válido dispara."""
    if len(set(digitos)) == 1:
        return False
    soma = 0
    for indice, caractere in enumerate(reversed(digitos)):
        numero = int(caractere)
        if indice % 2 == 1:
            numero *= 2
            if numero > 9:
                numero -= 9
        soma += numero
    return soma % 10 == 0


def _contem_documento(texto):
    """CPF/CNPJ/cartão agrupados, com dígito verificador/Luhn.

    O agrupamento canônico não é a única grafia: separador qualquer
    (asterisco, cerquilha, til, igual, barra invertida, aspas,
    parênteses), agrupamento alternativo ou dígito a dígito
    escondiam o mesmo identificador válido da varredura, que só
    conferia os agrupamentos nomeados. A varredura acumula grupos
    de dígitos vizinhos separados só por pontuação/espaço curto e
    confere cada total de 11 (CPF), 14 (CNPJ) ou 15/16 (cartão)
    dígitos (cartão de 12 a 19); o dígito verificador/Luhn é o portão,
    então versão, data ou número agrupado sem dígito verificador
    passa. Notação científica textual do identificador idem.
    """
    pesos_cpf = (range(10, 1, -1), range(11, 1, -1))
    pesos_cnpj = (
        (5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2),
        (6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2),
    )
    for padrao, pesos in (
        (r"\b(\d)\.(\d{10})[eE]\+?10\b", pesos_cpf),
        (r"\b(\d)\.(\d{13})[eE]\+?13\b", pesos_cnpj),
    ):
        for inicio, resto in re.findall(padrao, texto):
            if _documento_valido(inicio + resto, pesos):
                return True
    grupos = [
        (achado.group(), achado.start(), achado.end())
        for achado in re.finditer(r"\d+", texto)
    ]
    # Separador repetido ou espaçado ("123----456",
    # "123 - - - 456", "123-----456") agrupa o mesmo
    # identificador que o simples; o dígito verificador/Luhn
    # continua sendo o portão, então versão/data passam.
    # "x" entre grupos ("123x456x...") também separa o mesmo
    # identificador; dimensão/versão sem dígito verificador passa.
    # Lote 75: qualquer letra solta (uma só, com pontuação ou
    # espaço ao redor) entre grupos idem; palavra inteira entre
    # grupos não separa, e o dígito verificador/Luhn continua
    # sendo o portão, então versão/dimensão/contagem passam.
    separacao = re.compile(
        r"[ \t]*(?:(?:[^\w\s]|_)[ \t]*)*"
        r"(?:[A-Za-z][ \t]*(?:(?:[^\w\s]|_)[ \t]*)*)?"
    )

    def _letra_solta_valida(indice, seguinte, cruzou_espaco, vaos):
        # Revisao lote 75 (CI qualidade vermelho): letra solta
        # juntava grupos sem relacao ate fechar digito
        # verificador/Luhn por acaso -- versao/hash seguido de
        # data e enumeracao de PRs com "e". Letra solta so conta
        # sem cruzar espaco sem letra no caminho e fora de token
        # com corrida de letras entre digitos (hash/versao);
        # palavra-prefixo/sufixo do token nao bloqueia.
        # Redespacho lote 75: letra solta misturada a grupos
        # espacados sem letra e o mesmo identificador quando
        # todos os vaos sao so espaco ou letra solta espacada/
        # colada, sem pontuacao (enumeracao com virgula/# e
        # versao/hash com data pontuada seguem fora), grupos
        # curtos de identificador e digito verificador/Luhn
        # como portao.
        if cruzou_espaco or any(
            re.fullmatch(r"[ \t]+[A-Za-z][ \t]+", vao)
            and vao.strip().lower() in "aeo"
            for vao in vaos
        ) or any(
            any(c.isspace() for c in vao)
            and any(not c.isalnum() and not c.isspace() for c in vao)
            and re.search(r"[A-Za-z]", vao)
            for vao in vaos
        ):
            tamanhos = [
                len(grupo[0])
                for grupo in grupos[indice:seguinte + 1]
            ]
            return (
                len(tamanhos) >= 3
                and all(1 <= tamanho <= 5 for tamanho in tamanhos)
                and any(
                    re.search(r"[ \t]", vao) for vao in vaos
                )
                and all(
                    re.fullmatch(
                        # Revisao 12:05: pontuacao espacada
                        # misturada a letra solta e grupos
                        # espacados idem; pontuacao colada
                        # (enumeracao com virgula/#) segue fora.
                        r"[ \t]+|[ \t]*[A-Za-z][ \t]*|"
                        r"[ \t]+(?:[A-Za-z]|[^\w\s])[ \t]+"
                        r"(?:(?:[A-Za-z]|[^\w\s])[ \t]+)*|"
                        # Revisao 12:35: letra solta entre
                        # pontuacao colada e espacos ao redor
                        # ("(x)", "_x_", "~x~") idem; pontuacao
                        # colada sem espacos segue fora.
                        r"[ \t]+(?:[^\w\s]|_)*[A-Za-z]"
                        r"(?:[^\w\s]|_)*[ \t]+|"
                        # Revisao 14:20: pontuacao colada de um
                        # so lado da letra solta (" (x)444",
                        # "111(x) ") misturada a grupos
                        # espacados idem; enumeracao sem letra
                        # segue fora.
                        r"[ \t]+(?:[^\w\s]|_)+[A-Za-z]"
                        r"(?:[^\w\s]|_)*|"
                        r"(?:[^\w\s]|_)+[A-Za-z]"
                        r"(?:[^\w\s]|_)*[ \t]+",
                        vao,
                    )
                    for vao in vaos
                )
            )
        inicio, fim = grupos[indice][1], grupos[seguinte][2]
        while inicio > 0 and texto[inicio - 1].isalnum():
            inicio -= 1
        while fim < len(texto) and texto[fim].isalnum():
            fim += 1
        trecho = texto[inicio:fim]
        return not re.search(r"\d[A-Za-z]{2,}\d", trecho)

    for indice in range(len(grupos)):
        digitos = ""
        usou_letra = False
        cruzou_espaco = False
        vaos = []
        for seguinte in range(indice, len(grupos)):
            if seguinte > indice:
                vao = texto[grupos[seguinte - 1][2]:grupos[seguinte][1]]
                if not separacao.fullmatch(vao):
                    break
                vaos.append(vao)
                if re.search(r"[A-Za-z]", vao):
                    # "a"/"e"/"o" espacado e letra com espaco e
                    # pontuacao sao fronteira de prosa, salvo a
                    # forma misturada so com espacos validada em
                    # _letra_solta_valida (redespacho lote 75).
                    usou_letra = True
                elif any(c.isspace() for c in vao):
                    cruzou_espaco = True
            digitos += grupos[seguinte][0]
            if len(digitos) > 19:
                break
            if usou_letra and not _letra_solta_valida(
                indice, seguinte, cruzou_espaco, vaos
            ):
                continue
            if len(digitos) == 11 and _documento_valido(
                digitos, pesos_cpf
            ):
                return True
            if len(digitos) == 14 and _documento_valido(
                digitos, pesos_cnpj
            ):
                return True
            if 12 <= len(digitos) <= 19 and _luhn_valido(digitos):
                # Prefixo de agrupamento maior (até 19 dígitos)
                # não é cartão sozinho: o total maior é conferido
                # na acumulação seguinte, sem sobrebloquear número
                # agrupado cujo prefixo fecha Luhn por acaso.
                continua = False
                if seguinte + 1 < len(grupos):
                    vao = texto[
                        grupos[seguinte][2]:grupos[seguinte + 1][1]
                    ]
                    continua = (
                        bool(separacao.fullmatch(vao))
                        and len(digitos)
                        + len(grupos[seguinte + 1][0]) <= 19
                    )
                # Cartão seguido de grupo curto (CVV de 3, ou
                # grupo de até 4 após 15/16) continua sendo
                # cartão, mesmo agrupado; prefixo de agrupamento
                # maior com grupo de 4 após 12-14 não dispara só.
                if not continua or (
                    len(grupos[seguinte + 1][0]) == 3
                    or (
                        len(digitos) in (15, 16)
                        and len(grupos[seguinte + 1][0]) <= 4
                    )
                ):
                    return True
    return False


def contem_padrao_sensivel(texto):
    """True para segredo/dado pessoal em padrão, sem ecoar o valor."""
    if not isinstance(texto, str):
        return False
    # Invisível (Cf, grapheme joiner, seletor de variação) partindo o
    # padrão não pode escondê-lo da detecção. Marca combinante
    # (Mn/Me) partindo a palavra-chave ou o token, separador de
    # linha/parágrafo (Zl/Zp) no meio do valor e acento no domínio
    # do e-mail são a mesma grafia escondida: a detecção roda sobre
    # a forma decomposta sem marcas, sem alterar o texto guardado.
    limpo = "".join(
        c
        for c in unicodedata.normalize(
            "NFD", unicodedata.normalize("NFKC", texto)
        )
        if unicodedata.category(c) not in ("Cf", "Mn", "Me", "Zl", "Zp")
        and not "\U000e0100" <= c <= "\U000e01ef"
    )
    limpo = limpo.translate(HOMOGLIFOS)
    # Ponto ideográfico no domínio é o mesmo ponto do e-mail.
    limpo = limpo.replace("\u3002", ".")
    # Percent-encoding (inclusive duplo) e entidade HTML do @, do
    # ponto e do separador de atribuição não mudam o valor gravado.
    limpo = re.sub(r"(?i)%25(?=(?:40|2e|3d|3a))", "%", limpo)
    for codificado, claro in (
        ("%40", "@"), ("%2e", "."), ("%3d", "="), ("%3a", ":"),
    ):
        limpo = re.sub(r"(?i)" + codificado, claro, limpo)
    for entidade, claro in (
        (r"&#0*64;|&#x0*40;|&commat;", "@"),
        (r"&#0*46;|&#x0*2e;|&period;", "."),
        (r"&#0*61;|&#x0*3d;|&equals;", "="),
        (r"&#0*58;|&#x0*3a;|&colon;", ":"),
    ):
        limpo = re.sub(r"(?i)" + entidade, claro, limpo)
    return any(
        padrao.search(limpo) for padrao in PADROES_SENSIVEIS
    ) or _contem_documento(limpo)


def contem_sensivel(texto):
    """True para segredo/dado pessoal/controle, sem ecoar o valor."""
    if not isinstance(texto, str):
        return False
    if any(unicodedata.category(c) in ("Cc", "Cf") for c in texto):
        return True
    return contem_padrao_sensivel(texto)


def _numero_contem_documento(valor):
    """CPF/CNPJ válido gravado como número, não como texto.

    YAML sem aspas transforma o identificador em ``int`` (ou ``float``
    integral em notação científica), e a varredura de texto não o via.
    Só dispara com dígito verificador válido, como no texto: número
    comum, pequeno ou sem dígito verificador passa. Até três zeros à
    esquerda perdidos na conversão para número (8 a 10 dígitos para
    CPF, 11 a 13 para CNPJ) também são conferidos na forma completa
    de 11/14 dígitos; abaixo de 8 dígitos o número comum (telefone,
    código curto) não é completado. A faixa de magnitude é checada
    antes de converter, para inteiro gigante não derrubar a
    varredura no limite de conversão do Python.
    """
    magnitude = abs(valor)
    if not 10**7 <= magnitude < 10**14:
        return False
    digitos = (
        str(magnitude)
        if isinstance(valor, int)
        else f"{magnitude:.0f}"
    )
    if _contem_documento(digitos):
        return True
    # Três zeros à esquerda também se perdem: 8 dígitos completam o
    # CPF e 11 dígitos completam o CNPJ, como as formas com um ou
    # dois zeros perdidos. Um número de 11 dígitos pode ser CPF
    # completo ou CNPJ com três zeros; as duas formas são conferidas.
    if len(digitos) in (8, 9, 10) and _contem_documento(
        digitos.rjust(11, "0")
    ):
        return True
    return len(digitos) in (11, 12, 13) and _contem_documento(
        digitos.rjust(14, "0")
    )


def contem_sensivel_recursivo(valor):
    """True se alguma chave/texto/número aninhado contém dado sensível.

    Estruturas YAML com aliases podem formar ciclos. Cada contêiner é
    inspecionado uma vez por identidade; revisitar um objeto já percorrido
    encerra aquele ramo sem esconder texto sensível encontrado antes.
    """
    # Pilha explícita: aninhamento profundo sem ciclo também não pode
    # derrubar a varredura com RecursionError. Conjuntos (``!!set``) e
    # bytes (``!!binary``) são tipos YAML reais e entram na inspeção.
    vistos = set()
    pilha = [valor]
    while pilha:
        item = pilha.pop()
        if isinstance(item, str):
            if contem_sensivel(item):
                return True
        elif isinstance(item, (bytes, bytearray)):
            if contem_sensivel(bytes(item).decode("utf-8", "ignore")):
                return True
        elif isinstance(item, bool):
            continue
        elif isinstance(item, int):
            # Identificador válido sem aspas vira inteiro no YAML e
            # escapava da varredura, que só olhava texto/bytes.
            if _numero_contem_documento(item):
                return True
        elif isinstance(item, float):
            if item.is_integer() and _numero_contem_documento(item):
                return True
        elif isinstance(item, dict):
            if id(item) in vistos:
                continue
            vistos.add(id(item))
            for chave, conteudo in item.items():
                # Campo de credencial aninhado em campo opcional de
                # recurso escapava: só o nome no topo era recusado e
                # o valor opaco não casa padrão algum. O nome, em
                # qualquer grafia, já basta, como no topo.
                if _campo_credencial(chave):
                    return True
                pilha.append(chave)
                pilha.append(conteudo)
        elif isinstance(item, (list, tuple, set, frozenset)):
            if id(item) in vistos:
                continue
            vistos.add(id(item))
            pilha.extend(item)
    return False


def rotulo_seguro(caminho, indice):
    """Rótulo de achado que nunca ecoa caminho sensível ou com controle."""
    if len(caminho) > 300 or contem_sensivel(caminho):
        if indice is None:
            return "documento com caminho sensível"
        return f"documentos[{indice}]"
    return caminho


def carregar_yaml_estrito(texto):
    """safe_load recusando chave duplicada (última venceria em silêncio).

    Chave duplicada na raiz, num registro ou num recurso esconderia o
    valor anterior — inclusive um registro inteiro de ``documentos``.
    A mensagem não ecoa chave nem valor, só a linha.
    """
    import yaml

    class Carregador(yaml.SafeLoader):
        pass

    def construir_mapa(carregador, no, deep=False):
        vistos = set()
        for chave_no, _ in no.value:
            chave = carregador.construct_object(chave_no, deep=deep)
            try:
                duplicada = chave in vistos
            except TypeError:
                raise ValueError(
                    "YAML com chave não escalar na linha "
                    f"{chave_no.start_mark.line + 1}"
                ) from None
            if duplicada:
                raise ValueError(
                    "YAML com chave duplicada na linha "
                    f"{chave_no.start_mark.line + 1}"
                )
            vistos.add(chave)
        return yaml.SafeLoader.construct_mapping(carregador, no, deep=deep)

    Carregador.add_constructor(
        yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, construir_mapa
    )
    try:
        return yaml.load(texto, Loader=Carregador)
    except yaml.YAMLError as exc:
        # O erro do parser ecoa o trecho da linha, que pode conter o
        # próprio segredo; só a linha vai para a saída de CI.
        marca = getattr(exc, "problem_mark", None)
        linha = marca.line + 1 if marca is not None else "?"
        raise ValueError(f"YAML inválido na linha {linha}") from None


def validar_uso(item):
    """Valida classificação de navegação/carga; ausência é retrocompatível."""
    if "uso" not in item:
        return []
    uso = item["uso"]
    if not isinstance(uso, dict):
        return ["uso deve ser um objeto"]
    erros = []
    if set(uso) - CAMPOS_USO:
        erros.append("uso com campo não reconhecido")
    obrigatorios = ("classe", "carga", "criterio", "quando", "nao_carregar_por_padrao")
    for campo in obrigatorios:
        valor = uso.get(campo)
        if not isinstance(valor, str) or not valor.strip():
            erros.append(f"uso.{campo} ausente ou inválido")
        elif campo not in ("classe", "carga") and contem_sensivel(valor):
            erros.append(f"uso.{campo} contém dado sensível ou controle")
    classe = uso.get("classe")
    carga = uso.get("carga")
    if classe is not None and (
        not isinstance(classe, str) or classe not in CLASSES_USO
    ):
        erros.append("uso.classe inválida")
    if carga is not None and (
        not isinstance(carga, str) or carga not in CARGAS_USO
    ):
        erros.append("uso.carga inválida")
    if (
        isinstance(classe, str)
        and classe in ("desenvolvimento", "historico")
        and carga != "sob_demanda"
    ):
        erros.append(f"uso.carga deve ser sob_demanda para {classe}")
    return erros


def validar(recursos):
    erros = []
    vistos = set()
    if not isinstance(recursos, list):
        return ["recursos: coleção deve ser uma lista"]
    for indice, recurso in enumerate(recursos):
        if not isinstance(recurso, dict):
            erros.append(f"recursos[{indice}]: registro deve ser objeto")
            continue
        rid = recurso.get("id")
        if not isinstance(rid, str) or not rid.strip() or contem_sensivel(rid):
            erros.append(f"recursos[{indice}]: id inválido")
            rid = f"recursos[{indice}]"
        if rid in vistos:
            erros.append(f"{rid}: id duplicado")
        vistos.add(rid)
        for campo in OBRIGATORIOS:
            valor = recurso.get(campo)
            if campo == "revisado_em":
                if not isinstance(valor, (str, date)) or not str(valor).strip():
                    erros.append(f"{rid}: falta {campo}")
            elif not isinstance(valor, str) or not valor.strip():
                erros.append(f"{rid}: falta {campo}")
        # Todo campo do recurso é metadado versionado, não só
        # nome/responsavel: link, licenca, uso_agentes, riscos,
        # revisado_em textual, opcionais aninhados e campo extra
        # também não podem carregar segredo/dado pessoal/controle,
        # e o achado nunca ecoa nome de campo sensível nem valor.
        for campo, valor in recurso.items():
            if campo == "id":
                continue
            if not isinstance(campo, str) or contem_sensivel(campo):
                erros.append(
                    f"{rid}: campo com nome sensível ou controle"
                )
            elif _campo_credencial(campo):
                # Campo de credencial com valor opaco não casa padrão
                # algum; o nome já basta para recusar, sem ecoar valor.
                erros.append(f"{rid}: campo de credencial não reconhecido")
            elif contem_sensivel_recursivo(valor):
                erros.append(
                    f"{rid}: {campo} contém dado sensível ou controle"
                )
        link = recurso.get("link")
        if isinstance(link, str) and link.strip() and not link.startswith(
            "https://"
        ):
            erros.append(f"{rid}: link deve ser https")
        status = recurso.get("status")
        if isinstance(status, str) and status.strip() and status not in STATUS_RECURSO:
            erros.append(f"{rid}: status inválido")
        licenca = "".join(
            c
            for c in unicodedata.normalize(
                "NFKD", str(recurso.get("licenca", "")).lower()
            )
            if not unicodedata.combining(c)
        )
        sem_licenca = any(
            termo in licenca
            for termo in (
                "nao declarada", "sem licenca", "desconhecid",
                "nao informada", "n/a", "nenhuma", "source-available",
            )
        )
        adotado = recurso.get("status") in (
            "adotado", "adotado com restrições"
        )
        if adotado and sem_licenca:
            erros.append(f"{rid}: adotado sem licença declarada")
    return erros


def validar_documentos(catalogo, root=ROOT, hoje=None):
    """Retorna achados; ausência de registro é reportada, não inventada."""
    hoje = hoje or date.today()
    erros = []
    if not isinstance(catalogo, dict):
        return ["catálogo: raiz deve ser um objeto"]
    if set(catalogo) - {"documentos"}:
        erros.append("catálogo: campo de raiz não reconhecido")
    if "documentos" not in catalogo:
        return [*erros, "documentos: coleção ausente"]
    registros = catalogo["documentos"]
    if not isinstance(registros, list):
        return ["documentos: coleção deve ser uma lista"]
    por_caminho = {}
    for indice, item in enumerate(registros):
        if not isinstance(item, dict):
            erros.append(f"documentos[{indice}]: registro deve ser objeto")
            continue
        caminho = item.get("caminho")
        if not isinstance(caminho, str) or not caminho.strip():
            erros.append(f"documentos[{indice}]: caminho inválido")
            continue
        rotulo = rotulo_seguro(caminho, indice)
        if contem_sensivel(caminho):
            erros.append(f"{rotulo}: caminho contém dado sensível ou controle")
        if set(item) - CAMPOS_DOCUMENTO:
            erros.append(f"{rotulo}: campo não reconhecido no registro")
        if caminho in por_caminho:
            erros.append(f"{rotulo}: registro duplicado")
        por_caminho[caminho] = item
        curadoria = item.get("curadoria")
        erros.extend(f"{rotulo}: {erro}" for erro in validar_uso(item))
        if curadoria not in (None, "pendente"):
            erros.append(f"{rotulo}: curadoria inválida")
        campos_texto = (
            ("tipo", "evidencia")
            if curadoria == "pendente"
            else ("tipo", "maturidade", "proprietario", "revisado_em", "evidencia")
        )
        for campo in campos_texto:
            valor = item.get(campo)
            if valor is None or valor == "":
                erros.append(f"{rotulo}: metadado ausente: {campo}")
            elif not isinstance(valor, str) or not valor.strip():
                erros.append(f"{rotulo}: metadado inválido: {campo}")
        for campo in ("evidencia", "proprietario"):
            valor = item.get(campo)
            if isinstance(valor, str) and contem_sensivel(valor):
                erros.append(
                    f"{rotulo}: {campo} contém dado sensível ou controle"
                )
        intervalo = item.get("revisar_em_dias")
        if curadoria != "pendente":
            if intervalo is None:
                erros.append(f"{rotulo}: metadado ausente: revisar_em_dias")
            elif (
                isinstance(intervalo, bool)
                or not isinstance(intervalo, int)
                or not 1 <= intervalo <= REVISAR_EM_DIAS_MAXIMO
            ):
                erros.append(
                    f"{rotulo}: revisar_em_dias inválido "
                    f"(1 a {REVISAR_EM_DIAS_MAXIMO})"
                )
        referencias = item.get("referencias", [])
        if not isinstance(referencias, list):
            erros.append(f"{rotulo}: referências devem ser uma lista")
            referencias = []
        if not referencias:
            # Evidência de maturidade/proveniência precisa de ao menos
            # uma referência verificável (A2-2026-003), completa ou não.
            rotulo_ref = (
                "curadoria pendente" if curadoria == "pendente"
                else "registro completo"
            )
            erros.append(f"{rotulo}: {rotulo_ref} sem referências")
        if curadoria == "pendente":
            for campo in ("maturidade", "proprietario", "revisado_em", "revisar_em_dias"):
                if item.get(campo) not in (None, ""):
                    erros.append(
                        f"{rotulo}: curadoria pendente não pode declarar {campo}"
                    )
        tipo = item.get("tipo")
        if tipo is not None and (
            not isinstance(tipo, str) or tipo not in TIPOS
        ):
            erros.append(f"{rotulo}: tipo inválido")
        maturidade = item.get("maturidade")
        if maturidade is not None and (
            not isinstance(maturidade, str) or maturidade not in MATURIDADES
        ):
            erros.append(f"{rotulo}: maturidade inválida")
        revisado = item.get("revisado_em")
        data_revisao = None
        if revisado is not None:
            try:
                if not isinstance(revisado, str) or not DATA_CANONICA.fullmatch(
                    revisado
                ):
                    raise ValueError
                data_revisao = date.fromisoformat(revisado)
            except (TypeError, ValueError):
                erros.append(f"{rotulo}: revisado_em inválido")
        if data_revisao is not None and data_revisao > hoje:
            # Revisão futura nunca vence: é metadado fabricado ou erro.
            erros.append(f"{rotulo}: revisado_em no futuro")
            data_revisao = None
        if (
            curadoria != "pendente"
            and isinstance(intervalo, int)
            and not isinstance(intervalo, bool)
            and 1 <= intervalo <= REVISAR_EM_DIAS_MAXIMO
            and data_revisao is not None
            and data_revisao + timedelta(days=intervalo) < hoje
        ):
            erros.append(
                f"{rotulo}: revisão vencida desde "
                f"{data_revisao + timedelta(days=intervalo)}"
            )
        referencias_vistas = set()
        destinos_vistos = {}
        try:
            documento_destino = (root / caminho).resolve()
        except (OSError, RuntimeError, ValueError):
            documento_destino = None
        for referencia in referencias:
            if not isinstance(referencia, str) or not referencia.strip():
                erros.append(f"{rotulo}: referência inválida")
                continue
            if contem_padrao_sensivel(referencia):
                erros.append(
                    f"{rotulo}: referência contém dado sensível ou controle"
                )
                continue
            if contem_sensivel(referencia):
                # Controle (ex.: NUL) mantém o achado histórico de
                # referência não resolvível, sem ecoar o valor.
                limpa = "".join(
                    c
                    for c in referencia
                    if unicodedata.category(c) not in ("Cc", "Cf")
                )
                if contem_padrao_sensivel(limpa):
                    # Controle partindo o segredo: ecoar a referência
                    # limpa reconstruiria o valor na saída de CI.
                    erros.append(
                        f"{rotulo}: referência contém dado sensível "
                        "ou controle"
                    )
                else:
                    erros.append(
                        f"{rotulo}: referência inválida ou não "
                        f"resolvível: {limpa}"
                    )
                continue
            if referencia in referencias_vistas:
                erros.append(f"{rotulo}: referência duplicada: {referencia}")
                continue
            referencias_vistas.add(referencia)
            try:
                destino = (root / referencia).resolve()
            except (OSError, RuntimeError, ValueError):
                erros.append(
                    f"{rotulo}: referência inválida ou não resolvível: {referencia}"
                )
                continue
            try:
                destino.relative_to(root.resolve())
            except ValueError:
                erros.append(
                    f"{rotulo}: referência fora do repositório: {referencia}"
                )
                continue
            if not destino.is_file():
                erros.append(
                    f"{rotulo}: referência quebrada: {referencia}"
                )
                continue
            relativo = destino.relative_to(root.resolve()).as_posix()
            if relativo == "knowledge/catalogo.yaml" or NOME_SENSIVEL.search(
                relativo
            ):
                # O próprio catálogo não é evidência do que ele declara,
                # e arquivo de segredo não é referência verificável.
                erros.append(
                    f"{rotulo}: referência não é evidência verificável: "
                    f"{referencia}"
                )
                continue
            if destino == documento_destino:
                # O próprio documento não é evidência verificável da
                # maturidade que ele mesmo declara.
                erros.append(
                    f"{rotulo}: referência ao próprio documento "
                    f"não é evidência verificável: {referencia}"
                )
                continue
            referencia_anterior = destinos_vistos.get(destino)
            if referencia_anterior is not None:
                erros.append(
                    f"{rotulo}: referência equivalente duplicada: "
                    f"{referencia} (mesmo destino de {referencia_anterior})"
                )
                continue
            destinos_vistos[destino] = referencia

    knowledge = root / "knowledge"
    arquivos = set()
    if knowledge.is_symlink():
        erros.append(
            "knowledge: link simbólico não é diretório registrável"
        )
    for path in knowledge.rglob("*"):
        rel = path.relative_to(root).as_posix()
        if path.is_symlink():
            # Symlink quebrado, para diretório ou para fora do
            # repositório não é documento registrável, e subdiretório
            # symlink esconderia documentos da descoberta.
            erros.append(
                f"{rel}: link simbólico na knowledge "
                "não é documento registrável"
            )
            if (
                path.suffix.lower() in EXTENSOES_DOCUMENTO
                and rel not in ESTRUTURAIS
            ):
                arquivos.add(rel)
            continue
        if path.suffix.lower() not in EXTENSOES_DOCUMENTO:
            continue
        if path.is_dir():
            erros.append(f"{rel}: diretório com extensão de documento")
            continue
        if not path.is_file():
            erros.append(f"{rel}: documento não é arquivo regular")
        if rel not in ESTRUTURAIS:
            arquivos.add(rel)
    for caminho in sorted(arquivos - set(por_caminho)):
        erros.append(
            f"{rotulo_seguro(caminho, None)}: "
            "sem registro de metadados no catálogo"
        )
    for caminho in sorted(set(por_caminho) - arquivos):
        erros.append(
            f"{rotulo_seguro(caminho, None)}: "
            "catálogo aponta para documento inexistente"
        )
    return erros


def main():
    try:
        recursos = carregar_yaml_estrito(
            (ROOT / "knowledge/ferramentas/recursos.yaml").read_text(
                encoding="utf-8"
            )
        )
        catalogo = carregar_yaml_estrito(
            (ROOT / "knowledge/catalogo.yaml").read_text(encoding="utf-8")
        )
    except ValueError as exc:
        print(f"catálogo recusado: {exc}")
        raise SystemExit(1) from None
    if not isinstance(recursos, dict) or "recursos" not in recursos:
        print("recursos: coleção ausente")
        raise SystemExit(1)
    erros = validar(recursos["recursos"])
    erros.extend(validar_documentos(catalogo))
    if erros:
        print("\n".join(erros))
        faltantes = sum("sem registro de metadados" in erro for erro in erros)
        outros = len(erros) - faltantes
        print(
            f"\nCatálogo: {faltantes} documentos sem registro; "
            f"{outros} inconsistências de metadados/referências."
        )
        if outros:
            raise SystemExit(1)
    pendentes = sum(
        item.get("curadoria") == "pendente"
        for item in catalogo.get("documentos", [])
    )
    completos = len(catalogo.get("documentos", [])) - pendentes
    sem_registro = sum("sem registro de metadados" in erro for erro in erros)
    print(
        f"catálogo de recursos ok: {len(recursos['recursos'])} recursos; "
        f"documentos com metadados completos: {completos}; "
        f"curadoria pendente: {pendentes}; sem registro: {sem_registro}"
    )


if __name__ == "__main__":
    main()
