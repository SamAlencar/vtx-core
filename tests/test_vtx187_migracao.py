"""VTX-187: manifesto da migração da documentação de med-hub/plataforma.

Garante que todo arquivo legado em projects/med-hub e
projects/plataforma-projetos (fora os README-ponteiro) está classificado no
manifesto, que os ponteiros citam o repositório do produto e o manifesto, e
que a evidência nomeia o bloqueio (destino privado). Documento novo no legado
sem classificação faz o teste falhar. O manifesto é lido com parse estrito
(chave duplicada recusada), esquema exato (sem campo extra) e conferido
contra a árvore real: documento interno apagado, alterado ou substituído
por link simbólico sem reconciliar o manifesto faz o teste falhar.
"""
from __future__ import annotations

import hashlib
import re
import tempfile
import unicodedata
import unittest
from collections import Counter
from copy import deepcopy
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parents[1]
MANIFESTO = RAIZ / "docs/evidencias/vtx-187-manifesto.yaml"
EVIDENCIA = RAIZ / "docs/evidencias/vtx-187-migracao-documentacao-2026-12-17.md"
LEGADO = ("projects/med-hub", "projects/plataforma-projetos")
PONTEIROS = {"projects/med-hub/README.md", "projects/plataforma-projetos/README.md"}
CLASSES = {
    "interno-aguardando-destino-privado",
    "interno-migrado-destino-privado",
    "publicavel-ja-migrado",
    "descartar-na-migracao",
}
CAMPOS_ITEM = {
    "repositorio",
    "origem",
    "destino",
    "classificacao",
    "bytes",
    "blob_sha",
    "nota",
}
HEX40 = re.compile(r"^[0-9a-f]{40}$")
# A nota é texto livre em repositório público: contato ou padrão de
# credencial nela é vazamento, não metadado de migração.
NOTA_SENSIVEL = re.compile(
    r"[\w.+-]+@[\w-]+\.[\w.]+"
    r"|[\w.+-]+\s*(?:\[at\]|\(at\)|\{at\}|<at>|\[a\s*t\]|\[a-t\]|\(a\)|\[a\]"
    r"|\[arroba\]|\(arroba\)"
    r"|\{arroba\}|<arroba>|arroba|@)"
    r"\s*[\w-]+(?:\s*(?:\.|\[\.\]|\(\.\)|\(dot\)|\[dot\]|\{dot\}|<dot>|\[ponto\]"
    r"|\(ponto\)|\{ponto\}|<ponto>)"
    r"\s*[\w-]+)+"
    r"|[\w.+-]+\s+(?:at|arroba)\s+[\w-]+\s+(?:dot|ponto)\s+[\w-]+"
    r"|[\w.+-]+\s*\((?:at|arroba)\)\s*[\w-]+\s*\((?:dot|ponto)\)"
    r"\s*[\w-]+"
    r"|gh[pousr]_[A-Za-z0-9]|github_pat_|sk-[A-Za-z0-9]|AKIA[0-9A-Z]"
    r"|ASIA[0-9A-Z]|(?:sk|rk)_(?:live|test)_[A-Za-z0-9]"
    r"|AIza[0-9A-Za-z_-]|xox[baprsce]-|glpat-|npm_[A-Za-z0-9]|pypi-AgEI"
    r"|whsec_[A-Za-z0-9]|shp(?:ca|ss|pa|sa)_[A-Za-z0-9]|ya29\.[A-Za-z0-9_-]"
    r"|pk_(?:live|test)_[A-Za-z0-9]|hf_[A-Za-z]|gsk_[A-Za-z0-9]|xai-[A-Za-z0-9]"
    r"|dop_v1_[A-Za-z0-9]|sbp_[A-Za-z0-9]|pplx-[A-Za-z0-9]"
    r"|r8_[A-Za-z0-9]|sb_secret_[A-Za-z0-9]|shpat_[A-Za-z0-9]"
    r"|re_[A-Za-z0-9]|pypi-[A-Za-z0-9]|GOCSPX-[A-Za-z0-9]"
    r"|sq0csp-[A-Za-z0-9]|do[or]_v1_[A-Za-z0-9]"
    r"|SG\.[A-Za-z0-9_-]{8,}|sq0atp-[A-Za-z0-9]|xapp-[A-Za-z0-9]"
    r"|(?:ABIA|ACCA|AKID|LTAI)[0-9A-Z]|dapi[0-9a-f]{8,}"
    r"|eyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{4,}\."
    r"|(?:Bearer|Basic)[\s:]+(?!(?:authentication|auth)\b)\S"
    r"|Token\s*:\s*\S|Token\s+(?=\S*\d)\S"
    r"|(?:bearer|basic)\s*=\s*\S"
    r"|PRIVATE KEY|chave[\s_-]privada"
    r"|\b(?:[0-9a-f]{2}[:\-_/]){5}[0-9a-f]{2}\b"
    r"|\b[0-9a-f]{4}[.\-_][0-9a-f]{4}[.\-_][0-9a-f]{4}\b"
    r"|(?<![0-9a-f]{4} )\b[0-9a-f]{4} [0-9a-f]{4} [0-9a-f]{4}\b(?![ ][0-9a-f]{4}\b)"
    r"|\b(?:[0-9a-f]{2} ){5}[0-9a-f]{2}\b"
    r"|authorization\s*:\s*\S"
    r"|digest\s+(?:\w+=\"[^\"]*\"|\w+=\S)"
    r"|digest\s*[:=]\s*(?=\S*\d)\S"
    r"|\bauth\s*[:=]\s*(?!(?:authentication|auth)\b)\S"
    # Credencial com valor ligado por "é"/"is" ou só por espaço também
    # vaza; exigir dígito no valor não sobrebloqueia prosa ("senha é
    # obrigatória", "senha no cofre").
    r"|(?:senhas?|passwords?|passwd|pwd|api[\s_.-]?key|secret[\s_-]?key"
    r"|access[\s_-]?(?:token|key)|tokens?|segredos?|credenciais|credencial"
    r"|chave[\s_-]?de[\s_-]?acesso|chave[\s_-]?secreta|auth"
    r"|client[\s_-]?secret|passcode|otp|pin|tan|authenticator|pix"
    r"|passphrase|seed)"
    r"\s+(?:é|e|is|vale|igual\s+a|definida\s+como|definido\s+como)"
    r"\s+(?=\S*\d)\S"
    r"|(?:senhas?|passwords?|passwd|pwd|api[\s_.-]?key|secret[\s_-]?key"
    r"|access[\s_-]?(?:token|key)|tokens?|segredos?|credenciais|credencial"
    r"|chave[\s_-]?de[\s_-]?acesso|chave[\s_-]?secreta)"
    r"\s+(?=\S*\d)\S{8,}"
    r"|(?:client[\s_-]?secret|passcode|otp|pin|mfa|2fa|cvv|cvc|tan"
    r"|authenticator(?:[\s_-]?code)?|chave[\s_-]?pix|pix)"
    r"\s+(?=\S*\d)\S+"
    r"|(?:secret[\s_-]?key|access[\s_-]?(?:token|key)|api[\s_.-]?key"
    r"|encryption[\s_-]?key|chave[\s_-]?api|senhas?|passwords?|passwd|pwd"
    r"|credencial|credenciais|credentials?|cookies?|sessions?|sessao|tokens?"
    r"|segredos?|autentica[cç][aã]o|c[oó]digo[\s_-]?secreto"
    r"|chave[\s_-]?secreta|chave[\s_-]?de[\s_-]?acesso"
    r"|chave[\s_-]?privada|private[\s_-]?key|client[\s_-]?secret"
    r"|passc[0o]de|[0o]tp|p[1i]n|mfa|2fa|cvv|cvc"
    r"|(?:verification|recovery|backup|auth|security)[\s_-]?code"
    r"|c[oó]digo[\s_-]?(?:de[\s_-]?)?verifica[cç][aã]o"
    r"|(?:seed|recovery)[\s_-]?phrase|c[lI]ient[\s_-]?secret"
    r"|(?:api|app|shared|webhook)[\s_-]?secret|(?:signing|session)[\s_-]?key"
    r"|(?:otp|pin|sms|email|access)[\s_-]?code"
    r"|c[oó]digo[\s_-]?(?:sms|de[\s_-]?acesso)|secrets?|chave|key"
    r"|tan|authenticator(?:[\s_-]?code)?|chave[\s_-]?pix|pix"
    r"|service[\s_-]?account|passphrase|mnemonic(?:[\s_-]?phrase)?"
    r"|seed(?:[\s_-]?words)?|password[\s_-]?hash|senha[\s_-]?hash"
    r"|(?:db|database)[\s_-]?pass|assinatura|hmac"
    r"|dsn|connection[\s_-]?string|database[\s_-]?url|webhook|csrf|nonce"
    r"|username|login|rg|cnh|passaporte"
    r"|senhas?[\s_-]\w+|chave[\s_-](?:mestra|mestre|ssh|de[\s_-]\w+)"
    r"|token[\s_-]de[\s_-]\w+"
    r"|pass[\s_-]?phrase|secret[\s_-]?phrase"
    r"|segredos?[\s_-]compartilhados?"
    r"|credencia(?:l|is)[\s_-]de[\s_-]\w+"
    r"|usuario|user[\s_-]?name|nome[\s_-]de[\s_-]usuario"
    r"|e-?mail|telefone|celular|whatsapp|endereco"
    r"|cpf|cnpj|pis|pasep|nis|titulo[\s_-]de[\s_-]eleitor"
    r"|conta[\s_-]bancaria|agencia|iban"
    r"|cartao[\s_-]de[\s_-]credito|numero[\s_-]do[\s_-]cartao"
    r"|cookie[\s_-]value|client[\s_-]?id|conn[\s_-]?str"
    r"|(?:db|database|redis|mongo(?:db)?|amqp|kafka|connection"
    r"|service|api|webhook|callback|redirect)[\s_-]?(?:url|uri)"
    r"|endpoint|hostname|salt|doi|isbn|issn"
    r"|account[\s_-]?name|defaultendpointsprotocol"
    r"|shared[\s_-]?access[\s_-]?signature"
    r"|matricula|prontuario|jwt|certificado|certificate|keystore"
    r"|truststore|orcid|linha[\s_-]digitavel|boleto"
    r"|c[oó]digo[\s_-]de[\s_-]barras"
    r"|(?:tenant|customer|subscription|workspace|project|user"
    r"|account|org)[\s_-]?id"
    r"|senhas?[\s_-](?:do|da|de)[\s_-]\w+"
    r"|(?:postgres(?:ql)?|mysql|sqlite|rabbitmq|elasticsearch|supabase"
    r"|firebase|storage|bucket)[\s_-]?(?:url|uri|name)"
    r"|s3[\s_-]?bucket|phone[\s_-]?number|mobile[\s_-]?number"
    r"|cell[\s_-]?phone|fone|ramal|address|street[\s_-]?address"
    r"|zip[\s_-]?code|postal[\s_-]?code|cep"
    r"|data[\s_-]?(?:de[\s_-]?)?nascimento|birth[\s_-]?date"
    r"|date[\s_-]?of[\s_-]?birth|dob|nome[\s_-]?completo"
    r"|full[\s_-]?name|first[\s_-]?name|last[\s_-]?name|sobrenome"
    r"|nome[\s_-]?da[\s_-]?mae|estado[\s_-]?civil|ctps"
    r"|cartao[\s_-]?sus|bank[\s_-]?account|account[\s_-]?number"
    r"|routing[\s_-]?number|swift[\s_-]?code"
    r"|(?:db|database|redis|mongo|mysql|postgres)[\s_-]?(?:host|hostname|port)"
    r"|c[oó]digo[\s_-]?(?:acesso|seguranca)|chave[\s_-]?acesso"
    r"|certificado[\s_-]?digital|assinatura[\s_-]?digital"
    r"|token[\s_-]?acesso|imei|imsi|ipv4|ipv6"
    r"|host[\s_-]?name|domain[\s_-]?name|subdomain"
    r"|(?:link[\s_-]?acesso|convite[\s_-]?link|reset[\s_-]?link"
    r"|magic[\s_-]?link|verification[\s_-]?link"
    r"|download[\s_-]?link|public[\s_-]?link|private[\s_-]?link)"
    r"|(?:cliente|empresa|organizacao|grupo|equipe|member|employee"
    r"|patient|doctor|student|teacher|order|invoice|payment"
    r"|transaction|device|installation|visitor|tracking|campaign"
    r"|channel|message|chat|thread|ticket|issue|document|record"
    r"|file|folder|product|asset|resource|service|event|job|task"
    r"|workflow|pipeline|request|trace|correlation)[\s_-]id"
    r"|(?:db|database)[\s_-]?user"
    r"|(?:smtp|ftp|ssh|vpn|proxy)[\s_-]?(?:host|port|user)"
    r"|(?:proxy|base|auth|login|signup|reset|verify|invite|download"
    r"|upload|image|avatar|profile|site|app|admin|dashboard|portal"
    r"|internal|private|public)[\s_-]?url"
    r"|span[\s_-]?id|(?:user|account|customer|order|device)[\s_-]?uuid"
    r"|certidao|(?:instagram|twitter)[\s_-]?handle"
    r"|(?:facebook|linkedin)[\s_-]?profile|whatsapp[\s_-]?number"
    r"|latitude|longitude|coordenadas|gps|geolocation"
    r"|serial[\s_-]?number|numero[\s_-]?serie|iccid|meid|uuid|guid"
    r"|(?:authorization|device|user|login|activation|invite|referral"
    r"|promo|coupon|voucher|sort)[\s_-]?code"
    r"|(?:gift|credit|debit)[\s_-]?card|bic|ifsc|clabe"
    r"|(?:team|group|organization|company|vendor|supplier|partner"
    r"|merchant|seller|buyer|shop|branch|warehouse|inventory|author"
    r"|editor|reviewer|approver|assignee|reporter|owner|creator|build"
    r"|deploy|release|commit|repo|repository|parent)[\s_-]id"
    r"|sku|barcode|ean|upc|gtin"
    r"|chave[\s_-]?aleatoria|numero[\s_-]?conta"
    r"|conta[\s_-]?(?:corrente|poupanca)|titular[\s_-]?conta"
    r"|favorecido|beneficiario"
    r"|(?:operation|batch|auth)[\s_-]?id"
    r"|(?:telegram|discord)[\s_-]?handle|signal[\s_-]?number"
    r"|carteira[\s_-]?trabalho|reservista|numero[\s_-]?sus|nit"
    r"|numero[\s_-]?beneficio|geohash|plus[\s_-]?code"
    r"|numero[\s_-]?carteirinha|plano[\s_-]?saude"
    r"|placa[\s_-]?veiculo|renavam|chassi|vin"
    r"|registro[\s_-]?aluno|telefone[\s_-]?contato"
    r"|email[\s_-]?contato|endereco[\s_-]?completo"
    r"|codigo[\s_-]?swift|swift[\s_-]?bic|banco[\s_-]?codigo|codigo[\s_-]?banco"
    r"|chave[\s_-]?pix[\s_-]?aleatoria|cpf[\s_-]?titular"
    r"|cnpj[\s_-]?empresa|numero[\s_-]?documento"
    r"|documento[\s_-]?identidade|certidao[\s_-]?nascimento"
    r"|titulo[\s_-]?eleitor|zona[\s_-]?eleitoral"
    r"|secao[\s_-]?eleitoral|crm|cro|crea|oab"
    r"|matricula[\s_-]?funcional|registro[\s_-]?profissional"
    r"|(?:cpf|rg|passaporte|cnh|prontuario|placa|chassi|renavam"
    r"|titulo|zona|secao|matricula|registro|crm|oab|crea|cro"
    r"|telefone|celular|iban)[\s_-]numero"
    r"|conta[\s_-]id|banco[\s_-]id|cliente[\s_-]numero"
    r"|numero[\s_-]cliente|chave[\s_-]bancaria|codigo[\s_-]bancario"
    r"|bic[\s_-]swift|email[\s_-]pessoal|endereco[\s_-]residencial"
    r"|nome[\s_-]pai|nome[\s_-]mae|data[\s_-]nascimento[\s_-]paciente"
    r"|cartao[\s_-]sus[\s_-]numero)"
    r"(?:[\s_-]?id)?[\"']?\s*(?::|=|->|→)\s*\S"
    r"|(?:c[oó]digo|code)(?:\s*[:=]\s*\d[\d\s-]{3,}\d"
    r"|\s+\d{6}|\s+\d{3}[\s-]\d{3})\b"
    r"|(?:senhas?|passwords?|tokens?|segredos?|api[\s_.-]?key"
    r"|client[\s_-]?secret|passcode|otp|pin|tan|authenticator|pix)"
    r"\s*(?:\||#|\(\s*|~|;|/|>|<|\[|\{|-|»|\u203a|•|·|\*|\+|@|\$|%|\^|&|!|\?|\\)"
    r"\s*(?=\S*\d)\S"
    # Separador fraco (vírgula, ponto, fecha-parênteses/colchete/chave,
    # seção, parágrafo, adaga) só com valor longo com dígito, para não
    # sobrebloquear pontuação comum da nota.
    r"|(?:senhas?|passwords?|tokens?|segredos?|api[\s_.-]?key"
    r"|client[\s_-]?secret|passcode|otp|pin|tan|authenticator|pix)"
    r"\s*(?:,|\.|\)|\]|\}|§|¶|†)\s*(?=\S*\d)\S{4,}"
    r"|\d{3}\.\d{3}\.\d{3}-\d{2}|\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}"
    r"|(?<!\d)\(?\d{2}\)?[-_.\s]*9[-_.\s]?\d{4}[-_.\s]?\d{4}(?!\d)"
    r"|(?<!\d)\(?\d{2}\)?[-_.\s]*[2-5]\d{3}[-_.\s]?\d{4}(?!\d)"
    r"|\b0800[ -]?\d{3,4}[ -]?\d{4}\b"
    r"|(?:https?|ftp)://\S|//[\w-]+(?:\.[\w-]+)+"
    r"|(?:mailto|tel|sms):\S"
    r"|(?:ssh|ws|wss|postgres(?:ql)?|mysql|mongodb|redis|amqp|ldap"
    r"|sftp|file|git|ipfs|ipns|rtsp|rtmp|telnet|ldaps|imaps?|pop3s?"
    r"|smtps?|irc|gopher|nntp|news|mms)://\S"
    r"|(?:magnet|bitcoin|ethereum|sip|sips|xmpp):\S"
    r"|(?:javascript|vbscript|blob|view-source|about|turn|stun):\S"
    r"|(?:chrome|chrome-extension|moz-extension|coap|coaps|mqtt|mqtts"
    r"|nats|kafka|grpc|grpcs|cassandra|couchdb|elasticsearch|neo4j|bolt"
    r"|memcached|zookeeper|docker|kubernetes)://\S"
    r"|(?:litecoin|dogecoin|monero|zcash|solana|cardano|polkadot"
    r"|avalanche|cosmos|near|algorand|stellar|ripple|tron|tezos|eos"
    r"|iota|nano|dash|decred|digibyte|ravencoin|vertcoin|peercoin"
    r"|namecoin|primecoin|feathercoin|terracoin|novacoin):\S"
    r"|data:(?:[\w.+-]+/[\w.+-]+|;base64,)\S"
    r"|(?:mongodb\+srv|mariadb|sqlite|oracle|sqlserver|mssql"
    r"|cockroachdb|clickhouse|snowflake|bigquery|duckdb|opensearch"
    r"|solr|etcd|consul|vault|s3|gs|gcs|abfs|wasbs|hdfs|webhdfs"
    r"|ftps|scp|rsync|nfs|smb|cifs|afp|dav|davs|webdav|svn|hg|bzr"
    r"|amqps|rediss|thrift|snmp|tftp|dns|ntp|sntp|rtmps|webrtc"
    r"|mysql2)://\S"
    r"|(?:vscode|cursor|slack|discord|steam|obsidian|notion|figma"
    r"|webcal|feed|rss|jabber)://\S"
    r"|(?:spotify|telegram|skype|zoommtg|msteams|callto|facetime"
    r"|urn|geo|turns):\S"
    r"|(?:couchbase|arangodb|influxdb|tidb|surrealdb|rethinkdb"
    r"|orientdb|memsql|presto|trino|hive|spark|finger|whois|tg"
    r"|signal|viber|line|weixin|alipay|vscode-insiders|jetbrains"
    r"|idea|pycharm|webstorm|androidstudio|xcode|itunes|appstore"
    r"|market|itms-apps|zoomus|webex|gotomeeting|ringcentral"
    r"|evernote|onenote|bear|omnifocus|todoist|safari-extension"
    r"|edge|brave|opera|firefox|minio|ceph)://\S"
    r"|(?:wa|fb|facebook|instagram|twitter|linkedin|tiktok|youtube|twitch"
    r"|reddit|sublime|vivaldi|arc|zmq|zeromq|rabbitmq|scylla"
    r"|tigergraph|daytime|echo|chargen)://\S"
    r"|(?:ms-word|ms-excel|ms-powerpoint|ms-outlook|ms-teams"
    r"|bitcoin-cash):\S"
    r"|(?:pinterest|snapchat|zoom|teams|imessage|messenger|wechat"
    r"|qq|kakao|bitbucket|gitlab|github|gist|sourcegraph|jira"
    r"|confluence|trello|asana|monday|clickup|airtable|miro|canva"
    r"|dropbox|box|drive|onedrive|icloud)://\S"
    r"|(?:threema|element|matrix|guilded|revolt|epicgames|origin"
    r"|battlenet|gog|itch|kick|rumble|vimeo|dailymotion|soundcloud"
    r"|bandcamp|deezer|tidal|overcast|pocketcasts|gitea|forgejo"
    r"|sourcehut|shortcut|ticktick|calendly|whereby|gather|podman"
    r"|helm|terraform|pulumi|ansible|vagrant|mosh|rdp|vnc|citrix"
    r"|anydesk|teamviewer|parsec|moonlight|sunshine|calibre|zotero"
    r"|mendeley|readwise|pocket|instapaper|raindrop|mymind|capacities"
    r"|tana|mem|reflect|craft|logseq|roam|anytype|affine|appflowy"
    r"|bookstack)://\S"
    r"|(?:mastodon|lemmy|bluesky|bsky|threads|bereal|clubhouse"
    r"|quora|medium|substack|patreon|etsy|ebay|shopify|wix"
    r"|squarespace|wordpress|webflow|framer|bubble|retool|appsmith"
    r"|budibase|tooljet|n8n|zapier|make|ifttt|pipedream|temporal"
    r"|airflow|prefect|dagster|dbt|fivetran|airbyte|segment"
    r"|amplitude|mixpanel|heap|fullstory|hotjar|logrocket|sentry"
    r"|datadog|newrelic|grafana|prometheus|pagerduty|opsgenie"
    r"|statuspage|launchdarkly|optimizely|ably|pusher|pubnub"
    r"|sendbird|twilio|vonage|plivo|intercom|drift|crisp|zendesk"
    r"|freshdesk|helpscout|front|superhuman|protonmail|tutanota"
    r"|fastmail|zoho|odoo|sap|salesforce|hubspot|attio|smartsheet"
    r"|wrike|basecamp|teamwork|proofhub)://\S"
    r"|(?:vercel|netlify|render|railway|supabase|firebase|auth0|okta"
    r"|clerk|stripe|paypal|loom|gitpod|codespaces|replit|heroku|linode"
    r"|vultr|cloudflare|fastly|akamai|keycdn|bunnycdn)://\S"
    r"|(?:height|plane|briar|keybase|venmo|cashapp|nubank|picpay"
    r"|mercadopago|azuredevops|githubdesktop|sourcetree|fork|tower"
    r"|postman|insomnia|tableplus|dbeaver|pgadmin|redisinsight"
    r"|mongodbcompass|dockerdesktop|orbstack|warp|iterm|alacritty"
    r"|kitty|wezterm|ghostty|raycast|windsurf|zed|sketch|ghost"
    r"|devto|hashnode|gitbook|readthedocs)://\S"
    # Domínio com ponto espaçado dos dois lados; exigir os dois espaços
    # não sobrebloqueia fim de frase ("documentação. Com destino...").
    r"|\b[\w-]+(?:\.|\s+\.\s+)(?:com|net|org|io|dev|invalid|br|xyz|app"
    r"|site|online|cloud|tech|ai|co|museum|info|biz|name|pro|gov|edu"
    r"|me|tv|cc|us|uk|de|fr|jp|cn|top|click|website|space|club|work"
    r"|life|world|today|digital|network|systems|solutions|group|global|engineering|finance|email|security|agency|design|studio|software|services|support|company|technology|consulting|construction|academy|legal|health|xn--[a-z0-9-]{2,59}"
    r"|mil|int|aero|jobs|mobi|travel|tel|asia|cat|coop"
    r"|local|internal|onion|zip|mov|eth|crypto|corp|lan|intranet|home"
    r"|bit|dao|nft"
    r"|bank|insurance|law|clinic|pharmacy|university|school|art|arts"
    r"|music|video|games|hotel|restaurant|coffee|cafe|shop|store"
    r"|market|news|blog|chat|social|events|tickets|family|kids|pet"
    r"|farm|garden|cars|properties|homes|house|capital|money"
    r"|exchange|trading|estate|mortgage|loans|credit|fund|investments"
    r"|doctor|hospital|dental|vet|travel|flights|tours|taxi|rentals"
    r"|apartments|land|gold|jewelry|shoes|clothing|boutique|shopping"
    r"|deals|sale|gifts|toys|baby|dating|love|wedding|party|theater"
    r"|movie|film|media|press|community|forum|photo|gallery|sport"
    r"|football|fashion|beauty|salon|spa|yoga|fitness|care|healthcare"
    r"|lawyer|attorney|accountant|tax|audit|book|books|publishing"
    r"|education|training|courses|degree|mba|phd|research|science"
    r"|energy|solar|green|eco|organic|food|kitchen|recipes|bar|pub"
    r"|beer|wine|pizza|delivery|catering|events|wedding|flowers"
    r"|florist|diamonds|watches|bikes|boats|yachts|motorcycles|auto"
    r"|parts|repair|tires|tools|equipment|industrial|manufacturing"
    r"|logistics|shipping|transport|storage|warehouse|office|workplace"
    r"|business|computer|hosting|marketing|management|international"
    r"|foundation|institute|directory|enterprises|industries|partners"
    r"|productions|photography|pictures|plumbing|property|realty"
    r"|reviews|singles|soccer|stream|style|supplies|supply|surf|surgery"
    r"|tattoo|team|tennis|theatre|tips|town|trade|tube|uno|vacations"
    r"|ventures|villas|vip|vision|vote|watch|webcam|wiki|win|works|zone"
    r"|actor|adult|airforce|army|associates|auction|band|bargains|best"
    r"|bid|bike|bingo|bio|black|blue|bond|boo|build|builders|buzz|cab"
    r"|camera|camp|cards|careers|cash|casino|center|ceo|charity|cheap"
    r"|church|city|claims|cleaning|coach|codes|college|condos|contact"
    r"|contractors|cooking|cool|country|coupons|creditcard|cruises|dad"
    r"|dance|date|day|democrat|dentist|desi|direct|discount|dog|domains"
    r"|download|earth|engineer|expert|exposed|express|fail|faith|fans"
    r"|fish|fishing|fit|fly|foo|forsale|fun|furniture|futbol|fyi|game"
    r"|gay|gives|glass|golf|graphics|gratis|gripe|guide|guitars|guru"
    r"|hair|haus|help|hiphop|hockey|holdings|holiday|horse|host|how|icu"
    r"|immo|immobilien|ink|insure|kaufen|kim|lease|lgbt|lighting|limited"
    r"|limo|live|living|loan|lol|ltd|luxe|luxury|maison|markets|memorial"
    r"|men|menu|moda|moe|mom|monster|nagoya|navy|ninja|now|observer"
    r"|okinawa|one|ong|physio|pics|pink|place|plus|poker|porn|promo|prof"
    r"|qpon|quebec|racing|radio|red|rehab|reisen|rent|report|republican"
    r"|rip|rocks|rodeo|rugby|run|schule|select|sex|sexy|show|ski|soy"
    r"|study|sucks|accountants|financial|audio"
    r"|ads|africa|analytics|android|archi|autos|basketball"
    r"|blackfriday|career|christmas|cricket|feedback|llc|photos"
    r"|accountant"
    # ccTLD restantes que não colidem com extensão comum de arquivo
    # (py/rs/md/sh/go/ts/js ficam fora: app.py, teste.ts são legítimos).
    r"|es|pt|eu|it|nl|mx|ar|au|nz|ru|tr|pl|se|fi|dk|ie|gr|cz|hu"
    r"|ro|ua|il|ae|sa|cl|pe|ve|uy|bo|ec|be|ch|at|sg|hk|tw|kr|za"
    r"|ng|ke|eg|ma|qa|kw|om|jo|lb"
    r"|amsterdam|berlin|boston|casa|gmbh|irish|juegos|page|london"
    r"|paris|tokyo|nyc|miami|vegas|sydney|melbourne|cologne|hamburg"
    r"|bayern|nrw|wien|tirol|brussels|gent|madrid|barcelona|eus|gal"
    r"|corsica|bzh|alsace|cancerresearch|abogado"
    r"|id|ph|pk|th|vn|my|no|lt|lv|ee|hr|sk|si|bg|ba|mk|al|ge|am"
    r"|az|kz|uz|by|lu|mt|cy|is|li|mc|ad|sm|va|gi|je|gg|im|fo|gl"
    r"|ky|bm|bs|bb|jm|tt|do|pr|pa|cr|gt|hn|ni|sv|cu"
    r"|wtf|ing|meme|esq|box|bot|car|scot|wales|cymru|koeln"
    r"|tienda|viajes|vuelos|ltda|sarl|inc|xxx|eat|new"
    r"|ao|bf|bj|bw|cd|cg|ci|cm|cv|dj|dz|er|et|ga|gh|gm|gn|gq|gw"
    r"|km|lr|ls|ly|mg|mr|mu|mw|mz|na|ne|rw|sc|sd|sl|sn|ss|st|sz"
    r"|td|tg|tn|tz|ug|zm|zw|af|bd|bh|bn|bt|fm|iq|ir|kh|kp|la|lk"
    r"|mm|mn|mo|mv|np|ps|sy|tj|tm|ye|ax|sj|ag|aw|bz|dm|gd|gy|ht"
    r"|kn|lc|ms|sr|sx|tc|vc|vg|vi|as|ck|fj|gu|ki|mh|mp|nc|nf|nr"
    r"|nu|pf|pg|pw|sb|to|vu|ws|tk|aq|bv|hm|tf|um"
    r"|bet|baseball|volleyball|hunting|camping|outdoors|bible"
    r"|catholic|islam|halal|kosher|vegan|veterans|police|safety"
    r"|resume|hire|recruiting|staffing|google|apple|amazon|microsoft"
    r"|windows|azure|youtube|gmail|chrome|samsung|sony|nike|bmw|audi"
    r"|toyota|ford|honda|volvo|fiat|jeep|dodge|mini|ferrari|porsche"
    r"|lexus|hyundai|kia|nissan|mazda|subaru|yamaha|ducati|vespa"
    r"|europe|lat|kyoto|osaka|yokohama|kobe|sapporo|sendai|hiroshima"
    r"|fukuoka|nagano|aichi|nara|wakayama|okayama|yamaguchi|kagawa"
    r"|ehime|kochi|saga|nagasaki|kumamoto|oita|miyazaki|kagoshima"
    r"|lotto|slots|gambling|realestate|humanresources"
    r"|nfl|nba|mlb|nhl|fifa|bbc|cnn|hbo|fox|sky|itv|arte|nhk|abc"
    r"|cbs|nbc|mtv|espn|makeup|nails|massage|therapy|eyewear|glasses"
    r"|vlaanderen|frl|ruhr|saarland|schweiz|swiss|zuerich|helsinki"
    r"|stockholm|oslo|dubai|moscow|istanbul"
    r"|diet|swim|diving|sailing|rowing|cycling|marathon|triathlon"
    r"|boxing|judo|karate|snow|adidas|airbus|alibaba|aol|bbva"
    r"|bing|canon|cisco|dell|deloitte|dhl|disney|ebay|ericsson"
    r"|fedex|flickr|ibm|intel|jaguar|kpmg|landrover|lego"
    r"|mcdonalds|netflix|nokia|oracle|orange|panasonic|philips"
    r"|playstation|pwc|redbull|ricoh|sap|siemens|skype"
    r"|starbucks|swatch|target|toshiba|ubisoft|visa|walmart"
    r"|xbox|yahoo|zara|meta|spotify|uber|airbnb|booking|expedia"
    r"|paypal|stripe|shopify|wordpress|ikea|shell|total"
    r"|aws|bosch|chanel|comcast|epson|fujitsu|goodyear|hitachi|hyatt"
    r"|intuit|itau|jcb|lidl|marriott|mattel|mckinsey|merck|metlife"
    r"|mitsubishi|mtn|natura|nec|nikon|norton|ntt)"
    r"(?:\.[a-z]{2})?\b"
    r"|\b[\w-]+\s+(?:dot|ponto)\s+"
    r"(?:com|net|org|io|dev|invalid|br|museum|info|biz|gov|edu)\b",
    re.IGNORECASE,
)
# Documento sem formatação, agrupado com espaços ou com separadores
# mistos só é recusado com dígito verificador válido, para não
# sobrebloquear número comum da nota.
_DOCUMENTO_CANDIDATO = re.compile(
    r"\b\d{3}[ ./_:\;|+#*~@\\,\u2013\u2014-]?\d{3}[ ./_:\;|+#*~@\\,\u2013\u2014-]?"
    r"\d{3}[ -/_:\;|+#*~@\\,\u2013\u2014]?\d{2}\b"
    r"|\b\d{2}[ ./_:\;|+#*~@\\,\u2013\u2014-]?\d{3}[ ./_:\;|+#*~@\\,\u2013\u2014-]?"
    r"\d{3}[ ./_:\;|+#*~@\\,\u2013\u2014-]?\d{4}[ -/_:\;|+#*~@\\,\u2013\u2014]?\d{2}\b"
)
# Cartão de 13 a 19 dígitos, agrupado ou contínuo, só com Luhn válido.
_CARTAO_CANDIDATO = re.compile(
    r"\b\d(?:[ ./_:\;|+#*~@\\,\u2013\u2014-]?\d){12,18}\b"
)
# IPv4 com octetos válidos; versão de três partes não casa.
_IPV4_CANDIDATO = re.compile(r"\b(?:\d{1,3}\s*\.\s*){3}\d{1,3}\b")
# IPv6 (com :: ou grupo com letra a-f, para não sobrebloquear hora).
_IPV6_CANDIDATO = re.compile(r"\b(?:[0-9a-f]{0,4}:){2,7}[0-9a-f]{0,4}\b", re.IGNORECASE)


def _digito_valido(digitos, pesos):
    resto = sum(int(d) * peso for d, peso in zip(digitos, pesos)) % 11
    return (0 if resto < 2 else 11 - resto) == int(digitos[len(pesos)])


def _nota_tem_documento(texto):
    for candidato in _DOCUMENTO_CANDIDATO.findall(texto):
        digitos = re.sub(r"\D", "", candidato)
        if len(set(digitos)) == 1:
            continue
        if len(digitos) == 11 and _digito_valido(
            digitos, range(10, 1, -1)
        ) and _digito_valido(digitos, range(11, 1, -1)):
            return True
        if len(digitos) == 14 and _digito_valido(
            digitos, (5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)
        ) and _digito_valido(digitos, (6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)):
            return True
    return False


def _nota_tem_cartao_ou_ipv4(texto):
    for candidato in _CARTAO_CANDIDATO.findall(texto):
        digitos = re.sub(r"\D", "", candidato)
        if len(set(digitos)) == 1:
            continue
        soma = 0
        for indice, digito in enumerate(reversed(digitos)):
            valor = int(digito)
            if indice % 2 == 1:
                valor = valor * 2 - 9 if valor > 4 else valor * 2
            soma += valor
        if soma % 10 == 0:
            return True
    if any(
        all(int(octeto) <= 255 for octeto in re.split(r"\s*\.\s*", candidato))
        for candidato in _IPV4_CANDIDATO.findall(texto)
    ):
        return True
    return any(
        "::" in candidato or re.search(r"[a-f]", candidato, re.IGNORECASE)
        for candidato in _IPV6_CANDIDATO.findall(texto)
    )
REPOSITORIOS = {"SamAlencar/4medco-med-hub", "SamAlencar/plataforma-projetos"}
# Commit da main cujas identidades (bytes/blob_sha) o manifesto e a
# allowlist abaixo reconciliam; declarar outra base sem reconciliar as
# identidades faz o contrato falhar.
BASE_RECONCILIADA = "2b3289118145568d9d7d9a8f06e518ec25610181"


# Homóglifos cirílicos/gregos comuns dobrados para o latino antes dos
# padrões: palavra-chave com letra trocada não escapa.
_HOMOGLIFOS = str.maketrans({
    "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
    "\u0441": "c", "\u0445": "x", "\u0443": "y", "\u0456": "i",
    "\u0458": "j", "\u0455": "s", "\u04bb": "h", "\u043a": "k",
    "\u043c": "m", "\u0442": "t", "\u0432": "b", "\u0410": "A",
    "\u0415": "E", "\u041e": "O", "\u0420": "P", "\u0421": "C",
    "\u0425": "X", "\u0423": "Y", "\u0406": "I", "\u0408": "J",
    "\u0405": "S", "\u041a": "K", "\u041c": "M", "\u0422": "T",
    "\u0412": "B", "\u03b1": "a", "\u03bf": "o", "\u03b5": "e",
    "\u03b9": "i", "\u03ba": "k", "\u03bd": "v", "\u03c1": "p",
    "\u03c4": "t", "\u03c5": "u", "\u03c7": "x", "\u03c9": "w",
    "\u03b7": "n", "\u043f": "n", "\u0397": "H", "\u041f": "N",
})


def _sem_invisiveis(texto):
    # Token partido por invisível (word joiner, seletor de variação,
    # grapheme joiner, marca direcional) não escapa dos padrões.
    # Acento removido e homóglifo dobrado pelo mesmo motivo; o ponto
    # ideográfico vira ponto comum.
    limpo = "".join(
        c
        for c in texto
        if unicodedata.category(c) != "Cf"
        and c not in "\u034f\ufe0e\ufe0f"
        and not ("\U000e0100" <= c <= "\U000e01ef")
    )
    limpo = re.sub(r"(?<=\w)\u02d9(?=\w)", ".", limpo)
    # Qualquer pontuação de frase de outro alfabeto (categoria Po a
    # partir do armênio, mais o operador ponto) entre letras/dígitos
    # também é separador disfarçado; espaçada ou ASCII (vírgula de
    # contagem, barra de data), segue pontuação comum da nota.
    limpo = "".join(
        "."
        if ((unicodedata.category(c) == "Po" and ord(c) >= 0x550) or c == "\u22c5")
        and 0 < i < len(limpo) - 1
        and (limpo[i - 1].isalnum() or limpo[i - 1] == "_")
        and (limpo[i + 1].isalnum() or limpo[i + 1] == "_")
        else c
        for i, c in enumerate(limpo)
    )
    limpo = unicodedata.normalize("NFKC", limpo)
    limpo = limpo.replace("\u3002", ".").replace("\u2219", ".")
    # Ponto de outro alfabeto entre letras/dígitos é separador de
    # domínio disfarçado; espaçado, segue pontuação comum da nota.
    limpo = re.sub(
        r"(?<=\w)[\u00b7\u0387\u16eb\u2022\u2027\u30fb\u02d9\u0589"
        r"\u066b\u0701\u0702\u06d4\u104a\u1361\u17d4\u1802\u1944"
        r"\u1a1e\u2e31\ua60e](?=\w)",
        ".",
        limpo,
    )
    limpo = "".join(
        c
        for c in unicodedata.normalize("NFKD", limpo)
        if unicodedata.category(c) != "Mn"
    )
    return limpo.translate(_HOMOGLIFOS)


def _tem_invisivel(texto):
    return any(
        unicodedata.category(c) in ("Cc", "Cf")
        or c in "\u034f\ufe0e\ufe0f"
        or "\U000e0100" <= c <= "\U000e01ef"
        for c in texto
    )


def _caminho_canonico_relativo(caminho):
    if not isinstance(caminho, str) or not caminho or "\\" in caminho:
        return False
    if _tem_invisivel(caminho) or re.match(r"^[A-Za-z]:", caminho):
        return False
    partes = caminho.split("/")
    return all(
        parte not in ("", ".", "..") and parte == parte.strip()
        for parte in partes
    )


class _LoaderEstrito(yaml.SafeLoader):
    """SafeLoader que recusa chave duplicada em qualquer mapa."""


def _mapa_sem_duplicidade(loader, node):
    mapa = {}
    for chave_node, valor_node in node.value:
        chave = loader.construct_object(chave_node, deep=True)
        if not isinstance(chave, str) or chave in mapa:
            raise yaml.YAMLError(f"chave duplicada ou não textual: {chave!r}")
        mapa[chave] = loader.construct_object(valor_node, deep=True)
    return mapa


_LoaderEstrito.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _mapa_sem_duplicidade
)


def _carregar_manifesto(texto):
    return yaml.load(texto, Loader=_LoaderEstrito)


class TestVtx187Migracao(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.manifesto = _carregar_manifesto(
            MANIFESTO.read_text(encoding="utf-8")
        )
        cls.arquivos = cls.manifesto["arquivos"]

    def _assert_esquema_exato(self, manifesto):
        self.assertIsInstance(manifesto, dict)
        self.assertEqual(
            set(manifesto), {"tarefa", "base_vtx_core", "arquivos"}
        )
        self.assertEqual(manifesto["tarefa"], "VTX-187")
        self.assertIsInstance(manifesto["base_vtx_core"], str)
        self.assertRegex(manifesto["base_vtx_core"], HEX40)
        self.assertEqual(manifesto["base_vtx_core"], BASE_RECONCILIADA)
        self.assertIsInstance(manifesto["arquivos"], list)
        for item in manifesto["arquivos"]:
            self.assertIsInstance(item, dict)
            self.assertEqual(set(item), CAMPOS_ITEM, item.get("origem"))
            for campo in ("repositorio", "origem", "classificacao", "nota"):
                self.assertIsInstance(item[campo], str, campo)
                self.assertTrue(item[campo].strip(), campo)
            self.assertIn(item["repositorio"], REPOSITORIOS)
            self.assertIn(item["classificacao"], CLASSES)
            self.assertTrue(
                _caminho_canonico_relativo(item["origem"]), item["origem"]
            )
            self.assertIsInstance(item["blob_sha"], str)
            self.assertRegex(item["blob_sha"], HEX40)
            self.assertIs(type(item["bytes"]), int)
            self.assertGreaterEqual(item["bytes"], 0)
            self.assertFalse(_tem_invisivel(item["nota"]), item["origem"])
            nota_limpa = _sem_invisiveis(item["nota"])
            self.assertIsNone(
                NOTA_SENSIVEL.search(nota_limpa), item["origem"]
            )
            self.assertFalse(_nota_tem_documento(nota_limpa), item["origem"])
            self.assertFalse(
                _nota_tem_cartao_ou_ipv4(nota_limpa), item["origem"]
            )
            if item["destino"] is not None:
                self.assertTrue(
                    _caminho_canonico_relativo(item["destino"]),
                    item["origem"],
                )

    def test_manifesto_tem_esquema_exato(self):
        self._assert_esquema_exato(self.manifesto)

    def test_esquema_sintetico_com_campo_extra_ou_tipo_errado_e_bloqueado(self):
        mutacoes = (
            lambda m: m["arquivos"][0].update(autorizado_publicar=True),
            lambda m: m.update(autorizacao="publicar"),
            lambda m: m["arquivos"][0].pop("nota"),
            lambda m: m["arquivos"][0].update(bytes=True),
            lambda m: m["arquivos"][0].update(destino="../fora.md"),
            lambda m: m["arquivos"][0].update(
                nota="contato sintetico@example.invalid"
            ),
            lambda m: m["arquivos"][0].update(
                nota="contato sintetico [at] example.invalid"
            ),
            lambda m: m["arquivos"][0].update(
                nota="contato sintetico arroba example.invalid"
            ),
            lambda m: m["arquivos"][0].update(
                nota="doc sintetico 529.982.247-25"
            ),
            lambda m: m["arquivos"][0].update(
                nota="ligar (11) 98765-4321"
            ),
            lambda m: m["arquivos"][0].update(
                nota="secretKey: sintetico123456"
            ),
            lambda m: m["arquivos"][0].update(
                nota="Authorization: Token sintetico123456"
            ),
            lambda m: m["arquivos"][0].update(
                nota="ghp\u2060_sintetico123456"
            ),
            lambda m: m["arquivos"][0].update(origem="../../fora.md"),
            lambda m: m["arquivos"][0].update(origem="/fora.md"),
            lambda m: m["arquivos"][0].update(destino=""),
            lambda m: m["arquivos"][0].update(destino="..\\fora.md"),
            lambda m: m.update(base_vtx_core=int("1" * 40)),
            lambda m: m["arquivos"][0].update(repositorio="Outro/repo"),
            lambda m: m["arquivos"][0].update(classificacao="publico"),
            lambda m: m["arquivos"][0].update(
                nota="contato sintetico [arroba] example.invalid"
            ),
            lambda m: m["arquivos"][0].update(
                nota="contato sintetico @ example . invalid"
            ),
            lambda m: m["arquivos"][0].update(
                nota="doc sintetico 52998224725"
            ),
            lambda m: m["arquivos"][0].update(
                nota="doc sintetico 529 982 247 25"
            ),
            lambda m: m["arquivos"][0].update(
                nota="doc sintetico 11222333000181"
            ),
            lambda m: m["arquivos"][0].update(nota="ligar 11 98765-4321"),
            lambda m: m["arquivos"][0].update(nota="ligar 11987654321"),
            lambda m: m["arquivos"][0].update(
                nota="api key: sintetico123456"
            ),
            lambda m: m["arquivos"][0].update(
                nota="secret-key: sintetico123456"
            ),
            lambda m: m["arquivos"][0].update(
                nota='senha": "sintetico123456"'
            ),
            lambda m: m["arquivos"][0].update(
                nota="ver https://example.invalid/x"
            ),
            lambda m: m["arquivos"][0].update(
                nota="ver ftp://example.invalid/x"
            ),
            lambda m: m["arquivos"][0].update(nota="ver example.invalid/x"),
            lambda m: m["arquivos"][0].update(
                nota="Authorization: Digest sintetico123456"
            ),
            lambda m: m["arquivos"][0].update(destino="C:/fora.md"),
            lambda m: m["arquivos"][0].update(destino="docs/x.md "),
            lambda m: m["arquivos"][0].update(
                destino="docs/\u2060x.md"
            ),
            lambda m: m["arquivos"][0].update(
                nota="contato sintetico at example dot invalid"
            ),
            lambda m: m["arquivos"][0].update(
                nota="contato sintetico(at)example(dot)invalid"
            ),
            lambda m: m["arquivos"][0].update(
                nota="encryptionKey: sinteti" + "co123456"
            ),
            lambda m: m["arquivos"][0].update(
                nota="credencial: sintetico123456"
            ),
            lambda m: m["arquivos"][0].update(
                nota="passwd: sinteti" + "co123456"
            ),
            lambda m: m["arquivos"][0].update(
                nota="cookie: session=sintetico123456"
            ),
            lambda m: m["arquivos"][0].update(
                nota="jwt " + "eyJ" + "hbGciOiJIUzI1NiJ9.eyJzdWIiOiIxIn0.assinatura"
            ),
            lambda m: m["arquivos"][0].update(
                nota="glpat" + "-sintetico123456"
            ),
            lambda m: m["arquivos"][0].update(
                nota="chave privada: sintetico123456"
            ),
            lambda m: m["arquivos"][0].update(
                nota="bearer: sintetico123456"
            ),
            lambda m: m["arquivos"][0].update(nota="ver example dot invalid"),
            lambda m: m["arquivos"][0].update(
                nota="segredo: sinteti" + "co123456"
            ),
            lambda m: m["arquivos"][0].update(
                nota="credenciais: sinteti" + "co123456"
            ),
            lambda m: m["arquivos"][0].update(
                nota="autenticacao: sinteti" + "co123456"
            ),
            lambda m: m["arquivos"][0].update(
                nota="codigo_secreto: sinteti" + "co123456"
            ),
            lambda m: m["arquivos"][0].update(
                nota="bearer=sinteti" + "co123456"
            ),
            lambda m: m["arquivos"][0].update(
                nota="basic=sinteti" + "co123456"
            ),
            lambda m: m["arquivos"][0].update(
                nota="senha -> sinteti" + "co123456"
            ),
            lambda m: m["arquivos"][0].update(
                nota="chave-privada sinteti" + "co123456"
            ),
            lambda m: m["arquivos"][0].update(
                nota="contato sintetico [at] example [dot] invalid"
            ),
            lambda m: m["arquivos"][0].update(
                nota="doc sintetico 529-982-247-25"
            ),
            lambda m: m["arquivos"][0].update(
                nota="doc sintetico 11.222.333.0001-81"
            ),
            lambda m: m["arquivos"][0].update(nota="ligar (11) 3456-7890"),
            lambda m: m["arquivos"][0].update(nota="ver example.xyz/x"),
            lambda m: m["arquivos"][0].update(
                nota="ver //host.example.xyz/x"
            ),
            lambda m: m["arquivos"][0].update(
                nota="gho" + "_sintetico123456"
            ),
            lambda m: m["arquivos"][0].update(
                nota="sk_" + "live_sintetico123456"
            ),
            lambda m: m.update(base_vtx_core="0" * 40),
            # Variantes da segunda revisão do PR #759, só sintético.
            lambda m: m["arquivos"][0].update(nota="contato usuario <at> exemplo <dot> com"),
            lambda m: m["arquivos"][0].update(nota="usuario [a t] exemplo [.] com"),
            lambda m: m["arquivos"][0].update(nota="ver exemplo.me depois"),
            lambda m: m["arquivos"][0].update(nota="ver exemplo.top depois"),
            lambda m: m["arquivos"][0].update(nota="host fe80::1ff:fe23:4567 interno"),
            lambda m: m["arquivos"][0].update(nota="host 192 . 168 . 10 . 5 interno"),
            lambda m: m["arquivos"][0].update(nota="numero 4111.1111.1111.1111 anotado"),
            lambda m: m["arquivos"][0].update(nota="doc 529/982/247-25 anotado"),
            lambda m: m["arquivos"][0].update(nota="ligar 11.98765.4321 hoje"),
            lambda m: m["arquivos"][0].update(nota="ligar 0800 123 4567 hoje"),
            lambda m: m["arquivos"][0].update(nota="senhas: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="tokens: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="api.key = " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="api_key_id: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="senha \u2192 " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="pk_" + "live_" + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="hf_" + "Ab" * 8),
            lambda m: m["arquivos"][0].update(nota="gsk_" + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="xai-" + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="placa 00:1B:44:11:3A:B7 registrada"),
            lambda m: m["arquivos"][0].update(nota="usuario@exemplo\u2219com"),
            lambda m: m["arquivos"][0].update(nota="chave de acesso \u00e9 " + "x9" * 6),
            # Variantes da revisão do PR #759, só com sintético.
            lambda m: m["arquivos"][0].update(
                nota="contato sintetico {at} example {dot} invalid"
            ),
            lambda m: m["arquivos"][0].update(
                nota="contato sintetico {arroba} example {ponto} invalid"
            ),
            lambda m: m["arquivos"][0].update(nota="ver example . invalid"),
            lambda m: m["arquivos"][0].update(nota="ver example.museum/x"),
            lambda m: m["arquivos"][0].update(nota="ver example.info/x"),
            lambda m: m["arquivos"][0].update(
                nota="ver example\u3002invalid/x"
            ),
            lambda m: m["arquivos"][0].update(nota="host 192.0.2.10 interno"),
            lambda m: m["arquivos"][0].update(
                nota="ligar +55 11 9 8765-4321"
            ),
            lambda m: m["arquivos"][0].update(nota="ligar 11 9 8765 4321"),
            lambda m: m["arquivos"][0].update(
                nota="doc sintetico 529 982 247-25"
            ),
            lambda m: m["arquivos"][0].update(
                nota="doc sintetico 529982247-25"
            ),
            lambda m: m["arquivos"][0].update(
                nota="doc sintetico 11 222 333/0001-81"
            ),
            lambda m: m["arquivos"][0].update(
                nota="cartao sintetico 4111 1111 1111 1111"
            ),
            lambda m: m["arquivos"][0].update(
                nota="cartao sintetico 4111111111111111"
            ),
            lambda m: m["arquivos"][0].update(
                nota="senha e sintetico123456"
            ),
            lambda m: m["arquivos"][0].update(nota="senha sintetico123456"),
            lambda m: m["arquivos"][0].update(
                nota="api key e si" + "ntetico123456"
            ),
            lambda m: m["arquivos"][0].update(
                nota="auth: sintetico123456"
            ),
            lambda m: m["arquivos"][0].update(
                nota="xoxe" + "-sintetico123456"
            ),
            lambda m: m["arquivos"][0].update(
                nota="whsec" + "_sintetico123456"
            ),
            lambda m: m["arquivos"][0].update(
                nota="shpca" + "_sintetico123456"
            ),
            lambda m: m["arquivos"][0].update(
                nota="ya29" + ".sintetico123456"
            ),
            lambda m: m["arquivos"][0].update(
                nota="s\u0435nha: sintetico123456"
            ),
            lambda m: m["arquivos"][0].update(
                nota="s\u00e9nha: sintetico123456"
            ),
            # Variantes do follow-up pós-#759, só com sintético.
            lambda m: m["arquivos"][0].update(nota="usuario@exemplo\u00b7com"),
            lambda m: m["arquivos"][0].update(nota="usuario@exemplo\u30fbcom"),
            lambda m: m["arquivos"][0].update(nota="usuario@exemplo\u2022com"),
            lambda m: m["arquivos"][0].update(nota="usuario@exemplo\u16ebcom"),
            lambda m: m["arquivos"][0].update(nota="usuario [a-t] exemplo [.] com"),
            lambda m: m["arquivos"][0].update(nota="client_secret: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="client secret = " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="passcode: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="otp: 123456"),
            lambda m: m["arquivos"][0].update(nota="pin: 1234"),
            lambda m: m["arquivos"][0].update(nota="senha | " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="senha # " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="senha vale " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="senha ( " + "x9" * 6 + " )"),
            lambda m: m["arquivos"][0].update(nota="doc 529_982_247_25 anotado"),
            lambda m: m["arquivos"][0].update(
                nota="cartao 4111/1111/1111/1111 anotado"
            ),
            lambda m: m["arquivos"][0].update(
                nota="placa 001B.4411.3AB7 registrada"
            ),
            lambda m: m["arquivos"][0].update(nota="se\u03b7ha: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="dop_v1_" + "a1" * 10),
            lambda m: m["arquivos"][0].update(nota="sbp_" + "a1" * 10),
            lambda m: m["arquivos"][0].update(nota="pplx-" + "a1" * 10),
            # Variantes da revisão corretora do PR #773, só sintético.
            lambda m: m["arquivos"][0].update(nota="usuario@exemplo\u104acom"),
            lambda m: m["arquivos"][0].update(nota="usuario@exemplo\u1361com"),
            lambda m: m["arquivos"][0].update(nota="usuario@exemplo\u0589com"),
            lambda m: m["arquivos"][0].update(nota="usuario@exemplo\u17d4com"),
            lambda m: m["arquivos"][0].update(nota="pin 1234 anotado"),
            lambda m: m["arquivos"][0].update(nota="otp 123456 anotado"),
            lambda m: m["arquivos"][0].update(nota="passcode vale " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="client_secret " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="mfa: 123456"),
            lambda m: m["arquivos"][0].update(nota="2fa: 123456"),
            lambda m: m["arquivos"][0].update(nota="cvv: 123"),
            lambda m: m["arquivos"][0].update(nota="verification_code: 123456"),
            lambda m: m["arquivos"][0].update(nota="recovery_code: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="seed_phrase: alfa bravo"),
            lambda m: m["arquivos"][0].update(nota="senha ~ " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="senha ; " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="otp - 123456"),
            lambda m: m["arquivos"][0].update(nota="r8_" + "a1" * 10),
            lambda m: m["arquivos"][0].update(nota="sb_secret_" + "a1" * 10),
            lambda m: m["arquivos"][0].update(nota="shpat_" + "a1" * 10),
            lambda m: m["arquivos"][0].update(nota="doc 529:982:247-25 anotado"),
            lambda m: m["arquivos"][0].update(nota="cartao 4111;1111;1111;1111"),
            lambda m: m["arquivos"][0].update(nota="placa aabb ccdd eeff registrada"),
            lambda m: m["arquivos"][0].update(nota="passc0de: 123456"),
            lambda m: m["arquivos"][0].update(nota="cIient_secret: " + "x9" * 6),
            # Variantes da segunda revisão corretora do PR #773.
            lambda m: m["arquivos"][0].update(nota="usuario@exemplo\u16eccom"),
            lambda m: m["arquivos"][0].update(nota="usuario@exemplo\u1362com"),
            lambda m: m["arquivos"][0].update(nota="usuario@exemplo\u166ecom"),
            lambda m: m["arquivos"][0].update(nota="usuario@exemplo\u0964com"),
            lambda m: m["arquivos"][0].update(nota="usuario@exemplo\u22c5com"),
            lambda m: m["arquivos"][0].update(
                nota="usuario (a) exemplo (.) com"
            ),
            lambda m: m["arquivos"][0].update(nota="senha » " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="senha * " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="senha @ " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="senha \\ " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="api_secret: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(
                nota="webhook_secret: " + "x9" * 6
            ),
            lambda m: m["arquivos"][0].update(nota="signing_key: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="session_key: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="otp_code: 123456"),
            lambda m: m["arquivos"][0].update(nota="sms_code: 123456"),
            lambda m: m["arquivos"][0].update(nota="codigo_de_acesso: 123456"),
            lambda m: m["arquivos"][0].update(nota="secret: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="doc 529*982*247*25"),
            lambda m: m["arquivos"][0].update(nota="cartao 4111#1111#1111#1111"),
            lambda m: m["arquivos"][0].update(
                nota="placa aa_bb_cc_dd_ee_ff registrada"
            ),
            lambda m: m["arquivos"][0].update(
                nota="placa aabb-ccdd-eeff registrada"
            ),
            # Variantes da terceira revisão corretora do PR #773.
            lambda m: m["arquivos"][0].update(nota="AKID" + "A1" * 8),
            lambda m: m["arquivos"][0].update(nota="LTAI" + "A1" * 8),
            lambda m: m["arquivos"][0].update(nota="tan: 123456"),
            lambda m: m["arquivos"][0].update(nota="tan vale 123456"),
            lambda m: m["arquivos"][0].update(
                nota='Digest username="u9", response="a1b2c3"'
            ),
            lambda m: m["arquivos"][0].update(nota="digest: a1b2c3d4"),
            lambda m: m["arquivos"][0].update(nota="authenticator: 123456"),
            lambda m: m["arquivos"][0].update(
                nota="authenticator_code: 123456"
            ),
            lambda m: m["arquivos"][0].update(nota="chave_pix: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="pix: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(
                nota="service_account: " + "x9" * 6
            ),
            lambda m: m["arquivos"][0].update(nota="codigo: 123456"),
            lambda m: m["arquivos"][0].update(nota="code=123456"),
            lambda m: m["arquivos"][0].update(nota="codigo 123456 anotado"),
            lambda m: m["arquivos"][0].update(nota="senha < " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="senha [ " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="senha { " + "x9" * 6),
            # TLDs válidos fora da allowlist histórica e TLD IDN em A-label.
            lambda m: m["arquivos"][0].update(nota="ver portal.example.engineering/guia"),
            lambda m: m["arquivos"][0].update(nota="ver conta.example.finance/acesso"),
            lambda m: m["arquivos"][0].update(nota="ver api.example.security/v1"),
            lambda m: m["arquivos"][0].update(nota="ver portal.example.xn--p1ai/ajuda"),
            # Revisao corretora pos-#790: TLDs validos e esquemas restantes.
            lambda m: m["arquivos"][0].update(nota="ver conta.example.bank/acesso"),
            lambda m: m["arquivos"][0].update(nota="ver portal.example.clinic/agenda"),
            lambda m: m["arquivos"][0].update(nota="ver loja.example.shop/catalogo"),
            lambda m: m["arquivos"][0].update(nota="ver curso.example.university/turma"),
            lambda m: m["arquivos"][0].update(nota="ver portal.example.insurance/apolice"),
            lambda m: m["arquivos"][0].update(nota="ver jornal.example.news/edicao"),
            lambda m: m["arquivos"][0].update(nota="arquivo file:///tmp/exemplo"),
            lambda m: m["arquivos"][0].update(nota="repo git://exemplo/repo"),
            lambda m: m["arquivos"][0].update(nota="link ipfs://bafyexemplo"),
            lambda m: m["arquivos"][0].update(nota="link magnet:?xt=urn:btih:abc123"),
            lambda m: m["arquivos"][0].update(nota="stream rtsp://exemplo/live"),
            lambda m: m["arquivos"][0].update(nota="acesso telnet://exemplo"),
            lambda m: m["arquivos"][0].update(nota="diretorio ldaps://exemplo"),
            lambda m: m["arquivos"][0].update(nota="correio imaps://exemplo"),
            lambda m: m["arquivos"][0].update(nota="chamada sip:contato@exemplo"),
            lambda m: m["arquivos"][0].update(nota="anexo data:text/plain;base64,QUJD"),
            # Revisao corretora rodada 12:05: TLDs/esquemas restantes.
            lambda m: m["arquivos"][0].update(nota="ver portal.example.business/guia"),
            lambda m: m["arquivos"][0].update(nota="ver portal.example.computer/guia"),
            lambda m: m["arquivos"][0].update(nota="ver portal.example.hosting/guia"),
            lambda m: m["arquivos"][0].update(nota="ver portal.example.international/guia"),
            lambda m: m["arquivos"][0].update(nota="ver portal.example.foundation/guia"),
            lambda m: m["arquivos"][0].update(nota="ver portal.example.team/guia"),
            lambda m: m["arquivos"][0].update(nota="ver portal.example.wiki/guia"),
            lambda m: m["arquivos"][0].update(nota="ver portal.example.zone/guia"),
            lambda m: m["arquivos"][0].update(nota="ver portal.example.city/guia"),
            lambda m: m["arquivos"][0].update(nota="ver portal.example.live/guia"),
            lambda m: m["arquivos"][0].update(nota="ver portal.example.host/guia"),
            lambda m: m["arquivos"][0].update(nota="ver portal.example.one/guia"),
            lambda m: m["arquivos"][0].update(nota="link javascript:exemplo"),
            lambda m: m["arquivos"][0].update(nota="link blob:exemplo"),
            lambda m: m["arquivos"][0].update(nota="link chrome://exemplo"),
            lambda m: m["arquivos"][0].update(nota="link mqtt://exemplo"),
            lambda m: m["arquivos"][0].update(nota="link kafka://exemplo"),
            lambda m: m["arquivos"][0].update(nota="link grpc://exemplo"),
            lambda m: m["arquivos"][0].update(nota="link neo4j://exemplo"),
            lambda m: m["arquivos"][0].update(nota="link litecoin:exemplo"),
            lambda m: m["arquivos"][0].update(nota="link solana:exemplo"),
            lambda m: m["arquivos"][0].update(nota="password_hash: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="mnemonic_phrase: alfa bravo"),
            lambda m: m["arquivos"][0].update(nota="seed_words: alfa bravo"),
            lambda m: m["arquivos"][0].update(nota="db_pass: " + "x9" * 6),
            # Variantes do follow-up pós-#773, só com sintético.
            lambda m: m["arquivos"][0].update(nota="passphrase: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="mnemonic: alfa bravo"),
            lambda m: m["arquivos"][0].update(nota="seed: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="assinatura: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="hmac: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="dsn: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(
                nota="connection_string: " + "x9" * 6
            ),
            lambda m: m["arquivos"][0].update(nota="database_url: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="webhook: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="csrf: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="nonce: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="senha_admin: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="senha_mestra: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(
                nota="token_de_acesso: " + "x9" * 6
            ),
            lambda m: m["arquivos"][0].update(nota="chave_de_api: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="chave_mestra: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="chave ssh: " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="username: usuario9"),
            lambda m: m["arquivos"][0].update(nota="login: usuario9"),
            lambda m: m["arquivos"][0].update(nota="rg: 123456789"),
            lambda m: m["arquivos"][0].update(nota="cnh: 12345678901"),
            lambda m: m["arquivos"][0].update(nota="passaporte: AB1234567"),
            lambda m: m["arquivos"][0].update(nota="senha , " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="senha . " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="senha ) " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="senha ] " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="senha } " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="senha \u00a7 " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="senha \u00b6 " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="senha \u2020 " + "x9" * 6),
            lambda m: m["arquivos"][0].update(nota="senha igual a " + "x9" * 6),
            lambda m: m["arquivos"][0].update(
                nota="senha definida como " + "x9" * 6
            ),
            lambda m: m["arquivos"][0].update(nota="re_" + "a1" * 10),
            lambda m: m["arquivos"][0].update(nota="pypi-" + "a1" * 10),
            lambda m: m["arquivos"][0].update(nota="GOCSPX-" + "a1" * 10),
            lambda m: m["arquivos"][0].update(nota="sq0csp-" + "a1" * 10),
            lambda m: m["arquivos"][0].update(nota="doo_v1_" + "a1" * 10),
            lambda m: m["arquivos"][0].update(nota="dor_v1_" + "a1" * 10),
            lambda m: m["arquivos"][0].update(nota="ver exemplo.local depois"),
            lambda m: m["arquivos"][0].update(nota="ver exemplo.internal depois"),
            lambda m: m["arquivos"][0].update(nota="ver exemplo.onion depois"),
            lambda m: m["arquivos"][0].update(nota="ver exemplo.zip depois"),
            lambda m: m["arquivos"][0].update(nota="ver exemplo.eth depois"),
            lambda m: m["arquivos"][0].update(nota="mailto:usuario"),
            lambda m: m["arquivos"][0].update(nota="tel:+5511987654321"),
            lambda m: m["arquivos"][0].update(nota="ssh://localhost/x"),
            lambda m: m["arquivos"][0].update(nota="ws://localhost/x"),
            lambda m: m["arquivos"][0].update(
                nota="postgres://usuario:x9@hostinterno/db"
            ),
            lambda m: m["arquivos"][0].update(nota="doc 529,982,247,25"),
            lambda m: m["arquivos"][0].update(nota="cartao 4111,1111,1111,1111"),
            lambda m: m["arquivos"][0].update(
                nota="doc 529\u2013982\u2013247\u201325"
            ),
            lambda m: m["arquivos"][0].update(
                nota="cartao 4111\u20131111\u20131111\u20131111"
            ),
            lambda m: m["arquivos"][0].update(nota="ligar 11-98765-4321 hoje"),
            lambda m: m["arquivos"][0].update(nota="ligar 11_98765_4321 hoje"),
            lambda m: m["arquivos"][0].update(nota="ligar 11-3456-7890 hoje"),
            lambda m: m["arquivos"][0].update(nota="usuario [a] exemplo [.] com"),
            lambda m: m["arquivos"][0].update(nota="codigo: 123-456 anotado"),
            lambda m: m["arquivos"][0].update(nota="code 123 456 anotado"),
        )
        for mutacao in mutacoes:
            alterado = deepcopy(self.manifesto)
            mutacao(alterado)
            with self.assertRaises(AssertionError):
                self._assert_esquema_exato(alterado)

    def test_nota_legitima_sintetica_nao_e_sobre_bloqueada(self):
        for nota in (
            "arquivo objetos-ifc.md classificado no manifesto",
            "reuniao as 12:30:45 registrada na nota",
            "versao 1.2.3 do documento interno",
            "23 documentos internos aguardando destino privado",
            "documentação de produto; copiar só com destino privado",
            "senha no cofre, sem valor na nota",
            "senha é obrigatória no destino",
            "token de acesso guardado no cofre",
            "versao 1.2.3 do documento",
            "contagem 12345678901 itens",
            "cartao sem luhn 4111 1111 1111 1112",
            "documentação revisada. Com destino privado, copiar",
            "pin de versao registrado na nota",
            "client secret guardado no cofre sem valor",
            "item \u2022 outro item da lista interna",
            "data 18/12/2026 registrada na nota",
            "mfa obrigatorio no destino, sem valor",
            "cvv nao registrado na nota",
            "otp no cofre sem valor na nota",
            "item \u104a outro item da lista interna",
            "senha - obrigatoria no destino",
            "item \u1362 outro item da lista interna",
            "senha + token no cofre sem valor",
            "api secret guardado no cofre sem valor",
            "otp code no cofre sem valor na nota",
            "contagem 1,2,3 itens registrados",
            "secret guardado no cofre sem valor",
            "tan registrado sem valor na nota",
            "digest do arquivo conferido sem valor",
            "digest sha256 conferido na nota",
            "authenticator obrigatorio sem valor",
            "pix registrado sem valor na nota",
            "service account sem valor na nota",
            "codigo: VTX-187 registrado na nota",
            "senha < obrigatoria no destino",
            "tanque interno registrado na nota",
            "arquivo PRD.md e README.md revisados na nota",
            "versao 1.2.3 do documento interno, sem URL",
            "documentacao interna aguardando destino privado",
            "passphrase no cofre sem valor na nota",
            "seed registrada sem valor na nota",
            "assinatura do documento conferida na nota",
            "webhook registrado sem valor na nota",
            "login registrado sem valor na nota",
            "rg nao registrado na nota",
            "senha, token no cofre sem valor",
            "item \u00a7 outro item da lista interna",
            "codigo: 123 registrado na nota",
            "usuario [a] lista interna registrada",
            "nota sobre banco, clinica e escola sem destino",
            "arquivo de arte e musica classificado na nota",
            "loja e mercado internos sem endereco na nota",
            "data: 2026-12-18 registrada na nota",
            "familia e criancas no escopo da migracao",
            "nota sobre javascript: linguagem do documento",
            "about: documento interno registrado",
            "equipe team registrada na nota",
            "arquivo config.yaml e dados.json revisados",
            "script deploy.sh e consulta.sql revisados",
            "pagina index.html e estilo.css revisados",
            "modulo app.py e teste.ts revisados",
            "nota sobre cidade, igreja e escola sem destino",
            "banda e show internos sem endereco",
            "arquivo de audio e video classificado",
            "live registrada sem endereco na nota",
            "host registrado sem valor na nota",
        ):
            alterado = deepcopy(self.manifesto)
            alterado["arquivos"][0]["nota"] = nota
            self._assert_esquema_exato(alterado)

    def test_followup_pos_789_rejeita_variantes_restantes(self):
        # Follow-up do produtor pós-#789 (rodada watchdog 12:05), só
        # sintético: TLDs/ccTLDs, esquemas de banco/armazenamento/
        # aplicativo e palavras-chave de contato/documento restantes
        # escapavam da nota livre; fechados no mesmo contrato.
        recusadas = (
            "ver exemplo.ads depois",
            "ver exemplo.africa depois",
            "ver exemplo.analytics depois",
            "ver exemplo.android depois",
            "ver exemplo.archi depois",
            "ver exemplo.autos depois",
            "ver exemplo.basketball depois",
            "ver exemplo.blackfriday depois",
            "ver exemplo.career depois",
            "ver exemplo.christmas depois",
            "ver exemplo.cricket depois",
            "ver exemplo.feedback depois",
            "ver exemplo.llc depois",
            "ver exemplo.photos depois",
            "ver exemplo.accountant depois",
            "ver exemplo.es depois",
            "ver exemplo.pt depois",
            "ver exemplo.eu depois",
            "ver exemplo.it depois",
            "ver exemplo.nl depois",
            "ver exemplo.mx depois",
            "ver exemplo.ar depois",
            "ver exemplo.au depois",
            "ver exemplo.nz depois",
            "ver exemplo.ru depois",
            "ver exemplo.tr depois",
            "ver exemplo.pl depois",
            "ver exemplo.se depois",
            "ver exemplo.fi depois",
            "ver exemplo.dk depois",
            "ver exemplo.ie depois",
            "ver exemplo.gr depois",
            "ver exemplo.cz depois",
            "ver exemplo.hu depois",
            "ver exemplo.ro depois",
            "ver exemplo.ua depois",
            "ver exemplo.il depois",
            "ver exemplo.ae depois",
            "ver exemplo.sa depois",
            "ver exemplo.cl depois",
            "ver exemplo.pe depois",
            "ver exemplo.ve depois",
            "ver exemplo.uy depois",
            "ver exemplo.bo depois",
            "ver exemplo.ec depois",
            "ver exemplo.be depois",
            "ver exemplo.ch depois",
            "ver exemplo.at depois",
            "ver exemplo.sg depois",
            "ver exemplo.hk depois",
            "ver exemplo.tw depois",
            "ver exemplo.kr depois",
            "ver exemplo.za depois",
            "ver exemplo.ng depois",
            "ver exemplo.ke depois",
            "ver exemplo.eg depois",
            "ver exemplo.ma depois",
            "ver exemplo.qa depois",
            "ver exemplo.kw depois",
            "ver exemplo.om depois",
            "ver exemplo.jo depois",
            "ver exemplo.lb depois",
            "ver mongodb+srv://exemplo/x",
            "ver mariadb://exemplo/x",
            "ver sqlite://exemplo/x",
            "ver oracle://exemplo/x",
            "ver sqlserver://exemplo/x",
            "ver mssql://exemplo/x",
            "ver cockroachdb://exemplo/x",
            "ver clickhouse://exemplo/x",
            "ver snowflake://exemplo/x",
            "ver bigquery://exemplo/x",
            "ver duckdb://exemplo/x",
            "ver opensearch://exemplo/x",
            "ver solr://exemplo/x",
            "ver etcd://exemplo/x",
            "ver consul://exemplo/x",
            "ver vault://exemplo/x",
            "ver s3://exemplo/x",
            "ver gs://exemplo/x",
            "ver gcs://exemplo/x",
            "ver abfs://exemplo/x",
            "ver wasbs://exemplo/x",
            "ver hdfs://exemplo/x",
            "ver webhdfs://exemplo/x",
            "ver ftps://exemplo/x",
            "ver scp://exemplo/x",
            "ver rsync://exemplo/x",
            "ver nfs://exemplo/x",
            "ver smb://exemplo/x",
            "ver cifs://exemplo/x",
            "ver afp://exemplo/x",
            "ver dav://exemplo/x",
            "ver davs://exemplo/x",
            "ver webdav://exemplo/x",
            "ver svn://exemplo/x",
            "ver hg://exemplo/x",
            "ver bzr://exemplo/x",
            "ver amqps://exemplo/x",
            "ver rediss://exemplo/x",
            "ver thrift://exemplo/x",
            "ver snmp://exemplo/x",
            "ver tftp://exemplo/x",
            "ver dns://exemplo/x",
            "ver ntp://exemplo/x",
            "ver sntp://exemplo/x",
            "ver rtmps://exemplo/x",
            "ver webrtc://exemplo/x",
            "ver mysql2://exemplo/x",
            "abrir vscode://exemplo/x",
            "abrir cursor://exemplo/x",
            "abrir slack://exemplo/x",
            "abrir discord://exemplo/x",
            "abrir steam://exemplo/x",
            "abrir obsidian://exemplo/x",
            "abrir notion://exemplo/x",
            "abrir figma://exemplo/x",
            "abrir webcal://exemplo/x",
            "abrir feed://exemplo/x",
            "abrir rss://exemplo/x",
            "abrir jabber://exemplo/x",
            "abrir spotify:exemplo",
            "abrir telegram:exemplo",
            "abrir skype:exemplo",
            "abrir zoommtg:exemplo",
            "abrir msteams:exemplo",
            "abrir callto:exemplo",
            "abrir facetime:exemplo",
            "ver urn:exemplo:123",
            "ver geo:-23,-46",
            "ver turns:exemplo",
            "usuario: sintetico123",
            "user_name: sintetico123",
            "nome de usuario: sintetico123",
            "email: sintetico123",
            "e-mail: sintetico123",
            "telefone: sintetico123",
            "celular: sintetico123",
            "whatsapp: sintetico123",
            "endereco: rua sintetica 123",
            "cpf: sintetico123",
            "cnpj: sintetico123",
            "pis: sintetico123",
            "pasep: sintetico123",
            "nis: sintetico123",
            "titulo de eleitor: sintetico123",
            "conta bancaria: sintetico123",
            "agencia: sintetico123",
            "iban: sintetico123",
            "cartao de credito: sintetico123",
            "numero do cartao: sintetico123",
            "pass_phrase: sintetico123",
            "secret_phrase: sintetico123",
            "segredo compartilhado: sintetico123",
            "credencial de acesso: sintetico123",
            "cookie_value: sintetico123",
            "client_id: sintetico123",
            "conn_str: sintetico123",
            "db_url: sintetico123",
            "redis_url: sintetico123",
            "mongo_uri: sintetico123",
            "database_uri: sintetico123",
            "connection_uri: sintetico123",
            "endpoint: sintetico123",
            "hostname: sintetico123",
            "salt: sintetico123",
            "doi: 10.1234/exemplo",
            "isbn: sintetico123",
            "issn: sintetico123",
            "DefaultEndpointsProtocol=https;AccountName=sintetico",
            "shared_access_signature: sintetico123",
        )
        for nota in recusadas:
            alterado = deepcopy(self.manifesto)
            alterado["arquivos"][0]["nota"] = nota
            with self.assertRaises(AssertionError, msg=nota):
                self._assert_esquema_exato(alterado)
        for nota in (
            "nota sobre carreira e fotos da equipe sem destino",
            "modulo app.py e teste.ts revisados na nota",
            "arquivo exemplo.rs e exemplo.go revisados",
            "script exemplo.sh e pagina exemplo.md revisados",
            "usuario sem valor na nota interna",
            "email sem valor na nota interna",
            "telefone sem valor na nota interna",
            "endereco sem valor na nota interna",
            "cpf sem valor na nota interna",
            "agencia sem valor na nota interna",
            "conta sem valor na nota interna",
            "cartao sem numero na nota interna",
            "segredo de justica registrado na nota",
            "endpoint sem valor na nota interna",
            "hostname sem valor na nota interna",
            "salt sem valor na nota interna",
            "nota sobre spotify: musica do documento",
            "nota sobre slack sem destino na prosa",
            "nota sobre discord sem destino na prosa",
            "swift: linguagem do documento interno",
            "documentacao interna aguardando destino privado",
        ):
            alterado = deepcopy(self.manifesto)
            alterado["arquivos"][0]["nota"] = nota
            self._assert_esquema_exato(alterado)


    def test_revisao_802_rejeita_variantes_restantes(self):
        # Revisão corretora independente do PR #802 (rodada
        # watchdog 12:05), só sintético: TLDs geográficos,
        # ccTLDs, esquemas e palavras-chave restantes
        # escapavam da nota livre; fechados no mesmo contrato.
        recusadas = (
            "ver exemplo.amsterdam depois",
            "ver exemplo.berlin depois",
            "ver exemplo.boston depois",
            "ver exemplo.casa depois",
            "ver exemplo.gmbh depois",
            "ver exemplo.irish depois",
            "ver exemplo.juegos depois",
            "ver exemplo.page depois",
            "ver exemplo.london depois",
            "ver exemplo.paris depois",
            "ver exemplo.tokyo depois",
            "ver exemplo.nyc depois",
            "ver exemplo.miami depois",
            "ver exemplo.vegas depois",
            "ver exemplo.sydney depois",
            "ver exemplo.melbourne depois",
            "ver exemplo.cologne depois",
            "ver exemplo.hamburg depois",
            "ver exemplo.bayern depois",
            "ver exemplo.nrw depois",
            "ver exemplo.wien depois",
            "ver exemplo.tirol depois",
            "ver exemplo.brussels depois",
            "ver exemplo.gent depois",
            "ver exemplo.madrid depois",
            "ver exemplo.barcelona depois",
            "ver exemplo.eus depois",
            "ver exemplo.gal depois",
            "ver exemplo.corsica depois",
            "ver exemplo.bzh depois",
            "ver exemplo.alsace depois",
            "ver exemplo.cancerresearch depois",
            "ver exemplo.abogado depois",
            "ver exemplo.id depois",
            "ver exemplo.ph depois",
            "ver exemplo.pk depois",
            "ver exemplo.th depois",
            "ver exemplo.vn depois",
            "ver exemplo.my depois",
            "ver exemplo.no depois",
            "ver exemplo.lt depois",
            "ver exemplo.lv depois",
            "ver exemplo.ee depois",
            "ver exemplo.hr depois",
            "ver exemplo.sk depois",
            "ver exemplo.si depois",
            "ver exemplo.bg depois",
            "ver exemplo.ba depois",
            "ver exemplo.mk depois",
            "ver exemplo.al depois",
            "ver exemplo.ge depois",
            "ver exemplo.am depois",
            "ver exemplo.az depois",
            "ver exemplo.kz depois",
            "ver exemplo.uz depois",
            "ver exemplo.by depois",
            "ver exemplo.lu depois",
            "ver exemplo.mt depois",
            "ver exemplo.cy depois",
            "ver exemplo.is depois",
            "ver exemplo.li depois",
            "ver exemplo.mc depois",
            "ver exemplo.ad depois",
            "ver exemplo.sm depois",
            "ver exemplo.va depois",
            "ver exemplo.gi depois",
            "ver exemplo.je depois",
            "ver exemplo.gg depois",
            "ver exemplo.im depois",
            "ver exemplo.fo depois",
            "ver exemplo.gl depois",
            "ver exemplo.ky depois",
            "ver exemplo.bm depois",
            "ver exemplo.bs depois",
            "ver exemplo.bb depois",
            "ver exemplo.jm depois",
            "ver exemplo.tt depois",
            "ver exemplo.do depois",
            "ver exemplo.pr depois",
            "ver exemplo.pa depois",
            "ver exemplo.cr depois",
            "ver exemplo.gt depois",
            "ver exemplo.hn depois",
            "ver exemplo.ni depois",
            "ver exemplo.sv depois",
            "ver exemplo.cu depois",
            "ver couchbase://exemplo depois",
            "ver arangodb://exemplo depois",
            "ver influxdb://exemplo depois",
            "ver tidb://exemplo depois",
            "ver surrealdb://exemplo depois",
            "ver rethinkdb://exemplo depois",
            "ver orientdb://exemplo depois",
            "ver memsql://exemplo depois",
            "ver presto://exemplo depois",
            "ver trino://exemplo depois",
            "ver hive://exemplo depois",
            "ver spark://exemplo depois",
            "ver finger://exemplo depois",
            "ver whois://exemplo depois",
            "ver tg://exemplo depois",
            "ver signal://exemplo depois",
            "ver viber://exemplo depois",
            "ver line://exemplo depois",
            "ver weixin://exemplo depois",
            "ver alipay://exemplo depois",
            "ver vscode-insiders://exemplo depois",
            "ver jetbrains://exemplo depois",
            "ver idea://exemplo depois",
            "ver pycharm://exemplo depois",
            "ver webstorm://exemplo depois",
            "ver androidstudio://exemplo depois",
            "ver xcode://exemplo depois",
            "ver itunes://exemplo depois",
            "ver appstore://exemplo depois",
            "ver market://exemplo depois",
            "ver itms-apps://exemplo depois",
            "ver zoomus://exemplo depois",
            "ver webex://exemplo depois",
            "ver gotomeeting://exemplo depois",
            "ver ringcentral://exemplo depois",
            "ver evernote://exemplo depois",
            "ver onenote://exemplo depois",
            "ver bear://exemplo depois",
            "ver omnifocus://exemplo depois",
            "ver todoist://exemplo depois",
            "ver safari-extension://exemplo depois",
            "ver edge://exemplo depois",
            "ver brave://exemplo depois",
            "ver opera://exemplo depois",
            "ver firefox://exemplo depois",
            "ver minio://exemplo depois",
            "ver ceph://exemplo depois",
            "postgres_url: exemplo123",
            "mysql_url: exemplo123",
            "sqlite_url: exemplo123",
            "rabbitmq_url: exemplo123",
            "elasticsearch_url: exemplo123",
            "supabase_url: exemplo123",
            "firebase_url: exemplo123",
            "storage_url: exemplo123",
            "bucket_name: exemplo123",
            "s3_bucket: exemplo123",
            "phone_number: exemplo123",
            "mobile_number: exemplo123",
            "cell_phone: exemplo123",
            "fone: exemplo123",
            "ramal: exemplo123",
            "address: exemplo123",
            "street_address: exemplo123",
            "zip_code: exemplo123",
            "cep: exemplo123",
            "postal_code: exemplo123",
            "data_nascimento: exemplo123",
            "birth_date: exemplo123",
            "date_of_birth: exemplo123",
            "dob: exemplo123",
            "nome_completo: exemplo123",
            "full_name: exemplo123",
            "first_name: exemplo123",
            "last_name: exemplo123",
            "sobrenome: exemplo123",
            "nome_da_mae: exemplo123",
            "estado_civil: exemplo123",
            "ctps: exemplo123",
            "cartao_sus: exemplo123",
            "bank_account: exemplo123",
            "account_number: exemplo123",
            "routing_number: exemplo123",
            "swift_code: exemplo123",
        )
        for nota in recusadas:
            alterado = deepcopy(self.manifesto)
            alterado["arquivos"][0]["nota"] = nota
            with self.assertRaises(AssertionError, msg=nota):
                self._assert_esquema_exato(alterado)
        for nota in (
            "nota sobre casa e pagina sem destino",
            "nota sobre londres e paris sem destino",
            "arquivo exemplo.so e exemplo.in revisados",
            "arquivo exemplo.ml e exemplo.lua revisados",
            "pagina exemplo.php e estilo exemplo.css revisados",
            "dados exemplo.json e exemplo.yaml revisados",
            "cidade: Sul na nota interna",
            "contato sem valor na nota interna",
            "cep sem numero na nota interna",
            "nome completo do projeto na nota",
            "data de nascimento do projeto na nota",
            "bucket de fotos da equipe sem destino",
            "endereco do documento interno sem valor",
            "nota sobre signal: mensageiro do documento",
            "nota sobre edge: navegador do documento",
            "nota sobre idea: ferramenta do documento",
            "documentacao interna aguardando destino privado",
        ):
            alterado = deepcopy(self.manifesto)
            alterado["arquivos"][0]["nota"] = nota
            self._assert_esquema_exato(alterado)

    def test_revisao_802_redespacho_rejeita_variantes_restantes(self):
        # Redespacho do revisor corretor do PR #802 (rodada
        # watchdog 12:35), só sintético: TLDs, esquemas e
        # palavras-chave restantes escapavam da HEAD despachada
        # 12ab35ce; fechados no mesmo contrato.
        recusadas = (
            "ver exemplo.wtf depois",
            "ver exemplo.ing depois",
            "ver exemplo.meme depois",
            "ver exemplo.esq depois",
            "ver exemplo.box depois",
            "ver exemplo.bot depois",
            "ver exemplo.car depois",
            "ver exemplo.scot depois",
            "ver exemplo.wales depois",
            "ver exemplo.cymru depois",
            "ver exemplo.koeln depois",
            "ver exemplo.tienda depois",
            "ver exemplo.viajes depois",
            "ver exemplo.vuelos depois",
            "ver exemplo.ltda depois",
            "ver exemplo.sarl depois",
            "ver exemplo.inc depois",
            "ver exemplo.xxx depois",
            "ver exemplo.eat depois",
            "ver exemplo.new depois",
            "ver wa://exemplo depois",
            "ver fb://exemplo depois",
            "ver instagram://exemplo depois",
            "ver twitter://exemplo depois",
            "ver linkedin://exemplo depois",
            "ver tiktok://exemplo depois",
            "ver youtube://exemplo depois",
            "ver twitch://exemplo depois",
            "ver reddit://exemplo depois",
            "ver sublime://exemplo depois",
            "ver vivaldi://exemplo depois",
            "ver arc://exemplo depois",
            "ver zmq://exemplo depois",
            "ver zeromq://exemplo depois",
            "ver rabbitmq://exemplo depois",
            "ver scylla://exemplo depois",
            "ver tigergraph://exemplo depois",
            "ver daytime://exemplo depois",
            "ver echo://exemplo depois",
            "ver chargen://exemplo depois",
            "ver ms-word:exemplo depois",
            "ver ms-excel:exemplo depois",
            "ver ms-powerpoint:exemplo depois",
            "ver ms-outlook:exemplo depois",
            "ver ms-teams:exemplo depois",
            "ver bitcoin-cash:exemplo depois",
            "matricula: exemplo123",
            "prontuario: exemplo123",
            "tenant_id: exemplo123",
            "customer_id: exemplo123",
            "subscription_id: exemplo123",
            "workspace_id: exemplo123",
            "project_id: exemplo123",
            "user_id: exemplo123",
            "account_id: exemplo123",
            "org_id: exemplo123",
            "jwt: exemplo123",
            "certificado: exemplo123",
            "certificate: exemplo123",
            "keystore: exemplo123",
            "truststore: exemplo123",
            "orcid: exemplo123",
            "linha digitavel: exemplo123",
            "codigo de barras: exemplo123",
            "boleto: exemplo123",
            "senha do wifi: exemplo123",
            "senha da rede: exemplo123",
        )
        for nota in recusadas:
            alterado = deepcopy(self.manifesto)
            alterado["arquivos"][0]["nota"] = nota
            with self.assertRaises(AssertionError, msg=nota):
                self._assert_esquema_exato(alterado)
        for nota in (
            "nota sobre caixa e robo sem destino",
            "nota sobre carro e viagem sem destino",
            "nota sobre rede social sem perfil",
            "matricula sem valor na nota interna",
            "projeto sem identificador na nota interna",
            "certificado sem valor na nota interna",
            "boleto sem numero na nota interna",
            "senha do documento interno sem valor",
            "arquivo exemplo.so e exemplo.in revisados",
            "dados exemplo.json e exemplo.yaml revisados",
            "documentacao interna aguardando destino privado",
        ):
            alterado = deepcopy(self.manifesto)
            alterado["arquivos"][0]["nota"] = nota
            self._assert_esquema_exato(alterado)

    def test_followup_pos_802_rejeita_variantes_restantes(self):
        # Follow-up do produtor pós-#802 (rodada watchdog
        # 12:35), só sintético: esquemas sociais/de
        # produtividade, ccTLDs restantes e palavras-chave
        # de identificador/link/host com valor escapavam
        # da main 26c864ac; fechados no mesmo contrato.
        recusadas = (
            "ver pinterest://exemplo depois",
            "ver snapchat://exemplo depois",
            "ver zoom://exemplo depois",
            "ver teams://exemplo depois",
            "ver imessage://exemplo depois",
            "ver messenger://exemplo depois",
            "ver wechat://exemplo depois",
            "ver qq://exemplo depois",
            "ver kakao://exemplo depois",
            "ver bitbucket://exemplo depois",
            "ver gitlab://exemplo depois",
            "ver github://exemplo depois",
            "ver gist://exemplo depois",
            "ver sourcegraph://exemplo depois",
            "ver jira://exemplo depois",
            "ver confluence://exemplo depois",
            "ver trello://exemplo depois",
            "ver asana://exemplo depois",
            "ver monday://exemplo depois",
            "ver clickup://exemplo depois",
            "ver airtable://exemplo depois",
            "ver miro://exemplo depois",
            "ver canva://exemplo depois",
            "ver dropbox://exemplo depois",
            "ver box://exemplo depois",
            "ver drive://exemplo depois",
            "ver onedrive://exemplo depois",
            "ver icloud://exemplo depois",
            "ver exemplo.ao depois",
            "ver exemplo.bf depois",
            "ver exemplo.bj depois",
            "ver exemplo.bw depois",
            "ver exemplo.cd depois",
            "ver exemplo.cg depois",
            "ver exemplo.ci depois",
            "ver exemplo.cm depois",
            "ver exemplo.cv depois",
            "ver exemplo.dj depois",
            "ver exemplo.dz depois",
            "ver exemplo.er depois",
            "ver exemplo.et depois",
            "ver exemplo.ga depois",
            "ver exemplo.gh depois",
            "ver exemplo.gm depois",
            "ver exemplo.gn depois",
            "ver exemplo.gq depois",
            "ver exemplo.gw depois",
            "ver exemplo.km depois",
            "ver exemplo.lr depois",
            "ver exemplo.ls depois",
            "ver exemplo.ly depois",
            "ver exemplo.mg depois",
            "ver exemplo.mr depois",
            "ver exemplo.mu depois",
            "ver exemplo.mw depois",
            "ver exemplo.mz depois",
            "ver exemplo.na depois",
            "ver exemplo.ne depois",
            "ver exemplo.rw depois",
            "ver exemplo.sc depois",
            "ver exemplo.sd depois",
            "ver exemplo.sl depois",
            "ver exemplo.sn depois",
            "ver exemplo.ss depois",
            "ver exemplo.st depois",
            "ver exemplo.sz depois",
            "ver exemplo.td depois",
            "ver exemplo.tg depois",
            "ver exemplo.tn depois",
            "ver exemplo.tz depois",
            "ver exemplo.ug depois",
            "ver exemplo.zm depois",
            "ver exemplo.zw depois",
            "ver exemplo.af depois",
            "ver exemplo.bd depois",
            "ver exemplo.bh depois",
            "ver exemplo.bn depois",
            "ver exemplo.bt depois",
            "ver exemplo.fm depois",
            "ver exemplo.iq depois",
            "ver exemplo.ir depois",
            "ver exemplo.kh depois",
            "ver exemplo.kp depois",
            "ver exemplo.la depois",
            "ver exemplo.lk depois",
            "ver exemplo.mm depois",
            "ver exemplo.mn depois",
            "ver exemplo.mo depois",
            "ver exemplo.mv depois",
            "ver exemplo.np depois",
            "ver exemplo.ps depois",
            "ver exemplo.sy depois",
            "ver exemplo.tj depois",
            "ver exemplo.tm depois",
            "ver exemplo.ye depois",
            "ver exemplo.ax depois",
            "ver exemplo.sj depois",
            "ver exemplo.ag depois",
            "ver exemplo.aw depois",
            "ver exemplo.bz depois",
            "ver exemplo.dm depois",
            "ver exemplo.gd depois",
            "ver exemplo.gy depois",
            "ver exemplo.ht depois",
            "ver exemplo.kn depois",
            "ver exemplo.lc depois",
            "ver exemplo.ms depois",
            "ver exemplo.sr depois",
            "ver exemplo.sx depois",
            "ver exemplo.tc depois",
            "ver exemplo.vc depois",
            "ver exemplo.vg depois",
            "ver exemplo.vi depois",
            "ver exemplo.as depois",
            "ver exemplo.ck depois",
            "ver exemplo.fj depois",
            "ver exemplo.gu depois",
            "ver exemplo.ki depois",
            "ver exemplo.mh depois",
            "ver exemplo.mp depois",
            "ver exemplo.nc depois",
            "ver exemplo.nf depois",
            "ver exemplo.nr depois",
            "ver exemplo.nu depois",
            "ver exemplo.pf depois",
            "ver exemplo.pg depois",
            "ver exemplo.pw depois",
            "ver exemplo.sb depois",
            "ver exemplo.to depois",
            "ver exemplo.vu depois",
            "ver exemplo.ws depois",
            "ver exemplo.tk depois",
            "ver exemplo.aq depois",
            "ver exemplo.bv depois",
            "ver exemplo.hm depois",
            "ver exemplo.tf depois",
            "ver exemplo.um depois",
            "db_host: exemplo123",
            "database_host: exemplo123",
            "redis_port: exemplo123",
            "codigo_acesso: exemplo123",
            "codigo_seguranca: exemplo123",
            "chave_acesso: exemplo123",
            "certificado_digital: exemplo123",
            "assinatura_digital: exemplo123",
            "token_acesso: exemplo123",
            "imei: exemplo123",
            "imsi: exemplo123",
            "ipv4: exemplo123",
            "ipv6: exemplo123",
            "host_name: exemplo123",
            "domain_name: exemplo123",
            "subdomain: exemplo123",
            "link_acesso: exemplo123",
            "convite_link: exemplo123",
            "reset_link: exemplo123",
            "magic_link: exemplo123",
            "verification_link: exemplo123",
            "download_link: exemplo123",
            "public_link: exemplo123",
            "private_link: exemplo123",
            "cliente_id: exemplo123",
            "empresa_id: exemplo123",
            "organizacao_id: exemplo123",
            "grupo_id: exemplo123",
            "equipe_id: exemplo123",
            "member_id: exemplo123",
            "employee_id: exemplo123",
            "patient_id: exemplo123",
            "doctor_id: exemplo123",
            "student_id: exemplo123",
            "teacher_id: exemplo123",
            "order_id: exemplo123",
            "invoice_id: exemplo123",
            "payment_id: exemplo123",
            "transaction_id: exemplo123",
            "device_id: exemplo123",
            "installation_id: exemplo123",
            "visitor_id: exemplo123",
            "tracking_id: exemplo123",
            "campaign_id: exemplo123",
            "channel_id: exemplo123",
            "message_id: exemplo123",
            "chat_id: exemplo123",
            "thread_id: exemplo123",
            "ticket_id: exemplo123",
            "issue_id: exemplo123",
            "document_id: exemplo123",
            "record_id: exemplo123",
            "file_id: exemplo123",
            "folder_id: exemplo123",
            "product_id: exemplo123",
            "asset_id: exemplo123",
            "resource_id: exemplo123",
            "service_id: exemplo123",
            "event_id: exemplo123",
            "job_id: exemplo123",
            "task_id: exemplo123",
            "workflow_id: exemplo123",
            "pipeline_id: exemplo123",
            "request_id: exemplo123",
            "trace_id: exemplo123",
            "correlation_id: exemplo123",
        )
        for nota in recusadas:
            alterado = deepcopy(self.manifesto)
            alterado["arquivos"][0]["nota"] = nota
            with self.assertRaises(AssertionError, msg=nota):
                self._assert_esquema_exato(alterado)
        for nota in (
            "nota sobre pinterest e snapchat sem perfil",
            "nota sobre jira e trello sem destino",
            "cliente sem identificador na nota interna",
            "documento sem identificador na nota interna",
            "link de acesso sem destino na nota interna",
            "host do banco sem valor na nota interna",
            "codigo de acesso sem valor na nota interna",
            "certificado digital sem valor na nota interna",
            "nota sobre barco e viagem sem destino",
            "arquivo exemplo.so e exemplo.in revisados",
            "dados exemplo.json e exemplo.yaml revisados",
            "documentacao interna aguardando destino privado",
        ):
            alterado = deepcopy(self.manifesto)
            alterado["arquivos"][0]["nota"] = nota
            self._assert_esquema_exato(alterado)

    def test_revisao_804_rejeita_variantes_restantes(self):
        # Revisão corretora independente do PR #804
        # (rodada watchdog 12:35), só sintético: esquemas,
        # TLDs e palavras-chave restantes escapavam da
        # HEAD despachada; fechados no mesmo contrato.
        recusadas = (
            "ver threema://exemplo depois",
            "ver element://exemplo depois",
            "ver matrix://exemplo depois",
            "ver guilded://exemplo depois",
            "ver revolt://exemplo depois",
            "ver epicgames://exemplo depois",
            "ver origin://exemplo depois",
            "ver battlenet://exemplo depois",
            "ver gog://exemplo depois",
            "ver itch://exemplo depois",
            "ver kick://exemplo depois",
            "ver rumble://exemplo depois",
            "ver vimeo://exemplo depois",
            "ver dailymotion://exemplo depois",
            "ver soundcloud://exemplo depois",
            "ver bandcamp://exemplo depois",
            "ver deezer://exemplo depois",
            "ver tidal://exemplo depois",
            "ver overcast://exemplo depois",
            "ver pocketcasts://exemplo depois",
            "ver gitea://exemplo depois",
            "ver forgejo://exemplo depois",
            "ver sourcehut://exemplo depois",
            "ver shortcut://exemplo depois",
            "ver ticktick://exemplo depois",
            "ver calendly://exemplo depois",
            "ver whereby://exemplo depois",
            "ver gather://exemplo depois",
            "ver podman://exemplo depois",
            "ver helm://exemplo depois",
            "ver terraform://exemplo depois",
            "ver pulumi://exemplo depois",
            "ver ansible://exemplo depois",
            "ver vagrant://exemplo depois",
            "ver mosh://exemplo depois",
            "ver rdp://exemplo depois",
            "ver vnc://exemplo depois",
            "ver citrix://exemplo depois",
            "ver anydesk://exemplo depois",
            "ver teamviewer://exemplo depois",
            "ver parsec://exemplo depois",
            "ver moonlight://exemplo depois",
            "ver sunshine://exemplo depois",
            "ver calibre://exemplo depois",
            "ver zotero://exemplo depois",
            "ver mendeley://exemplo depois",
            "ver readwise://exemplo depois",
            "ver pocket://exemplo depois",
            "ver instapaper://exemplo depois",
            "ver raindrop://exemplo depois",
            "ver mymind://exemplo depois",
            "ver capacities://exemplo depois",
            "ver tana://exemplo depois",
            "ver mem://exemplo depois",
            "ver reflect://exemplo depois",
            "ver craft://exemplo depois",
            "ver logseq://exemplo depois",
            "ver roam://exemplo depois",
            "ver anytype://exemplo depois",
            "ver affine://exemplo depois",
            "ver appflowy://exemplo depois",
            "ver bookstack://exemplo depois",
            "ver exemplo.bet depois",
            "ver exemplo.baseball depois",
            "ver exemplo.volleyball depois",
            "ver exemplo.hunting depois",
            "ver exemplo.camping depois",
            "ver exemplo.outdoors depois",
            "ver exemplo.bible depois",
            "ver exemplo.catholic depois",
            "ver exemplo.islam depois",
            "ver exemplo.halal depois",
            "ver exemplo.kosher depois",
            "ver exemplo.vegan depois",
            "ver exemplo.veterans depois",
            "ver exemplo.police depois",
            "ver exemplo.safety depois",
            "ver exemplo.resume depois",
            "ver exemplo.hire depois",
            "ver exemplo.recruiting depois",
            "ver exemplo.staffing depois",
            "ver exemplo.google depois",
            "ver exemplo.apple depois",
            "ver exemplo.amazon depois",
            "ver exemplo.microsoft depois",
            "ver exemplo.windows depois",
            "ver exemplo.azure depois",
            "ver exemplo.youtube depois",
            "ver exemplo.gmail depois",
            "ver exemplo.chrome depois",
            "ver exemplo.samsung depois",
            "ver exemplo.sony depois",
            "ver exemplo.nike depois",
            "ver exemplo.bmw depois",
            "ver exemplo.audi depois",
            "ver exemplo.toyota depois",
            "ver exemplo.ford depois",
            "ver exemplo.honda depois",
            "ver exemplo.volvo depois",
            "ver exemplo.fiat depois",
            "ver exemplo.jeep depois",
            "ver exemplo.dodge depois",
            "ver exemplo.mini depois",
            "ver exemplo.ferrari depois",
            "ver exemplo.porsche depois",
            "ver exemplo.lexus depois",
            "ver exemplo.hyundai depois",
            "ver exemplo.kia depois",
            "ver exemplo.nissan depois",
            "ver exemplo.mazda depois",
            "ver exemplo.subaru depois",
            "ver exemplo.yamaha depois",
            "ver exemplo.ducati depois",
            "ver exemplo.vespa depois",
            "ver exemplo.europe depois",
            "ver exemplo.lat depois",
            "ver exemplo.kyoto depois",
            "ver exemplo.osaka depois",
            "ver exemplo.yokohama depois",
            "ver exemplo.kobe depois",
            "ver exemplo.sapporo depois",
            "ver exemplo.sendai depois",
            "ver exemplo.hiroshima depois",
            "ver exemplo.fukuoka depois",
            "ver exemplo.nagano depois",
            "ver exemplo.aichi depois",
            "ver exemplo.nara depois",
            "ver exemplo.wakayama depois",
            "ver exemplo.okayama depois",
            "ver exemplo.yamaguchi depois",
            "ver exemplo.kagawa depois",
            "ver exemplo.ehime depois",
            "ver exemplo.kochi depois",
            "ver exemplo.saga depois",
            "ver exemplo.nagasaki depois",
            "ver exemplo.kumamoto depois",
            "ver exemplo.oita depois",
            "ver exemplo.miyazaki depois",
            "ver exemplo.kagoshima depois",
            "ver exemplo.lotto depois",
            "ver exemplo.slots depois",
            "ver exemplo.gambling depois",
            "ver exemplo.realestate depois",
            "ver exemplo.humanresources depois",
            "db_user: exemplo123",
            "database_user: exemplo123",
            "smtp_host: exemplo123",
            "smtp_port: exemplo123",
            "ftp_host: exemplo123",
            "ssh_host: exemplo123",
            "ssh_user: exemplo123",
            "vpn_host: exemplo123",
            "proxy_host: exemplo123",
            "proxy_url: exemplo123",
            "base_url: exemplo123",
            "auth_url: exemplo123",
            "login_url: exemplo123",
            "signup_url: exemplo123",
            "reset_url: exemplo123",
            "verify_url: exemplo123",
            "invite_url: exemplo123",
            "download_url: exemplo123",
            "upload_url: exemplo123",
            "image_url: exemplo123",
            "avatar_url: exemplo123",
            "profile_url: exemplo123",
            "site_url: exemplo123",
            "app_url: exemplo123",
            "admin_url: exemplo123",
            "dashboard_url: exemplo123",
            "portal_url: exemplo123",
            "internal_url: exemplo123",
            "private_url: exemplo123",
            "public_url: exemplo123",
            "span_id: exemplo123",
            "user_uuid: exemplo123",
            "account_uuid: exemplo123",
            "customer_uuid: exemplo123",
            "order_uuid: exemplo123",
            "device_uuid: exemplo123",
            "certidao: exemplo123",
            "instagram_handle: exemplo123",
            "twitter_handle: exemplo123",
            "facebook_profile: exemplo123",
            "linkedin_profile: exemplo123",
            "whatsapp_number: exemplo123",
            "latitude: exemplo123",
            "longitude: exemplo123",
            "coordenadas: exemplo123",
            "gps: exemplo123",
            "geolocation: exemplo123",
            "serial_number: exemplo123",
            "numero_serie: exemplo123",
            "iccid: exemplo123",
            "meid: exemplo123",
            "uuid: exemplo123",
            "guid: exemplo123",
        )
        for nota in recusadas:
            alterado = deepcopy(self.manifesto)
            alterado["arquivos"][0]["nota"] = nota
            with self.assertRaises(AssertionError, msg=nota):
                self._assert_esquema_exato(alterado)
        for nota in (
            "nota sobre threema e element sem perfil",
            "nota sobre vimeo e kick sem destino",
            "aposta bet sem destino na nota interna",
            "latitude e longitude sem valor na nota interna",
            "uuid e guid sem valor na nota interna",
            "base e proxy sem destino na nota interna",
            "coordenadas sem valor na nota interna",
            "instagram sem perfil na nota interna",
            "serial sem numero na nota interna",
            "arquivo exemplo.so e exemplo.in revisados",
            "dados exemplo.json e exemplo.yaml revisados",
            "documentacao interna aguardando destino privado",
        ):
            alterado = deepcopy(self.manifesto)
            alterado["arquivos"][0]["nota"] = nota
            self._assert_esquema_exato(alterado)

    def test_revisao_804_redespacho_rejeita_variantes_restantes(self):
        # Redespacho da revisão do PR #804 (rodada watchdog
        # 13:05), só sintético: esquemas, TLDs e
        # palavras-chave restantes escapavam da HEAD
        # despachada; fechados no mesmo contrato.
        recusadas = (
            "ver mastodon://exemplo depois",
            "ver lemmy://exemplo depois",
            "ver bluesky://exemplo depois",
            "ver bsky://exemplo depois",
            "ver threads://exemplo depois",
            "ver bereal://exemplo depois",
            "ver clubhouse://exemplo depois",
            "ver quora://exemplo depois",
            "ver medium://exemplo depois",
            "ver substack://exemplo depois",
            "ver patreon://exemplo depois",
            "ver etsy://exemplo depois",
            "ver ebay://exemplo depois",
            "ver shopify://exemplo depois",
            "ver wix://exemplo depois",
            "ver squarespace://exemplo depois",
            "ver wordpress://exemplo depois",
            "ver webflow://exemplo depois",
            "ver framer://exemplo depois",
            "ver bubble://exemplo depois",
            "ver retool://exemplo depois",
            "ver appsmith://exemplo depois",
            "ver budibase://exemplo depois",
            "ver tooljet://exemplo depois",
            "ver n8n://exemplo depois",
            "ver zapier://exemplo depois",
            "ver make://exemplo depois",
            "ver ifttt://exemplo depois",
            "ver pipedream://exemplo depois",
            "ver temporal://exemplo depois",
            "ver airflow://exemplo depois",
            "ver prefect://exemplo depois",
            "ver dagster://exemplo depois",
            "ver dbt://exemplo depois",
            "ver fivetran://exemplo depois",
            "ver airbyte://exemplo depois",
            "ver segment://exemplo depois",
            "ver amplitude://exemplo depois",
            "ver mixpanel://exemplo depois",
            "ver heap://exemplo depois",
            "ver fullstory://exemplo depois",
            "ver hotjar://exemplo depois",
            "ver logrocket://exemplo depois",
            "ver sentry://exemplo depois",
            "ver datadog://exemplo depois",
            "ver newrelic://exemplo depois",
            "ver grafana://exemplo depois",
            "ver prometheus://exemplo depois",
            "ver pagerduty://exemplo depois",
            "ver opsgenie://exemplo depois",
            "ver statuspage://exemplo depois",
            "ver launchdarkly://exemplo depois",
            "ver optimizely://exemplo depois",
            "ver ably://exemplo depois",
            "ver pusher://exemplo depois",
            "ver pubnub://exemplo depois",
            "ver sendbird://exemplo depois",
            "ver twilio://exemplo depois",
            "ver vonage://exemplo depois",
            "ver plivo://exemplo depois",
            "ver intercom://exemplo depois",
            "ver drift://exemplo depois",
            "ver crisp://exemplo depois",
            "ver zendesk://exemplo depois",
            "ver freshdesk://exemplo depois",
            "ver helpscout://exemplo depois",
            "ver front://exemplo depois",
            "ver superhuman://exemplo depois",
            "ver protonmail://exemplo depois",
            "ver tutanota://exemplo depois",
            "ver fastmail://exemplo depois",
            "ver zoho://exemplo depois",
            "ver odoo://exemplo depois",
            "ver sap://exemplo depois",
            "ver salesforce://exemplo depois",
            "ver hubspot://exemplo depois",
            "ver attio://exemplo depois",
            "ver smartsheet://exemplo depois",
            "ver wrike://exemplo depois",
            "ver basecamp://exemplo depois",
            "ver teamwork://exemplo depois",
            "ver proofhub://exemplo depois",
            "ver exemplo.nfl depois",
            "ver exemplo.nba depois",
            "ver exemplo.mlb depois",
            "ver exemplo.nhl depois",
            "ver exemplo.fifa depois",
            "ver exemplo.bbc depois",
            "ver exemplo.cnn depois",
            "ver exemplo.hbo depois",
            "ver exemplo.fox depois",
            "ver exemplo.sky depois",
            "ver exemplo.itv depois",
            "ver exemplo.arte depois",
            "ver exemplo.nhk depois",
            "ver exemplo.abc depois",
            "ver exemplo.cbs depois",
            "ver exemplo.nbc depois",
            "ver exemplo.mtv depois",
            "ver exemplo.espn depois",
            "ver exemplo.makeup depois",
            "ver exemplo.nails depois",
            "ver exemplo.massage depois",
            "ver exemplo.therapy depois",
            "ver exemplo.eyewear depois",
            "ver exemplo.glasses depois",
            "ver exemplo.vlaanderen depois",
            "ver exemplo.frl depois",
            "ver exemplo.ruhr depois",
            "ver exemplo.saarland depois",
            "ver exemplo.schweiz depois",
            "ver exemplo.swiss depois",
            "ver exemplo.zuerich depois",
            "ver exemplo.helsinki depois",
            "ver exemplo.stockholm depois",
            "ver exemplo.oslo depois",
            "ver exemplo.dubai depois",
            "ver exemplo.moscow depois",
            "ver exemplo.istanbul depois",
            "authorization_code: exemplo123",
            "device_code: exemplo123",
            "user_code: exemplo123",
            "login_code: exemplo123",
            "activation_code: exemplo123",
            "invite_code: exemplo123",
            "referral_code: exemplo123",
            "promo_code: exemplo123",
            "coupon_code: exemplo123",
            "voucher_code: exemplo123",
            "gift_card: exemplo123",
            "credit_card: exemplo123",
            "debit_card: exemplo123",
            "bic: exemplo123",
            "sort_code: exemplo123",
            "ifsc: exemplo123",
            "clabe: exemplo123",
            "team_id: exemplo123",
            "group_id: exemplo123",
            "organization_id: exemplo123",
            "company_id: exemplo123",
            "vendor_id: exemplo123",
            "supplier_id: exemplo123",
            "partner_id: exemplo123",
            "merchant_id: exemplo123",
            "seller_id: exemplo123",
            "buyer_id: exemplo123",
            "shop_id: exemplo123",
            "branch_id: exemplo123",
            "warehouse_id: exemplo123",
            "inventory_id: exemplo123",
            "sku: exemplo123",
            "barcode: exemplo123",
            "ean: exemplo123",
            "upc: exemplo123",
            "gtin: exemplo123",
            "author_id: exemplo123",
            "editor_id: exemplo123",
            "reviewer_id: exemplo123",
            "approver_id: exemplo123",
            "assignee_id: exemplo123",
            "reporter_id: exemplo123",
            "owner_id: exemplo123",
            "creator_id: exemplo123",
            "build_id: exemplo123",
            "deploy_id: exemplo123",
            "release_id: exemplo123",
            "commit_id: exemplo123",
            "repo_id: exemplo123",
            "repository_id: exemplo123",
            "parent_id: exemplo123",
        )
        for nota in recusadas:
            alterado = deepcopy(self.manifesto)
            alterado["arquivos"][0]["nota"] = nota
            with self.assertRaises(AssertionError, msg=nota):
                self._assert_esquema_exato(alterado)
        for nota in (
            "nota sobre mastodon e lemmy sem perfil",
            "nota sobre shopify e wordpress sem destino",
            "nota sobre sentry e grafana sem destino",
            "cidade de dubai e moscow na nota interna",
            "esporte nfl e nba sem destino na nota",
            "authorization e device sem codigo na nota",
            "team e group sem identificador na nota",
            "sku e barcode sem valor na nota interna",
            "author e reviewer sem identificador na nota",
            "arquivo exemplo.so e exemplo.in revisados",
            "dados exemplo.json e exemplo.yaml revisados",
            "documentacao interna aguardando destino privado",
        ):
            alterado = deepcopy(self.manifesto)
            alterado["arquivos"][0]["nota"] = nota
            self._assert_esquema_exato(alterado)

    def test_revisao_804_redespacho_1350_rejeita_variantes_restantes(self):
        # Redespacho da revisão do PR #804 (rodada watchdog
        # 13:50), só sintético: esquemas e TLDs restantes
        # escapavam da HEAD despachada; fechados no mesmo
        # contrato. CI vermelho era falso positivo do
        # gitleaks (SHA público citado na evidência),
        # tratado com fingerprint exato, sem afrouxar regra.
        recusadas = (
            "ver vercel://exemplo depois",
            "ver netlify://exemplo depois",
            "ver render://exemplo depois",
            "ver railway://exemplo depois",
            "ver supabase://exemplo depois",
            "ver firebase://exemplo depois",
            "ver auth0://exemplo depois",
            "ver okta://exemplo depois",
            "ver clerk://exemplo depois",
            "ver stripe://exemplo depois",
            "ver paypal://exemplo depois",
            "ver loom://exemplo depois",
            "ver gitpod://exemplo depois",
            "ver codespaces://exemplo depois",
            "ver replit://exemplo depois",
            "ver heroku://exemplo depois",
            "ver linode://exemplo depois",
            "ver vultr://exemplo depois",
            "ver cloudflare://exemplo depois",
            "ver fastly://exemplo depois",
            "ver akamai://exemplo depois",
            "ver keycdn://exemplo depois",
            "ver bunnycdn://exemplo depois",
            "ver exemplo.diet depois",
            "ver exemplo.swim depois",
            "ver exemplo.diving depois",
            "ver exemplo.sailing depois",
            "ver exemplo.rowing depois",
            "ver exemplo.cycling depois",
            "ver exemplo.marathon depois",
            "ver exemplo.triathlon depois",
            "ver exemplo.boxing depois",
            "ver exemplo.judo depois",
            "ver exemplo.karate depois",
        )
        for nota in recusadas:
            alterado = deepcopy(self.manifesto)
            alterado["arquivos"][0]["nota"] = nota
            with self.assertRaises(AssertionError, msg=nota):
                self._assert_esquema_exato(alterado)
        for nota in (
            "nota sobre vercel e netlify sem destino",
            "nota sobre supabase e firebase sem destino",
            "nota sobre stripe e paypal sem destino",
            "nota sobre loom e replit sem destino",
            "nota sobre heroku e cloudflare sem destino",
            "esporte swim e diving sem destino na nota",
            "esporte cycling e marathon sem destino",
            "esporte boxing e judo sem destino na nota",
            "dieta e karate sem destino na nota interna",
            "arquivo exemplo.so e exemplo.in revisados",
            "dados exemplo.json e exemplo.yaml revisados",
            "documentacao interna aguardando destino privado",
        ):
            alterado = deepcopy(self.manifesto)
            alterado["arquivos"][0]["nota"] = nota
            self._assert_esquema_exato(alterado)

    def test_revisao_804_redespacho_1420_rejeita_variantes_restantes(self):
        # Redespacho da revisão do PR #804 (rodada watchdog
        # 14:20), só sintético: esquemas, TLDs de marca e
        # palavras-chave restantes escapavam da HEAD
        # despachada; fechados no mesmo contrato. O gate
        # qualidade segue vermelho só pelo gitleaks
        # cross-branch fora deste diff, sem tocar
        # .gitleaksignore nem outros PRs.
        recusadas = (
            "ver height://exemplo depois",
            "ver plane://exemplo depois",
            "ver briar://exemplo depois",
            "ver keybase://exemplo depois",
            "ver venmo://exemplo depois",
            "ver cashapp://exemplo depois",
            "ver nubank://exemplo depois",
            "ver picpay://exemplo depois",
            "ver mercadopago://exemplo depois",
            "ver azuredevops://exemplo depois",
            "ver githubdesktop://exemplo depois",
            "ver sourcetree://exemplo depois",
            "ver fork://exemplo depois",
            "ver tower://exemplo depois",
            "ver postman://exemplo depois",
            "ver insomnia://exemplo depois",
            "ver tableplus://exemplo depois",
            "ver dbeaver://exemplo depois",
            "ver pgadmin://exemplo depois",
            "ver redisinsight://exemplo depois",
            "ver mongodbcompass://exemplo depois",
            "ver dockerdesktop://exemplo depois",
            "ver orbstack://exemplo depois",
            "ver warp://exemplo depois",
            "ver iterm://exemplo depois",
            "ver alacritty://exemplo depois",
            "ver kitty://exemplo depois",
            "ver wezterm://exemplo depois",
            "ver ghostty://exemplo depois",
            "ver exemplo.snow depois",
            "ver exemplo.adidas depois",
            "ver exemplo.airbus depois",
            "ver exemplo.alibaba depois",
            "ver exemplo.aol depois",
            "ver exemplo.bbva depois",
            "ver exemplo.bing depois",
            "ver exemplo.canon depois",
            "ver exemplo.cisco depois",
            "ver exemplo.dell depois",
            "ver exemplo.deloitte depois",
            "ver exemplo.dhl depois",
            "ver exemplo.disney depois",
            "ver exemplo.ebay depois",
            "ver exemplo.ericsson depois",
            "ver exemplo.fedex depois",
            "ver exemplo.flickr depois",
            "ver exemplo.ibm depois",
            "ver exemplo.intel depois",
            "ver exemplo.jaguar depois",
            "ver exemplo.kpmg depois",
            "ver exemplo.landrover depois",
            "ver exemplo.lego depois",
            "ver exemplo.mcdonalds depois",
            "ver exemplo.netflix depois",
            "ver exemplo.nokia depois",
            "ver exemplo.oracle depois",
            "ver exemplo.orange depois",
            "ver exemplo.panasonic depois",
            "ver exemplo.philips depois",
            "ver exemplo.playstation depois",
            "ver exemplo.pwc depois",
            "ver exemplo.redbull depois",
            "ver exemplo.ricoh depois",
            "ver exemplo.sap depois",
            "ver exemplo.siemens depois",
            "ver exemplo.skype depois",
            "ver exemplo.starbucks depois",
            "ver exemplo.swatch depois",
            "ver exemplo.target depois",
            "ver exemplo.toshiba depois",
            "ver exemplo.ubisoft depois",
            "ver exemplo.visa depois",
            "ver exemplo.walmart depois",
            "ver exemplo.xbox depois",
            "ver exemplo.yahoo depois",
            "ver exemplo.zara depois",
            "chave_aleatoria: exemplo",
            "numero_conta: exemplo",
            "conta_corrente: exemplo",
            "conta_poupanca: exemplo",
            "titular_conta: exemplo",
            "favorecido: exemplo",
            "beneficiario: exemplo",
            "operation_id: exemplo",
            "batch_id: exemplo",
            "auth_id: exemplo",
            "telegram_handle: exemplo",
            "discord_handle: exemplo",
            "signal_number: exemplo",
            "carteira_trabalho: exemplo",
            "reservista: exemplo",
            "numero_sus: exemplo",
            "nit: exemplo",
            "numero_beneficio: exemplo",
            "geohash: exemplo",
            "plus_code: exemplo",
            "numero_carteirinha: exemplo",
            "plano_saude: exemplo",
            "placa_veiculo: exemplo",
            "renavam: exemplo",
            "chassi: exemplo",
            "vin: exemplo",
            "registro_aluno: exemplo",
            "telefone_contato: exemplo",
            "email_contato: exemplo",
            "endereco_completo: exemplo",
        )
        for nota in recusadas:
            alterado = deepcopy(self.manifesto)
            alterado["arquivos"][0]["nota"] = nota
            with self.assertRaises(AssertionError, msg=nota):
                self._assert_esquema_exato(alterado)
        for nota in (
            "nota sobre height e plane sem destino",
            "nota sobre venmo e nubank sem destino",
            "nota sobre postman e insomnia sem destino",
            "nota sobre warp e ghostty sem destino",
            "neve snow e marca adidas sem destino na nota",
            "entrega fedex e dhl sem destino na nota interna",
            "streaming netflix e xbox sem destino na nota",
            "palavra-chave sem valor na nota interna revisada",
            "conta e titular sem numero na nota interna",
            "veiculo e placa sem valor na nota interna",
            "arquivo exemplo.so e exemplo.in revisados",
            "documentacao interna aguardando destino privado",
        ):
            alterado = deepcopy(self.manifesto)
            alterado["arquivos"][0]["nota"] = nota
            self._assert_esquema_exato(alterado)

    def test_revisao_804_watchdog_2035_rejeita_variantes_restantes(self):
        # Revisão corretora independente do PR #804 (watchdog
        # 20:35), só sintético: esquemas, TLDs de marca e
        # palavras-chave restantes escapavam da HEAD
        # despachada; fechados no mesmo contrato, com
        # sincronização em união sobre a main pós-#803.
        recusadas = (
            "ver raycast://exemplo depois",
            "ver windsurf://exemplo depois",
            "ver zed://exemplo depois",
            "ver sketch://exemplo depois",
            "ver ghost://exemplo depois",
            "ver devto://exemplo depois",
            "ver hashnode://exemplo depois",
            "ver gitbook://exemplo depois",
            "ver readthedocs://exemplo depois",
            "ver exemplo.meta depois",
            "ver exemplo.spotify depois",
            "ver exemplo.uber depois",
            "ver exemplo.airbnb depois",
            "ver exemplo.booking depois",
            "ver exemplo.expedia depois",
            "ver exemplo.paypal depois",
            "ver exemplo.stripe depois",
            "ver exemplo.shopify depois",
            "ver exemplo.wordpress depois",
            "ver exemplo.ikea depois",
            "ver exemplo.shell depois",
            "ver exemplo.total depois",
            "codigo_swift: exemplo",
            "banco_codigo: exemplo",
            "codigo_banco: exemplo",
            "chave_pix_aleatoria: exemplo",
            "cpf_titular: exemplo",
            "cnpj_empresa: exemplo",
            "numero_documento: exemplo",
            "documento_identidade: exemplo",
            "certidao_nascimento: exemplo",
            "titulo_eleitor: exemplo",
            "zona_eleitoral: exemplo",
            "secao_eleitoral: exemplo",
            "crm: exemplo",
            "cro: exemplo",
            "crea: exemplo",
            "oab: exemplo",
            "matricula_funcional: exemplo",
            "registro_profissional: exemplo",
        )
        for nota in recusadas:
            alterado = deepcopy(self.manifesto)
            alterado["arquivos"][0]["nota"] = nota
            with self.assertRaises(AssertionError, msg=nota):
                self._assert_esquema_exato(alterado)
        for nota in (
            "nota sobre raycast e windsurf sem destino",
            "nota sobre zed e sketch sem destino",
            "nota sobre ghost e devto sem destino",
            "nota sobre gitbook e readthedocs sem destino",
            "musica spotify e viagem uber sem destino na nota",
            "hospedagem airbnb e booking sem destino na nota",
            "pagamento paypal e stripe sem destino na nota",
            "loja shopify e wordpress sem destino na nota",
            "banco e codigo sem valor na nota interna",
            "documento e certidao sem numero na nota interna",
            "registro profissional sem numero na nota interna",
            "documentacao interna aguardando destino privado",
        ):
            alterado = deepcopy(self.manifesto)
            alterado["arquivos"][0]["nota"] = nota
            self._assert_esquema_exato(alterado)

    def test_revisao_804_watchdog_2105_rejeita_variantes_restantes(self):
        # Revisão corretora independente do PR #804 (watchdog
        # 21:05), só sintético: esquema facebook, TLDs de marca
        # reais restantes e palavras-chave com sufixo
        # _numero/_id escapavam da HEAD despachada; fechados
        # no mesmo contrato, sem sobrebloquear nota legítima.
        recusadas = (
            "ver facebook://exemplo depois",
            "ver exemplo.aws depois",
            "ver exemplo.bosch depois",
            "ver exemplo.chanel depois",
            "ver exemplo.comcast depois",
            "ver exemplo.epson depois",
            "ver exemplo.fujitsu depois",
            "ver exemplo.goodyear depois",
            "ver exemplo.hitachi depois",
            "ver exemplo.hyatt depois",
            "ver exemplo.intuit depois",
            "ver exemplo.itau depois",
            "ver exemplo.jcb depois",
            "ver exemplo.lidl depois",
            "ver exemplo.marriott depois",
            "ver exemplo.mattel depois",
            "ver exemplo.mckinsey depois",
            "ver exemplo.merck depois",
            "ver exemplo.metlife depois",
            "ver exemplo.mitsubishi depois",
            "ver exemplo.mtn depois",
            "ver exemplo.natura depois",
            "ver exemplo.nec depois",
            "ver exemplo.nikon depois",
            "ver exemplo.norton depois",
            "ver exemplo.ntt depois",
            "cpf_numero: exemplo",
            "rg_numero: exemplo",
            "passaporte_numero: exemplo",
            "cnh_numero: exemplo",
            "conta_id: exemplo",
            "banco_id: exemplo",
            "cliente_numero: exemplo",
            "numero_cliente: exemplo",
            "chave_bancaria: exemplo",
            "codigo_bancario: exemplo",
            "bic_swift: exemplo",
            "iban_numero: exemplo",
            "telefone_numero: exemplo",
            "celular_numero: exemplo",
            "email_pessoal: exemplo",
            "endereco_residencial: exemplo",
            "nome_pai: exemplo",
            "nome_mae: exemplo",
            "data_nascimento_paciente: exemplo",
            "prontuario_numero: exemplo",
            "cartao_sus_numero: exemplo",
            "placa_numero: exemplo",
            "chassi_numero: exemplo",
            "renavam_numero: exemplo",
            "titulo_numero: exemplo",
            "zona_numero: exemplo",
            "secao_numero: exemplo",
            "matricula_numero: exemplo",
            "registro_numero: exemplo",
            "crm_numero: exemplo",
            "oab_numero: exemplo",
            "crea_numero: exemplo",
            "cro_numero: exemplo",
        )
        for nota in recusadas:
            alterado = deepcopy(self.manifesto)
            alterado["arquivos"][0]["nota"] = nota
            with self.assertRaises(AssertionError, msg=nota):
                self._assert_esquema_exato(alterado)
        for nota in (
            "nota sobre facebook sem destino na nota interna",
            "nota sobre natura e marriott sem destino",
            "cpf e numero sem valor na nota interna",
            "conta e banco sem identificador na nota",
            "telefone e celular sem numero na nota",
            "nome e mae sem valor na nota interna",
            "documento e registro sem numero na nota",
            "swift: linguagem do documento interno",
            "banco e codigo sem valor na nota interna",
            "documentacao interna aguardando destino privado",
        ):
            alterado = deepcopy(self.manifesto)
            alterado["arquivos"][0]["nota"] = nota
            self._assert_esquema_exato(alterado)

    def test_chave_yaml_duplicada_sintetica_e_bloqueada(self):
        # Sem parse estrito, a segunda ocorrência esconde a primeira:
        # reclassificação pública ou lista inteira somem do resultado.
        textos = (
            "tarefa: VTX-187\narquivos: []\narquivos: []\n",
            (
                "arquivos:\n"
                "  - classificacao: publicavel-ja-migrado\n"
                "    classificacao: interno-aguardando-destino-privado\n"
            ),
        )
        for texto in textos:
            with self.assertRaises(yaml.YAMLError):
                _carregar_manifesto(texto)

    def _assert_arvore_confere(self, arquivos, raiz):
        for item in arquivos:
            caminho = raiz / item["origem"]
            if item["classificacao"] in (
                "descartar-na-migracao",
                "interno-migrado-destino-privado",
            ):
                self.assertFalse(
                    caminho.exists() or caminho.is_symlink(), item["origem"]
                )
                continue
            pai = raiz
            for parte in Path(item["origem"]).parts[:-1]:
                pai = pai / parte
                self.assertFalse(
                    pai.is_symlink(), f"{item['origem']} sob link simbólico"
                )
            self.assertTrue(caminho.is_file(), f"{item['origem']} ausente")
            self.assertFalse(
                caminho.is_symlink(), f"{item['origem']} é link simbólico"
            )
            dados = caminho.read_bytes()
            self.assertEqual(len(dados), item["bytes"], item["origem"])
            cabecalho = f"blob {len(dados)}\0".encode()
            blob = hashlib.sha1(
                cabecalho + dados, usedforsecurity=False
            ).hexdigest()
            self.assertEqual(blob, item["blob_sha"], item["origem"])

    def test_manifesto_confere_com_a_arvore_real(self):
        self._assert_arvore_confere(self.arquivos, RAIZ)

    def test_arvore_sintetica_divergente_e_bloqueada(self):
        conteudo = b"documento sintetico\n"
        item = {
            "origem": "projects/med-hub/docs/sintetico.md",
            "classificacao": "interno-aguardando-destino-privado",
            "bytes": len(conteudo),
            "blob_sha": hashlib.sha1(
                f"blob {len(conteudo)}\0".encode() + conteudo,
                usedforsecurity=False,
            ).hexdigest(),
        }
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            caminho = raiz / item["origem"]
            caminho.parent.mkdir(parents=True)
            with self.assertRaises(AssertionError):  # apagado
                self._assert_arvore_confere([item], raiz)
            caminho.write_bytes(b"outro conteudo sintetico\n")
            with self.assertRaises(AssertionError):  # alterado
                self._assert_arvore_confere([item], raiz)
            caminho.write_bytes(conteudo)
            self._assert_arvore_confere([item], raiz)  # íntegro passa
            alvo = raiz / "alvo.md"
            alvo.write_bytes(conteudo)
            caminho.unlink()
            try:
                caminho.symlink_to(alvo)
            except OSError:
                self.skipTest("link simbólico indisponível")
            with self.assertRaises(AssertionError):  # link, não arquivo
                self._assert_arvore_confere([item], raiz)

    def test_manifesto_cobre_todo_o_legado(self):
        origens = {a["origem"] for a in self.arquivos}
        self.assertEqual(len(origens), len(self.arquivos), "origem repetida")
        for pasta in LEGADO:
            for path in sorted((RAIZ / pasta).rglob("*")):
                if not path.is_file():
                    continue
                rel = path.relative_to(RAIZ).as_posix()
                if rel in PONTEIROS:
                    continue
                self.assertIn(rel, origens, f"{rel} fora do manifesto VTX-187")

    def test_classificacoes_e_destinos(self):
        for item in self.arquivos:
            with self.subTest(origem=item["origem"]):
                self.assertIn(item["classificacao"], CLASSES)
                self.assertEqual(len(item["blob_sha"]), 40)
                self.assertGreaterEqual(item["bytes"], 0)
                if item["classificacao"] == "descartar-na-migracao":
                    self.assertIsNone(item["destino"])
                else:
                    self.assertTrue(item["destino"])


    def _assert_manifesto_fail_closed(self, arquivos):
        classes = Counter(item["classificacao"] for item in arquivos)
        self.assertEqual(
            classes,
            Counter({
                "interno-migrado-destino-privado": 23,
                "publicavel-ja-migrado": 1,
                "descartar-na-migracao": 3,
            }),
        )
        internos_por_repo = Counter(
            item["repositorio"]
            for item in arquivos
            if item["classificacao"] == "interno-migrado-destino-privado"
        )
        self.assertEqual(
            internos_por_repo,
            Counter({
                "SamAlencar/4medco-med-hub": 12,
                "SamAlencar/plataforma-projetos": 11,
            }),
        )
        internos = {
            (
                item["repositorio"],
                item["origem"],
                item["destino"],
                item["blob_sha"],
                item["bytes"],
            )
            for item in arquivos
            if item["classificacao"] == "interno-migrado-destino-privado"
        }
        self.assertEqual(len(internos), 23)
        self.assertEqual(
            internos,
            {
            ("SamAlencar/4medco-med-hub", "projects/med-hub/conhecimento/pesquisa-dominio.md", "conhecimento/pesquisa-dominio.md", "02ef968361d5d8badcbbbd5c5ce0afc47c01fa3c", 11594),
            ("SamAlencar/4medco-med-hub", "projects/med-hub/docs/adr/0001-refazer-do-zero.md", "docs/adr/0001-refazer-do-zero.md", "bec05ded3d8572f4f8bc5b6d88bde7afc8ccd266", 3589),
            ("SamAlencar/4medco-med-hub", "projects/med-hub/docs/adr/0002-supabase-nuvem-gratuito.md", "docs/adr/0002-supabase-nuvem-gratuito.md", "ab4a0aeaa7c5be3534e96d3346a7c136f1728391", 2172),
            ("SamAlencar/4medco-med-hub", "projects/med-hub/docs/adr/0003-chat-first-3-mcps.md", "docs/adr/0003-chat-first-3-mcps.md", "df2d557e01b1070673612b641d7ca4de01497fe5", 2251),
            ("SamAlencar/4medco-med-hub", "projects/med-hub/docs/adr/0004-seguro-cobrado-pela-corretora.md", "docs/adr/0004-seguro-cobrado-pela-corretora.md", "867afa09c0541fbb045544c6a5090e87a50dc635", 1437),
            ("SamAlencar/4medco-med-hub", "projects/med-hub/docs/adr/diagramas/0001-refazer-do-zero.html", "docs/adr/diagramas/0001-refazer-do-zero.html", "3b6ee0c4186999bc4b3cd9219858f3a53cbc5e57", 5480),
            ("SamAlencar/4medco-med-hub", "projects/med-hub/docs/adr/diagramas/0002-supabase-nuvem-gratuito.html", "docs/adr/diagramas/0002-supabase-nuvem-gratuito.html", "ab44222e0e964dbf786e8d4ae24f7441a123fea6", 4870),
            ("SamAlencar/4medco-med-hub", "projects/med-hub/docs/adr/diagramas/0003-chat-first-3-mcps.html", "docs/adr/diagramas/0003-chat-first-3-mcps.html", "e1017f63cdc2a1d540067cffa127c411c9563b3b", 6273),
            ("SamAlencar/4medco-med-hub", "projects/med-hub/docs/adr/diagramas/0004-seguro-cobrado-pela-corretora.html", "docs/adr/diagramas/0004-seguro-cobrado-pela-corretora.html", "a5bfd4bad6d666a4ba37516c44dfed3c67043bb8", 4216),
            ("SamAlencar/4medco-med-hub", "projects/med-hub/docs/adr/diagramas/README.md", "docs/adr/diagramas/README.md", "f1a45e9e0a74f3dbe3d10397c9ce1109d1f652e4", 741),
            ("SamAlencar/4medco-med-hub", "projects/med-hub/docs/plano.md", "docs/plano.md", "fb2878e08ff92bfc220d12d755670362052a29c9", 5869),
            ("SamAlencar/4medco-med-hub", "projects/med-hub/docs/produto/PRD.md", "docs/produto/PRD.md", "4be6d5575b88e1377444477dcc517b3f7084cf45", 26490),
            ("SamAlencar/plataforma-projetos", "projects/plataforma-projetos/conhecimento/bim-ifc.md", "conhecimento/bim-ifc.md", "0320f35f7317fc8f8713e3287fc12caa52eda5d6", 17033),
            ("SamAlencar/plataforma-projetos", "projects/plataforma-projetos/conhecimento/tekto-ferramentas.md", "conhecimento/tekto-ferramentas.md", "fe3730dc326325cbc8e1610fcab52e6b9316d7f3", 8358),
            ("SamAlencar/plataforma-projetos", "projects/plataforma-projetos/docs/lacunas-vtx.md", "docs/lacunas-vtx.md", "e408dd911005989cda7d10666399e988f74637cf", 4089),
            ("SamAlencar/plataforma-projetos", "projects/plataforma-projetos/docs/poc/objetos-ifc.md", "docs/poc/objetos-ifc.md", "b3a20b2140806f94a05b0b07e80a3f4f58406c09", 15698),
            ("SamAlencar/plataforma-projetos", "projects/plataforma-projetos/docs/produto/PRD.md", "docs/produto/PRD.md", "b6f2ccbb79f1c7928785e40f13fd8a66d9da72a5", 10754),
            ("SamAlencar/plataforma-projetos", "projects/plataforma-projetos/docs/retrospectivas/2026-12-16-piloto-vtx051.md", "docs/retrospectivas/2026-12-16-piloto-vtx051.md", "c4464e9748ab03c5e312a51e48652027e47a7355", 4915),
            ("SamAlencar/plataforma-projetos", "projects/plataforma-projetos/ficha.md", "ficha.md", "9bda8ff0d8ba5399d8a3753458bb419316b79e5b", 2154),
            ("SamAlencar/plataforma-projetos", "projects/plataforma-projetos/docs/juridico/README.md", "docs/juridico/README.md", "c956ff01bd3d32d1a5bdd074ee9d25d7a67a7e8c", 6056),
            ("SamAlencar/plataforma-projetos", "projects/plataforma-projetos/docs/juridico/termos-de-uso.md", "docs/juridico/termos-de-uso.md", "6fefcbf047dfeeccf3f63d53be4ffa0aa1534d68", 5384),
            ("SamAlencar/plataforma-projetos", "projects/plataforma-projetos/docs/juridico/politica-de-privacidade.md", "docs/juridico/politica-de-privacidade.md", "c8283d16a359435c25970aeeca654d3d7b6854e1", 5794),
            ("SamAlencar/plataforma-projetos", "projects/plataforma-projetos/docs/juridico/mapa-de-dados.md", "docs/juridico/mapa-de-dados.md", "d251b492167e866f3946afa7961d5bc74e9627cc", 8394),
            },
        )
        publicaveis = {
            (
                item["repositorio"],
                item["origem"],
                item["destino"],
                item["blob_sha"],
                item["bytes"],
            )
            for item in arquivos
            if item["classificacao"] == "publicavel-ja-migrado"
        }
        self.assertEqual(
            publicaveis,
            {
                (
                    "SamAlencar/plataforma-projetos",
                    "projects/plataforma-projetos/conexoes.yaml",
                    "conexoes.yaml",
                    "8d5fb75e5d3e09bff2a5637e177d909c9ef31b39",
                    63,
                )
            },
        )
        descartados = {
            (
                item["repositorio"],
                item["origem"],
                item["destino"],
                item["blob_sha"],
                item["bytes"],
            )
            for item in arquivos
            if item["classificacao"] == "descartar-na-migracao"
        }
        self.assertEqual(
            descartados,
            {
                (
                    "SamAlencar/plataforma-projetos",
                    path,
                    None,
                    "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391",
                    0,
                )
                for path in (
                    "projects/plataforma-projetos/conhecimento/.gitkeep",
                    "projects/plataforma-projetos/docs/adr/.gitkeep",
                    "projects/plataforma-projetos/docs/produto/.gitkeep",
                )
            },
        )

    def test_manifesto_tem_allowlist_exata_antes_de_qualquer_publicacao(self):
        self._assert_manifesto_fail_closed(self.arquivos)

    def test_reclassificacao_sintetica_de_documento_interno_e_bloqueada(self):
        alterado = deepcopy(self.arquivos)
        documento = next(
            item
            for item in alterado
            if item["classificacao"] == "interno-migrado-destino-privado"
        )
        documento["classificacao"] = "publicavel-ja-migrado"
        with self.assertRaises(AssertionError):
            self._assert_manifesto_fail_closed(alterado)

    def test_substituicao_sintetica_de_documento_interno_e_bloqueada(self):
        # Contagem igual não basta: trocar identidade/destino/hash de um
        # interno (ou duplicar outro no lugar) tem de falhar.
        for mutacao in (
            lambda item: item.update(destino="outro.md"),
            lambda item: item.update(blob_sha="0" * 40, bytes=1),
            lambda item: item.update(
                origem="projects/med-hub/novo.md", destino="novo.md"
            ),
        ):
            alterado = deepcopy(self.arquivos)
            mutacao(alterado[0])
            with self.assertRaises(AssertionError):
                self._assert_manifesto_fail_closed(alterado)
        duplicado = deepcopy(self.arquivos)
        duplicado[1] = deepcopy(duplicado[0])
        with self.assertRaises(AssertionError):
            self._assert_manifesto_fail_closed(duplicado)

    def test_marcadores_vazios_classificados_para_descarte_foram_removidos(self):
        descartados = [
            item["origem"]
            for item in self.arquivos
            if item["classificacao"] == "descartar-na-migracao"
        ]
        self.assertEqual(len(descartados), 3)
        for rel in descartados:
            with self.subTest(arquivo=rel):
                self.assertFalse((RAIZ / rel).exists(), f"{rel} ainda existe")

    def test_ponteiros_citam_produto_e_manifesto(self):
        esperado = {
            "projects/med-hub/README.md": "SamAlencar/4medco-med-hub",
            "projects/plataforma-projetos/README.md": (
                "SamAlencar/plataforma-projetos"
            ),
        }
        for rel, repo in esperado.items():
            texto = (RAIZ / rel).read_text(encoding="utf-8")
            self.assertIn(repo, texto, rel)
            self.assertIn("vtx-187-manifesto.yaml", texto, rel)
            self.assertIn("VTX-187", texto, rel)

    def test_evidencia_nomeia_parcial_e_bloqueio(self):
        texto = EVIDENCIA.read_text(encoding="utf-8")
        for trecho in (
            "parcial nomeada, não concluída",
            "aguardando-destino-privado",
            "Samuel",
            "nenhum documento interno foi copiado",
        ):
            self.assertIn(trecho, texto)


    def test_diario_registra_merge_do_pr_645_sem_estado_obsoleto(self):
        diario = (RAIZ / "backlog/2026-12-17.yaml").read_text(encoding="utf-8")
        self.assertIn("PR #645 mesclado em 2026-12-17 às 04:30:18", diario)
        self.assertIn("07:30:18Z", diario)
        self.assertNotIn("PR #645 aberto", diario)
        evidencia = EVIDENCIA.read_text(encoding="utf-8")
        self.assertIn("458239d78e0f827e52c329f81b9b662fed08ac1b", evidencia)

if __name__ == "__main__":
    unittest.main()
