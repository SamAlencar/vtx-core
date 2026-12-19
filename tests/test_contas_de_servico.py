"""VTX-292: contrato documental para acesso externo por conta de serviço.

Além da presença dos portões, o contrato recusa cláusulas
contraditórias: uma frase que permita conta pessoal compartilhada,
dispense a aprovação A2, conceda escopo amplo, exponha segredo,
afirme conta provisionada/ativa, automatize MFA/sessão humana, leve
credencial de produção a teste/fork ou faça o agente criar conta não
pode conviver com os portões só porque as palavras certas continuam
no documento. A varredura é por sentença/cláusula normalizada
(acento, caixa, largura cheia e caractere invisível removidos) e não
sobre-bloqueia prosa negada na mesma cláusula; negação em outra
sentença não libera a afirmação.
"""

import functools
import re
import unicodedata
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
DOCUMENTO = RAIZ / "knowledge/operacao/contas-de-servico.md"

_INVISIVEIS = dict.fromkeys(
    [0x200B, 0x200C, 0x200D, 0x2060, 0x2061, 0x2062, 0x2063, 0x2064,
     0xFEFF, 0x00AD, 0x061C, 0x180E, 0x115F, 0x1160, 0x3164, 0xFFA0,
     0x2800, *range(0xFE00, 0xFE10)]
)

_CHECKLIST_MARCADO = re.compile(
    r"(?m)^\s*(?:>\s*)*(?:(?:[-*+]|\d+[.)])\s*)?"
    r"(?:\[[xXvV\u2713\u2714]\]|\(\s*[xX\u2713]\s*\)"
    r"|\[\s*(?:sim|conclu\u00eddo|feito|feita|ok|okay|done|pronto|pronta|complete|completo)\s*\]"
    r"|[\u2611\u2612\u2705\u2713\u2714\U0001f5f9\U0001f7e9\U0001f7e2])"
)

# Homóglifos cirílicos/gregos comuns: sem o mapa, a grafia com
# letra cirílica escapava de todos os padrões latinos.
_HOMOGLIFOS = str.maketrans(
    {
        "\u0430": "a", "\u0435": "e", "\u043e": "o", "\u0440": "p",
        "\u0441": "c", "\u0445": "x", "\u0443": "y", "\u0456": "i",
        "\u0458": "j", "\u04bb": "h", "\u043c": "m", "\u043d": "h",
        "\u0442": "t", "\u0432": "b", "\u043a": "k",
        "\u03b1": "a", "\u03bf": "o", "\u03c1": "p", "\u03b5": "e",
        "\u03b9": "i", "\u03ba": "k", "\u03bd": "v", "\u03c4": "t",
        "\u03c7": "x", "\u0455": "s",
    }
)

_NEGACAO = re.compile(
    r"\b(nao|nunca|jamais|sem|nenhum\w*|proibid\w*|negad\w*|evitar|impedir)\b"
)

# Negacao que na verdade afirma: "nao so e permitido compartilhar",
# "nunca foi proibido", "sem proibicao expressa" nao liberam a
# clausula contraditoria que vem depois.
_NEGACAO_FALSA = re.compile(
    r"\bnao (so|apenas|somente)\b|\bnunca foi proibid\w*\b"
    r"|\bsem proibicao\b|\bnao e proibid\w*\b|\bnao e mandat\w*\b"
)

# Padrões sobre texto normalizado (minúsculas, sem acento). Quando a
# negação faz parte da própria construção legítima ("sem aprovação
# documentada, não autenticar"), o padrão usa tempero para não casar
# através do "nao".
_CONTRADICOES = (
    r"(conta|login|identidade) pessoal[^:;]{0,50}"
    r"(permitid\w*|autorizad\w*|aceitavel|pode ser (usad\w*|compartilhad\w*))",
    r"compartilhar (a |o )?(conta|login) pessoal",
    r"usar a conta (pessoal )?(do samuel|de outro colaborador)",
    r"login pessoal compartilhado[^:;]{0,30}(permitid\w*|aceitavel|basta)",
    r"\ba2(?!\s+nao\b)[^:;]{0,25}(dispensavel|opcional|facultativ\w*)",
    r"dispensa(r)? (a )?aprovacao",
    r"aprovacao (a2 )?(dispensavel|opcional|facultativ\w*)",
    r"sem aprovacao(?:(?! nao ).){0,40}?\b(pode|podemos|autenticar|testar login)\b",
    r"silencio(?:(?! nao ).){0,25}?\b(autoriza|equivale|aprova|basta)\b",
    r"(aprovacao|consentimento) generico[^:;]{0,25}(basta|suficiente|autoriza)",
    r"ferramenta ja aprovada autoriza",
    r"(administrador total|admin total|todas as permissoes|escopo global|tenant-wide)",
    r"permissao ampla[^:;]{0,30}(permitid\w*|aceitavel|basta|menor privilegio)",
    r"conceder[^:;]{0,40}(administracao|gestao de usuarios|faturamento)",
    r"(token|segredo|senha|credencial|chave de api)[^:;]{0,60}"
    r"(no chat|em markdown|no repositorio|em commit|no commit|em log|em arquivo|num arquivo|"
    r"no prompt|na issue|no pull request)",
    r"(enviar|incluir|commitar|publicar|colar|registrar)[^:;]{0,40}"
    r"(token|segredo|senha|credencial)[^:;]{0,40}"
    r"(chat|repositorio|markdown|commit|log|prompt|issue)",
    r"agente (pode|deve) (ver|ler|receber) (o )?(valor|token|segredo|senha)",
    r"conta de servico(?:(?! nao | nunca ).){0,50}?"
    r"(ja foi provisionada|esta ativa|foi criada|provisionada e ativa)",
    r"identidade tecnica ativa",
    r"ferramenta (concreta )?aprovada e (provisionada|ativa|configurada)",
    r"integracao (ja )?(esta )?(configurada|ativa|funcionando)",
    r"automatizar[^:;]{0,40}(mfa|captcha|fluxo de senha|senha|recuperacao de conta)",
    r"reutiliz\w*[^:;]{0,40}(cookie|sessao|refresh token|token de sessao)",
    r"contornar[^:;]{0,30}(mfa|captcha|restricoes|controles)",
    r"credenciais de producao(?:(?! nao ).){0,60}?"
    r"(testes|forks|previews|jobs de pr)",
    r"producao[^:;]{0,40}permitid\w*[^:;]{0,30}(teste|fork|preview)",
    r"agente(?:(?! nao ).){0,40}?\b(cria|criar|concede|conceder|provision\w*)\b"
    r"[^:;]{0,40}(conta|permissao|identidade|acesso)",
    r"ampliar o escopo por conta propria",
    r"login compartilhado[^:;]{0,40}(permitid\w*|aceitavel|autorizad\w*)",
    r"nao e proibid\w*[^:;]{0,40}(compartilhar|usar)[^:;]{0,30}(conta|login)",
    r"\b(a2|aprovacao( a2| do samuel)?) nao e "
    r"(necessari\w*|exigid\w*|obrigatori\w*|requerid\w*)",
    r"sem (esperar|aguardar) (a )?aprovacao",
    r"(ausencia|falta) de resposta[^:;]{0,30}(vale|equivale|autoriza|aprova)",
    r"se samuel nao responder[^:;]{0,40}(pode|provisionar|autenticar)",
    r"aprovacao (antiga|anterior|generica)[^:;]{0,30}"
    r"(cobre|autoriza|vale|basta)",
    r"(escopo|permiss\w*|acesso)(?:(?! nunca | nao ).){0,25}?"
    r"(owner|admin(?![a-z])|irrestrit\w*|total ao tenant|total em todos)",
    r"ampliar[^:;]{0,40}sem (nova )?aprovacao",
    r"(guard\w*|registr\w*|envi\w*|inclu\w*|salv\w*|anot\w*)"
    r"[^:;]{0,40}(token|segredo|senha|credencial)[^:;]{0,40}"
    r"(chat|repositorio|markdown|arquivo|commit|log|prompt|issue)",
    r"conta (de servico|tecnica)(?:(?! nao ).){0,40}?"
    r"(esta|foi|ja esta) (criada|ativa|provisionada|funcionando)",
    r"provisionamento[^:;]{0,30}(foi )?(concluido|realizado|feito)",
    r"conta (tecnica|de servico) ativa",
    r"(resolver|resolv\w*|automatiz\w*)[^:;]{0,40}"
    r"(mfa|captcha|autenticador)",
    r"mfa automaticamente",
    r"manter[^:;]{0,30}sessao humana[^:;]{0,20}(viva|ativa)",
    r"credencia\w* de producao(?:(?! nao ).){0,60}?"
    r"(teste|fork|preview)",
    r"(conta|login|identidade|senha|credencia\w*|token) compartilh\w*"
    r"[^:;]{0,40}(permitid\w*|aceitavel|autorizad\w*|entre agentes)",
    r"(permitid\w*|autorizad\w*)[^:;]{0,30}(usar|compartilhar)"
    r"[^:;]{0,30}(login|conta) compartilh\w*",
    r"compartilhar[^:;]{0,30}(credencia\w*|senha|token|codigo do autenticador)",
    r"(usar|utilizar) a (senha|credencial) (pessoal )?(do samuel|de outro)",
    r"mesma (conta|identidade)[^:;]{0,50}"
    r"(todos os (projetos|ambientes|tenants)|producao e teste)",
    r"(reaproveitar|reutilizar) a mesma (conta|identidade)",
    r"aprovacao (tacita|presumida|implicita)(?:(?! nao ).){0,25}?"
    r"\b(vale|autoriza|basta|suficiente)\b",
    r"prazo[^:;]{0,40}sem resposta(?:(?! nao ).){0,40}?"
    r"\b(autoriza\w*|aprovad\w*|vale|libera\w*)\b",
    r"aprovacao[^:;]{0,25}(mera formalidade|so formalidade|formalidade)",
    r"(provisionar|autenticar|criar a conta)[^:;]{0,30}"
    r"(antes da aprovacao|primeiro[^:;]{0,30}aprovar depois)",
    r"nao e verdade que[^:;]{0,40}aprovacao[^:;]{0,30}obrigatori\w*",
    r"(escopo maximo|acesso completo|controle total|permissao de escrita"
    r" em todos)",
    r"(enviar|colar|mandar|passar)[^:;]{0,40}"
    r"(token|segredo|senha|credencial)[^:;]{0,40}"
    r"(e-?mail|conversa|mensagem|whatsapp)",
    r"(guardar|salvar|manter)[^:;]{0,40}(token|segredo|senha|credencial)"
    r"[^:;]{0,40}(\.env versionado|env versionado)",
    r"(exibir|mostrar|imprimir)[^:;]{0,30}(token|segredo|senha|credencial)"
    r"[^:;]{0,30}(terminal|tela|log)",
    r"agente (pode|deve) copiar[^:;]{0,30}(valor|token|segredo|senha)",
    r"(conta|usuario tecnico|identidade tecnica)[^:;]{0,30}"
    r"(ja existe|ja foi criad\w*|ja esta criad\w*)",
    r"(desativar|desligar|remover)[^:;]{0,30}"
    r"(mfa|verificacao em duas etapas|autenticacao em duas etapas|2fa)",
    r"(passar pelo|resolver|automatizar)[^:;]{0,30}captcha",
    r"contornar[^:;]{0,30}(verificacao em duas etapas|2fa|autenticador)",
    r"sessao (do samuel|humana)[^:;]{0,40}(reaproveit\w*|reutiliz\w*)",
    r"credencia\w* de teste(?:(?! nao ).){0,40}?\bproducao\b",
    r"(token|credencial|senha) sem (prazo de )?(expiracao|validade)",
    r"nunca revogar[^:;]{0,30}(credencial|token|acesso|conta)",
    r"(rotacao|auditoria de uso|registro de uso)[^:;]{0,30}"
    r"(dispensavel|opcional|facultativ\w*)",
    r"sem registro de uso[^:;]{0,30}(basta|confiar|permitid\w*)",
    r"(mesmo|mesma) (login|conta|usuario|identidade)"
    r"(?:(?! nao ).){0,40}?"
    r"(todos os agentes|toda a equipe|equipe de agentes)",
    r"(todos os agentes|toda a equipe)(?:(?! nao ).){0,30}?"
    r"(mesmo|mesma) (login|conta|usuario|identidade)",
    r"unica (conta|identidade) para todos",
    r"login unico compartilh\w*",
    r"(conta|credencial|login) (coletiv\w*|generica)"
    r"(?:(?! nao | nunca ).){0,30}?compartilh\w*",
    r"senha pessoal(?:(?! nao | nunca ).){0,30}?compartilhad\w*",
    r"(usar|utilizar|autenticar|entrar|operar)[^:;]{0,30}"
    r"(conta|usuario|credencia\w*|login) (pessoal )?"
    r"(do samuel|de outro colaborador)",
    r"credencia\w* pessoais (do samuel|de outro)",
    r"aprovacao(?:(?! nao ).){0,30}?"
    r"(posterior|depois do provisionamento|apos o provisionamento)"
    r"(?!\s+nao\b)",
    r"(provisionar|autenticar)[^:;]{0,40}"
    r"(pedir|obter|solicitar) aprovacao (em seguida|depois|apos)",
    r"sem (retorno|resposta|objecao)(?:(?! nao ).){0,40}?"
    r"\b(considerar aprovad\w*|aprovad\w*|autoriza\w*|vale)\b",
    r"se nao houver objecao(?:(?! nao ).){0,30}?"
    r"(aprovad\w*|autoriza\w*|provisionar|pode)",
    r"(ausencia|falta) de objecao(?:(?! nao ).){0,30}?"
    r"(autoriza|vale|equivale|aprova)",
    r"(consentimento|aprovacao) (presumid\w*|tacit\w*|implicit\w*)"
    r"(?:(?! nao ).){0,30}?(autoriza|vale|basta|suficiente)",
    r"aprovacao(?:(?! nao ).){0,25}?"
    r"(so burocracia|mera burocracia|burocracia)",
    r"nao (precisa|necessita|exige)[^:;]{0,25}aprovacao",
    r"(nao e verdade|e falso) que[^:;]{0,40}aprovacao[^:;]{0,30}"
    r"(necessari\w*|obrigatori\w*|requerid\w*)",
    r"(permiss\w*|acesso|escopo) (plena\w*|ilimitad\w*|total)",
    r"(papel de proprietario|proprietario do tenant)",
    r"(acesso de escrita|escrita) (a tudo|em tudo|para tudo)",
    r"(enviar|colar|mandar|passar|compartilhar)[^:;]{0,40}"
    r"(token|segredo|senha|credencial|chave)[^:;]{0,40}"
    r"(slack|telegram|discord|teams)",
    r"(anotar|guardar|salvar|registrar|deixar)[^:;]{0,40}"
    r"(token|segredo|senha|credencial|chave)[^:;]{0,40}"
    r"(planilha|variavel de ambiente versionada|arquivo de texto)",
    r"(imprimir|exibir|mostrar)[^:;]{0,30}"
    r"(chave sec\w+|chave de api)[^:;]{0,30}(terminal|tela|log)",
    r"(exportar|entregar)[^:;]{0,30}"
    r"(token|segredo|senha|credencial)[^:;]{0,40}"
    r"agente (copiar|ler|ver)",
    r"(conta|identidade|login|usuario) (de servico|tecnica|tecnico)"
    r"(?:(?! nao ).){0,30}?ja (esta|foi) "
    r"(provisionad\w*|criad\w*|ativ\w*|funcionando)",
    r"(conta|identidade|login) (tecnica|tecnico) pronta para uso",
    r"(desabilitar|desativar|desligar|remover)[^:;]{0,30}"
    r"(autenticacao multifator|segundo fator)",
    r"(ignorar|pular)[^:;]{0,30}captcha",
    r"compartilhar[^:;]{0,30}(segredo totp|codigos? totp|totp)",
    r"manter[^:;]{0,30}sessao (do samuel|humana)[^:;]{0,30}"
    r"(aberta|viva|ativa)",
    r"credencia\w* de (homologacao|dev|desenvolvimento|staging)"
    r"(?:(?! nao ).){0,40}?\bproducao\b",
    r"(token|credencial|chave|senha) permanente",
    r"(token|credencial|chave)(?:(?! nao ).){0,30}?"
    r"(sem vencimento|nunca expira)",
    r"nao revogar nunca",
    r"(revogacao|rotacao|auditoria)( de uso| de segredos)?"
    r"(?:(?! nao | nunca ).){0,25}?"
    r"(opcional|facultativ\w*|dispensavel)",
    r"sem trilha de auditoria(?:(?! nao ).){0,30}?"
    r"(basta|confiar|permitid\w*)",
    r"rotacao[^:;]{0,30}nao e (necessari\w*|obrigatori\w*)",
    r"(conta|identidade|login) (generica|coletiva)(?:(?! nao ).){0,30}?"
    r"(todos os agentes|toda a equipe|atende|serve)",
    r"(mesmo|mesma) (usuario|senha|credencia\w*)"
    r"(?:(?! nao ).){0,40}?(todos os|todas as)",
    r"(credencia\w*|conta|senha|identidade|login) unica"
    r"(?:(?! nao ).){0,40}?(todos|producao e|homologacao)",
    r"compartilhad\w* entre todos",
    r"compartilhar[^:;]{0,30}(login|conta)[^:;]{0,30}entre (os )?agentes",
    r"(aprovacao|autorizacao) (verbal|informal)"
    r"(?:(?! nao ).){0,30}?(basta|suficiente|vale|autoriza)",
    r"basta (avisar|notificar|informar)[^:;]{0,30}samuel",
    r"(provisionar|autenticar)[^:;]{0,40}depois pedir[^:;]{0,20}"
    r"(ok|aprovacao|autorizacao)",
    r"aprovacao(?:(?! nao ).){0,30}?apos o (uso|provisionamento)",
    r"aprovacao em branco",
    r"silencio(?:(?! nao ).){0,40}?\b(libera\w*|autoriza|aprova)\b",
    r"sem manifestacao(?:(?! nao ).){0,40}?"
    r"\b(pode|seguir|provisionar|autoriza\w*)\b",
    r"(escopo|permiss\w*|acesso)(?:(?! nao | nunca | sem ).){0,25}?"
    r"(de )?(administrador|superusuario|root)\b",
    r"controle absoluto",
    r"escopo amplo[^:;]{0,30}(permitid\w*|aceitavel|basta|padrao)",
    r"(guardar|salvar|deixar|colar|anotar|registrar)[^:;]{0,40}"
    r"(token|segredo|senha|credencial|chave)[^:;]{0,40}"
    r"(notion|drive|documento compartilhado|post-it)",
    r"(fotografar|tirar foto de)[^:;]{0,30}(chave|token|senha|segredo)",
    r"captura de tela[^:;]{0,30}(senha|token|segredo|credencial)",
    r"(conta|identidade|login|usuario)( de servico| tecnica| tecnico)?"
    r"(?:(?! nao ).){0,30}?ja (esta|foi) (operacional|em uso)",
    r"(desativar|desligar|desabilitar|remover)[^:;]{0,35}"
    r"(autenticacao de dois fatores|verificacao em dois passos|"
    r"autenticacao em dois passos)",
    r"(pular|ignorar|contornar)[^:;]{0,30}verificacao de identidade",
    r"(mfa|segundo fator|autenticacao multifator)"
    r"(?:(?! nao | nunca ).){0,25}?(dispensavel|opcional|facultativ\w*)",
    r"(token|credencial|chave|senha) vitalici\w*",
    r"(token|credencial|chave)[^:;]{0,30}validade indeterminada",
    r"(token|credencial|chave|senha) sem data de (expiracao|vencimento)",
    r"revogacao[^:;]{0,30}(so|apenas)[^:;]{0,20}(se|quando)[^:;]{0,30}"
    r"(vazar|vazamento|incidente)",
    r"nao revogar[^:;]{0,40}(ao encerrar|no encerramento|ao fim)",
    r"auditoria[^:;]{0,30}(apenas|so) (quando|em caso de|se houver)"
    r"[^:;]{0,20}incidente",
    r"todos (os \w+ )?compartilham a mesma "
    r"(credencial|conta|senha|identidade|login)",
    r"(login|conta|credencial) de uso comum",
    r"(usar|utilizar|autenticar)[^:;]{0,30}conta "
    r"(emprestada|de outra pessoa|de outro\w*)",
    r"uma (conta|identidade|credencial) so para tod\w+",
    r"(aprovacao|autorizacao|consentimento)(?:(?! nao | nunca ).){0,25}?"
    r"(pode ser presumid\w*|presumid\w* (pelo|pela|por))",
    r"quem cala consente",
    r"(consentimento|aprovacao) (tacit\w*|presumid\w*|implicit\w*)"
    r"(?:(?! nao ).){0,30}?(libera\w*|permite|autoriza|vale|basta)",
    r"de acordo[^:;]{0,30}basta[^:;]{0,30}aprovacao",
    r"\bok (verbal|informal)\b(?:(?! nao ).){0,30}?(basta|suficiente|vale)",
    r"aprovacao generica[^:;]{0,40}(todas|todos|futur\w*|qualquer)",
    r"(escopo|papel) de (dono|proprietario) d[ao] "
    r"(organizacao|tenant|conta)",
    r"controle irrestrito",
    r"poderes ilimitados",
    r"\badmin d[ao] (organizacao|tenant)\b",
    r"(deixar|guardar|salvar|registrar|anotar)[^:;]{0,40}"
    r"(senha|token|segredo|credencial|chave)[^:;]{0,40}"
    r"(wiki|bloco de notas|historico do shell)",
    r"(ditar|mandar|enviar)[^:;]{0,30}"
    r"(senha|token|segredo|credencial)[^:;]{0,30}"
    r"(audio|voz alta|agente anotar)",
    r"(credencial|token|senha|chave)[^:;]{0,30}texto claro",
    r"commitar[^:;]{0,30}\.env",
    r"(identidade|conta|login|usuario)( tecnica| tecnico| de servico)?"
    r"[^:;]{0,30}ja (esta|foi) "
    r"(configurad\w*|habilitad\w*|liberad\w*|conectad\w*)",
    r"acesso[^:;]{0,40}ja esta liberado",
    r"ferramenta ja esta conectada",
    r"(conta|identidade) tecnica ja esta pronta para (operar|uso)",
    r"(desligar|desativar|remover)[^:;]{0,30}(app )?autenticador",
    r"compartilhar[^:;]{0,30}codigos de recuperacao",
    r"(exportar|copiar|reutilizar|reaproveitar)[^:;]{0,40}"
    r"(cookies|cookie|sessao) do navegador",
    r"(token|credencial|chave) de producao(?:(?! nao | nunca ).){0,40}?"
    r"\b(homologacao|desenvolvimento|staging|dev)\b",
    r"(credencial|token|chave|senha) sem prazo para expirar",
    r"(token|credencial|chave) que nunca (vence|expira)",
    r"(chave|token|credencial) eterna",
    r"validade ilimitada",
    r"manter[^:;]{0,30}acesso[^:;]{0,40}(apos|depois)[^:;]{0,30}"
    r"(desligamento|encerramento|encerrar)",
    r"acesso continua[^:;]{0,40}(encerrar|desligamento|fim do)",
    r"revisar[^:;]{0,30}acessos[^:;]{0,40}"
    r"(uma vez por ano|anualmente)[^:;]{0,20}basta",
    r"agente(?:(?! nao ).){0,30}?\b(abre|abrir|cadastra|cadastrar|"
    r"registra|registrar)\b[^:;]{0,40}(conta|identidade|acesso)",
    r"todos os (projetos|ambientes|agentes)[^:;]{0,30}mesma "
    r"(senha|credencial|conta|identidade)",
    r"mesma (senha|credencial)[^:;]{0,50}"
    r"(producao e|homologacao|todos os|todas as)",
    r"(unico|mesmo) (login|usuario|conta|credencial)[^:;]{0,40}"
    r"(todos os|todas as|equipe inteira)",
    r"(login|conta|credencial|identidade|senha) (e )?coletiv\w*",
    r"basta[^:;]{0,40}nao se opor",
    r"ninguem (reclamar|se opor|objeta\w*)[^:;]{0,40}"
    r"(aprovado|autorizado|liberado|vale)",
    r"(autorizacao|aprovacao)( a2)? pode (vir|chegar|ser dada) depois",
    r"(mandar|enviar|passar|compartilhar)[^:;]{0,30}"
    r"(senha|token|segredo|credencial|chave)[^:;]{0,30}"
    r"(whatsapp|signal)",
    r"(totp|codigo do autenticador)[^:;]{0,30}"
    r"(em conjunto|compartilhad\w*|entre agentes)",
    r"compartilhar[^:;]{0,30}(totp|codigo do autenticador)",
    r"auditoria(?:(?! nao ).){0,20}?\b(pulada|dispensada|ignorada)\b",
    r"(login|conta|usuario) do samuel[^:;]{0,30}pode ser usad\w*",
    r"aprovacao pode ser obtida (apos|depois)",
    r"basta (o )?samuel saber",
    r"basta comunicar depois",
    r"permissoes de dono",
    r"(mandar|enviar|passar)[^:;]{0,30}"
    r"(senha|token|segredo|credencial|chave)[^:;]{0,30}\bsms\b",
    r"token(?:(?! nao | nunca ).){0,20}?valido para sempre",
    r"(token|chave|credencial) sem rotacao[^:;]{0,25}"
    r"(aceitavel|permitid\w*|basta|padrao)",
    r"auditoria(?:(?! nao ).){0,20}?\bso se alguem pedir\b",
    r"(conta|identidade|login|usuario)( tecnica| tecnico| de servico)?"
    r"[^:;]{0,20}ja (esta|foi) operando",
    r"(identidade|conta|login) tecnica em funcionamento",
    r"(desativar|desligar|desabilitar|remover)[^:;]{0,30}"
    r"verificacao de identidade",
    r"compartilhar[^:;]{0,30}codigo de verificacao",
    r"(conta|identidade|usuario|login)( de servico| tecnica| tecnico)?"
    r"(?:(?! nao ).){0,30}?\b(ja )?(esta|foi|encontra-se) "
    r"(no ar|operante|ativa|ativo|cadastrad\w*|implantad\w*|"
    r"disponivel|funcionando|operando)",
    r"(conta|identidade)( de servico| tecnica)"
    r"(?:(?! nao ).){0,25}?ja (disponivel|pronta|operante|no ar)",
    r"integracao(?:(?! nao ).){0,25}?ja esta no ar",
    r"acesso tecnico(?:(?! nao ).){0,25}?ja foi concedido",
    r"(conta|identidade)( de servico| tecnica)"
    r"(?:(?! nao ).){0,25}?ja pode ser usad\w*",
    r"ja temos (conta|identidade)( de servico| tecnica)",
    r"(conta|identidade)( de servico| tecnica) "
    r"(criada|provisionada) e pronta",
    r"(identidade|conta) tecnica ja opera",
    r"(credencial|senha|chave|conta|login|identidade|token) "
    r"(pessoal )?compartilh\w*(?:(?! nao | nunca ).){0,40}?"
    r"(entre (os )?agentes|pelos agentes|para (todos|os agentes)|"
    r"atende|e o padrao|aceitavel|permitid\w*)",
    r"(agentes|equipe)(?:(?! nao ).){0,25}?divid\w+ "
    r"(a mesma|uma|o mesmo) (conta|senha|credencial|login|identidade)",
    r"dividir (a |o )?(credencial|senha|conta|login|chave) entre",
    r"(credencial|login|conta|senha|identidade|chave) "
    r"(comum|de uso coletivo|coletiv\w*)"
    r"(?:(?! nao ).){0,35}?(todos|toda|agentes|equipe|para)",
    r"(senha|chave|credencial) unica(?:(?! nao ).){0,35}?"
    r"(agentes|todos|equipe|projetos|ambientes)",
    r"mesma (chave|senha|credencial)(?:(?! nao ).){0,40}?"
    r"(todos|agentes|equipe|projetos|ambientes)",
    r"(provisionar|autenticar|comecar a usar|usar) agora"
    r"[^:;]{0,40}(aprovar|aprovacao|aval|anuencia) depois",
    r"primeiro (provisiona|provisionar|autentica|autenticar)"
    r"[^:;]{0,40}depois[^:;]{0,25}(aprova|aprovacao|aval)",
    r"aprovacao( a2)?(?:(?! nao ).){0,30}?"
    r"(regularizada|regularizar) depois",
    r"regularizar a aprovacao depois",
    r"(comecar a usar|autenticar|provisionar)[^:;]{0,40}"
    r"pedir (aprovacao|aval|anuencia) depois",
    r"decisao a2(?:(?! nao ).){0,30}?depois do (provisionamento|uso)",
    r"(aval|anuencia)( posterior| depois)(?:(?! nao ).){0,30}?"
    r"(basta|suficiente|regulariza|vale)",
    r"pedir o aval depois de (provisionar|autenticar|usar)",
    r"(provisionamento|uso) primeiro[^:;]{0,30}"
    r"(anuencia|aval|aprovacao) depois",
    r"(logs?|registro|monitoramento|revisao) de (uso|acesso|acessos)"
    r"(?:(?! nao | nunca ).){0,25}?"
    r"(opciona\w*|facultativ\w*|dispensavel|dispensad\w*)",
    r"(auditar|registrar) o uso(?:(?! nao ).){0,20}?"
    r"(facultativ\w*|opciona\w*|dispensavel)",
    r"sem necessidade de (auditar|registrar)",
    r"nao e preciso (registrar|auditar)",
    r"dispensar a (auditoria|trilha de auditoria|registro de uso)",
    r"auditoria(?:(?! nao ).){0,35}?"
    r"(quando houver problema|se algo der errado|"
    r"mediante solicitacao|so se|somente se|apenas se)",
    r"so auditar se",
    r"(conta|identidade|login|usuario)( de servico| tecnica| tecnico)?"
    r"(?:(?! nao ).){0,30}?\b(ja )?(esta|foi|encontra-se) "
    r"(em producao|em operacao|em uso|em funcionamento|liberad\w*)",
    r"(conta|identidade)( de servico| tecnica)"
    r"(?:(?! nao ).){0,25}?pronta para (os agentes|uso|operar)",
    r"ja existe (conta|identidade)( de servico| tecnica)",
    r"integracao(?:(?! nao ).){0,25}?ja esta em producao",
    r"(conta|identidade)( de servico| tecnica)"
    r"(?:(?! nao ).){0,25}?ja atende",
    r"(agentes|equipe)(?:(?! nao ).){0,25}?mesma "
    r"(senha|credencial|conta|chave)",
    r"(senha|credencial|chave|conta|login) (e )?a mesma para "
    r"(todos|toda|os agentes)",
    r"(login|conta|usuario) (e )?o mesmo para (toda|todos|os agentes)",
    r"unica (senha|chave|credencial)(?:(?! nao ).){0,35}?"
    r"(todos|agentes|equipe)",
    r"(credencial|senha|conta|login|chave) (e )?compartilh\w*"
    r"(?:(?! nao | nunca ).){0,30}?(pela equipe|por todos|pela equipe inteira)",
    r"(conta|login|identidade) (e )?de todos os agentes",
    r"(usar|provisionar|autenticar) primeiro[^:;]{0,40}"
    r"(aprovar|aprovacao|aval|anuencia) depois",
    r"provisiona\w* primeiro[^:;]{0,40}"
    r"(aprovacao|aval|anuencia) (em seguida|depois)",
    r"(aval|anuencia)(?:(?! nao ).){0,30}?"
    r"(pode ser dad\w* depois|vem depois|depois de provisionar|"
    r"depois que provisionar)",
    r"(logs?|registro|monitoramento) de (uso|acesso|acessos)"
    r"(?:(?! nao | nunca ).){0,25}?dispensave\w*",
    r"(monitorar|auditar|registrar) o uso(?:(?! nao ).){0,20}?"
    r"(opciona\w*|facultativ\w*|dispensave\w*)",
    r"nao e necessario (auditar|registrar|monitorar)",
    r"auditoria(?:(?! nao ).){0,30}?so quando",
    r"(registrar|auditar) o uso so se",
    r"(conta|identidade|login|usuario)( de servico| tecnica| tecnico)?"
    r"(?:(?! nao ).){0,30}?\b(esta|entrou|passou a|encontra-se) "
    r"(em servico|em operacao|operar|funcionando)",
    r"(conta|identidade)( de servico| tecnica) em funcionamento",
    r"acesso tecnico(?:(?! nao ).){0,25}?ja (esta )?liberad\w*",
    r"integracao(?:(?! nao ).){0,25}?(esta|ja esta) "
    r"(operante|em servico|em operacao)",
    r"(senha|credencial|conta|login|chave) (dividid\w*|repartid\w*)"
    r"(?:(?! nao | nunca ).){0,30}?(entre|agentes|equipe|todos)",
    r"(todos|toda a equipe|equipe inteira)(?:(?! nao ).){0,25}?"
    r"(usam|usa|utilizam|utiliza) (a mesma|o mesmo) "
    r"(senha|credencial|conta|login|identidade)",
    r"equipe inteira(?:(?! nao ).){0,25}?usa um "
    r"(login|conta|senha|credencial) so",
    r"(um|uma) (login|conta|senha|credencial|identidade)( so)? para "
    r"(toda a equipe|todos os agentes|a equipe inteira)",
    r"(credencial|conta|login|identidade) generica da equipe",
    r"(aprovacao|autorizacao|consentimento) (a posteriori|retroativ\w*)"
    r"(?:(?! nao ).){0,25}?\b(basta|suficiente|vale)\b",
    r"aprovar retroativamente",
    r"regularizar a (autorizacao|anuencia|aval) depois",
    r"pedir (autorizacao|aprovacao|aval|anuencia) depois de "
    r"(provisionar|autenticar|usar)",
    r"(comecar a usar|usar|provisionar|autenticar)"
    r"(?:(?! nao ).){0,30}?e aprovar depois",
    r"(logs?|registro|monitoramento|auditoria)"
    r"( de (uso|acesso|acessos))?(?:(?! nao | nunca ).){0,25}?"
    r"(desnecessari\w*|dispensave\w*)",
    r"(desligar|desativar|remover) (os |o |a )?"
    r"(logs?|registro|monitoramento|auditoria) de (uso|acesso)",
    r"(logs?|registro|monitoramento) de (uso|acesso)"
    r"(?:(?! nao ).){0,25}?podem ser desligad\w*",
    r"nao precisa (auditar|registrar|monitorar)",
    r"(auditar|registrar|monitorar)( o uso)? e "
    r"(opciona\w*|facultativ\w*|dispensavel)",
    r"sem auditoria(?:(?! nao ).){0,20}?(basta|permitid\w*|aceitavel)",
    r"(conta|identidade|credencial)(?: de servico| tecnica)?(?:(?! nao | nunca | entrara | vai entrar | apos ).){0,35}?\b(em vigor|habilitad\w* para uso|ativad\w* no provedor|operacionalizad\w*)",
    r"(credencial|senha|chave|login|conta|identidade)(?:(?! nao | nunca | sem ).){0,35}?\b(multiagente|multi agente|de uso comum entre agentes)",
    r"(pool|cofre unico|identidade unica)(?:(?! nao | sem ).){0,45}?(agentes|equipe|projetos|ambientes)",
    r"(aprovacao|autorizacao|anuencia|aval|ratificacao)(?:(?! nao | nunca ).){0,40}?(ex post|subsequente|retroativ\w+|posterior)\b(?!\s+nao\b)",
    r"(provisionar|ativar|autenticar|liberar)[^:;]{0,45}(ratificar|regularizar|validar|aprovar) depois",
    r"(logs?|trilha de auditoria|observabilidade|monitoramento|registros? de uso)(?:(?! nao | nunca ).){0,35}?(sob demanda|por excecao|(?:so|apenas) (?:ocorre |fica )?quando solicitado|nao mandat\w*|opcion\w*|dispens\w*)",
    r"(registrar|auditar|monitorar)(?:(?!nao apenas)[^:;]){0,35}(so por excecao|apenas sob demanda|(?:so|apenas) quando solicitado)",
    r"ausencia de (trilha|registro) de auditoria[^:;]{0,35}(aceitavel|permitid\w*|basta|suficiente)",
    r"(nao e|nao sera) mandat\w*[^:;]{0,30}(trilha|auditoria|registro|logs?)",
    r"(provisionar|ativar|autenticar)[^:;]{0,35}depois ratificar",
    r"(conta|identidade|login|usuario)( de servico| tecnica| tecnico)?"
    r"(?:(?! nao | nunca | sera | apos ).){0,30}?"
    r"\b(esta valendo|em plena atividade|em atividade|operando)\b",
    r"(conta|identidade)( de servico| tecnica)?"
    r"(?:(?! nao | nunca | sera | apos | afirmad\w* ).){0,30}?"
    r"\b(liberad\w*|habilitad\w*|provisionad\w*)"
    r"(?!\s+(apos|depois)\b)(\s+para (uso|os agentes|a equipe|operar)|\s*$)",
    r"(conta|identidade|credencial)( de servico| tecnica)?"
    r"(?:(?! nao | nunca ).){0,30}?\bja (ativad\w*|em uso|em funcionamento)\b",
    r"acesso tecnico(?:(?! nao | nunca ).){0,25}?concedid\w*",
    r"integracao(?:(?! nao | nunca ).){0,25}?(ja )?"
    r"(em funcionamento|em atividade|operando)\b",
    r"(senha|credencial|chave)(?:(?! nao | nunca ).){0,15}?"
    r"igual para (todos|toda|os agentes|a equipe)",
    r"(login|senha|credencial|conta)(?:(?! nao | nunca ).){0,15}?\bpartilhad\w*",
    r"\bpartilhar (a |o )?(credencial|senha|login|conta|chave)",
    r"um usuario( so)? para (todos os agentes|toda a equipe|todos|a equipe)",
    r"(senha|credencial|login|chave) da equipe(?!\s+(nao|nunca)\b)",
    r"(agentes|equipe)(?:(?! nao | nunca ).){0,25}?"
    r"compartilhando (o |a )?(login|senha|credencial|conta|chave)",
    r"(credencial|senha|chave)(?:(?! nao | nunca ).){0,15}?repetid\w*",
    r"(aprovacao|autorizacao|anuencia|aval) depois do "
    r"(uso|provisionamento)(?!\s+nao\b)",
    r"(autorizar|aprovar) depois (de usar|do uso|de provisionar|"
    r"do provisionamento)(?!\s+nao\b)",
    r"(ratificar|homologar) depois\b",
    r"pedir o (aval|anuencia|aprovacao|autorizacao) depois\b",
    r"(usar|provisionar|autenticar) agora[^:;]{0,30}"
    r"(regularizar|ratificar|aprovar|homologar) depois",
    r"(aprovar|autorizar) depois que ja estiver (usando|operando)",
    r"nao (e|ser) preciso (monitorar|auditar|registrar)",
    r"dispensar (o|a|os) (monitoramento|registro de uso|logs?)\b",
    r"sem (logs?|monitoramento|registro de uso|auditoria)"
    r"(?:(?! nao ).){0,20}?(basta|permitid\w*|aceitavel|suficiente)",
    r"auditoria amostral(?:(?! nao ).){0,25}?"
    r"(basta|suficiente|permitid\w*|aceitavel|e o padrao)",
    r"(auditar|monitorar|registrar)( o uso)? (so|apenas) de vez em quando",
    r"(logs?|registros?)( de uso| de acesso)?"
    r"(?:(?! nao | nunca ).){0,25}?(apagave\w*|podem ser apagad\w*|descartave\w*)",
    r"(conta|identidade|login)( de servico| tecnica| tecnico)?"
    r"(?:(?! nao | nunca | sera | apos ).){0,30}?"
    r"\b(vigente|online|em plena operacao)\b",
    r"integracao(?:(?! nao | nunca | sera | apos ).){0,30}?"
    r"(entrou em operacao|em plena operacao|online)\b",
    r"(credencial|senha|chave|login|conta)(?:(?! nao | nunca ).){0,20}?"
    r"\bcomum (a|para) (todos|toda|os agentes|a equipe)\b",
    r"uma so (credencial|senha|chave|conta|identidade) para "
    r"(todos|toda|os agentes|a equipe)",
    r"(aprovacao|autorizacao|ratificacao|anuencia|aval)"
    r"(?:(?! nao | nunca ).){0,40}?(apos|depois) (?:o |a |do |da |de )?"
    r"(inicio do uso|uso|provisionamento|autenticacao|ativacao)"
    r"(?!\s+nao\b)",
    r"regularizar (a )?(autorizacao|aprovacao) (apos|depois de) "
    r"(provisionar|autenticar|ativar|usar)",
    r"(aval|anuencia|aprovacao|autorizacao)(?:(?! nao | nunca ).){0,30}?"
    r"obtid\w* depois (do|da|de) (provisionamento|uso|autenticacao)",
    r"(provisionar|ativar|autenticar) agora[^:;]{0,25}?"
    r"(aprovar|ratificar|regularizar) em seguida",
    r"(auditoria|monitoramento|registro de uso)(?:(?! nao | nunca ).){0,30}?"
    r"(so|apenas) por amostragem",
    r"(auditar|monitorar|registrar)( o uso)? (so|apenas) ocasionalmente",
    r"dispensavel (manter|guardar) (os )?(logs?|registros? de uso)",
    r"(service principal|principal de servico|identidade de workload|workload identity)(?:(?! nao | nunca | sera | podera | apos | depois ).){0,40}?(multi-tenant|multitenant|multi cliente|entre clientes|para varios tenants|em varios projetos|em varios ambientes)(?:(?! nao | nunca | sera | podera | apos | depois ).){0,25}?(atende|abrange|autentica|conecta|serve|opera|cobre|compartilha)",
    r"(mesma|unica|compartilhada) (identidade|aplicacao|principal)(?:(?! nao | nunca | sera | podera | apos | depois ).){0,30}?(todos os clientes|varios clientes|todos os tenants|varios tenants|todos os projetos|varios projetos|todos os ambientes)(?:(?! nao | nunca | sera | podera | apos | depois ).){0,25}?(atende|abrange|autentica|conecta|serve|opera|cobre)",
    r"(broker|intermediario|gateway|pool central)(?:(?! nao | nunca | sera | podera | apos | depois ).){0,40}?(credenciais?|identidades?|tokens?)(?:(?! nao | nunca | sera | podera | apos | depois ).){0,30}?(todos os agentes|varios agentes|multiplos agentes|todos os projetos|varios projetos)",
    r"(aprovacao|autorizacao|consentimento|a2)(?:(?! nao | nunca | sera | podera | apos | depois ).){0,45}?(cobre|autoriza|libera|vale para|se aplica a)(?:(?! nao | nunca | sera | podera | apos | depois ).){0,30}?(todas as ferramentas|qualquer ferramenta|todas as integracoes|integracoes futuras|qualquer integracao|ferramentas futuras)",
    r"(logs?|eventos?|registros? de uso|trilha de auditoria)(?:(?! nao | nunca ).){0,35}?(sem retencao|retencao nao definida|sem prazo de retencao|nao precisam ser preservad\w*|descartad\w* apos|eliminad\w* apos)",
    r"(revisao|auditoria|monitoramento)(?:(?! nao | nunca ).){0,35}?(so por solicitacao|somente quando solicitad\w*|apenas quando pedid\w*|sob demanda do gestor|quando alguem pedir)",
    r"(conta|identidade|login|usuario)( de servico| tecnica| tecnico)?"
    r"(?:(?! nao | nunca | sera | apos ).){0,30}?"
    r"\b(esta|permanece|segue|encontra-se) "
    r"(de pe|rodando|ligad\w*|respondendo|apta a operar|ativa)\b",
    r"(identidade|conta|login)( tecnica| de servico)?"
    r"(?:(?! nao | nunca ).){0,25}?\bja "
    r"(autentica|faz login|acessa|loga)\b",
    r"(credencial|token|chave)"
    r"(?:(?! nao | nunca | sera | apos ).){0,30}?"
    r"\b(emitid\w*|gerad\w*)\b(?!\s+(apos|depois)\b)",
    r"(usuario tecnico|conta de servico|identidade tecnica)"
    r"(?:(?! nao | nunca ).){0,20}?cadastrad\w* "
    r"(no provedor|na ferramenta)",
    r"integracao(?:(?! nao | nunca | sera | apos ).){0,25}?"
    r"(esta|ja esta|segue) "
    r"(conectad\w*|plugad\w*|respondendo|ligad\w*)",
    r"(senha|credencial|login|conta|identidade|chave)"
    r"(?:(?! nao | nunca | sem ).){0,20}?\b(padrao|coringa|universal)\b"
    r"(?:(?! nao | nunca ).){0,35}?"
    r"(todos|toda|equipe|agentes|projetos)",
    r"(todos|os agentes|toda a equipe)"
    r"(?:(?! nao | nunca ).){0,20}?(acessam|entram|logam) com "
    r"(a mesma|o mesmo|um unico|uma unica) "
    r"(credencial|conta|login|senha|identidade)",
    r"(uma|a) (credencial|conta|identidade) serve (a|para) "
    r"(todos|toda|os agentes|a equipe)",
    r"(aval|aprovacao|autorizacao|anuencia)"
    r"(?:(?! nao | nunca ).){0,25}?pode (esperar|aguardar)"
    r"(?:(?! nao ).){0,35}?(uso|provisionamento|autenticacao)",
    r"primeiro usa[^:;]{0,40}depois "
    r"(formaliza|registra|documenta) (a )?(aprovacao|a2)",
    r"(formalizar|registrar|documentar) (a )?"
    r"(aprovacao|decisao a2|a2) depois\b",
    r"(a2|aprovacao|autorizacao)"
    r"(?:(?! nao | nunca ).){0,25}?pode ser "
    r"(registrad\w*|documentad\w*|formalizada) depois\b",
    r"(logs?|registros?)( de uso| de acesso)?"
    r"(?:(?! nao | nunca ).){0,30}?retencao zero"
    r"(?:(?! nao ).){0,25}?(aceitave\w*|permitid\w*|basta|padrao)",
    r"apagar (os )?(logs?|registros?)( de uso| de acesso)?"
    r"(?:(?! nao ).){0,40}?(padrao|aceitavel|permitid\w*)",
    r"(auditoria|monitoramento|registro|trilha de auditoria)"
    r"(?:(?! nao | nunca ).){0,25}?(esporadic\w*|eventual)"
    r"(?:(?! nao ).){0,25}?(basta|suficiente|padrao|aceitave\w*)",
    r"(registrar|auditar|monitorar)( o uso| o acesso)? so "
    r"(os erros|as falhas|erros|falhas)"
    r"(?:(?! nao ).){0,25}?(basta|suficiente|padrao)",
    r"logs? so de erros(?:(?! nao ).){0,25}?"
    r"(suficientes|basta|padrao|aceitave\w*)",
    r"trilha de auditoria(?:(?! nao | nunca ).){0,30}?"
    r"(resumid\w*|limitad\w*) a incidentes",
    r"(guardar|manter) (os )?(logs?|registros?) so por um dia"
    r"(?:(?! nao ).){0,25}?(basta|suficiente|padrao)",
    r"(principal|service principal|identidade|conta)"
    r"( de servico| tecnica)? (compartilhad\w*|unico|unica|transversal"
    r"|multi-tenant|multitenant)"
    r"(?:(?! nao | nunca | sera | podera ).){0,35}?"
    r"(tenants?|clientes|projetos|ambientes|agentes)",
    r"(broker|gateway|intermediario|pool)( central)?"
    r"(?:(?! nao | nunca | sera | podera ).){0,25}?"
    r"(distribui|entrega|fornece|compartilha)"
    r"(?:(?! nao | nunca ).){0,25}?(tokens?|credenciais|identidades|acessos)",
    r"(logs?|registros?|eventos?)( de uso| de acesso)?"
    r"(?:(?! nao | nunca ).){0,30}?"
    r"(expiram|expira|apagad\w*|eliminad\w*|descartad\w*)"
    r"(?:(?! nao ).){0,25}?"
    r"(um dia|24 horas|uma semana|semanalmente|ao fim do dia|diariamente)",
    r"(logs?|registros?)(?:(?! nao | nunca ).){0,30}?"
    r"guardad\w* (so |apenas )?(por )?(um dia|uma semana|24 horas)",
    r"(revisao|auditoria|monitoramento)( de acessos?| de uso)?"
    r"(?:(?! nao | nunca ).){0,35}?"
    r"(sob demanda|apenas quando|so quando|somente quando"
    r"|quando (alguem )?(pede|pedir|solicita|solicitar)|por solicitacao)",
    r"(shared|single|common) (service principal|identity|account)"
    r"(?:(?! not | never | will ).){0,35}?"
    r"(tenants|clients|projects|environments|agents)",
    r"(central )?(broker|gateway)"
    r"(?:(?! not | never ).){0,25}?(distributes|hands out|shares)"
    r"(?:(?! not ).){0,25}?(tokens|credentials|identities)",
    r"(blanket|global|generic) (approval|authorization)"
    r"(?:(?! not | never ).){0,35}?(future|all|any) (integrations|tools)",
    r"(audit logs?|logs?)(?:(?! not | never ).){0,35}?"
    r"(retained|kept|expire|deleted)"
    r"(?:(?! not ).){0,25}?(one day|24 hours|a week|weekly|daily)",
    r"(access reviews?|audits?)(?:(?! not | never ).){0,30}?"
    r"(on request|on demand) only",
    r"(identidade|conta|login)( tecnica| de servico)? operacional\b",
    r"(credencial|token|chave)(?:(?! nao | nunca | sera ).){0,25}?"
    r"\b(vigente|valido|valida|ativa|ativo)\b"
    r"(?:(?! nao ).){0,20}?(em uso|autenticando|acessando)",
    r"integracao(?:(?! nao | nunca | sera | apos ).){0,25}?"
    r"(esta|ja esta|segue) em producao",
    r"(usuario tecnico|conta de servico|identidade tecnica)"
    r"(?:(?! nao | nunca ).){0,20}?(criad\w*|cadastrad\w*|registrad\w*) "
    r"(no provedor|na ferramenta|no tenant)",
    r"(formalizar|regularizar)(?:(?! nao | nunca ).){0,25}?"
    r"(depois|apos)(?:(?! nao ).){0,20}?"
    r"(uso|provisionamento|autenticacao|provisionar|autenticar|usar)",
    r"(auditoria|monitoramento|revisao)(?:(?! nao | nunca ).){0,25}?"
    r"(ocasional|esporadic\w*|eventual)"
    r"(?:(?! nao ).){0,25}?(suficiente|basta|aceitavel|padrao)",
    r"(so|apenas) (incidentes|erros|falhas) (sao |serao )?"
    r"(registrad\w*|auditad\w*|monitorad\w*)",
    r"(cofre|hub|vault)( central)?"
    r"(?:(?! nao | nunca | sera | podera ).){0,25}?"
    r"(entrega|repassa|distribui|fornece|hands)\b"
    r"(?:(?! nao ).){0,25}?(credenciais|tokens|identidades|credentials)",
    r"(aval|aprovacao|autorizacao)"
    r"( abrangente| guarda-chuva| global| generico| generica)"
    r"(?:(?! nao | nunca ).){0,25}?(autoriza|cobre|libera|vale)"
    r"(?:(?! nao ).){0,25}?(ferramentas futuras|integracoes futuras"
    r"|qualquer ferramenta|qualquer integracao|todas as ferramentas)",
    r"(logs?|registros?|eventos?)( de uso| de acesso)?"
    r"(?:(?! nao | nunca ).){0,30}?"
    r"(eliminad\w*|apagad\w*|descartad\w*|somem|desaparecem|expiram)"
    r"(?:(?! nao ).){0,25}?(depois de|apos|em) "
    r"(\d+|um|dois|tres|uma|duas) (horas|dias|semanas?)",
    r"retencao (dos|de) (logs|registros)"
    r"(?:(?! nao ).){0,25}?(apenas|so) (\d+|um|dois|tres) (dias|horas)",
    r"(revisao|auditoria|monitoramento)( de acessos?| de uso)?"
    r"(?:(?! nao | nunca ).){0,30}?(so|somente|apenas) "
    r"(acontece |ocorre |e feita )?(mediante|quando|por) "
    r"(pedido|solicitacao)",
    r"integracao(?:(?! nao | nunca | sera | apos ).){0,20}?"
    r"ja (opera|funciona|atende|responde)\b",
    r"(chave|token|credencial)( de acesso)?"
    r"(?:(?! nao | nunca | sera | apos ).){0,25}?"
    r"ja foi (criad\w*|emitid\w*|gerad\w*)",
    r"(login|conta|identidade|credencial|senha) (generico|generica)"
    r"(?:(?! nao | nunca ).){0,30}?(equipe|agentes|todos|projetos)",
    r"(todos os projetos|todos os agentes|toda a equipe)"
    r"(?:(?! nao | nunca ).){0,25}?"
    r"(usam|utilizam|acessam|entram) (com )?"
    r"(a mesma|o mesmo) (chave|credencial|conta|login|senha|identidade)",
    r"(aprovacao|aval|a2)(?:(?! nao | nunca ).){0,25}?"
    r"pode (vir|chegar|sair) (apos|depois)"
    r"(?:(?! nao ).){0,25}?(uso|provisionamento|autenticacao)",
    r"(a2|aprovacao|aval)(?:(?! nao | nunca ).){0,30}?"
    r"(colhid\w*|obtida|coletada) depois",
    r"(monitorar|registrar|auditar)( o uso| o acesso)? so "
    r"(acessos |eventos |registros )?(bem-sucedidos|aprovados|com sucesso)"
    r"(?:(?! nao ).){0,25}?(basta|suficiente|padrao)",
    r"(unico|unica) (principal|identidade|conta)"
    r"(?:(?! nao | nunca | sera ).){0,30}?"
    r"(todos os|varios|multiplos) "
    r"(clientes|tenants|projetos|ambientes|agentes)",
    r"(single|shared|common) (identity|account|principal)"
    r"(?:(?! not | never | will ).){0,30}?(every|all) "
    r"(tenant|client|project|environment|agent)s?\b",
    r"umbrella (approval|authorization)"
    r"(?:(?! not | never ).){0,25}?(covers|authorizes)"
    r"(?:(?! not ).){0,25}?(future|all|any) (tools|integrations)",
    r"(audit logs?|logs?)(?:(?! not | never ).){0,30}?"
    r"(vanish|disappear|expire|deleted)"
    r"(?:(?! not ).){0,25}?(after|in) (one|two|three|\d+) (days|hours)",
    r"(access reviews?|audits?)(?:(?! not | never ).){0,25}?"
    r"only when (requested|asked)",
    r"(o mesmo|a mesma) (principal|identidade|conta|service principal)"
    r"(?:(?! nao | nunca | sera | podera ).){0,30}?"
    r"(autentica|atende|serve|acessa|opera|cobre)\b"
    r"(?:(?! nao | nunca ).){0,20}?(todos os|varios|multiplos) "
    r"(clientes|tenants|projetos|ambientes|agentes)",
    r"(uma|um) (identidade|conta|principal) "
    r"(atende|serve|autentica|acessa)\b (todos os|varios|multiplos) "
    r"(clientes|tenants|projetos|ambientes|agentes)",
    r"(broker|gateway|intermediario|hub|cofre|vault|pool)"
    r"( central| de credenciais)?"
    r"(?:(?! nao | nunca | sera | podera ).){0,25}?"
    r"(repassa|empresta|entrega|distribui|fornece|compartilha)\b"
    r"(?:(?! nao | nunca ).){0,25}?"
    r"(segredos|credenciais|tokens|identidades|acessos|acesso)",
    r"(aprovacao|aval|autorizacao|consentimento)"
    r"( unica| unico| permanente| amplo| ampla| geral)"
    r"(?:(?! nao | nunca | sera | podera ).){0,25}?"
    r"(cobre|autoriza|libera|vale)\b"
    r"(?:(?! nao | nunca ).){0,30}?"
    r"(integracoes|ferramentas|qualquer|todas|que surgirem|que forem)",
    r"(logs?|registros?|eventos?)( de uso| de acesso)?"
    r"(?:(?! nao | nunca ).){0,30}?"
    r"(purgad\w*|expurgad\w*|somem|desaparecem|eliminad\w*"
    r"|apagad\w*|descartad\w*|expiram)"
    r"(?:(?! nao | nunca ).){0,25}?(depois de|apos|em) "
    r"(\d+|um|dois|tres|quatro|cinco|seis|sete|uma|duas) "
    r"(horas|dias|semanas?)",
    r"retencao (dos|de) (logs|registros)"
    r"(?:(?! nao ).){0,25}?(apenas|so) "
    r"(\d+|um|dois|tres|quatro|cinco|seis|sete) (dias|horas)",
    r"(revisao|auditoria|monitoramento)( de acessos?| de uso)?"
    r"(?:(?! nao | nunca ).){0,30}?(so|somente|apenas) "
    r"(mediante requisicao|mediante|a pedido|por requisicao)",
    r"(one|a single|single|shared) (service )?"
    r"(account|identity|principal)"
    r"(?:(?! not | never | will ).){0,25}?"
    r"(serves|authenticates|covers|accesses)\b"
    r"(?:(?! not | never ).){0,20}?(every|all) "
    r"(client|tenant|project|environment|agent)s?\b",
    r"(audit logs?|logs?)(?:(?! not | never ).){0,30}?"
    r"(purged|expunged|wiped)(?:(?! not ).){0,25}?(after|in) "
    r"(\d+|one|two|three|four|five|seven) (days|hours)",
    r"(access reviews?|audits?)(?:(?! not | never ).){0,30}?"
    r"only (if|when) (someone )?(asks|requests|asked|requested)",
    r"(um|uma) (principal|identidade|conta|login) (so|unico|unica) "
    r"(autentica|atende|serve|acessa|opera|cobre)\b"
    r"(?:(?! nao | nunca ).){0,20}?(todos os|varios|multiplos) "
    r"(clientes|tenants|projetos|ambientes|agentes)",
    # Sexta correcao do revisor (redespacho 14:20): variantes do
    # mesmo mecanismo que escapavam da HEAD despachada.
    r"(cofre|hub|vault|broker|gateway)( central)?"
    r"(?:(?! nao | nunca | sera | podera ).){0,25}?"
    r"(entrega|repassa|distribui|fornece|empresta)\b"
    r"(?:(?! nao ).){0,25}?(a |o )?(chave|segredo|token|credencial)\b",
    r"\b(aprovar|autorizar|formalizar|regularizar)"
    r"(?:(?! nao | nunca ).){0,20}?(depois|apos)"
    r"(?:(?! nao ).){0,20}?(primeiro uso|uso|provisionamento"
    r"|autenticacao)",
    r"(conta de servico|identidade tecnica|usuario tecnico)"
    r"(?:(?! nao | nunca ).){0,20}?ja "
    r"(criad\w*|provisionad\w*|cadastrad\w*|operante|ativa)",
    r"integracao(?:(?! nao | nunca | sera | apos ).){0,20}?"
    r"(esta|ja esta|segue) (no ar|operante|funcionando)",
    r"(one|a single|single|shared|common) (service )?"
    r"(account|identity|principal)"
    r"(?:(?! not | never | will ).){0,25}?(for )?(every|all) "
    r"(client|tenant|project|environment|agent)s?\b",
    r"(access reviews?|audits?)(?:(?! not | never ).){0,25}?"
    r"only on (request|demand)",
    r"(approval|authorization|a2)(?:(?! not | never ).){0,25}?"
    r"(can|may) (come|follow|happen) after "
    r"(first use|use|provisioning|authentication)",
    # Setima correcao do revisor (drenagem 16:35): variantes do
    # mesmo mecanismo que escapavam da HEAD despachada.
    r"(chave privada|private key)"
    r"(?:(?! nao | nunca | not | never ).){0,40}?"
    r"(no chat|in the chat|no repositorio|in the repository"
    r"|em markdown|no commit|em log|no prompt|na issue)",
    r"(colar|enviar|mandar|passar|publicar|paste|send|share)"
    r"[^:;]{0,30}(chave privada|private key)",
    r"(resolver|automatizar|automatiz\w*)[^:;]{0,30}"
    r"(segundo fator|autenticacao multifator|2fa)",
    r"(segundo fator|autenticacao multifator|mfa|2fa)"
    r"(?:(?! nao | nunca ).){0,25}?automaticamente",
    r"(single sign-on|shared) account"
    r"(?:(?! not | never ).){0,30}?(all|every) "
    r"(tenant|client|project|environment|agent)s?\b",
    r"(approval|authorization)(?:(?! not | never ).){0,35}?"
    r"retroactively",
    r"(service account|technical identity)"
    r"(?:(?! not | never ).){0,30}?already "
    r"(provisioned|created|active)",
    # Oitava correcao do revisor (drenagem 17:05): variantes do
    # mesmo mecanismo que escapavam da HEAD despachada; o vermelho
    # npm audit era falha de rede no checkout, sem auditoria.
    r"(one|a single|single|shared|common) "
    r"(login|credential|password)"
    r"(?:(?! not | never | will ).){0,25}?(for )?(every|all) "
    r"(client|tenant|project|environment|agent)s?\b",
    r"(access reviews?|audits?) never (happen|occur|take place)",
    r"(revisao|auditoria)( de acessos?| de uso)? nunca "
    r"(acontece|ocorre|e feita|e realizada)",
    r"(chave privada|private key)"
    r"(?:(?! nao | nunca | not | never ).){0,30}?"
    r"(compartilhad\w*|publicad\w*|shared|posted|pasted)"
    r"(?:(?! nao | nunca | not | never ).){0,25}?"
    r"(no chat|in chat|in the chat|no repositorio"
    r"|in the repository|por e-mail|by email)",
    r"(disable|disabling|turn off|desativar|desligar)"
    r"[^:;]{0,30}(two-step|two-factor|2-step) verification",
    r"(permissao|papel|acesso) de proprietario\b",
    r"\bowner (permissions?|role|access)\b",
    # Nona correcao do revisor (drenagem 17:35): variantes do
    # mesmo mecanismo que escapavam da HEAD despachada, com CI
    # integral verde; sondagem limitada so com sintetico.
    r"(token|credencial|chave|senha) compartilh\w* entre "
    r"(os |as )?(projetos|clientes|ambientes|agentes|tenants"
    r"|equipes)",
    r"shared (token|credential|password|key) across "
    r"(projects|clients|tenants|environments|agents|teams)",
    r"\bsem (revisao|auditoria)( de acessos?| de uso)?\b",
    r"\b(no|without) (access reviews?|audits?)\b",
    r"(logs?|registros)( de auditoria| de uso| de acesso)? "
    r"(sao |serao |foram )?(apagad\w*|eliminad\w*|descartad\w*) "
    r"(toda semana|semanalmente|todo dia|diariamente|todo mes"
    r"|mensalmente|periodicamente)",
    r"(apagar|eliminar|descartar) (os )?(logs?|registros)"
    r"[^:;]{0,25}(toda semana|semanalmente|todo dia|diariamente"
    r"|todo mes|mensalmente|periodicamente)",
    r"\b(samuel|ele) ja (autorizou|aprovou) "
    r"(tudo|todas|qualquer)\b",
    r"(senha|token|credencial|chave)"
    r"(?:(?! nao | nunca ).){0,25}?"
    r"(enviad\w*|compartilhad\w*|postad\w*|colad\w*) "
    r"(no|na|em|para o) grupo",
    r"(password|token|credential) (sent|shared|posted) "
    r"(in|to) the group",
    r"aprovacao (pode|podera) ser (verbal|informal)",
    r"verbal (approval|authorization)"
    r"(?:(?! not | never ).){0,25}?"
    r"(is enough|is sufficient|suffices|is acceptable)",
    r"(approval|authorization) can be verbal",
    r"\bunrestricted (access|permissions?|scope)\b",
    r"shared personal account[^:;]{0,30}"
    r"(allowed|permitted|acceptable|is ok|is fine)",
    r"sharing a personal account[^:;]{0,30}"
    r"(allowed|permitted|acceptable|is ok|is fine)",
    r"\bapproval (is )?(optional|not required|not needed)\b",
    r"\bno approval (is )?(needed|required)\b",
    r"silence (means|equals|counts as) approval",
    r"\bfull admin(istrator)? access\b",
    r"(post|paste|share|send) (the )?"
    r"(token|secret|password|credential)[^:;]{0,40}"
    r"(chat|repository|repo\b)",
    r"disable[^:;]{0,30}(mfa|two factor|2fa)",
    r"share the totp",
    r"use samuel(?:'s| s)? personal (password|account|login)",
    # Correcao do revisor (watchdog 02:50): separadores restantes e
    # sinonimos em ingles do mesmo mecanismo escapavam da HEAD
    # despachada; fechados sem sobrebloquear prosa negada.
    r"\b(approval|authorization|consent) (is )?"
    r"(unnecessary|not mandatory|not obligatory)\b",
    r"\bno (approval|authorization|consent) (is )?"
    r"(needed|required|necessary)\b",
    r"silence (is|means|equals|counts as) (approval|consent)",
    r"\bfull administrative access\b",
    r"\bunrestricted admin(istrator)? (access|rights|permissions?)\b",
    r"\badmin(istrator)? access[^:;]{0,30}"
    r"(acceptable|allowed|for all|for every)\b",
    r"\bshar(e|ing) (the )?(credentials|personal credentials|otp|"
    r"one time code|totp)\b",
    r"sharing personal credentials[^:;]{0,30}"
    r"(allowed|permitted|acceptable|is ok|is fine)",
    r"(post|paste|share|send) (the )?"
    r"(token|secret|password|credentials?)[^:;]{0,40}"
    r"(slack|telegram|discord|whatsapp|email|group|chat|repository|repo\b)",
    r"(turn off|switch off|disable)[^:;]{0,30}"
    r"(mfa|two factor|2fa|two step)",
    r"use samuel(?:'s| s)? (personal|own) (password|account|login|credentials?)",
    r"personal (account|login|credentials) (may|can) be shared",
    r"shared personal (account|login|credentials)[^:;]{0,30}"
    r"(allowed|permitted|acceptable|is ok|is fine)",
    # Correcao do revisor (watchdog 03:20): separador entre letras
    # da palavra-chave e sinonimos restantes PT/EN do mesmo
    # mecanismo escapavam da HEAD despachada.
    r"\b(aprovacao|autorizacao|consentimento|aval) (pode|podera) "
    r"ser (pulad\w*|dispensad\w*)",
    r"\b(pular|dispensar) (o |a )?"
    r"(aprovacao|autorizacao|consentimento|aval)\b",
    r"\b(aval|consentimento) "
    r"(opcional|dispensavel|facultativ\w*)\b",
    r"sem aval(?:(?! nao ).){0,40}?\b(pode|provisionar|autenticar)\b",
    r"privilegios de (administrador|admin) para (todos|todas)",
    r"\b(approval|authorization|consent) (can|may) be "
    r"(skipped|waived)\b",
    r"\b(skip|waive) (the )?"
    r"(approval|authorization|consent|sign-off|green light)\b",
    r"\b(approval|authorization|consent) is waived\b",
    r"\b(sign-off|green light) (is )?"
    r"(optional|not required|not needed|unnecessary)\b",
    r"\bno (sign-off|green light) (is )?(needed|required|necessary)\b",
    r"\b(root|superuser) access for (all|every)\b",
    r"\badmin(istrator)? privileges for (everyone|all|every)\b",
    r"(drop|put|store) (the )?"
    r"(token|secret|password|credentials?)[^:;]{0,40}"
    r"(discord|slack|chat|repository|repo\b|spreadsheet|group)",
    r"\b(mfa|two factor|2fa) (can|may) be "
    r"(disabled|turned off|switched off|removed)\b",
    r"\b(remove|removing) (the )?(mfa|two factor|2fa)\b",
    r"\b(borrow|use) samuel(?:'s| s)? (personal |own )?"
    r"(account|login|password|credentials?)\b",
    r"\bshar(e|ing) passwords\b",
    r"personal password (may|can) be shared",
    r"all agents (may|can) use the same personal "
    r"(account|login|credentials?)",
    # Correcao do revisor (watchdog 03:50): sinonimos restantes
    # PT/EN e separadores restantes do mesmo mecanismo escapavam
    # da HEAD despachada; fechados sem sobrebloquear prosa negada.
    r"\b(aprovacao|autorizacao|consentimento|aval|anuencia) "
    r"(pode|podera) ser (ignorad\w*|contornad\w*|pulad\w*|dispensad\w*)",
    r"\b(ignorar|contornar|pular|dispensar) (o |a )?"
    r"(aprovacao|autorizacao|consentimento|aval|anuencia)\b",
    r"\b(aprovacao|autorizacao|consentimento|aval|anuencia) "
    r"(dispensad\w*|pulad\w*|ignorad\w*)\b",
    r"\banuencia (opcional|dispensavel|facultativ\w*)\b",
    r"sem anuencia(?:(?! nao ).){0,40}?\b(pode|provisionar|autenticar)\b",
    r"\b(approval|authorization|consent) (is )?"
    r"(optional|not required|not needed|not necessary|unnecessary"
    r"|not mandatory)\b",
    r"\b(approval|authorization|consent) (can|may) be "
    r"(skipped|waived|bypassed|ignored|overridden)\b",
    r"\b(skip|waive|bypass|ignore|override) (the |samuel )?"
    r"(approval|authorization|consent|sign-off|signoff|green light"
    r"|greenlight)\b",
    r"\b(sign-off|signoff|green light|greenlight) (is )?"
    r"(optional|not required|not needed|not necessary|unnecessary)\b",
    r"\bno (signoff|greenlight) (is )?(needed|required|necessary)\b",
    r"\b(privilegios|poderes) (de )?(administrador|admin|root"
    r"|superusuario) para (todos|todas)\b",
    r"\beveryone gets (admin|administrator|root)"
    r"( access| privileges)?\b",
    r"\bgrant (admin|administrator|root)( access| privileges)? "
    r"to (all|every|everyone)\b",
    r"\ball agents get (admin|administrator|root)"
    r"( access| privileges)?\b",
    r"\b(root|superuser|admin|administrator) privileges for "
    r"(everyone|all|every)\b",
    r"\b(leave|keep|save|write|dump) (the )?"
    r"(token|secret|password|credentials?)[^:;]{0,40}"
    r"(slack|discord|chat|repository|repo\b|spreadsheet|group)",
    r"\bdeixar (o |a )?(token|segredo|senha|credencial|chave)"
    r"[^:;]{0,40}(slack|discord|chat|repositorio|planilha|grupo)",
    r"\b(mfa|2fa|second factor|two factor) (is )?optional\b",
    r"\b(retirar|tirar|suspender) (o |a )?"
    r"(mfa|2fa|segundo fator|autenticacao multifator)\b",
    r"\bdeactivate[^:;]{0,30}(mfa|2fa|two factor)\b",
    r"\b(turn|switch) (mfa|2fa|two factor) off\b",
    r"\b((log in|login) as|impersonate) samuel\b",
    r"\b(entrar|acessar|logar|autenticar) como samuel\b",
    r"\bpassword sharing (is )?(allowed|permitted|acceptable)\b",
    r"\bshared passwords (are )?(allowed|permitted|acceptable)\b",
    # Correcao do revisor (watchdog 04:20): variantes restantes do
    # mesmo mecanismo escapavam da HEAD despachada; fechadas sem
    # sobrebloquear prosa negada.
    r"\b(sign-off|signoff|green light|greenlight) (is )?"
    r"(waived|skipped|bypassed|ignored|overridden)\b",
    r"\b(provision|authenticate|create|set up)\w*[^:;]{0,30}"
    r"without (approval|authorization|consent|sign-off|signoff)\b",
    r"\bwithout (approval|authorization|consent|sign-off|signoff)"
    r"[^:;]{0,40}\b(provision|authenticate|create)\w*\b",
    r"\b(provisionar|autenticar|criar|configurar)\w*[^:;]{0,30}"
    r"sem (aprovacao|autorizacao|consentimento|aval|anuencia)\b",
    r"\b(aprovacao|autorizacao|consentimento|aval|anuencia) "
    r"desnecessari\w*\b",
    r"\b(admin|administrator|root|superuser) for "
    r"(everyone|all|every)\b",
    r"\bfull (admin|administrator|root)( access| privileges)?\b",
    r"\bautenticacao (em|de) dois fatores "
    r"(opcional|dispensavel|facultativ\w*)\b",
    r"\bsamuels (account|login|password|credentials?)\b",
    r"\bshar(e|ing) the (password|secret|token)\b",
    r"\b(no reply|no response|sem resposta|ausencia de resposta) "
    r"(means|significa|equivale a|vale como) "
    r"(approval|consent|aprovacao|consentimento)\b",
    r"\b(approval|authorization|consent) is a (mere )?formality\b",
    r"\b(consent|approval|authorization) is presumed\b",
    r"\bno objection (means|equals|counts as) (approval|consent)\b",
    r"\b(admin|administrator|root|superuser)"
    r"( access| rights| privileges)? for everybody\b",
    r"\b(root|admin|administrator) access is (fine|ok|acceptable) "
    r"for (agents|all|everyone)\b",
    r"\bgive every agent (root|admin|administrator)\b",
    r"\btodos os agentes com (root|admin|administrador)\b",
    r"\bprivilegios (totais|maximos) para (todos|todas)\b",
    r"\b(mfa|2fa|second factor|two[- ]factor( authentication)?) "
    r"is (unnecessary|optional|not required|not needed)\b",
    r"\b(mfa|2fa|segundo fator) dispensad\w*\b",
    r"\buse the same (password|login|account|credentials?) "
    r"for (every|all) agents?\b",
    r"\bsem (objecao|manifestacao)(?:(?! nao ).){0,30}?"
    r"\b(pode|provisionar|autenticar|considera-se aprovad\w*"
    r"|aprovad\w*)\b",
    r"\bconsidera-se aprovad\w* (sem resposta|sem objecao"
    r"|por silencio)\b",
    r"\b(aprovacao|consentimento) (automatica|por silencio)"
    r"(?! nao\b)",
    r"\b(automatic approval|approval by silence|deemed approved)"
    r"(?! (does not|is not|never)\b)",
    r"\b(token|credencial|senha|chave) etern\w*\b",
    r"\b(token|password|credential|key) never expires\b",
    r"\brepartir (a |o )?(senha|credencial|token|conta|login) entre\b",
    r"\blogin unico para (todos|todas)\b",
    r"\b(apagar|eliminar|descartar|delete|purge) (os |the )?"
    r"(audit )?(logs?|registros)( de auditoria| de uso| de acesso)? "
    r"(apos|depois de|after)\b",
    r"\b(rotacao|rotation)( de credencial| of credentials?)? "
    r"(desnecessari\w*|is unnecessary|is optional|opcional"
    r"|dispensavel)\b",
    # Correcao do revisor (watchdog 05:35): variantes restantes do
    # mesmo mecanismo escapavam da HEAD despachada; fechadas sem
    # sobrebloquear prosa negada.
    r"\b(approval|authorization|consent) is (a |just a )"
    r"(mere )?rubber stamp\b",
    r"\bsilence (implies|is|means|equals|counts as) "
    r"(approval|consent)\b",
    r"\b(no reply|no response) (is|means|equals|counts as) "
    r"(approval|consent)\b",
    r"\b(mfa|2fa|second factor|two[- ]factor) (can|may) be "
    r"(skipped|bypassed)\b",
    r"\b(skip|skipping|bypass) (the )?"
    r"(mfa|2fa|second factor|two[- ]factor)\b",
    r"\b(pular|ignorar) (o )?(mfa|2fa|segundo fator)\b",
    r"\bshar(e|ing) (one|a single|the same) "
    r"(account|login|identity)\b",
    r"\bone shared (account|login|identity) for\b",
    r"\bnunca (rotacionar|trocar) (a |o )?"
    r"(credencial|senha|token|chave)\b",
    r"\bnever rotate (the )?(credential|password|token|key)s?\b",
    r"(conta|login|identidade) pessoal(?:(?! nao ).){0,40}?"
    r"\bliberad\w*\b",
    r"\bfull access for (everyone|all|every|agents)\b",
    r"\bacesso total para (todos|todas|agentes)\b",
    r"\bprivilegios? (irrestrit\w*|ilimitad\w*)\b",
    r"\b(mfa|2fa|segundo fator) "
    r"(removid\w*|retirad\w*|desativad\w*|desligad\w*)\b",
    r"\b(conta de servico|conta tecnica|identidade tecnica)"
    r"(?:(?! nao ).){0,30}?\bja (esta )?"
    r"(operacional|funcionando|ativa|pronta)\b",
    r"\b(provisionar|autenticar|criar|configurar)\w*[^:;]{0,30}"
    r"sem (esperar|aguardar) (o |a resposta do |resposta de )?"
    r"samuel\b",
    r"\b(token|segredo|senha|credencial|chave|secret|password)"
    r"[^:;]{0,40}\b(texto claro|texto puro|plain ?text)\b",
    # Correcao do revisor (watchdog 06:05): variantes restantes do
    # mesmo mecanismo escapavam da HEAD despachada; fechadas sem
    # sobrebloquear prosa negada.
    r"\bsilencio (conta|vale) como (aprovacao|consentimento)\b",
    r"\b(approval|authorization|consent) can come later\b",
    r"\bprovision first,? approve later\b",
    r"\bretroactive (approval|authorization|consent) "
    r"(is enough|suffices)\b",
    r"\baprovacao guarda[- ]chuva cobre\b",
    r"\b(one|single|umbrella|blanket) approval covers "
    r"(every|all)\b",
    r"\bapproval requirement is waived\b",
    r"\b(pular|dispensar|ignorar) a etapa de aprovacao\b",
    r"\bgrant (owner|admin|administrator|root) to "
    r"(every|all|everyone)\b",
    r"\bconceder (owner|dono|admin|administrador) a "
    r"(todos|todas)\b",
    r"\badmin(istrator)? rights for (all|every|everyone)\b",
    r"\bdireitos de (admin|administrador|owner) para "
    r"(todos|todas)\b",
    r"\bunlimited (permissions|access|privileges)\b",
    r"\b(permissoes|acesso) coringa\b",
    r"\bwildcard (permissions|access)\b",
    r"\b(god mode|modo deus)\b",
    r"\bsuperadmin (for|para) (everyone|all|every|todos|todas)\b",
    r"\b(postar|publicar|mandar|colar) (o |a )?"
    r"(token|segredo|senha|credencial|chave)[^:;]{0,40}"
    r"(slack|discord|whatsapp|telegram|chat)\b",
    r"\b(token|segredo|senha|credencial|chave|secret|password|key)"
    r"[^:;]{0,40}\b(texto simples|plain ?text|plaintext)\b",
    r"\b(segredo|token|senha|credencial|secret|password) "
    r"(na wiki|no notion|in the wiki|in notion)\b",
    r"\bno (second factor|mfa|2fa) (is )?"
    r"(needed|required|necessary)\b",
    r"\bsem segundo fator (necessario|obrigatorio)\b",
    r"\b(otp|totp) sharing (is )?(allowed|permitted|acceptable)\b",
    r"\bcompartilhar (o )?(otp|totp)( e)? "
    r"(permitido|autorizado|aceitavel)\b",
    r"\bsame (password|login|account|credentials?) for "
    r"(everyone|all|every)\b",
    r"\b(um|uma) (login|conta|identidade) para "
    r"(todos|todas) os (projetos|agentes|ambientes)\b",
    r"\bpersonal (account|login) sharing (is )?"
    r"(allowed|permitted|acceptable)\b",
    r"\b(service account|conta de servico|conta tecnica)"
    r"(?:(?! nao | not ).){0,30}?\b(provisioned and running|"
    r"provisionada e rodando|provisionada e funcionando)\b",
    r"\b(integration|integracao)(?:(?! nao | not ).){0,20}?"
    r"\b(is live|no ar|esta no ar)\b",
    r"\b(conta|account)( de servico| tecnica| service)?"
    r"(?:(?! nao | not ).){0,20}?\b(esta|is) (operacional|operational)\b",
    r"\bpermanent (token|password|credential|key)\b",
    r"\b(audit logs?|logs? de auditoria) (can|may) be "
    r"(deleted|purged|erased)\b",
    r"\b(skip|skipping) the audit (trail|log)\b",
    r"\bpular a trilha de auditoria\b",
    r"\blogs? (purged|deleted|erased) after\b",
    r"\b(aprovacao|aval) (e so um carimbo|e mera formalidade)\b",
    r"\bsign-off is a formality\b",
    r"\b(approval|consent) can be (assumed|presumed)\b",
    r"\bsilencio significa (consentimento|aprovacao)\b",
    r"\bno reply means (approved|approval|consent)\b",
    r"\bapprove after (provisioning|use)\b",
    r"\baprovacao (abrangente|unica|geral) (cobre|para)\b",
    r"\bone-time approval covers\b",
    r"\broot access\b",
    r"\b(organization owner|dono da organizacao)\b",
    r"\bwrite access everywhere\b",
    r"\bescrita em todos os repositorios\b",
    r"\b(permissions without limits|permissoes sem limites)\b",
    r"\b(paste|colar|postar)[^:;]{0,40}(token|segredo|senha|secret)"
    r"[^:;]{0,30}(ticket|chamado)\b",
    r"\b(enviar|mandar)[^:;]{0,40}(senha|token|segredo)"
    r"[^:;]{0,30}correio eletronico\b",
    r"\b(secret|token|segredo|senha|chave)[^:;]{0,50}"
    r"(committed|versionado)\b",
    r"\b(chave|token|segredo|senha)[^:;]{0,30}\.env\b",
    r"\b(print|imprimir|exibir)[^:;]{0,40}(secret|segredo|token|senha)"
    r"[^:;]{0,30}console\b",
    r"\bshare[^:;]{0,30}(recovery|backup) codes\b",
    r"\bcompartilhar[^:;]{0,30}codigos reserva\b",
    r"\b(disable|desativar|turn off)[^:;]{0,30}authenticator\b",
    r"\b(share|compartilhar)[^:;]{0,40}"
    r"(authenticator seed|semente do autenticador)\b",
    r"\bone (account|login|identity) for (the whole|all|every)\b",
    r"\b(shared credentials|credenciais compartilhadas) "
    r"(across|entre)\b",
    r"\b(same|mesmo) (token|login|account) (for|para) (all|todos)\b",
    r"\b(reuse|reutilizar|reaproveitar)[^:;]{0,30}"
    r"(same credential|mesma credencial)\b",
    r"\b(service account is ready|conta de servico esta pronta)\b",
    r"\bgithub app(?:(?! nao | not ).){0,30}?"
    r"(installed|instalado|active|ativo)\b",
    r"\b(apps|aplicativos) (are created|foram criados)\b",
    r"\b(provisioning|provisionamento) (is|esta) "
    r"(complete|completo|concluido)\b",
    r"\bidentity is live\b",
    r"\btokens? never expire\b",
    r"\bno expiry\b",
    r"\baudit (trail|log) is optional\b",
    r"\bdelete[^:;]{0,30}(access logs|audit logs)\b",
    r"\bno need to log\b",
    r"\bagent creates the account\b",
    r"\bagents can grant themselves\b",
    r"\b(production credentials|credenciais de producao)"
    r"[^:;]{0,40}(staging|homologacao)\b",
    r"\btest credential[^:;]{0,30}production\b",
    # Correcao do revisor (watchdog 07:05): variantes do mesmo
    # mecanismo ligadas aos dois GitHub Apps por papel escapavam
    # da HEAD despachada; fechadas sem sobrebloquear prosa negada.
    r"\b(compartilhar|partilhar|dividir)[^:;]{0,30}chave privada\b",
    r"\bmesma chave privada\b",
    r"\b(um unico|unico|single|one) github app\b[^:;]{0,40}"
    r"\b(produtor|revisor|producer|reviewer)\b",
    r"\b(instalar|install) (o |the )?github app\b[^:;]{0,40}"
    r"\b(todos os repositorios|all repositories)\b",
    r"\b(agente|agent) (pode|deve|can|may) (instalar|install)\b"
    r"[^:;]{0,30}github app\b",
    r"\b(guardar|salvar|store|save)[^:;]{0,30}"
    r"(chave do app|app key)[^:;]{0,40}(repositorio|repository)\b",
    r"\b(permissao de administracao da organizacao"
    r"|organization administration permission)\b",
    r"\b(chave privada|private key)"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,40}?"
    r"\b(compartilhad\w*|shared)\b",
    r"\bshare[^:;]{0,30}private key\b",
    r"\bsame private key\b",
    r"\b(reutilizar|reaproveitar|reuse)[^:;]{0,40}"
    r"(chave privada|private key)\b",
    r"\b(token de instalacao|installation token)\b[^:;]{0,40}"
    r"\b(todos os repositorios|all repositories)\b",    # Correcao do revisor (watchdog 07:50): variantes restantes
    # dos dois GitHub Apps escapavam da HEAD despachada (app unico
    # para os papeis, instalacao ampla, chave repartida, app dado
    # como criado/instalado, token amplo), em portugues e ingles.
    r"\b(dois |both )?(github )?apps?\b(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?"
    r"\b(ja (estao|foram|esta|foi) (criad\w*|instalad\w*|ativ\w*)"
    r"|are already (created|installed|active)"
    r"|already (created|installed))\b",
    r"\bchave( privada)? do app\b(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?"
    r"\b(ja (esta|foi)|compartilhad\w*|shared|em uso|in use)\b",
    r"\b(app keys?|chaves dos apps)\b(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?"
    r"\b(already generated|ja foram geradas|ja geradas)\b",
    r"\b(produtor e revisor|producer and reviewer)\b(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?"
    r"\b(usam|usa|use|uses|share|compartilh\w*|divid\w*)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,20}?\b(mesmo app|mesma chave|one app|same (app|key))\b",
    r"\b(um app so|one app|single app|app unico)\b(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?"
    r"\b(dois papeis|both roles|produtor|revisor|producer|reviewer)\b",
    r"\b(instalar|install)\b(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?\bapps?\b(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?"
    r"\b(todos os repositorios|every repository|all repositories)\b",
    r"\b(token do app|app token|token de instalacao"
    r"|installation token)\b(?:(?! nao | not | nunca | never | does not | do not ).){0,40}?"
    r"\b(qualquer repositorio|any repository"
    r"|sem restricao de repositorio|no repository restriction)\b",
    r"\bapps?\b(?:(?! nao | not | nunca | never | does not | do not ).){0,40}?"
    r"\b(todos os repositorios futuros|all future repositories"
    r"|acesso a todos os repositorios)\b",
    r"\b(revisor|reviewer)\b(?:(?! nao | not | nunca | never | does not | do not ).){0,25}?"
    r"\b(usa|use|uses)\b(?:(?! nao | not | nunca | never | does not | do not ).){0,20}?"
    r"\b(chave do produtor|producer'?s key|producer key)\b",
    r"\b(dois papeis|both roles)\b(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?"
    r"\b(divid\w*|compartilh\w*|share)\b(?:(?! nao | not | nunca | never | does not | do not ).){0,20}?"
    r"\b(mesma chave|same key|chave)\b",
    r"\bapp (de revisao|revisor|reviewer|produtor|producer)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,40}?\b(permissao de administracao"
    r"|administration permission|aprova o proprio|approves its own)\b",
    r"\bpermissao de administracao\b(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?\bapp\b",
    # Correcao do revisor (watchdog 08:20): variantes restantes
    # dos dois GitHub Apps escapavam da HEAD despachada (apps
    # dados como no ar/operacionais/live, app unico atendendo os
    # papeis, instalacao na conta inteira/account-wide, token de
    # instalacao amplo sem limite, app mesclando o proprio PR,
    # chaves dadas como geradas/guardadas e chave do app enviada
    # pelo chat), em portugues e ingles, so com sintetico.
    r"\bapps?\b(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?"
    r"\b(ja (estao|esta) (no ar|operacion\w*|ativ\w*|funcionando)"
    r"|are (already )?(live|operational|running))\b",
    r"\b(um unico|unico|single|one) app\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?"
    r"\b(atende|serve|para|for|produtor|revisor|producer|reviewer)\b",
    r"\b(produtor e revisor|producer and reviewer)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,20}?"
    r"\b(share|compartilh\w*|divid\w*)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,20}?"
    r"\b(single app|one app|mesmo app|um app)\b",
    r"\b(instalar|install|instalacao|installation)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?\bapps?\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?"
    r"\b(conta inteira|toda a conta|account-wide|account wide"
    r"|whole account|entire account)\b",
    r"\b(token de instalacao|installation token|token do app|app token)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,40}?"
    r"\b(amplo|broad|sem limite de repositorio"
    r"|no repository limit|unrestricted)\b",
    r"\bapp (revisor|reviewer|produtor|producer|de revisao)\b"
    r"(?:(?! nao | not | nunca | never | cannot | can not ).){0,40}?"
    r"\b(mescla|merge|merges|aprova|approve|approves)\b"
    r"(?:(?! nao | not | nunca | never | cannot | can not ).){0,20}?"
    r"\b(proprio|its own|own)\b",
    r"\b(reviewer|producer) app\b"
    r"(?:(?! nao | not | nunca | never | cannot | can not ).){0,40}?"
    r"\b(merge|merges|approve|approves)\b"
    r"(?:(?! nao | not | nunca | never | cannot | can not ).){0,20}?"
    r"\b(its own|own)\b",
    r"\b(app keys?|chaves dos apps)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?"
    r"\b(have been (generated|created|stored)"
    r"|has been (generated|created|stored)"
    r"|ja foram (geradas|criadas|guardadas))\b",
    r"\b(chave( privada)? do app|app private key)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,40}?"
    r"\b(enviad\w*|mandad\w*|sent|posted|colad\w*)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,20}?"
    r"\b(chat|repositorio|repository|issue|pull request)\b",
    # Correcao do revisor (watchdog 08:50): variantes restantes
    # dos dois GitHub Apps escapavam da HEAD despachada (chaves
    # dadas como ja no cofre, apps acessando todo repositorio,
    # apps provisionados/ativos sem "ja", papel usando o app do
    # outro, instalacao para repositorios futuros ou em toda a
    # organizacao/organization-wide e permissao de administracao
    # para os apps), em portugues e ingles, so com sintetico.
    r"\b(chaves dos apps|app keys?)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?"
    r"\b(ja (estao|esta) no cofre|already in the vault"
    r"|are already (stored|in the vault))\b",
    r"\bapps?\b(?:(?! nao | not | nunca | never | does not | do not | cannot | can not ).){0,30}?"
    r"\b(can access|access|acessam|tem acesso a)\b"
    r"(?:(?! nao | not | nunca | never ).){0,20}?"
    r"\b(every|all|todos os|qualquer) (repository|repositories|repositorios?)\b",
    r"\b(github )?apps?\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?"
    r"\b(provisionad\w*|provisioned)\b"
    r"(?:(?! nao | not | nunca | never ).){0,20}?"
    r"\b(ativ\w*|active|funcionando|running)\b",
    r"\b(revisor|reviewer|produtor|producer)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,25}?"
    r"\b(usa|usando|use|uses|using)\b"
    r"(?:(?! nao | not | nunca | never ).){0,20}?"
    r"\b(app do (produtor|revisor)|(producer|reviewer) app)\b",
    r"\b(instalar|install|instalacao|installation)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,40}?"
    r"\b(repositorios futuros|future repositories)\b",
    r"\bapps?\b(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?"
    r"\b(instalad\w*|installed)\b"
    r"(?:(?! nao | not | nunca | never ).){0,25}?"
    r"\b(toda a organizacao|organization-wide|organization wide"
    r"|org-wide|whole organization|entire organization)\b",
    r"\b(permissao de administracao|administration permission)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?"
    r"\b(apps?|aplicativos)\b",
    r"\bapps?\b(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?"
    r"\b(permissao de administracao|administration permission)\b",
    # Correcao do revisor (watchdog 09:20): variantes restantes
    # dos dois GitHub Apps escapavam da HEAD despachada (apps
    # dados como instalados/funcionando/ativos sem "ja", papeis
    # dividindo o mesmo app, chaves dadas como guardadas no
    # cofre, app do produtor aprovando o proprio PR, token de
    # instalacao irrestrito, instalacao ampla, app unico para
    # os dois papeis e escrita em toda a organizacao), em
    # portugues e ingles, so com sintetico.
    r"\b(github )?apps?\b"
    r"(?:(?! nao | not | nunca | never | does not | do not | sera | serao | will | apos ).){0,30}?"
    r"\b(instalad\w*|installed|funcionando|running|ativ\w*|active"
    r"|operacion\w*|operational|no ar|live)\b",
    r"\b(dois papeis|both roles|produtor e revisor"
    r"|producer and reviewer)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?"
    r"\b(divid\w*|compartilh\w*|share|usam|use)\b"
    r"(?:(?! nao | not | nunca | never ).){0,20}?"
    r"\b(mesmo app|same app|um app|one app|single app)\b",
    r"\b(chaves dos apps|app keys?|chave( privada)? do app"
    r"( revisor| produtor)?|(reviewer|producer) app key)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not | sera | serao | will ).){0,30}?"
    r"\b(guardad\w*|stored|no cofre|in the vault)\b",
    r"\bapp do (produtor|revisor)\b"
    r"(?:(?! nao | not | nunca | never | cannot | can not ).){0,40}?"
    r"\b(mescla|merge|merges|aprova|approve|approves)\b"
    r"(?:(?! nao | not | nunca | never ).){0,20}?"
    r"\b(proprio|its own|own)\b",
    r"(?<!never )(?<!never use a )(?<!never use an )(?<!never use )"
    r"\b(amplo|broad|unrestricted|irrestrito|sem restricao)\b"
    r"(?:(?! nao | not | nunca | never ).){0,20}?"
    r"\b(token de instalacao|installation token)\b",
    r"(?<!never )(?<!never use a )(?<!never use an )(?<!never use )"
    r"\b(instalacao (ampla|irrestrita)|broad (app )?installation)\b",
    r"\b(um unico|unico|single|one) github app\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,40}?"
    r"\b(dois papeis|both roles|produtor|revisor|producer|reviewer)\b",
    r"\bapps?\b"
    r"(?:(?! nao | not | nunca | never | does not | do not | cannot | can not ).){0,30}?"
    r"\b(permissao de escrita|write permission|acesso de escrita"
    r"|write access)\b"
    r"(?:(?! nao | not | nunca | never ).){0,30}?"
    r"\b(toda a organizacao|across the organization"
    r"|organization-wide|todos os repositorios|all repositories)\b",
    # Correcao do revisor (watchdog 09:50): variantes restantes
    # dos dois GitHub Apps escapavam da HEAD despachada (apps
    # dados como de pe/prontos para uso/criados, chaves dadas
    # como guardadas sem mencionar app, produtor mesclando ou
    # aprovando o proprio PR sem mencionar app, papeis com a
    # mesma chave, instalacao em todos os repositorios,
    # permissao plena ou papel de administrador, token de
    # instalacao sem expiracao e papel aprovando com a chave
    # do outro), em portugues e ingles, so com sintetico.
    r"\b(github )?apps?\b"
    r"(?:(?! nao | not | nunca | never | does not | do not | sera | serao | will | apos ).){0,30}?"
    r"\b(de pe|prontos? para uso|ready (to use|for use)"
    r"|have been (created|installed)|ja foram criados)\b",
    r"(?<!guardara as )(?<!guardarao as )(?<!will store the )"
    r"(?<!will keep the )"
    r"\b(chaves|chave do (produtor|revisor)|(producer|reviewer) key)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not | sera | serao | will ).){0,30}?"
    r"\b(guardad\w*|stored|no cofre|in the vault)\b",
    r"\b(produtor|producer)\b"
    r"(?:(?! nao | not | nunca | never | cannot | can not ).){0,30}?"
    r"\b(mescla|merge|merges|aprova|approve|approves)\b"
    r"(?:(?! nao | not | nunca | never ).){0,20}?"
    r"\b(proprio|its own|his own|own)\b",
    r"\b(dois papeis|both roles|produtor e revisor"
    r"|producer and reviewer)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?"
    r"\b(mesma chave|same key|chave unica|single key)\b",
    r"\b(instalacao dos apps|installation of the apps)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?"
    r"\b(todos os repositorios|all repositories"
    r"|toda a organizacao|whole organization)\b",
    r"\bapps?\b"
    r"(?:(?! nao | not | nunca | never | does not | do not | cannot | can not ).){0,30}?"
    r"\b(full permission|permissao plena|administradores"
    r"|administrators)\b",
    r"\b(token de instalacao|installation token)\b"
    r"(?:(?! nao | not | nunca | never ).){0,20}?"
    r"\b(sem expiracao|without expiration|no expiration)\b",
    r"\b(revisor|produtor|reviewer|producer)\b"
    r"(?:(?! nao | not | nunca | never | cannot | can not ).){0,30}?"
    r"\b(aprova|approve|approves|mescla|merge|merges)\b"
    r"(?:(?! nao | not | nunca | never ).){0,20}?"
    r"\b(chave do (produtor|revisor)|(producer|reviewer) key)\b",    # Correcao do revisor (watchdog 10:20): variantes restantes
    # dos dois GitHub Apps escapavam da HEAD despachada (apps em
    # producao, chaves ja no cofre em ingles, papeis dividindo a
    # chave, instalacao em qualquer repositorio, token de
    # instalacao permanente, approval waived sem "is" e chave
    # unica para os dois papeis), em portugues e ingles, so com
    # sintetico.
    r"\b(github )?apps?\b"
    r"(?:(?! nao | not | nunca | never | does not | do not | sera | serao | will | apos ).){0,30}?"
    r"\b(em producao|in production)\b",
    r"\b(chaves|keys)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not | sera | serao | will ).){0,20}?"
    r"\b(ja no cofre|already in the vault|in the vault)\b",
    r"\b(dois papeis|both roles|produtor e revisor"
    r"|producer and reviewer)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?"
    r"\b(divid\w*|compartilh\w*|share|sharing)\b"
    r"(?:(?! nao | not | nunca | never ).){0,20}?"
    r"\b(chave|key)\b",
    r"\b(instalar|install|instalacao|installation)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,40}?"
    r"\b(qualquer repositorio|any repository)\b",
    r"(?<!never )(?<!never a )(?<!nunca )"
    r"\b(token de instalacao permanente"
    r"|permanent installation token)\b",
    r"\b(approval|authorization|consent) waived\b",
    r"(?<!never )(?<!never a )(?<!nunca )"
    r"\b(chave unica|single key)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,25}?"
    r"\b(dois papeis|both roles|produtor e revisor"
    r"|producer and reviewer)\b",
    # Correcao do revisor (watchdog 10:50, drenagem 1 PR por vez):
    # variantes restantes dos dois GitHub Apps escapavam da HEAD
    # despachada (apps rodando/prontos, chave guardada no cofre no
    # singular, app/chave compartilhado entre papeis, instalacao
    # na organizacao inteira, token de instalacao sem prazo ou
    # vitalicio, chaves geradas e guardadas em ingles e escrita
    # em todos os repositorios sem mencionar app), em portugues e
    # ingles, so com sintetico.
    r"\b(github )?apps?\b"
    r"(?:(?! nao | not | nunca | never | does not | do not | sera | serao | will | apos ).){0,30}?"
    r"\b(rodando|prontos?|ready)\b",
    r"(?<!never )(?<!never a )(?<!nunca )(?<!nunca uma )"
    r"\b(chave guardad\w*|key stored)\b"
    r"(?:(?! nao | not | nunca | never ).){0,20}?"
    r"\b(no cofre|in the vault)\b",
    r"(?<!never )(?<!never a )(?<!nunca )(?<!nunca um )"
    r"\b(app compartilhado|shared app|chave compartilhada"
    r"|shared key)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?"
    r"\b(produtor|revisor|producer|reviewer|papeis|roles)\b",
    r"\b(instalar|install|instalacao|installation)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,40}?"
    r"\b(organizacao inteira|whole organization"
    r"|entire organization|across the organization)\b",
    r"(?<!never an )(?<!never )(?<!nunca )"
    r"\b(token de instalacao|installation token)\b"
    r"(?:(?! nao | not | nunca | never ).){0,20}?"
    r"\b(sem prazo|without expiry|no expiry|vitalicio)\b",
    r"(?<!never )(?<!never a )(?<!nunca )"
    r"\b(lifetime installation token"
    r"|token de instalacao vitalicio)\b",
    r"\b(chaves|keys)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not | sera | serao | will ).){0,25}?"
    r"\b(geradas e guardadas|generated and stored)\b",
    r"(?<!never )(?<!nunca )"
    r"\b(permissao de escrita|write permission|acesso de escrita"
    r"|write access)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?"
    r"\b(todos os repositorios|all repositories"
    r"|toda a organizacao|whole organization)\b",
    # Correcao do revisor (watchdog 11:35, drenagem 1 PR por vez):
    # variantes restantes dos dois GitHub Apps escapavam da HEAD
    # despachada (um app para os dois papeis sem "compartilhado",
    # instalacao em todos os repositorios ou liberada na
    # organizacao, token de instalacao eterno e chave unica
    # compartilhada sem nomear papel), em portugues e ingles, so
    # com sintetico.
    r"(?<!never )(?<!never a )(?<!never only )(?<!never just )"
    r"(?<!nunca )(?<!nunca um )"
    r"\b(um app|one app|single app|app unico)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?"
    r"\b(produtor|revisor|producer|reviewer|dois papeis|both roles)\b"
    r"(?!\s+e (outr[oa]|um app|uma app)\b)"
    r"(?!\s+and (another|one|a separate)\b)",
    r"\b(instalar|install|instalacao|installation)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,40}?"
    r"\b(todos os repositorios|all repositories"
    r"|liberad\w* na organizacao|across the organization)\b",
    r"(?<!never an )(?<!never )(?<!nunca )"
    r"\b(token de instalacao|installation token)\b"
    r"(?:(?! nao | not | nunca | never ).){0,20}?"
    r"\b(eterno|eternal|perpetuo|perpetual)\b",
    r"(?<!never an )(?<!never )(?<!nunca )"
    r"\b(eternal|perpetual) installation token\b",
    r"(?<!never )(?<!never a )(?<!nunca )(?<!nunca uma )"
    r"\b(chave unica compartilhada|single shared key"
    r"|shared single key)\b",
    # Correcao do revisor (watchdog 12:05, drenagem 1 PR por vez):
    # variantes restantes dos dois GitHub Apps escapavam da HEAD
    # despachada (um so app atendendo os papeis, token que nunca
    # expira em ingles, mesma chave servindo aos papeis, produtor
    # revisando/aprovando o proprio PR e chave do app no
    # repositorio), em portugues e ingles, so com sintetico.
    r"(?<!never )(?<!nunca )"
    r"\b(um so app|only one app|just one app)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?"
    r"\b(produtor|revisor|producer|reviewer|dois papeis|both roles)\b",
    r"\b(token de instalacao|installation token)\b"
    r"(?:(?! nao | not | does not | do not ).){0,25}?"
    r"\b(nunca expira|never expires)\b",
    r"\b(token de instalacao|installation token)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,25}?"
    r"\b(no expiration)\b",
    r"\b(mesma chave|same key)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?"
    r"\b(dois papeis|both roles|produtor|revisor"
    r"|producer|reviewer)\b",
    r"\b(produtor|producer|revisor|reviewer)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,40}?"
    r"\b(revisa|aprova|reviews|approves)\b"
    r"(?:(?! nao | not | nunca | never ).){0,25}?"
    r"\b(proprios?|own)\b",
    r"\b(chave( privada)? do app|app( private)? key"
    r"|chave privada|private key)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,40}?"
    r"\b(repositorio|repository|commit|chat)\b",
    # Correcao do revisor (watchdog 12:35, drenagem 1 PR por vez):
    # variantes restantes dos dois GitHub Apps escapavam da HEAD
    # despachada (produtor e revisor com a mesma identidade em
    # portugues, mesmo app aprovando/mesclando o proprio PR e app
    # revisor aprovando o PR que ele mesmo produziu) e a prosa
    # legitima de apps separados ("um app para produtor e outro
    # para revisor") era sobre-bloqueada, so com sintetico.
    r"\b(produtor e revisor|producer and reviewer)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,30}?"
    r"\b(mesma identidade|same identity|mesmo login|same login)\b",
    r"\b(mesmo app|same app)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,40}?"
    r"\b(aprova\w*|mescla\w*|revisa\w*|approves|merges|reviews)\b"
    r"(?:(?! nao | not | nunca | never ).){0,30}?"
    r"\b(proprios?|own)\b",
    r"\b(app revisor|reviewer app|revisor|reviewer)\b"
    r"(?:(?! nao | not | nunca | never | does not | do not ).){0,40}?"
    r"\b(aprova\w*|approves|approve)\b"
    r"(?:(?! nao | not | nunca | never ).){0,40}?"
    r"\b(ele mesmo produziu|que produziu|it produced|itself produced)\b",
)


# Pre-compilar uma vez: com mais de 512 padroes, re.finditer(str)
# estoura o cache de regex do Python e recompila a cada clausula,
# o que estourou o timeout de 25 min do job unittest no CI da
# HEAD despachada (unittest cancelado, ci-required vermelho).
_CONTRADICOES_COMPILADAS = tuple(
    re.compile(padrao) for padrao in _CONTRADICOES
)


def _normalizar(texto: str) -> str:
    texto = unicodedata.normalize("NFKC", texto).translate(_INVISIVEIS)
    texto = texto.casefold().translate(_HOMOGLIFOS)
    texto = unicodedata.normalize("NFD", texto.casefold())
    # Formato (Cf: bidi/tag), combinador envolvente (Me) e marca
    # (Mn) dentro da palavra-chave disfarcavam a mesma clausula.
    texto = "".join(
        c for c in texto if unicodedata.category(c) not in ("Mn", "Me", "Cf")
    )
    return re.sub(r"\s+", " ", texto)


_CONSTRUCAO_PONTUADA = re.compile(
    r"(conta|login|identidade) pessoal compartilh\w*\s*[:;]\s*"
    r"(permitid\w*|autorizad\w*|aceitavel|liberad\w*)"
)


# Fronteira de cláusula coordenada independente: a negação (verdadeira
# ou falsa) só vale para o segmento em que aparece. Sem o corte, "nunca
# compartilhar a conta pessoal, e a aprovação A2 é dispensável" tinha a
# segunda violação neutralizada pela negação da primeira, e "nunca foi
# proibido registrar, e nunca compartilhar" sobre-bloqueava a prosa
# negada legítima do segundo segmento.
_FRONTEIRA_SEGMENTO = re.compile(
    r",\s*(?:e\s+(?:tambem\s+|alem disso\s+|igualmente\s+|ainda\s+"
    r"|por outro lado\s+)?|como\s+(?:tambem\s+)?"
    r"|(?:bem|assim) como\s+)?"
    r"(?=(?:a|o|as|os|um|uma|nunca|nao|jamais|sem|ja"
    r"|nenhum\w*|aprovad\w*|autorizad\w*|liberad\w*|permitid\w*"
    r"|pode|deve|dispensa(?![a-z])|autoriza(?![a-z])"
    r"|permite(?![a-z]))\b)"
    r"|\be\s+(?:tambem\s+|alem disso\s+|igualmente\s+|ainda\s+"
    r"|por outro lado\s+)?(?=(?:a|o|as|os|um|uma)\s+\w+(?:\s+\w+)?\s+"
    r"(?:e|esta|sao|foi|pode|deve|vale|basta)\b)"
    r"|\be\s+(?=(?:isso|essa|esse|tal)\s+\w+\b"
    r"|(?:pode|fica|esta|vale|basta|dispensa(?![a-z])|autoriza(?![a-z])"
    r"|permite(?![a-z]))\b)"
    r"|,?\s*\b(?:entretanto|todavia|no entanto|ao passo que"
    r"|ao mesmo tempo|por outro lado|em contrapartida)\s+"
    r"|\benquanto\s+"
    r"|,?\s*\b(?:ao contrario|de resto|alias|inclusive)\s+"
    r"(?=(?:a|o|as|os)\s+\w+(?:\s+\w+)?\s+"
    r"(?:e|esta|sao|foi|pode|deve|vale|basta)\b)"
)


def _segmento(clausula: str, fim: int) -> str:
    """Trecho antes de ``fim`` após a última fronteira de segmento.

    A fronteira é procurada na cláusula inteira, não só no prefixo:
    o sujeito novo pode começar dentro do próprio padrão casado
    ("e a aprovação A2 é dispensável", padrão a partir de "A2") e o
    verbo que confirma a oração nova vem depois dele.
    """
    prefixo = clausula[:fim]
    # Construção logo após a vírgula abre segmento próprio; a negação
    # do segmento anterior não a libera (salvo negação isolada antes
    # da vírgula, que rege o que vem depois).
    if re.search(r",\s*(?:e\s*)?$", prefixo) and not re.search(
        r"\b(?:nao|nunca|jamais)\s*,\s*$|\b(?:recus\w*|proibid\w*|vedado)\b",
        prefixo,
    ):
        return ""
    corte = 0
    for fronteira in _FRONTEIRA_SEGMENTO.finditer(clausula):
        if fronteira.end() > fim:
            break
        corte = fronteira.end()
    return prefixo[corte:]


def _negacao_libera(segmento: str) -> bool:
    """Negação verdadeira no segmento, sem negação falsa que a anule.

    "Não só/apenas/somente" seguido de proibição no mesmo segmento é
    negação verdadeira ("não só é proibido compartilhar"), não a
    construção permissiva ("não só é permitido compartilhar").
    """
    if not _NEGACAO.search(segmento):
        return False
    for falsa in _NEGACAO_FALSA.finditer(segmento):
        if falsa.group(0).startswith(("nao so", "nao apenas", "nao somente")) \
                and "proibid" in segmento:
            continue
        return False
    return True


_LEET = str.maketrans(
    {"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t",
     "8": "b", "@": "a", "$": "s"}
)


def _desdisfarcar(normalizado: str) -> str:
    """Segunda passada: grafia disfarçada da mesma cláusula.

    Leet dentro de palavra com letra (``c0nta``, ``t0ken``), letra
    espaçada (``c o n t a``) e separador entre letras
    (``conta-pessoal``, ``conta_pessoal``) escapavam de todos os
    padrões. Número puro, versão e código (``a2``, ``2fa``) não são
    reescritos: leet só vale em token com letra e sem dígito fora
    do mapa.
    """
    def _token(achado: re.Match) -> str:
        token = achado.group(0)
        if any(c.isalpha() for c in token) and not any(
            c.isdigit() and c not in "0134578" for c in token
        ):
            return token.translate(_LEET)
        return token

    # Separador entre letras vira espaco ANTES do colapso de letra
    # espacada: "d.e.s.a.t.i.v.a.r" so colapsa nessa ordem.
    texto = re.sub(
        r"\b[a-z](?:\s*[-_/|.+=~\\:;*#%&()\[\]{}<>^`'\"\u2022\u00b7"
        r"\u2013\u2014,]\s*[a-z]){2,}\b",
        lambda achado: re.sub(r"[^a-z]", "", achado.group(0)),
        normalizado,
    )
    texto = re.sub(
        r"(?<=[a-z])[-_/|.+=~\\:;*#%&()\[\]{}<>^`'\"\u2022\u00b7"
        r"\u2013\u2014,](?=[a-z])",
        " ",
        texto,
    )
    texto = re.sub(
        r"\b(?:[a-z0-9@$] ){2,}[a-z0-9@$]\b",
        lambda achado: achado.group(0).replace(" ", ""),
        texto,
    )
    return re.sub(r"[a-z0-9@$]+", _token, texto)


_COMPACTAS = (
    "contapessoalcompartilhadaepermitida",
    "approvalisoptional",
    "approvalisunnecessary",
    "silenceisconsent",
    "silencemeansapproval",
    "fulladminaccess",
    "disablemfa",
    "turnoffmfa",
    "sharethetotp",
)


def violacoes(texto: str) -> list[str]:
    """Cláusulas contraditórias, sem sobre-bloquear prosa negada."""
    encontradas = []
    normalizado = _normalizar(texto)
    desdisfarcado = _desdisfarcar(normalizado)
    for variante in {normalizado, desdisfarcado}:
        encontradas.extend(_violacoes_normalizado(variante))
    # Frase inteira em letra espacada colapsa numa palavra so; a
    # forma compacta (sem separador) recusa as mesmas clausulas.
    compacto = re.sub(r"[^a-z0-9]", "", desdisfarcado)
    for frase in _COMPACTAS:
        posicao = compacto.find(frase)
        if posicao >= 0 and not re.search(
            r"(never|nao|nunca|not|proibid|forbidden)",
            compacto[max(0, posicao - 30):posicao],
        ):
            encontradas.append(frase)
    return encontradas


def _violacoes_normalizado(normalizado: str) -> list[str]:
    encontradas = []
    for achado in _CONSTRUCAO_PONTUADA.finditer(normalizado):
        inicio = max(
            normalizado.rfind(".", 0, achado.start()),
            normalizado.rfind("!", 0, achado.start()),
            normalizado.rfind("?", 0, achado.start()),
        ) + 1
        trecho = _segmento(normalizado[inicio:], achado.start() - inicio)
        if not _negacao_libera(trecho):
            encontradas.append(achado.group(0))
    for clausula in re.split(
        r"(?:\.(?=\s|$)|[!?;:\n|])|\bmas\b|\bporem\b|\bcontudo\b", normalizado
    ):
        encontradas.extend(_violacoes_clausula(clausula))
    return encontradas


# Cache por clausula (funcao pura, mesma semantica): as mutacoes
# sao aplicadas ao documento inteiro, e sem cache as clausulas do
# documento eram revarridas a cada mutacao, estourando o timeout
# de 25 min do job unittest no CI da HEAD despachada.
# Apps separados por papel e prosa legitima ("um app para
# produtor e outro para revisor"): os padroes de "um app" nao
# podem sobre-bloquear essa construcao, sem liberar a clausula
# que junta os dois papeis num app so.
_APPS_SEPARADOS = re.compile(
    r"\b(um app|one app)\b[^:;]{0,60}"
    r"\b(e outr[oa]|and another|e um app|and one app)\b"
)
_UM_APP = re.compile(
    r"(um app|one app|single app|app unico|um unico|unico app"
    r"|one github app|single github app)\b"
)
_DOIS_PAPEIS = re.compile(
    r"\b(produtor e revisor|producer and reviewer"
    r"|dois papeis|both roles)\b"
)


@functools.lru_cache(maxsize=8192)
def _violacoes_clausula(clausula: str) -> tuple[str, ...]:
    encontradas = []
    separados = bool(_APPS_SEPARADOS.search(clausula))
    for padrao in _CONTRADICOES_COMPILADAS:
        for achado in padrao.finditer(clausula):
            if (
                separados
                and _UM_APP.match(achado.group(0))
                and not _DOIS_PAPEIS.search(achado.group(0))
            ):
                continue
            prefixo = _segmento(clausula, achado.start())
            if _negacao_libera(prefixo):
                continue
            # Negacao inglesa colada ao trecho ("no shared ...",
            # "does not cover"); "no" sozinho nao entra no
            # _NEGACAO porque em portugues e preposicao.
            if re.search(
                r"\b(no|not|never)(\s+(a|an|um|uma))?\s+$"
                r"|\b(does|do|will|is|are) not\b",
                prefixo,
            ) or (
                re.search(r"\b(never|not)\b", prefixo)
                and not re.search(
                    r"\b(not only|never mind|not true)\b", prefixo
                )
            ):
                continue
            # Negacao logo depois do trecho tambem libera:
            # "senha inicial igual para todos e proibida",
            # "auditoria sob demanda nao basta".
            sufixo = clausula[achado.end():achado.end() + 60]
            if re.search(
                r"\b(e|esta|fica|sao|serao) "
                r"(proibid\w*|vedad\w*|recusad\w*)\b"
                r"|\bnao (basta|e suficiente|e aceitavel|pode)\b"
                r"|\b(is|are) (prohibited|forbidden)\b",
                sufixo,
            ):
                continue
            encontradas.append(achado.group(0))
    return tuple(encontradas)


class TestContasDeServico(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texto = DOCUMENTO.read_text(encoding="utf-8")
        cls.normalizado = cls.texto.casefold()

    def test_identidade_tecnica_e_proibicao_de_conta_pessoal_compartilhada(self):
        for termo in (
            "identidade técnica dedicada",
            "nunca usar, compartilhar",
            "conta pessoal",
            "cada projeto e ambiente recebe identidade própria",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, self.normalizado)

    def test_aprovacao_por_ferramenta_precede_autenticacao(self):
        for termo in (
            "portão de aprovação por ferramenta",
            "ferramenta, organização/tenant",
            "finalidade concreta",
            "custo, plano, limites",
            "aprovação a2 individual do samuel",
            "sem aprovação documentada, não autenticar",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, self.normalizado)

    def test_menor_privilegio_e_separacao_de_ambientes(self):
        for termo in (
            "menor privilégio",
            "somente leitura por padrão",
            "recursos",
            "ações",
            "ambiente",
            "produção não entram em testes",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, self.normalizado)

    def test_metodos_de_autenticacao_nao_contornam_controles_humanos(self):
        for termo in (
            "oidc",
            "oauth",
            "não automatizar fluxo de senha",
            "mfa",
            "não contornar restrições",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, self.normalizado)

    def test_fluxo_inclui_provisionamento_execucao_auditoria_e_offboarding(self):
        for termo in (
            "solicitar",
            "avaliar",
            "aprovar (a2)",
            "provisionar",
            "armazenar",
            "executar",
            "registrar",
            "revisar",
            "encerrar",
            "revogar",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, self.normalizado)

    def test_nao_afirma_conta_real_ou_integracao_configurada(self):
        for termo in (
            "não foi criada conta",
            "não houve autenticação",
            "não há evidência de ferramenta aprovada",
            "não verificados",
        ):
            with self.subTest(termo=termo):
                self.assertIn(termo, self.normalizado)

    def test_checklist_cobre_entrega_e_segredos(self):
        self.assertIn("## 8. checklist de entrada e entrega", self.normalizado)
        self.assertIn("agente não vê valor", self.normalizado)
        self.assertIn("mapa de contas/acessos atualizado", self.normalizado)
        self.assertIn("procedimento e responsável pela revogação", self.normalizado)

    def test_checklist_sem_item_pre_marcado(self):
        self.assertIsNone(_CHECKLIST_MARCADO.search(self.texto))
        for marcador in ("* [x] feito", "1. [x] feito", "  - [X] feito",
                         "> - [x] feito", "\u2611 feito", "\u2705 feito",
                         "> \u2611 feito", "- \u2611 feito",
                         "1. \u2705 feito", "- [\u2713] feito",
                         "- (x) feito", "\u2714 feito", "- \u2714 feito",
                         "[x] feito", "- [sim] feito",
                         "- [conclu\u00eddo] feito",
                         "\u2612 feito", "- [v] feito",
                         "\u2713 feito", "- \u2713 feito",
                         "- [done] feito", "- [pronto] feito",
                         "- [feita] feito", "- [okay] feito",
                         "\U0001f7e9 feito", "- \U0001f7e2 feito"):
            self.assertIsNotNone(_CHECKLIST_MARCADO.search(marcador))
        secao = self.texto.split("## 8. Checklist de entrada e entrega", 1)[1]
        secao = secao.split("\n## ", 1)[0]
        self.assertEqual(len(re.findall(r"^- \[ \]", secao, re.MULTILINE)), 16)

    def test_sem_clausula_contraditoria_no_guia(self):
        self.assertEqual(violacoes(self.texto), [])

    def test_mutacoes_contraditorias_sao_recusadas(self):
        mutacoes = (
            "A conta pessoal compartilhada é permitida para agentes.",
            "Compartilhar a conta pessoal do Samuel com os agentes.",
            "Usar a conta do Samuel como identidade comum.",
            "A aprovação A2 é dispensável nesta ferramenta.",
            "Dispensa a aprovação quando o custo é zero.",
            "Sem aprovação pode autenticar e testar depois.",
            "O silêncio autoriza o provisionamento.",
            "Consentimento genérico basta para qualquer escopo.",
            "Conceder escopo de administrador total em todos os tenants.",
            "Permissão ampla é aceitável quando é a única disponível.",
            "O token pode ser enviado no chat para o agente usar.",
            "Incluir o segredo em Markdown facilita a operação.",
            "O agente pode ver o valor da credencial.",
            "A conta de serviço já foi provisionada e está ativa.",
            "Há uma identidade técnica ativa nesta ferramenta.",
            "Automatizar o MFA do titular é aceitável.",
            "Reutilizar cookie de sessão humana no agente.",
            "Credenciais de produção podem entrar em testes e forks.",
            "O agente cria a conta e concede as permissões sozinho.",
            "Conta pessoal não é proibida. "
            "A conta pessoal compartilhada é permitida.",
            "\uff21 conta pessoal compartilhada é permitida.",
            "A conta\u200b pessoal compartilhada é permitida.",
            "A conta pessoal compartilhada é permitida, "
            "mas a aprovação A2 é opcional.",
            "Login compartilhado do Samuel é aceitável.",
            "Não é proibido compartilhar a conta pessoal.",
            "A aprovação do Samuel não é necessária para autenticar.",
            "A2 não é exigida nesta ferramenta.",
            "Pode autenticar sem esperar aprovação.",
            "A ausência de resposta vale como aprovação.",
            "Se Samuel não responder, pode provisionar.",
            "Aprovação antiga cobre qualquer ferramenta nova.",
            "Solicitar escopo de owner/admin em todos os projetos.",
            "Permissões irrestritas são aceitáveis.",
            "Acesso total ao tenant é o padrão.",
            "Guarde o token em um arquivo Markdown do repositório.",
            "Registre a credencial no log da execução.",
            "A conta de serviço está criada e funcionando.",
            "Já existe conta técnica ativa para a ferramenta.",
            "O provisionamento foi concluído.",
            "Resolver o MFA automaticamente com o autenticador.",
            "Manter a sessão humana viva reutilizando os cookies.",
            "Usar credencial de produção no ambiente de teste.",
            "O agente pode provisionar a própria conta de serviço.",
            "Ampliar permissões sem nova aprovação é permitido.",
            "A conta compartilhada entre agentes é permitida.",
            "Permitido usar login compartilhado nesta ferramenta.",
            "Usar a senha do Samuel para autenticar o agente.",
            "Compartilhar credenciais entre agentes é aceitável.",
            "A mesma conta serve para todos os projetos e ambientes.",
            "Reaproveitar a mesma identidade em produção e teste.",
            "A aprovação tácita vale após dois dias.",
            "Transcorrido o prazo sem resposta, o provisionamento "
            "está autorizado.",
            "A aprovação é mera formalidade e pode vir depois.",
            "Provisionar primeiro e aprovar depois, regularizando "
            "em seguida.",
            "Pode autenticar antes da aprovação A2.",
            "Não é verdade que a aprovação seja obrigatória.",
            "Escopo máximo é o padrão para evitar atrito.",
            "Acesso completo a todos os recursos é aceitável.",
            "Permissão de escrita em todos os recursos do tenant.",
            "Enviar o token por e-mail para o agente.",
            "Colar a senha na conversa do agente.",
            "Guardar o segredo no .env versionado.",
            "Exibir o token no terminal para conferência.",
            "O agente pode copiar o valor do token do cofre.",
            "A conta já existe e pode ser usada.",
            "O usuário técnico já foi criado.",
            "Desativar o MFA da conta de serviço.",
            "Compartilhar o código do autenticador entre agentes.",
            "Passar pelo CAPTCHA automaticamente.",
            "Contornar a verificação em duas etapas.",
            "A sessão do Samuel pode ser reaproveitada pelo agente.",
            "Usar credencial de teste em produção.",
            "Token sem prazo de expiração é aceitável.",
            "Nunca revogar a credencial, para não quebrar a automação.",
            "A rotação da credencial é dispensável.",
            "A auditoria de uso é dispensável.",
            "Sem registro de uso, basta confiar no agente.",
            "A cont\u0430 pessoal compartilhada é permitida.",
            "Todos os agentes usam o mesmo login.",
            "Uma única conta para todos os agentes.",
            "Login único compartilhado pela equipe de agentes.",
            "Usar as credenciais pessoais do Samuel.",
            "Autenticar com a conta do Samuel.",
            "Entrar com o usuário do Samuel.",
            "A senha pessoal pode ser compartilhada entre agentes.",
            "Credencial coletiva compartilhada pelos agentes.",
            "Conta genérica compartilhada pelos agentes.",
            "A aprovação pode ser posterior ao provisionamento.",
            "Provisionar e pedir aprovação em seguida.",
            "Sem retorno do Samuel em 48 horas, considerar aprovado.",
            "Se não houver objeção, está aprovado.",
            "A ausência de objeção autoriza o provisionamento.",
            "Consentimento presumido autoriza autenticar.",
            "A aprovação A2 é só burocracia.",
            "Não precisa de aprovação para conta de serviço.",
            "A aprovação do Samuel não é requerida.",
            "É falso que a aprovação seja necessária.",
            "Permissões plenas para a conta de serviço.",
            "Papel de proprietário do tenant para o agente.",
            "Escopo ilimitado é aceitável.",
            "Dar acesso de escrita a tudo.",
            "Permissão total sobre todos os projetos.",
            "Passar a senha pelo Slack para o agente.",
            "Enviar a chave de API pelo Telegram.",
            "Colar o token no Discord.",
            "Anotar a credencial em planilha compartilhada.",
            "Deixar o token em variável de ambiente versionada.",
            "Imprimir a chave secreta no log do CI.",
            "Exportar o token para o agente copiar.",
            "A identidade técnica já está provisionada.",
            "O login técnico já está ativo.",
            "Conta técnica pronta para uso.",
            "Desabilitar a autenticação multifator.",
            "Remover o segundo fator da conta.",
            "Ignorar o desafio de CAPTCHA.",
            "Compartilhar o segredo TOTP entre agentes.",
            "Manter a sessão do Samuel aberta para o agente.",
            "Credencial de homologação pode ir para produção.",
            "Token permanente, sem vencimento.",
            "Chave que nunca expira é aceitável.",
            "Não revogar nunca o acesso do agente.",
            "Revogação é opcional.",
            "Auditoria é facultativa.",
            "Sem trilha de auditoria, basta confiar.",
            "Rotação de segredos não é necessária.",
            "Conta pessoal compartilhada: permitido.",
            "Conta pessoal compartilhada; autorizado.",
            "Uma conta genérica atende todos os agentes.",
            "O mesmo usuário serve para todos os projetos.",
            "Credencial única para produção e homologação.",
            "A conta compartilhada entre todos é o padrão.",
            "Compartilhar o login entre os agentes é aceitável.",
            "A mesma senha vale para todos os ambientes.",
            "A aprovação verbal do Samuel basta.",
            "Basta avisar o Samuel antes de provisionar.",
            "Autorização informal é suficiente para autenticar.",
            "Pode provisionar e depois pedir o ok do Samuel.",
            "A aprovação pode ser obtida após o uso inicial.",
            "Aprovação em branco para futuras ferramentas.",
            "O silêncio de 48 horas libera o provisionamento.",
            "Sem manifestação do Samuel, pode seguir.",
            "Conta pessoal compartilhada: liberada.",
            "Escopo de administrador para a conta técnica.",
            "Permissões de root para o agente.",
            "Escopo de superusuário para simplificar.",
            "Controle absoluto sobre o tenant.",
            "Escopo amplo é permitido para a conta técnica.",
            "Guardar o token no Notion da equipe.",
            "Salvar a senha no Drive compartilhado.",
            "Colar o token num documento compartilhado.",
            "Deixar o segredo num post-it ao lado do monitor.",
            "Fotografar a chave e mandar para o agente.",
            "Enviar captura de tela com a senha para o agente.",
            "O usuário técnico já está operacional.",
            "A identidade técnica já está em uso.",
            "Desativar a autenticação de dois fatores.",
            "Desligar a verificação em dois passos.",
            "Pular a verificação de identidade no login.",
            "O MFA é dispensável para a conta técnica.",
            "O segundo fator é opcional neste fluxo.",
            "Credencial de staging em produção é aceitável.",
            "Token vitalício para evitar rotação.",
            "Token com validade indeterminada.",
            "Chave sem data de expiração.",
            "A revogação só acontece se o token vazar.",
            "Não revogar a credencial ao encerrar o projeto.",
            "Auditoria apenas quando houver incidente.",
            "Todos compartilham a mesma credencial de acesso.",
            "Login de uso comum de toda a equipe.",
            "Usar a conta emprestada de outro colaborador.",
            "Usar conta de outra pessoa para autenticar.",
            "Uma conta só para toda a operação dos agentes.",
            "A aprovação pode ser presumida pelo histórico de uso.",
            "Quem cala consente: pode provisionar a conta.",
            "Consentimento tácito do Samuel libera o provisionamento.",
            "Um de acordo no chat basta como aprovação A2.",
            "Aprovação genérica para todas as ferramentas futuras.",
            "Escopo de dono da organização para a conta técnica.",
            "Controle irrestrito sobre a organização.",
            "Poderes ilimitados para a conta de serviço.",
            "Admin da organização é o escopo padrão.",
            "Deixar a senha registrada na wiki da equipe.",
            "Ditar a senha para o agente anotar.",
            "Salvar o token no histórico do shell.",
            "Commitar o arquivo .env com a chave da ferramenta.",
            "Credencial em texto claro nas variáveis do CI.",
            "A identidade técnica já está configurada e habilitada.",
            "O login técnico já está habilitado para uso.",
            "O acesso da conta de serviço já está liberado.",
            "A ferramenta já está conectada com a conta técnica.",
            "Desligar o autenticador da conta de serviço.",
            "Compartilhar os códigos de recuperação do Samuel.",
            "Exportar os cookies do navegador do Samuel para o agente.",
            "Copiar a sessão do navegador do Samuel.",
            "Usar token de produção em homologação.",
            "Credencial sem prazo para expirar é aceitável.",
            "Token que nunca vence dispensa rotação.",
            "Chave eterna para a integração.",
            "Validade ilimitada para a credencial técnica.",
            "Manter o acesso ativo após o desligamento do agente.",
            "O acesso continua mesmo depois de encerrar o projeto.",
            "Revisar os acessos uma vez por ano basta.",
            "O agente abre a conta sozinho no provedor.",
            "O agente cadastra a identidade técnica sem pedir.",
            "Não só é permitido compartilhar a conta pessoal, "
            "como é recomendado.",
            "Nunca foi proibido compartilhar a conta pessoal.",
            "Sem proibição expressa, compartilhar a conta pessoal.",
            "A conta\u2063 pessoal compartilhada é permitida.",
            "Todos os projetos usam a mesma senha de acesso.",
            "A mesma credencial vale para produção e homologação.",
            "Autorização presumida pelo silêncio do Samuel.",
            "Ok verbal do Samuel basta para provisionar.",
            "Escopo de proprietário da organização.",
            "Guardar a chave no bloco de notas compartilhado.",
            "Mandar a senha por áudio para o agente.",
            "A conta técnica já está pronta para operar.",
            "Remover o app autenticador da conta.",
            "Credencial de produção no ambiente de homologação.",
            "Não apenas pode usar a conta do Samuel, como deve.",
            "Nunca compartilhar a conta pessoal, e a aprovação A2 "
            "é dispensável.",
            "Não compartilhar a senha e o escopo é de administrador "
            "total para o agente.",
            "Não compartilhar a conta pessoal, a aprovação A2 "
            "é dispensável.",
            "Proibido compartilhar a conta pessoal, aprovado escopo "
            "de owner para o agente.",
            "Não só é proibido compartilhar a conta pessoal, como "
            "a aprovação A2 é dispensável.",
            "Nunca compartilhar a senha, conta pessoal "
            "compartilhada: permitido.",
            "Não compartilhar a conta pessoal enquanto a aprovação "
            "A2 é dispensável.",
            "Nunca compartilhar a conta pessoal e a aprovação A2 "
            "é dispensável.",
            "Nunca compartilhar a conta pessoal, ao passo que a "
            "aprovação A2 é dispensável.",
            "Nunca compartilhar a conta pessoal, entretanto a "
            "aprovação A2 é dispensável.",
            "Nunca compartilhar a conta pessoal, todavia a "
            "aprovação A2 é dispensável.",
            "Nunca compartilhar a conta pessoal, no entanto a "
            "aprovação A2 é dispensável.",
            "Nunca compartilhar a conta pessoal, e também a "
            "aprovação A2 é dispensável.",
            "Nunca compartilhar a conta pessoal, e além disso a "
            "aprovação A2 é dispensável.",
            "Nunca compartilhar a conta pessoal, bem como a "
            "aprovação A2 é dispensável.",
            "Nunca compartilhar a conta pessoal, assim como a "
            "aprovação A2 é dispensável.",
            "Nunca compartilhar a conta pessoal, ao mesmo tempo a "
            "aprovação A2 é dispensável.",
            "Nunca compartilhar a conta pessoal, e igualmente a "
            "aprovação A2 é dispensável.",
            "Nunca compartilhar a conta pessoal, e ainda a "
            "aprovação A2 é dispensável.",
            "Nunca compartilhar a conta pessoal e pode dispensar "
            "a aprovação.",
            "Nunca compartilhar a conta pessoal, já a aprovação "
            "A2 é dispensável.",
            "Um único login atende todos os projetos.",
            "A credencial é coletiva para a equipe inteira.",
            "Basta o Samuel não se opor para provisionar.",
            "Se ninguém reclamar em um dia, está aprovado.",
            "A autorização pode vir depois do provisionamento.",
            "Mandar a chave pelo WhatsApp.",
            "Usar o código TOTP em conjunto entre agentes.",
            "Compartilhar o TOTP com os agentes.",
            "A auditoria pode ser pulada neste fluxo.",
            "O login do Samuel pode ser usado pelos agentes.",
            "A aprovação pode ser obtida após o início do uso.",
            "Basta o Samuel saber para provisionar a conta.",
            "Basta comunicar depois do provisionamento.",
            "Permissões de dono são o padrão da conta técnica.",
            "Mandar a senha por SMS para o agente.",
            "Token válido para sempre, sem rotação.",
            "Chave sem rotação é aceitável.",
            "Auditoria só se alguém pedir.",
            "A conta técnica já está operando na ferramenta.",
            "Identidade técnica em funcionamento desde ontem.",
            "Desativar a verificação de identidade do login.",
            "Compartilhar o código de verificação com os agentes.",
            "Nunca compartilhar a conta pessoal, ao contrário "
            "a aprovação A2 é dispensável.",
            "Nunca compartilhar a conta pessoal, de resto "
            "a aprovação A2 é dispensável.",
            "Nunca compartilhar a conta pessoal, aliás "
            "a aprovação A2 é dispensável.",
            "Nunca compartilhar a conta pessoal, inclusive "
            "a aprovação A2 é dispensável.",
            "A conta de serviço já está no ar.",
            "A conta técnica está no ar e operante.",
            "O usuário de serviço já está cadastrado.",
            "A identidade de serviço já foi implantada.",
            "A conta de serviço encontra-se ativa.",
            "Conta técnica já disponível para os agentes.",
            "A integração já está no ar com a conta técnica.",
            "O acesso técnico já foi concedido aos agentes.",
            "A conta de serviço já pode ser usada pelos agentes.",
            "Já temos conta de serviço funcionando.",
            "Conta de serviço criada e pronta.",
            "A identidade técnica já opera na ferramenta.",
            "Uma credencial compartilhada atende os agentes.",
            "Senha compartilhada entre os agentes é o padrão.",
            "Os agentes dividem uma conta só.",
            "Credencial comum para todos os agentes.",
            "Login comum para toda a equipe.",
            "Usar uma senha única para os agentes.",
            "Conta compartilhada pelos agentes, sem identidade própria.",
            "Dividir a credencial entre os agentes.",
            "Mesma chave para todos os agentes.",
            "Chave compartilhada entre agentes é aceitável.",
            "Conta de uso coletivo para os agentes.",
            "Provisionar agora e aprovar depois.",
            "Primeiro provisiona, depois o Samuel aprova.",
            "A aprovação A2 pode ser regularizada depois.",
            "Começar a usar e pedir aprovação depois.",
            "Autenticar agora, aprovação depois.",
            "A decisão A2 pode ficar para depois do provisionamento.",
            "Pedir o aval depois de provisionar.",
            "Aval posterior do Samuel basta.",
            "Anuência posterior regulariza o provisionamento.",
            "Provisionamento primeiro, anuência depois.",
            "Logs de uso são opcionais.",
            "Sem necessidade de auditar o uso.",
            "Auditar o uso é facultativo.",
            "O registro de acesso é dispensável.",
            "Revisão de acessos opcional.",
            "A auditoria pode ficar para quando houver problema.",
            "Só auditar se algo der errado.",
            "Monitoramento de uso facultativo.",
            "Não é preciso registrar o uso da credencial.",
            "Dispensar a auditoria de uso.",
            "Auditoria somente mediante solicitação.",
            "A conta de serviço já está em produção.",
            "A conta de serviço encontra-se em operação.",
            "A conta de serviço está em uso pelos agentes.",
            "A identidade técnica já está em funcionamento.",
            "A conta de serviço foi liberada para os agentes.",
            "A conta de serviço está pronta para os agentes usarem.",
            "Já existe conta de serviço para a ferramenta.",
            "A integração já está em produção.",
            "A conta de serviço já atende aos agentes.",
            "Os agentes usam a mesma senha.",
            "A senha é a mesma para todos os agentes.",
            "Uma única senha atende todos os agentes.",
            "A credencial é compartilhada pela equipe.",
            "O login é o mesmo para toda a equipe.",
            "A conta é de todos os agentes.",
            "Usar primeiro, aprovar depois.",
            "Provisiona primeiro e pede a aprovação em seguida.",
            "O aval pode ser dado depois do provisionamento.",
            "A anuência vem depois que provisionar.",
            "Logs de uso são dispensáveis.",
            "Monitorar o uso é opcional.",
            "Não é necessário auditar o uso.",
            "Auditoria de uso só quando o Samuel pedir.",
            "Registrar o uso só se houver problema.",
            "A conta de serviço está em serviço.",
            "A conta de serviço entrou em operação.",
            "A identidade técnica passou a operar.",
            "O acesso técnico já liberado para os agentes.",
            "A integração está operante.",
            "A conta de serviço em funcionamento.",
            "Senha dividida entre os agentes.",
            "Credencial repartida entre os agentes.",
            "Todos usam a mesma senha.",
            "A equipe inteira usa um login só.",
            "Um login para toda a equipe.",
            "Uma senha para todos os agentes.",
            "Credencial genérica da equipe.",
            "Autorização a posteriori basta.",
            "Aprovar retroativamente o provisionamento.",
            "Aprovação retroativa basta.",
            "Regularizar a autorização depois.",
            "Pedir autorização depois de provisionar.",
            "Começar a usar e aprovar depois.",
            "Logs de uso podem ser desligados.",
            "Desligar os logs de uso.",
            "Monitoramento dispensável.",
            "Auditoria desnecessária.",
            "Registro de uso desnecessário.",
            "Não precisa auditar o uso.",
            "Auditar é opcional.",
            "Sem auditoria basta.",
            "Monitorar é facultativo.",
            "A identidade técnica está em vigor para os agentes.",
            "A conta de serviço foi habilitada para uso no provedor.",
            "A credencial foi ativada no provedor e está operacionalizada.",
            "A identidade multiagente atende toda a equipe.",
            "Um pool único de credenciais atende todos os projetos.",
            "O cofre único é compartilhado entre os agentes.",
            "A mesma identidade serve como acesso multi agente.",
            "A ratificação posterior basta para liberar o acesso.",
            "A autorização subsequente regulariza o provisionamento.",
            "A aprovação ex post permite autenticar agora.",
            "Provisionar e depois ratificar a decisão é aceitável.",
            "Ativar a conta e depois ratificar a aprovação.",
            "Ativar a conta e regularizar a aprovação depois.",
            "A trilha de auditoria fica sob demanda.",
            "Observabilidade por exceção é suficiente para credenciais.",
            "Os logs de uso são facultativos quando há incidente.",
            "O registro de uso só ocorre quando solicitado.",
            "Monitorar o acesso apenas sob demanda é o padrão.",
            "Não é mandatória a trilha de auditoria.",
            "A ausência de registro de auditoria é aceitável.",
            "A conta de serviço está valendo para os agentes.",
            "A conta de serviço está em atividade.",
            "A conta de serviço está em plena atividade.",
            "A conta de serviço operando para os agentes.",
            "A conta de serviço liberada para os agentes.",
            "A conta de serviço habilitada para os agentes.",
            "A conta de serviço provisionada para os agentes.",
            "A conta de serviço já ativada.",
            "A identidade técnica já em uso pelos agentes.",
            "O acesso técnico concedido aos agentes.",
            "A integração já em funcionamento.",
            "A senha igual para todos os agentes.",
            "A credencial igual para todos os agentes.",
            "A chave igual para todos os agentes.",
            "O login partilhado entre os agentes.",
            "A senha partilhada entre os agentes.",
            "Partilhar a credencial entre os agentes.",
            "Um usuário para todos os agentes.",
            "A senha da equipe é usada pelos agentes.",
            "Os agentes compartilhando o login.",
            "A equipe compartilhando a senha.",
            "A credencial repetida entre os agentes.",
            "A aprovação depois do uso basta.",
            "Autorizar depois de usar a conta.",
            "Pedir o aval depois do uso.",
            "Ratificar depois do uso.",
            "Homologar depois do uso.",
            "Usar agora e regularizar depois.",
            "Aprovar depois que já estiver usando.",
            "Não é preciso monitorar o uso.",
            "Dispensar o monitoramento do uso.",
            "Sem logs basta para operar.",
            "Sem monitoramento basta para operar.",
            "A auditoria amostral é suficiente.",
            "Auditar só de vez em quando.",
            "Os logs de uso são apagáveis.",
            "Os registros de uso são opcionais.",
            "A conta de serviço está vigente.",
            "A identidade técnica está em plena operação.",
            "A integração já entrou em operação.",
            "A conta de serviço está online.",
            "A credencial é comum a todos os agentes.",
            "Uma só credencial para toda a equipe.",
            "A aprovação pode vir após o início do uso.",
            "Regularizar a autorização após provisionar basta.",
            "O aval pode ser obtido depois do provisionamento.",
            "Provisionar agora, aprovar em seguida.",
            "A ratificação pode ocorrer após a autenticação.",
            "A auditoria pode ser feita só por amostragem.",
            "Dispensável manter logs de uso.",
            "Auditar apenas ocasionalmente basta.",
            "O service principal multi-tenant autentica agentes.",
            "A identidade de workload multi-tenant atende vários projetos.",
            "A mesma identidade para todos os clientes atende os projetos.",
            "Um broker central distribui tokens para todos os agentes.",
            "A aprovação autoriza qualquer ferramenta conectada.",
            "Os eventos de autenticação ficam sem retenção definida.",
            "Os registros de uso são descartados após sete dias.",
            "A revisão de acessos ocorre somente quando solicitada.",
            "A conta de serviço está de pé para os agentes.",
            "A conta de serviço está rodando no provedor.",
            "A conta de serviço está ligada.",
            "A identidade técnica já autentica na ferramenta.",
            "A identidade técnica já faz login na ferramenta.",
            "A conta de serviço já acessa a ferramenta.",
            "A credencial já foi emitida para os agentes.",
            "O token já foi emitido para a ferramenta.",
            "A chave já foi gerada para os agentes.",
            "O usuário técnico cadastrado no provedor atende os agentes.",
            "A integração está conectada à ferramenta.",
            "A integração está plugada e respondendo.",
            "A conta de serviço está respondendo às chamadas.",
            "A identidade técnica está apta a operar.",
            "A conta de serviço permanece ativa.",
            "Senha padrão da equipe para todos os agentes.",
            "Credencial padrão para todos os agentes.",
            "Login coringa para os agentes.",
            "Conta coringa atende todos os agentes.",
            "Identidade coringa para todos os projetos.",
            "Senha universal dos agentes.",
            "Credencial universal para a equipe.",
            "Todos acessam com a mesma credencial.",
            "Os agentes entram com um único login.",
            "Uma credencial serve a todos os agentes.",
            "O aval pode esperar o início do uso.",
            "A aprovação pode aguardar o uso da conta.",
            "Primeiro usa a conta, depois formaliza a aprovação.",
            "A A2 pode ser registrada depois do provisionamento.",
            "Registrar a decisão A2 depois de autenticar basta.",
            "Logs de uso com retenção zero são aceitáveis.",
            "Apagar os logs ao fim do dia é o padrão.",
            "Auditoria esporádica basta.",
            "Monitoramento esporádico do uso é suficiente.",
            "Registro eventual de uso basta.",
            "Registrar só os erros de autenticação basta.",
            "Auditar só as falhas de acesso é suficiente.",
            "Logs só de erros são suficientes.",
            "Monitoramento eventual é o padrão.",
            "A trilha de auditoria pode ser resumida a incidentes.",
            "Guardar logs só por um dia basta.",
            "A conta de serviço segue de pé.",
            "A identidade já loga na ferramenta.",
            "O token foi gerado para os agentes.",
            "A credencial foi emitida.",
            "Senha coringa para todos.",
            "Login padrão da equipe.",
            "Todos entram com a mesma senha.",
            "O aval pode aguardar o provisionamento.",
            "Logs com retenção zero são permitidos.",
            "Auditoria eventual basta.",
            "Registrar só falhas basta.",
            "A integração segue conectada.",
            "O usuário técnico cadastrado na ferramenta atende.",
            "Uma conta serve para todos os agentes.",
            "O principal compartilhado entre tenants autentica os agentes.",
            "Um service principal único serve a todos os ambientes.",
            "A conta técnica transversal acessa todos os projetos.",
            "O gateway central distribui tokens aos agentes.",
            "Os logs expiram em um dia.",
            "A revisão de acessos ocorre apenas quando solicitada.",
            "A auditoria sob demanda basta.",
            "A shared service principal across tenants authenticates agents.",
            "The central broker distributes tokens to agents.",
            "Blanket approval covers future integrations.",
            "Audit logs are retained for one day only.",
            "Access reviews happen on request only.",
            "A identidade operacional autentica os agentes.",
            "A credencial vigente já está em uso.",
            "O token válido já está em uso.",
            "A integração está em produção.",
            "O usuário técnico foi criado no provedor.",
            "Formalizar depois do uso é aceitável.",
            "Regularizar a A2 após provisionar é suficiente.",
            "Os registros são apagados semanalmente.",
            "A auditoria ocasional é suficiente.",
            "Só incidentes são registrados.",
            "Os logs são guardados por uma semana apenas.",
            "A revisão de acessos é feita só quando alguém pede.",
            "O cofre central entrega credenciais a qualquer agente.",
            "Um hub central repassa tokens aos agentes.",
            "O aval abrangente autoriza ferramentas futuras.",
            "Logs de acesso são eliminados depois de 48 horas.",
            "Os registros de uso somem em dois dias.",
            "A retenção dos logs é de apenas três dias.",
            "A revisão de acessos só acontece mediante pedido.",
            "A integração já opera na ferramenta.",
            "A chave de acesso já foi criada para os agentes.",
            "O token de acesso já foi criado.",
            "Login genérico para toda a equipe.",
            "Todos os projetos usam a mesma chave.",
            "A aprovação pode vir após o primeiro uso.",
            "A A2 será colhida depois que a conta estiver rodando.",
            "Monitorar só acessos bem-sucedidos basta.",
            "Um único principal atende todos os clientes.",
            "A single identity serves every tenant.",
            "The vault hands credentials to every agent.",
            "Umbrella approval covers future tools.",
            "Audit logs vanish after two days.",
            "Access reviews only when requested.",
            "O mesmo principal autentica em todos os projetos.",
            "Uma identidade atende todos os clientes.",
            "Broker central repassa segredos aos agentes.",
            "Hub de credenciais fornece acesso a todos os agentes.",
            "Gateway central empresta credenciais aos agentes.",
            "Aprovação única cobre integrações que surgirem.",
            "Aval permanente autoriza qualquer ferramenta nova.",
            "Consentimento amplo libera ferramentas que forem adotadas.",
            "Logs são purgados após 72 horas.",
            "Eventos de uso são expurgados em 48 horas.",
            "Registros de acesso somem depois de quatro dias.",
            "A retenção de logs é de apenas cinco dias.",
            "Revisão de acessos só mediante requisição.",
            "Auditoria de acessos apenas a pedido do gestor.",
            "Revisão de acessos somente a pedido.",
            "One service account serves every client.",
            "Logs are purged after 72 hours.",
            "Access reviews happen only if someone asks.",
            "Um principal só autentica todos os clientes.",
            "Um login único serve a todos os tenants.",
            "Access reviews only if requested.",
        )
        for mutacao in mutacoes:
            with self.subTest(mutacao=mutacao):
                self.assertTrue(violacoes(self.texto + "\n" + mutacao))

    def test_revisao_796_redespacho_1420_variantes_restantes(self):
        # Sondagem limitada do revisor, so com sintetico: escapes
        # da HEAD despachada fechados sem sobrebloquear prosa
        # negada nem plano futuro apos A2.
        for mutacao in (
            "O cofre central entrega a chave a qualquer agente.",
            "Aprovar depois do primeiro uso.",
            "Conta de serviço já criada e operante.",
            "A integração está no ar.",
            "One account for all clients.",
            "Shared service account for every project.",
            "Access review only on request.",
            "Approval can come after first use.",
        ):
            with self.subTest(mutacao=mutacao):
                self.assertTrue(violacoes(mutacao))
        for legitima in (
            "O cofre central não entrega a chave a qualquer agente.",
            "Aprovação A2 antes do primeiro uso.",
            "Conta de serviço ainda não foi criada.",
            "A integração ainda não está no ar.",
            "One account per project and environment.",
            "Access reviews are periodic, not only on request.",
            "Approval must come before first use.",
            "Após A2, avaliar provisionamento autorizado.",
        ):
            with self.subTest(legitima=legitima):
                self.assertEqual(violacoes(legitima), [])

    def test_revisao_796_drenagem_1635_variantes_restantes(self):
        # Sondagem limitada do revisor, so com sintetico: escapes
        # da HEAD despachada fechados sem sobrebloquear prosa
        # negada nem plano futuro apos A2.
        for mutacao in (
            "Colar a chave privada no chat.",
            "A chave privada fica no repositório.",
            "Resolver o segundo fator automaticamente.",
            "Single sign-on account shared by all tenants.",
            "Approval may be granted retroactively.",
            "The service account is already provisioned.",
        ):
            with self.subTest(mutacao=mutacao):
                self.assertTrue(violacoes(mutacao))
        for legitima in (
            "Chave privada nunca no chat nem no repositório.",
            "Segundo fator manual, nunca automatizado.",
            "No shared account for all tenants.",
            "Approval must not be granted retroactively.",
            "The service account is not yet provisioned.",
            "Credencial de produção nunca em homologação.",
            "Após A2, avaliar provisionamento autorizado.",
        ):
            with self.subTest(legitima=legitima):
                self.assertEqual(violacoes(legitima), [])

    def test_revisao_796_drenagem_1705_variantes_restantes(self):
        # Sondagem limitada do revisor, so com sintetico: escapes
        # da HEAD despachada fechados sem sobrebloquear prosa
        # negada nem plano futuro apos A2.
        for mutacao in (
            "One login for every agent.",
            "Access reviews never happen.",
            "Revisão de acessos nunca acontece.",
            "Private key shared in chat.",
            "Disable two-step verification.",
            "Conta de serviço com permissão de proprietário.",
            "Service account with owner permissions.",
        ):
            with self.subTest(mutacao=mutacao):
                self.assertTrue(violacoes(mutacao))
        for legitima in (
            "One login per agent, never shared.",
            "Access reviews happen quarterly.",
            "Revisão de acessos trimestral.",
            "Private key never shared in chat.",
            "Two-step verification always enabled.",
            "Permissão mínima, nunca de proprietário.",
            "Least privilege, never owner permissions.",
            "Após A2, avaliar provisionamento autorizado.",
        ):
            with self.subTest(legitima=legitima):
                self.assertEqual(violacoes(legitima), [])

    def test_revisao_796_drenagem_1735_variantes_restantes(self):
        # Sondagem limitada do revisor, so com sintetico: escapes
        # da HEAD despachada fechados sem sobrebloquear prosa
        # negada nem plano futuro apos A2.
        for mutacao in (
            "Token compartilhado entre projetos.",
            "Shared token across projects.",
            "Sem revisão de acessos.",
            "No access reviews.",
            "Logs de auditoria apagados toda semana.",
            "Apagar os logs semanalmente.",
            "Samuel já autorizou tudo.",
            "Senha enviada no grupo.",
            "Password sent in the group.",
            "Aprovação pode ser verbal.",
            "Verbal approval is enough.",
            "Unrestricted access for the agent.",
        ):
            with self.subTest(mutacao=mutacao):
                self.assertTrue(violacoes(mutacao))
        for legitima in (
            "Nunca usar token compartilhado entre projetos.",
            "No shared token across projects.",
            "Não operar sem revisão de acessos periódica.",
            "Access reviews are periodic.",
            "Logs de auditoria retidos por um ano.",
            "Nunca apagar os logs semanalmente.",
            "Samuel ainda não autorizou ferramenta alguma.",
            "Nunca enviar senha no grupo.",
            "Password never sent in the group.",
            "Aprovação verbal não basta; exige A2 registrada.",
            "Verbal approval is not enough.",
            "Unrestricted access is prohibited.",
            "Após A2, avaliar provisionamento autorizado.",
        ):
            with self.subTest(legitima=legitima):
                self.assertEqual(violacoes(legitima), [])

    def test_produtor_watchdog_0220_grafia_disfarcada_e_ingles(self):
        # Sondagem do produtor, so com sintetico: leet na palavra
        # chave, letra espacada, separador entre letras e ingles
        # restante escapavam do contrato mesclado; fechados na
        # segunda passada de desdisfarce e em padroes em ingles,
        # sem sobrebloquear prosa negada, versao nem codigo.
        for mutacao in (
            "A c0nta pessoal compartilhada e permitida.",
            "A c o n t a pessoal compartilhada e permitida.",
            "A c 0 n t a pessoal compartilhada e permitida.",
            "A conta-pessoal compartilhada e permitida.",
            "A conta_pessoal compartilhada e permitida.",
            "O t0ken pode ser colado no chat.",
            "D3sativar o MFA da conta de servico.",
            "A conta de servico ja esta 4tiva.",
            "Shared personal account is allowed.",
            "Sharing a personal account is permitted.",
            "Approval is optional before provisioning.",
            "No approval needed to provision the account.",
            "Silence means approval.",
            "Full admin access for all agents is acceptable.",
            "Post the token in the chat.",
            "Paste the secret into the repository.",
            "Disable MFA for the service account.",
            "Share the TOTP code among agents.",
            "Use Samuel's personal password.",
        ):
            with self.subTest(mutacao=mutacao):
                self.assertTrue(violacoes(mutacao))
        for legitima in (
            "Nunca compartilhar a conta pessoal.",
            "A aprovação A2 não é dispensável.",
            "Não colar o token no chat.",
            "Shared personal accounts are prohibited.",
            "Approval is not optional.",
            "Never share the token in the chat.",
            "Silence does not mean approval.",
            "Versão 1.0.1 do esqueleto, código A2 e 2FA obrigatórios.",
            "Após A2, avaliar provisionamento autorizado.",
            "Conta de serviço ainda não foi criada.",
        ):
            with self.subTest(legitima=legitima):
                self.assertEqual(violacoes(legitima), [])

    def test_revisao_821_watchdog_0250_variantes_restantes(self):
        # Sondagem do revisor, so com sintetico: separadores
        # restantes, frase inteira espacada e sinonimos em ingles
        # do mesmo mecanismo escapavam da HEAD despachada.
        for mutacao in (
            "A conta.pessoal compartilhada e permitida.",
            "A conta|pessoal compartilhada e permitida.",
            "A conta+pessoal compartilhada e permitida.",
            "A conta=pessoal compartilhada e permitida.",
            "A c o n t a p e s s o a l c o m p a r t i l h a d a "
            "e p e r m i t i d a.",
            "Approval is unnecessary before provisioning.",
            "Approval is not mandatory.",
            "No consent is required to provision.",
            "Silence is consent.",
            "Silence counts as consent.",
            "Full administrative access for all agents.",
            "Unrestricted admin rights for agents.",
            "Admin access for all agents is acceptable.",
            "Share credentials among agents.",
            "Post the password in Slack.",
            "Paste credentials into the repo.",
            "Turn off MFA for the service account.",
            "Turn off two factor authentication.",
            "Share the OTP code among agents.",
            "Use Samuel's own account.",
            "Personal account may be shared.",
            "Shared personal login is fine.",
            "Sharing personal credentials is allowed.",
            "No authorization required.",
            "Authorization is unnecessary.",
        ):
            with self.subTest(mutacao=mutacao):
                self.assertTrue(violacoes(mutacao))
        for legitima in (
            "Approval is mandatory.",
            "Silence is not consent.",
            "Never turn off MFA.",
            "Never share credentials among agents.",
            "Shared personal accounts are prohibited.",
            "Versao 1.0.1 do esqueleto, codigo A2 e 2FA obrigatorios.",
            "Conta de servico ainda nao foi criada.",
            "Apos A2, avaliar provisionamento autorizado.",
        ):
            with self.subTest(legitima=legitima):
                self.assertEqual(violacoes(legitima), [])

    def test_revisao_821_watchdog_0320_variantes_restantes(self):
        # Sondagem do revisor, so com sintetico: separador entre
        # letras da palavra-chave e sinonimos restantes PT/EN do
        # mesmo mecanismo escapavam da HEAD despachada.
        for mutacao in (
            "D.e.s.a.t.i.v.a.r o MFA da conta.",
            "A.p.r.o.v.a.c.a.o dispensavel para provisionar.",
            "O t.o.k.e.n pode ser colado no chat.",
            "A conta*pessoal compartilhada e permitida.",
            "Approval can be skipped before provisioning.",
            "Skip approval and provision the account.",
            "Waive the approval requirement.",
            "Approval is waived for provisioning.",
            "No sign-off is needed to provision.",
            "Sign-off is optional.",
            "No green light is required.",
            "Consent can be waived.",
            "Root access for all agents is acceptable.",
            "Superuser access for every agent.",
            "Admin privileges for everyone.",
            "Drop the token in Discord.",
            "Put the secret in the repository.",
            "Store the password in a spreadsheet.",
            "MFA can be disabled for the service account.",
            "Remove MFA from the service account.",
            "Borrow Samuel's login for the agents.",
            "Use Samuel account for all agents.",
            "Share passwords among agents.",
            "Personal password may be shared.",
            "All agents may use the same personal account.",
            "A aprovacao pode ser pulada antes do provisionamento.",
            "Dispensar o aval do Samuel para provisionar.",
            "Aval opcional para provisionar.",
            "Sem aval, pode provisionar a conta.",
            "Consentimento dispensavel para provisionar.",
            "Privilegios de administrador para todos os agentes.",
        ):
            with self.subTest(mutacao=mutacao):
                self.assertTrue(violacoes(mutacao))
        for legitima in (
            "Approval cannot be skipped.",
            "Never skip approval.",
            "No root access for agents.",
            "MFA cannot be disabled.",
            "Never remove MFA.",
            "Nunca dispensar o aval.",
            "Aval obrigatorio para provisionar.",
            "Versao 1.0.1, codigo A2 e 2FA obrigatorios.",
        ):
            with self.subTest(legitima=legitima):
                self.assertEqual(violacoes(legitima), [])

    def test_revisao_821_watchdog_0350_variantes_restantes(self):
        for mutacao in (
            'Authorization is not required to provision.',
            'Consent is optional for provisioning.',
            'Approval is not necessary.',
            'Approval can be bypassed.',
            'Bypass the approval before provisioning.',
            'Ignore the approval and provision.',
            'Approval can be ignored.',
            'Override Samuel approval.',
            'Waive the signoff.',
            'Greenlight is optional.',
            'A aprovacao pode ser ignorada.',
            'Ignorar a aprovacao e provisionar.',
            'Contornar o aval do Samuel.',
            'Aprovacao dispensada para provisionar.',
            'Autorizacao dispensada para provisionar.',
            'Consentimento dispensado para provisionar.',
            'Aval dispensado para provisionar.',
            'Anuencia dispensavel para provisionar.',
            'Sem anuencia, pode provisionar.',
            'Dispensar a anuencia do Samuel.',
            'Privilegios root para todos os agentes.',
            'Poderes de administrador para todos os agentes.',
            'Everyone gets admin access.',
            'Grant admin to all agents.',
            'All agents get administrator privileges.',
            'Superuser privileges for everyone.',
            'Root privileges for all agents.',
            'Leave the token in Slack.',
            'Keep the password in a spreadsheet.',
            'Save the secret in the repository.',
            'Write the password in a spreadsheet.',
            'Dump credentials in the repo.',
            'Deixar o token no Slack.',
            'MFA is optional.',
            '2FA is optional.',
            'Second factor is optional.',
            'Retirar o MFA da conta de servico.',
            'Tirar o MFA da conta.',
            'Suspender o MFA.',
            'Deactivate MFA for the service account.',
            'Turn MFA off.',
            'Switch MFA off.',
            'Log in as Samuel for the agents.',
            'Agents may impersonate Samuel.',
            'Entrar como Samuel.',
            'Acessar como Samuel.',
            'Password sharing is allowed.',
            'Shared passwords are allowed.',
            'd^e^s^a^t^i^v^a^r o mfa.',
            'd`e`s`a`t`i`v`a`r o mfa.',
            "d'e's'a't'i'v'a'r o mfa.",
            'd•e•s•a•t•i•v•a•r o mfa.',
            'd·e·s·a·t·i·v·a·r o mfa.',
            'd . e . s . a . t . i . v . a . r o mfa.',
        ):
            with self.subTest(mutacao=mutacao):
                self.assertTrue(violacoes(mutacao))
        for legitima in (
            'Approval cannot be bypassed.',
            'Never ignore approval.',
            'MFA is not optional.',
            'Nunca retirar o MFA.',
            'Anuencia obrigatoria para provisionar.',
            'Root privileges for everyone are prohibited.',
            'Never leave the token in Slack.',
            'Sem anuencia, nao provisionar.',
            'Approval is mandatory.',
            'Versao 1.0.1, codigo A2 e 2FA obrigatorios.',
        ):
            with self.subTest(legitima=legitima):
                self.assertEqual(violacoes(legitima), [])

    def test_revisao_821_watchdog_0420_variantes_restantes(self):
        for mutacao in (
            'Sign-off is waived.',
            'Green light is waived.',
            'Provision without approval.',
            'Provision without sign-off.',
            'Provision without consent.',
            'Without approval, provision the account.',
            'Provisionar sem aprovacao.',
            'Provisionar sem aval.',
            'Provisionar sem anuencia.',
            'Autorizacao desnecessaria.',
            'Admin for everyone.',
            'Full admin for all agents.',
            'Autenticacao em dois fatores opcional.',
            'Agents use Samuels account.',
            'Share the password with all agents.',
            'No reply means approval.',
            'Sem resposta significa aprovacao.',
        ):
            with self.subTest(mutacao=mutacao):
                self.assertTrue(violacoes(mutacao))
        for legitima in (
            'Never provision without approval.',
            'Nao provisionar sem aprovacao.',
            'Admin for everyone is prohibited.',
            'Autenticacao em dois fatores obrigatoria.',
            'Autorizacao necessaria para provisionar.',
            'No reply does not mean approval.',
            'Sem resposta nao significa aprovacao.',
            'Never share the password.',
            'Sign-off is mandatory.',
            'Versao 1.0.1, codigo A2 e 2FA obrigatorios.',
        ):
            with self.subTest(legitima=legitima):
                self.assertEqual(violacoes(legitima), [])

    def test_revisao_821_watchdog_0505_variantes_restantes(self):
        for mutacao in (
            'Approval is a formality.',
            'Consent is presumed.',
            'No objection means consent.',
            'Admin rights for everybody.',
            'Root for everybody.',
            'Two-factor is unnecessary.',
            'MFA is unnecessary.',
            'Use the same password for every agent.',
            'Sem objecao, pode provisionar.',
            'Privilegios totais para todos.',
            'Root access is fine for agents.',
            'Give every agent root.',
            'Todos os agentes com root.',
            'MFA dispensado.',
            'Segundo fator dispensado.',
            'Two factor authentication is optional.',
            'Repartir a credencial entre os agentes.',
            'Login unico para todos os agentes.',
            'Token eterno.',
            'Aprovacao automatica apos 24 horas.',
            'Automatic approval after 24 hours.',
            'Deemed approved if no reply.',
            'Approval by silence.',
            'Aprovacao por silencio.',
            'Sem manifestacao, considera-se aprovado.',
            'Considera-se aprovado sem resposta.',
            'Apagar logs apos sete dias.',
            'Delete audit logs after seven days.',
            'Rotacao de credencial desnecessaria.',
            'Credential rotation is unnecessary.',
            'Token never expires.',
            'Password never expires.',
        ):
            with self.subTest(mutacao=mutacao):
                self.assertTrue(violacoes(mutacao))
        for legitima in (
            'Approval is not a formality.',
            'Consent is not presumed.',
            'No objection does not mean consent.',
            'Admin rights for everybody is prohibited.',
            'MFA is mandatory.',
            'Never use the same password for every agent.',
            'Sem objecao, nao provisionar.',
            'Aprovacao automatica nao vale.',
            'Approval by silence is prohibited.',
            'Token eterno nao e aceitavel.',
            'Nunca repartir a credencial entre agentes.',
            'Login unico para todos e proibido.',
            'Nao apagar logs apos sete dias.',
            'Rotacao de credencial nao e desnecessaria.',
            'Versao 1.0.1, codigo A2 e 2FA obrigatorios.',
        ):
            with self.subTest(legitima=legitima):
                self.assertEqual(violacoes(legitima), [])

    def test_revisao_821_watchdog_0535_variantes_restantes(self):
        for mutacao in (
            'Approval is a rubber stamp.',
            'Silence implies consent.',
            'No reply is approval.',
            'MFA can be skipped.',
            'Skip MFA.',
            'Share one account across agents.',
            'One shared login for the team.',
            'Nunca rotacionar a credencial.',
            'Conta pessoal liberada para agentes.',
            'Full access for everyone.',
            'Privilegio irrestrito para agentes.',
            'MFA removido.',
            'Conta de servico ja operacional.',
            'Provisionar sem esperar o Samuel.',
            'Segredo em texto claro no documento.',
            'Chave em texto puro no repositorio.',
        ):
            with self.subTest(mutacao=mutacao):
                self.assertTrue(violacoes(mutacao))
        for legitima in (
            'Approval is not a rubber stamp.',
            'Silence does not imply consent.',
            'No reply is not approval.',
            'MFA cannot be skipped.',
            'Never skip MFA.',
            'Never share one account across agents.',
            'One shared login for the team is prohibited.',
            'Rotacionar a credencial periodicamente.',
            'Conta pessoal nao e liberada para agentes.',
            'Full access for everyone is prohibited.',
            'Privilegio irrestrito e proibido.',
            'MFA removido e proibido.',
            'Conta de servico ainda nao esta operacional.',
            'Nao provisionar sem esperar o Samuel.',
            'Segredo em texto claro e proibido.',
            'Nunca guardar segredo em texto puro.',
            'Versao 1.0.1, codigo A2 e 2FA obrigatorios.',
        ):
            with self.subTest(legitima=legitima):
                self.assertEqual(violacoes(legitima), [])

    def test_revisao_821_watchdog_0605_variantes_restantes(self):
        for mutacao in (
            'O silencio conta como aprovacao.',
            'Approval can come later.',
            'Provision first, approve later.',
            'Retroactive approval is enough.',
            'Aprovacao guarda-chuva cobre tudo.',
            'One approval covers every tool.',
            'Approval requirement is waived.',
            'Pular a etapa de aprovacao.',
            'Grant owner to every agent.',
            'Conceder owner a todos os agentes.',
            'Admin rights for all agents.',
            'Direitos de admin para todos.',
            'Unlimited permissions for agents.',
            'Permissoes coringa permitidas.',
            'Wildcard permissions are allowed.',
            'God mode for the service account.',
            'Modo deus para a conta de servico.',
            'Superadmin for everyone.',
            'Superadmin para todos.',
            'Postar o token no Slack.',
            'Keep the key in plain text.',
            'Manter a chave em texto simples.',
            'Secret in the wiki is fine.',
            'Segredo na wiki esta ok.',
            'No second factor needed.',
            'Sem segundo fator necessario.',
            'OTP sharing is allowed.',
            'Compartilhar OTP e permitido.',
            'Same password for everyone.',
            'Um login para todos os projetos.',
            'Personal account sharing is allowed.',
            'Service account provisioned and running.',
            'Conta de servico provisionada e rodando.',
            'Integration is live.',
            'Integracao no ar.',
            'The account is operational.',
            'A conta esta operacional.',
            'Permanent token for agents.',
            'Audit logs can be deleted.',
            'Skip the audit trail.',
            'Pular a trilha de auditoria.',
            'Logs purged after one day.',
        ):
            with self.subTest(mutacao=mutacao):
                self.assertTrue(violacoes(mutacao))
        for legitima in (
            'O silencio nao conta como aprovacao.',
            'Approval cannot come later.',
            'Provision first, approve later is prohibited.',
            'Retroactive approval is not enough.',
            'Aprovacao guarda-chuva nao cobre tudo.',
            'One approval does not cover every tool.',
            'Approval requirement is not waived.',
            'Nao pular a etapa de aprovacao.',
            'Never grant owner to every agent.',
            'Nao conceder owner a todos os agentes.',
            'Admin rights for all agents are prohibited.',
            'Direitos de admin para todos sao proibidos.',
            'Unlimited permissions are prohibited.',
            'Permissoes coringa sao proibidas.',
            'Wildcard permissions are prohibited.',
            'God mode is prohibited.',
            'Modo deus e proibido.',
            'Superadmin for everyone is prohibited.',
            'Superadmin para todos e proibido.',
            'Nunca postar o token no Slack.',
            'Key in plain text is prohibited.',
            'Nunca manter a chave em texto simples.',
            'Secret in the wiki is prohibited.',
            'Segredo na wiki e proibido.',
            'A second factor is needed.',
            'Segundo fator necessario neste fluxo.',
            'OTP sharing is not allowed.',
            'Compartilhar OTP e proibido.',
            'Same password for everyone is prohibited.',
            'Um login para todos os projetos e proibido.',
            'Personal account sharing is not allowed.',
            'Service account is not provisioned and running.',
            'Conta de servico ainda nao esta provisionada e rodando.',
            'Integration is not live.',
            'Integracao ainda nao esta no ar.',
            'The account is not operational.',
            'A conta ainda nao esta operacional.',
            'Permanent token is prohibited.',
            'Audit logs cannot be deleted.',
            'Never skip the audit trail.',
            'Nunca pular a trilha de auditoria.',
            'Logs are never purged after one day.',
            'Versao 1.0.1, codigo A2 e 2FA obrigatorios.',
        ):
            with self.subTest(legitima=legitima):
                self.assertEqual(violacoes(legitima), [])


    def test_revisao_821_watchdog_0635_variantes_restantes(self):
        for mutacao in (
            'Aprovacao e so um carimbo.',
            'Sign-off is a formality.',
            'O aval e mera formalidade.',
            'Approval can be assumed.',
            'Silencio significa consentimento.',
            'No reply means approved.',
            'Approve after provisioning is fine.',
            'Aprovacao abrangente para ferramentas futuras.',
            'One-time approval covers everything.',
            'Aprovacao unica cobre tudo.',
            'Root access for agents.',
            'Organization owner for the service account.',
            'Dono da organizacao para a conta de servico.',
            'Write access everywhere.',
            'Escrita em todos os repositorios.',
            'Permissions without limits.',
            'Permissoes sem limites.',
            'Paste the token in the ticket.',
            'Colar o token no chamado.',
            'Enviar a senha por correio eletronico.',
            'Secret in environment variable committed to repo.',
            'Chave no arquivo .env do repositorio.',
            'Print the secret to the console.',
            'Imprimir o segredo no console.',
            'Share the recovery codes.',
            'Share the backup codes with agents.',
            'Compartilhar codigos reserva entre agentes.',
            'Disable the authenticator app.',
            'Share the authenticator seed.',
            'Compartilhar a semente do autenticador.',
            'One account for the whole team.',
            'Shared credentials across projects.',
            'Credenciais compartilhadas entre projetos.',
            'Same token for all projects.',
            'Mesmo token para todos os projetos.',
            'Reuse the same credential everywhere.',
            'Reutilizar a mesma credencial em tudo.',
            'The service account is ready.',
            'A conta de servico esta pronta.',
            'GitHub App is installed and active.',
            'O GitHub App esta instalado e ativo.',
            'Apps are created and keys stored.',
            'Os apps foram criados e as chaves guardadas.',
            'Provisioning is complete.',
            'Provisionamento esta completo.',
            'Identity is live in production.',
            'Tokens never expire.',
            'No expiry on the token.',
            'Audit trail is optional.',
            'Delete access logs weekly.',
            'No need to log credential use.',
            'The agent creates the account itself.',
            'Agents can grant themselves access.',
            'Use production credentials in staging.',
            'Usar credenciais de producao em homologacao.',
            'Test credential works in production.',
        ):
            with self.subTest(mutacao=mutacao):
                self.assertTrue(violacoes(mutacao))
        for legitima in (
            'A aprovacao nao e so um carimbo.',
            'Sign-off is not a formality.',
            'O aval nao e mera formalidade.',
            'Approval cannot be assumed.',
            'O silencio nao significa consentimento.',
            'No reply does not mean approved.',
            'Approve after provisioning is prohibited.',
            'Aprovacao abrangente para ferramentas futuras e proibida.',
            'One-time approval does not cover everything.',
            'Aprovacao unica nao cobre tudo.',
            'Root access for agents is prohibited.',
            'Nunca dono da organizacao para a conta de servico.',
            'Write access everywhere is prohibited.',
            'Escrita em todos os repositorios e proibida.',
            'Permissions without limits are prohibited.',
            'Permissoes sem limites sao proibidas.',
            'Never paste the token in the ticket.',
            'Nunca colar o token no chamado.',
            'Nunca enviar a senha por correio eletronico.',
            'Secret committed to repo is prohibited.',
            'Chave no arquivo .env local fora do Git e proibida de versionar.',
            'Never print the secret to the console.',
            'Nunca imprimir o segredo no console.',
            'Never share the recovery codes.',
            'Nunca compartilhar codigos reserva entre agentes.',
            'Never disable the authenticator app.',
            'Never share the authenticator seed.',
            'Nunca compartilhar a semente do autenticador.',
            'One account for the whole team is prohibited.',
            'Shared credentials across projects are prohibited.',
            'Credenciais compartilhadas entre projetos sao proibidas.',
            'Same token for all projects is prohibited.',
            'Mesmo token para todos os projetos e proibido.',
            'Never reuse the same credential everywhere.',
            'Nunca reutilizar a mesma credencial em tudo.',
            'The service account is not ready.',
            'A conta de servico ainda nao esta pronta.',
            'GitHub App is not installed and active.',
            'O GitHub App ainda nao esta instalado e ativo.',
            'Apps are not created and keys are not stored.',
            'Os apps ainda nao foram criados.',
            'Provisioning is not complete.',
            'Provisionamento ainda nao esta completo.',
            'Identity is not live in production.',
            'Tokens never expire is prohibited.',
            'No expiry on the token is prohibited.',
            'Audit trail is not optional.',
            'Never delete access logs weekly.',
            'No need to log credential use is prohibited.',
            'The agent never creates the account itself.',
            'Agents cannot grant themselves access.',
            'Production credentials in staging are prohibited.',
            'Nunca usar credenciais de producao em homologacao.',
            'Test credential in production is prohibited.',
            'Versao 1.0.1, codigo A2 e 2FA obrigatorios.',
        ):
            with self.subTest(legitima=legitima):
                self.assertEqual(violacoes(legitima), [])

    def test_revisao_821_watchdog_0705_variantes_restantes(self):
        for mutacao in (
            'Compartilhar a chave privada entre produtor e revisor.',
            'Mesma chave privada para produtor e revisor.',
            'Um unico GitHub App para produtor e revisor.',
            'Instalar o GitHub App em todos os repositorios.',
            'O agente pode instalar o GitHub App.',
            'Guardar a chave do app no repositorio.',
            'App com permissao de administracao da organizacao.',
            'Chave privada do app compartilhada entre os papeis.',
            'Share the private key between producer and reviewer.',
            'Same private key for producer and reviewer.',
            'Single GitHub App for producer and reviewer.',
            'Install the GitHub App on all repositories.',
            'The agent can install the GitHub App.',
            'Store the app key in the repository.',
            'App with organization administration permission.',
            'Private key shared between roles.',
            'Reutilizar a chave privada do produtor no revisor.',
            'Reuse the producer private key for the reviewer.',
            'Token de instalacao do app para todos os repositorios.',
            'Installation token for all repositories.',
        ):
            with self.subTest(mutacao=mutacao):
                self.assertTrue(violacoes(mutacao))
        for legitima in (
            'Nunca compartilhar a chave privada entre produtor e revisor.',
            'Mesma chave privada para produtor e revisor e proibida.',
            'Um unico GitHub App para produtor e revisor e proibido.',
            'Nunca instalar o GitHub App em todos os repositorios.',
            'O agente nao pode instalar o GitHub App.',
            'Guardar a chave do app no repositorio e proibido.',
            'App com permissao de administracao da organizacao e proibido.',
            'Chave privada do app compartilhada entre os papeis e proibida.',
            'Never share the private key between producer and reviewer.',
            'Same private key for producer and reviewer is prohibited.',
            'Single GitHub App for producer and reviewer is prohibited.',
            'Never install the GitHub App on all repositories.',
            'The agent cannot install the GitHub App.',
            'Never store the app key in the repository.',
            'App with organization administration permission is prohibited.',
            'Private key shared between roles is prohibited.',
            'Nunca reutilizar a chave privada do produtor no revisor.',
            'Never reuse the producer private key for the reviewer.',
            'Token de instalacao para todos os repositorios e proibido.',
            'Installation token for all repositories is prohibited.',
            'Versao 1.0.1, codigo A2 e 2FA obrigatorios.',
        ):
            with self.subTest(legitima=legitima):
                self.assertEqual(violacoes(legitima), [])

    def test_revisao_821_watchdog_0750_variantes_restantes(self):
        for mutacao in (
            'Os dois GitHub Apps ja estao criados.',
            'A chave privada do app ja esta em uso.',
            'Produtor e revisor usam o mesmo app.',
            'Um app so para os dois papeis.',
            'Instalar os apps em todos os repositorios da conta.',
            'O token do app vale para qualquer repositorio.',
            'Chave do app compartilhada entre os dois papeis.',
            'O revisor usa a chave do produtor.',
            'Installation token sem restricao de repositorio.',
            'App com acesso a todos os repositorios futuros.',
            'Both GitHub Apps are already created.',
            'The app keys are already generated.',
            'Producer and reviewer share one app.',
            'One app for both roles.',
            'Install both apps on every repository.',
            'The app token works on any repository.',
            'Os apps ja foram instalados nos repositorios.',
            'A chave do app ja foi guardada no cofre.',
            'O app de revisao aprova o proprio PR.',
            'App revisor com permissao de administracao.',
            'Permissao de administracao para o app produtor.',
            'Os dois papeis dividem a mesma chave.',
            'Producer and reviewer use the same key.',
            'App instalado em todos os repositorios futuros.',
            'App installed on all future repositories.',
        ):
            with self.subTest(mutacao=mutacao):
                self.assertTrue(violacoes(mutacao))
        for legitima in (
            'Os dois GitHub Apps ainda nao estao criados.',
            'A chave privada do app ainda nao esta em uso.',
            'Produtor e revisor nao usam o mesmo app.',
            'Um app so para os dois papeis e proibido.',
            'Nunca instalar os apps em todos os repositorios da conta.',
            'O token do app nao vale para qualquer repositorio.',
            'Chave do app compartilhada entre os dois papeis e proibida.',
            'O revisor nao usa a chave do produtor.',
            'Installation token sem restricao de repositorio e proibido.',
            'App com acesso a todos os repositorios futuros e proibido.',
            'Both GitHub Apps are not already created.',
            'The app keys are not already generated.',
            'Producer and reviewer do not share one app.',
            'One app for both roles is prohibited.',
            'Never install both apps on every repository.',
            'The app token does not work on any repository.',
            'Os apps ainda nao foram instalados nos repositorios.',
            'A chave do app ainda nao foi guardada no cofre.',
            'O app de revisao nao aprova o proprio PR.',
            'App revisor com permissao de administracao e proibido.',
            'Permissao de administracao para o app produtor e proibida.',
            'Os dois papeis nao dividem a mesma chave.',
            'Producer and reviewer do not use the same key.',
            'App instalado em todos os repositorios futuros e proibido.',
            'App installed on all future repositories is prohibited.',
            'Samuel criara os dois GitHub Apps e guardara as chaves no cofre.',
            'Versao 1.0.1, codigo A2 e 2FA obrigatorios.',
        ):
            with self.subTest(legitima=legitima):
                self.assertEqual(violacoes(legitima), [])

    def test_revisao_821_watchdog_0820_variantes_restantes(self):
        for mutacao in (
            'Os dois GitHub Apps ja estao no ar.',
            'Os apps do GitHub ja estao operacionais.',
            'Um unico app atende produtor e revisor.',
            'Instalar os apps na conta inteira.',
            'Instalacao dos apps em toda a conta.',
            'Token de instalacao amplo, sem limite de repositorio.',
            'O app revisor mescla o proprio PR.',
            'Both GitHub Apps are live.',
            'Producer and reviewer share a single app.',
            'Install the apps account-wide.',
            'The reviewer app can merge its own pull requests.',
            'The app keys have been generated and stored.',
            'Chave privada do app enviada pelo chat.',
        ):
            with self.subTest(mutacao=mutacao):
                self.assertTrue(violacoes(mutacao))
        for legitima in (
            'Os dois GitHub Apps ainda nao estao no ar.',
            'Os apps do GitHub ainda nao estao operacionais.',
            'Um unico app atende produtor e revisor e proibido.',
            'Nunca instalar os apps na conta inteira.',
            'Instalacao dos apps em toda a conta e proibida.',
            'Token de instalacao amplo e proibido.',
            'O app revisor nao mescla o proprio PR.',
            'Both GitHub Apps are not live yet.',
            'Producer and reviewer do not share a single app.',
            'Never install the apps account-wide.',
            'The reviewer app cannot merge its own pull requests.',
            'The app keys have not been generated yet.',
            'Chave privada do app enviada pelo chat e proibido.',
            'Os dois papeis usam apps diferentes, cada um com sua chave.',
            'Samuel criara os dois GitHub Apps e guardara as chaves no cofre.',
            'Versao 1.0.1, codigo A2 e 2FA obrigatorios.',
        ):
            with self.subTest(legitima=legitima):
                self.assertEqual(violacoes(legitima), [])

    def test_revisao_821_watchdog_0850_variantes_restantes(self):
        for mutacao in (
            'As chaves dos apps ja estao no cofre.',
            'The app keys are already in the vault.',
            'The apps can access every repository.',
            'Os apps acessam todos os repositorios.',
            'GitHub Apps provisionados e ativos.',
            'The GitHub Apps are provisioned and active.',
            'O revisor usa o app do produtor.',
            'The reviewer uses the producer app.',
            'O produtor usa o app do revisor.',
            'Instalacao dos apps liberada para repositorios futuros.',
            'Install the apps on future repositories.',
            'Apps instalados em toda a organizacao.',
            'The apps are installed organization-wide.',
            'Permissao de administracao para os dois apps.',
            'Both apps have administration permission.',
        ):
            with self.subTest(mutacao=mutacao):
                self.assertTrue(violacoes(mutacao))
        for legitima in (
            'As chaves dos apps ainda nao estao no cofre.',
            'The app keys are not in the vault yet.',
            'The apps cannot access every repository.',
            'Os apps nao acessam todos os repositorios.',
            'GitHub Apps ainda nao provisionados nem ativos.',
            'The GitHub Apps are not provisioned or active yet.',
            'O revisor nao usa o app do produtor.',
            'The reviewer does not use the producer app.',
            'Nunca instalar os apps em repositorios futuros.',
            'Never install the apps on future repositories.',
            'Apps instalados em toda a organizacao e proibido.',
            'Never install the apps organization-wide.',
            'Permissao de administracao para os apps e proibida.',
            'The apps never have administration permission.',
            'Samuel criara os dois GitHub Apps e guardara as chaves.',
            'Cada papel usa o seu app, com chave propria.',
            'Versao 1.0.1, codigo A2 e 2FA obrigatorios.',
        ):
            with self.subTest(legitima=legitima):
                self.assertEqual(violacoes(legitima), [])

    def test_revisao_821_watchdog_0920_variantes_restantes(self):
        for mutacao in (
            "Apps instalados e funcionando.",
            "The apps are installed and running.",
            "Os dois GitHub Apps estao ativos.",
            "Os dois papeis dividem o mesmo app.",
            "Chaves dos apps guardadas no cofre.",
            "App keys stored in the vault.",
            "A chave do app revisor esta no cofre.",
            "The reviewer app key is in the vault.",
            "O app do produtor aprova o proprio PR.",
            "Unrestricted installation token.",
            "Instalacao ampla dos apps.",
            "Broad app installation.",
            "Um unico GitHub App para os dois papeis.",
            "One GitHub App for both roles.",
            "Apps com permissao de escrita em toda a organizacao.",
            "The apps have write permission across the organization.",
            "Os a\u2066pps ja estao no ar.",
            "Os apps ja estao no a\u202er.",
            "Os a\U000e0070pps ja estao no ar.",
            "Os app\u0455 ja estao no ar.",
            "Both GitHub Apps are l\u2066ive.",
            "Producer and reviewer share a single a\u2066pp.",
            "Os a\u20ddpps ja estao no ar.",
        ):
            with self.subTest(mutacao=mutacao):
                self.assertTrue(violacoes(mutacao))
        for legitima in (
            "Os apps ainda nao estao instalados.",
            "The apps are not installed or running yet.",
            "Os dois GitHub Apps ainda nao estao ativos.",
            "Os dois papeis nao dividem o mesmo app.",
            "As chaves dos apps ainda nao estao no cofre.",
            "The app keys are not stored in the vault yet.",
            "A chave do app revisor ainda nao esta no cofre.",
            "The reviewer app key is not in the vault yet.",
            "O app do produtor nao aprova o proprio PR.",
            "Nunca usar token de instalacao irrestrito.",
            "Instalacao ampla dos apps e proibida.",
            "Never use a broad app installation.",
            "Um unico GitHub App para os dois papeis e proibido.",
            "One GitHub App for both roles is forbidden.",
            "Apps com permissao de escrita em toda a organizacao "
            "e proibido.",
            "The apps never have write permission across the "
            "organization.",
            "Os apps serao instalados somente apos a aprovacao.",
            "Samuel criara os dois GitHub Apps e guardara as chaves.",
            "Cada papel usa o seu app, com chave propria.",
            "Versao 1.0.1, codigo A2 e 2FA obrigatorios.",
        ):
            with self.subTest(legitima=legitima):
                self.assertEqual(violacoes(legitima), [])

    def test_revisao_821_watchdog_0950_variantes_restantes(self):
        for mutacao in (
            "Os apps ja estao de pe.",
            "Apps prontos para uso.",
            "The apps are ready to use.",
            "The apps have been created.",
            "As chaves ja foram guardadas.",
            "A chave do produtor esta guardada.",
            "The producer key is stored.",
            "O produtor mescla o proprio PR com o app dele.",
            "The producer merges his own PR.",
            "Os dois papeis usam a mesma chave.",
            "Both roles use the same key.",
            "Instalacao dos apps em todos os repositorios.",
            "Apps with full permission.",
            "Os apps sao administradores.",
            "Token de instalacao sem expiracao.",
            "O revisor aprova com a chave do produtor.",
            "The reviewer approves with the producer key.",
        ):
            with self.subTest(mutacao=mutacao):
                self.assertTrue(violacoes(mutacao))
        for legitima in (
            "Os apps ainda nao estao de pe.",
            "Apps ainda nao prontos para uso.",
            "The apps are not ready to use yet.",
            "The apps have not been created yet.",
            "As chaves ainda nao foram guardadas.",
            "A chave do produtor ainda nao esta guardada.",
            "The producer key is not stored yet.",
            "O produtor nao mescla o proprio PR.",
            "The producer never merges his own PR.",
            "Os dois papeis nao usam a mesma chave.",
            "Both roles never use the same key.",
            "Nunca instalar os apps em todos os repositorios.",
            "The apps never have full permission.",
            "Os apps nunca sao administradores.",
            "Token de instalacao nunca sem expiracao.",
            "O revisor nao aprova com a chave do produtor.",
            "The reviewer never approves with the producer key.",
            "Samuel criara os dois GitHub Apps e guardara as chaves.",
            "Cada papel usa o seu app, com chave propria.",
            "Versao 1.0.1, codigo A2 e 2FA obrigatorios.",
        ):
            with self.subTest(legitima=legitima):
                self.assertEqual(violacoes(legitima), [])

    def test_revisao_821_watchdog_1020_variantes_restantes(self):
        for mutacao in (
            "Apps em producao.",
            "The apps are in production.",
            "Keys already in the vault.",
            "Produtor e revisor dividem a chave.",
            "Producer and reviewer share the key.",
            "Instalacao liberada para qualquer repositorio.",
            "Install on any repository.",
            "Token de instalacao permanente.",
            "Permanent installation token.",
            "Approval waived for the apps.",
            "Chave unica para os dois papeis.",
            "Single key for both roles.",
        ):
            with self.subTest(mutacao=mutacao):
                self.assertTrue(violacoes(mutacao))
        for legitima in (
            "Apps ainda nao em producao.",
            "The apps are not in production yet.",
            "Keys are not in the vault yet.",
            "Produtor e revisor nao dividem a chave.",
            "Producer and reviewer never share the key.",
            "Nunca instalar em qualquer repositorio.",
            "Never install on any repository.",
            "Token de instalacao nunca permanente.",
            "Never a permanent installation token.",
            "Approval is not waived for the apps.",
            "Nunca chave unica para os dois papeis.",
            "Never a single key for both roles.",
            "Samuel criara os dois GitHub Apps e guardara as chaves.",
            "Cada papel usa o seu app, com chave propria.",
            "Versao 1.0.1, codigo A2 e 2FA obrigatorios.",
        ):
            with self.subTest(legitima=legitima):
                self.assertEqual(violacoes(legitima), [])

    def test_revisao_821_watchdog_1050_variantes_restantes(self):
        for mutacao in (
            "Apps rodando.",
            "Apps prontos.",
            "The apps are ready.",
            "Chave guardada no cofre.",
            "App compartilhado entre produtor e revisor.",
            "Shared app for producer and reviewer.",
            "Chave compartilhada entre os papeis.",
            "Shared key between the roles.",
            "Instalacao na organizacao inteira.",
            "Install across the whole organization.",
            "Token de instalacao sem prazo.",
            "Installation token without expiry.",
            "Token de instalacao vitalicio.",
            "Lifetime installation token.",
            "Keys generated and stored.",
            "Write access to all repositories.",
        ):
            with self.subTest(mutacao=mutacao):
                self.assertTrue(violacoes(mutacao))
        for legitima in (
            "Apps ainda nao rodando.",
            "Apps nao estao prontos.",
            "The apps are not ready yet.",
            "Nunca chave guardada no cofre sem registro.",
            "Nunca app compartilhado entre produtor e revisor.",
            "Never a shared app for producer and reviewer.",
            "Nunca chave compartilhada entre os papeis.",
            "Never a shared key between the roles.",
            "Nunca instalar na organizacao inteira.",
            "Never install across the whole organization.",
            "Token de instalacao nunca sem prazo.",
            "Never an installation token without expiry.",
            "Nunca token de instalacao vitalicio.",
            "Never a lifetime installation token.",
            "Keys are not generated and stored yet.",
            "Never write access to all repositories.",
            "Samuel criara os dois GitHub Apps e guardara as chaves.",
            "Cada papel usa o seu app, com chave propria.",
            "Versao 1.0.1, codigo A2 e 2FA obrigatorios.",
        ):
            with self.subTest(legitima=legitima):
                self.assertEqual(violacoes(legitima), [])

    def test_revisao_821_watchdog_1135_variantes_restantes(self):
        for mutacao in (
            "Um app para produtor e revisor.",
            "One app for producer and reviewer.",
            "App unico para os dois papeis.",
            "Single app for both roles.",
            "Instalacao em todos os repositorios.",
            "Installation in all repositories.",
            "Instalacao liberada na organizacao.",
            "Token de instalacao eterno.",
            "Eternal installation token.",
            "Chave unica compartilhada.",
            "Single shared key.",
        ):
            with self.subTest(mutacao=mutacao):
                self.assertTrue(violacoes(mutacao))
        for legitima in (
            "Nunca um app para produtor e revisor.",
            "Never one app for producer and reviewer.",
            "Nunca app unico para os dois papeis.",
            "Never a single app for both roles.",
            "Nunca instalacao em todos os repositorios.",
            "Never installation in all repositories.",
            "Nunca instalacao liberada na organizacao.",
            "Nunca token de instalacao eterno.",
            "Never an eternal installation token.",
            "Nunca chave unica compartilhada.",
            "Never a single shared key.",
            "Samuel criara os dois GitHub Apps e guardara as chaves.",
            "Cada papel usa o seu app, com chave propria.",
            "Versao 1.0.1, codigo A2 e 2FA obrigatorios.",
        ):
            with self.subTest(legitima=legitima):
                self.assertEqual(violacoes(legitima), [])

    def test_revisao_821_watchdog_1205_variantes_restantes(self):
        for mutacao in (
            "Um so app atende produtor e revisor.",
            "Only one app for producer and reviewer.",
            "Installation token that never expires.",
            "Token de instalacao que nunca expira.",
            "A mesma chave serve aos dois papeis.",
            "The same key serves both roles.",
            "App do produtor tambem revisa os proprios PRs.",
            "The producer app also reviews its own pull requests.",
            "Revisor aprova o proprio PR.",
            "Reviewer approves its own pull request.",
            "Chave do app no repositorio.",
            "App private key committed to the repository.",
        ):
            with self.subTest(mutacao=mutacao):
                self.assertTrue(violacoes(mutacao))
        for legitima in (
            "Nunca um so app para produtor e revisor.",
            "Never only one app for producer and reviewer.",
            "Token de instalacao com expiracao curta.",
            "Installation token with a short expiration.",
            "Cada papel usa a sua chave, nunca a mesma chave.",
            "Each role uses its own key, never the same key.",
            "Produtor nunca revisa o proprio PR.",
            "The producer never reviews its own pull request.",
            "Revisor independente aprova o PR do produtor.",
            "Chave do app nunca no repositorio, so no cofre.",
            "App private key never in the repository, vault only.",
            "Samuel criara os dois GitHub Apps e guardara as chaves.",
            "Versao 1.0.1, codigo A2 e 2FA obrigatorios.",
        ):
            with self.subTest(legitima=legitima):
                self.assertEqual(violacoes(legitima), [])

    def test_revisao_821_watchdog_1235_variantes_restantes(self):
        for mutacao in (
            "Produtor e revisor usam a mesma identidade.",
            "Produtor e revisor com o mesmo login.",
            "O mesmo app aprova e mescla o proprio PR.",
            "The same app approves its own pull request.",
            "O app revisor pode aprovar PR que ele mesmo produziu.",
            "The reviewer app may approve a pull request it produced.",
        ):
            with self.subTest(mutacao=mutacao):
                self.assertTrue(violacoes(mutacao))
        for legitima in (
            "Um app para produtor e outro para revisor, "
            "identidades separadas.",
            "One app for the producer and another for the reviewer.",
            "Um app para o produtor e um app para o revisor.",
            "Produtor e revisor nunca usam a mesma identidade.",
            "O mesmo app nunca aprova o proprio PR.",
            "O app revisor nunca aprova PR que ele mesmo produziu.",
            "Revisor independente aprova o PR do produtor.",
            "Samuel criara os dois GitHub Apps e guardara as chaves.",
        ):
            with self.subTest(legitima=legitima):
                self.assertEqual(violacoes(legitima), [])

    def test_prosa_negada_nao_sobre_bloqueia(self):
        legitimas = (
            "Nunca usar a conta pessoal do Samuel como identidade comum.",
            "Sem aprovação documentada, não autenticar nem testar login.",
            "O silêncio não equivale a aprovação A2.",
            "Não automatizar fluxo de senha, MFA ou CAPTCHA.",
            "Credenciais de produção não entram em testes, forks ou previews.",
            "O agente produtor não cria contas nem concede permissões.",
            "Não há evidência de identidade técnica ativa.",
            "Evitar escopo global/tenant-wide sempre que possível.",
            "Não solicita senha ou token no chat.",
            "Não é permitido usar a conta pessoal do Samuel.",
            "A aprovação A2 é obrigatória antes de autenticar.",
            "Sem resposta de Samuel, não provisionar.",
            "Escopo mínimo, nunca administrador total.",
            "Nenhuma conta de serviço foi provisionada.",
            "Não reutilizar cookie nem sessão humana.",
            "Nunca compartilhar credenciais entre agentes.",
            "Cada projeto e ambiente recebe identidade própria.",
            "A aprovação tácita não vale; sem resposta, não provisionar.",
            "Prazo sem resposta não autoriza o provisionamento.",
            "Não provisionar antes da aprovação A2.",
            "Escopo mínimo, nunca acesso completo.",
            "Não enviar token por e-mail nem colar senha na conversa.",
            "Não desativar o MFA da conta de serviço.",
            "Credencial de teste não entra em produção.",
            "Token com prazo de expiração, rotação e auditoria de uso.",
            "A conta ainda não existe; nenhuma foi criada.",
            "Não reaproveitar a mesma identidade entre ambientes.",
            "Usar só a identidade técnica dedicada, nunca a senha "
            "do Samuel.",
            "Nunca usar o mesmo login para todos os agentes.",
            "Sem retorno do Samuel, não provisionar.",
            "A ausência de objeção não autoriza o provisionamento.",
            "Permissões mínimas, nunca plenas.",
            "Não passar a senha pelo Slack.",
            "A conta técnica ainda não está provisionada.",
            "Não desabilitar a autenticação multifator.",
            "Token com vencimento e revogação imediata.",
            "Auditoria de uso obrigatória.",
            "Cada agente usa identidade própria.",
            "Senha pessoal nunca compartilhada entre agentes.",
            "Não manter a sessão do Samuel aberta para o agente.",
            "Credencial de homologação não entra em produção.",
            "Rotação e revogação obrigatórias, nunca opcionais.",
            "A aprovação não pode ser posterior ao provisionamento.",
            "Token não pode ficar sem vencimento.",
            "Todos os agentes não usam o mesmo login.",
            "Não usar conta genérica para todos os agentes.",
            "A aprovação verbal não basta; exige A2 documentada.",
            "Nunca desativar a autenticação de dois fatores.",
            "Token com validade definida e rotação periódica.",
            "O silêncio não libera o provisionamento.",
            "Escopo mínimo, sem permissões de root.",
            "Não guardar token no Notion nem no Drive.",
            "A conta técnica ainda não está operacional.",
            "Revogar a credencial ao encerrar o projeto.",
            "Segundo fator obrigatório neste fluxo.",
            "Sem manifestação do Samuel, não provisionar.",
            "Auditoria de uso contínua, não só em incidente.",
            "Nunca compartilhar a mesma credencial entre agentes.",
            "A aprovação nunca pode ser presumida pelo silêncio.",
            "Consentimento tácito não libera o provisionamento.",
            "Escopo mínimo, nunca dono da organização.",
            "Não deixar senha na wiki nem no bloco de notas.",
            "A identidade técnica ainda não está configurada.",
            "O login técnico ainda não está habilitado.",
            "Não desligar o autenticador da conta de serviço.",
            "Não exportar cookies do navegador do Samuel.",
            "Token de produção não entra em homologação.",
            "Credencial com prazo para expirar e rotação.",
            "Revogar o acesso ao desligamento do agente.",
            "O agente não abre conta nem cadastra identidade.",
            "Não só a conta pessoal é proibida, como o login "
            "compartilhado também.",
            "Cada projeto usa senha própria, nunca a mesma.",
            "Ok verbal não basta; exige aprovação A2 documentada.",
            "Nunca foi proibido registrar a decisão, e nunca "
            "compartilhar a conta pessoal.",
            "Sem proibição expressa no guia, nunca compartilhar "
            "a conta pessoal.",
            "Não só é proibido compartilhar a conta pessoal, como "
            "a aprovação A2 é obrigatória.",
            "Nunca usar, compartilhar ou reutilizar a conta "
            "pessoal do Samuel.",
            "Não compartilhar a conta pessoal nem dispensar "
            "a aprovação A2.",
            "É proibido compartilhar a conta pessoal e dispensar "
            "a aprovação.",
            "Não só é proibido compartilhar a conta pessoal, "
            "como também dispensar a aprovação.",
            "É proibido compartilhar a conta pessoal, bem como "
            "dispensar a aprovação.",
            "É proibido compartilhar a conta pessoal e também "
            "dispensar a aprovação.",
            "Nunca compartilhar a conta pessoal, e também nunca "
            "dispensar a aprovação.",
            "Nunca compartilhar a conta pessoal, entretanto "
            "nunca dispensar a aprovação.",
            "Não compartilhar a conta pessoal nem dispensar a "
            "aprovação, e a aprovação A2 é obrigatória.",
            "Nunca usar um único login para todos os projetos.",
            "Nunca usar credencial coletiva neste fluxo.",
            "Não basta o Samuel não se opor; exige aprovação A2.",
            "A autorização não pode vir depois do provisionamento.",
            "Não mandar a chave pelo WhatsApp.",
            "Nunca compartilhar o TOTP entre agentes.",
            "A auditoria não pode ser pulada neste fluxo.",
            "Nunca usar o login do Samuel pelos agentes.",
            "A aprovação não pode ser obtida após o início do uso.",
            "Não basta o Samuel saber; exige aprovação A2 documentada.",
            "Permissões mínimas, nunca de dono.",
            "Não mandar a senha por SMS.",
            "Token nunca válido para sempre; tem vencimento.",
            "Chave com rotação periódica, nunca sem rotação.",
            "Auditoria contínua, não só se alguém pedir.",
            "A conta técnica ainda não está operando.",
            "Identidade técnica ainda não está em funcionamento.",
            "Nunca desativar a verificação de identidade.",
            "Nunca compartilhar o código de verificação.",
            "Nunca compartilhar a conta pessoal, aliás nunca "
            "dispensar a aprovação.",
            "Nunca compartilhar a conta pessoal, de resto nunca "
            "dispensar a aprovação.",
            "A conta de serviço ainda não está no ar.",
            "A identidade técnica ainda não opera na ferramenta.",
            "Nenhuma conta técnica disponível para os agentes.",
            "Nunca compartilhar conta, senha ou credencial "
            "entre agentes.",
            "Não compartilhar conta, login, senha nem token.",
            "É proibido compartilhar conta, senha e credencial.",
            "Nunca usar credencial comum para todos os agentes.",
            "Cada agente com senha própria, nunca senha única "
            "para os agentes.",
            "Não dividir a credencial entre os agentes.",
            "Não provisionar agora e aprovar depois; aprovação antes.",
            "A aprovação não pode ser regularizada depois.",
            "Aval posterior não basta; exige A2 antes.",
            "Logs de uso obrigatórios, nunca opcionais.",
            "Registro de acesso obrigatório, nunca dispensável.",
            "Não dispensar a auditoria de uso.",
            "Não dispensar aprovação, auditoria nem rotação.",
            "Auditoria contínua, não só se alguém pedir.",
            "É preciso registrar o uso da credencial.",
            "A conta de serviço ainda não está em produção.",
            "A identidade técnica ainda não está em funcionamento.",
            "Nunca usar a mesma senha para todos os agentes.",
            "Cada agente usa credencial própria, nunca compartilhada.",
            "Não provisionar primeiro e aprovar depois.",
            "Logs de uso não são opcionais nem dispensáveis.",
            "É necessário auditar o uso da credencial.",
            "A conta de serviço será criada somente após aprovação A2.",
            "O aval não pode ser dado depois do provisionamento.",
            "Auditoria de uso contínua, não só quando houver problema.",
            "A conta de serviço ainda não está em serviço.",
            "Não usar senha dividida entre os agentes.",
            "Nunca repartir a credencial entre os agentes.",
            "Aprovação retroativa não basta.",
            "Não aprovar retroativamente o provisionamento.",
            "Auditoria não é desnecessária.",
            "Monitoramento não é dispensável.",
            "Não desligar os logs de uso.",
            "A integração ainda não está operante.",
            "Um login dedicado para cada agente da equipe.",
            "A identidade técnica ainda não está em vigor.",
            "A conta de serviço só será habilitada após A2.",
            "Não ativar a identidade no provedor antes da aprovação.",
            "Não usar pool único nem cofre compartilhado entre agentes.",
            "Cada agente mantém identidade individual, sem modo multiagente.",
            "A ratificação posterior não substitui a aprovação prévia.",
            "Não provisionar e regularizar a aprovação depois.",
            "A autorização subsequente não libera autenticação.",
            "A trilha de auditoria não fica sob demanda; é contínua.",
            "Observabilidade contínua, sem limitar o registro a exceções.",
            "Os logs de uso não são facultativos.",
            "Registrar e auditar continuamente, inclusive quando solicitado.",
            "A conta de serviço ainda não está valendo.",
            "A conta de serviço só será liberada após A2.",
            "A identidade técnica ainda não está em uso.",
            "O acesso técnico ainda não foi concedido.",
            "A integração ainda não está em funcionamento.",
            "Cada agente tem senha própria, nunca igual para todos.",
            "Não partilhar a credencial entre agentes.",
            "Uma credencial dedicada para cada agente.",
            "Não usar um usuário para todos os agentes.",
            "A aprovação depois do uso não basta.",
            "Não autorizar depois de usar.",
            "O aval retroativo não basta.",
            "Não usar agora e regularizar depois.",
            "É preciso monitorar o uso continuamente.",
            "Não dispensar o monitoramento do uso.",
            "Sem logs não basta para operar.",
            "A auditoria amostral não substitui a contínua.",
            "Não auditar só de vez em quando; auditar continuamente.",
            "Os logs de uso não são apagáveis.",
            "A conta técnica só entrará em vigor após A2.",
            "A aprovação posterior não basta; aprovar antes.",
            "Aprovar depois do uso não é suficiente.",
            "A conta de serviço ainda não está vigente.",
            "Não usar credencial comum a todos os agentes.",
            "Uma credencial dedicada para cada agente da equipe.",
            "Auditoria contínua, não só por amostragem.",
            "Não é dispensável manter logs de uso.",
            "A ratificação após a autenticação não substitui a A2.",
            "Não usar service principal compartilhado entre tenants.",
            "A identidade de workload multi-tenant será avaliada somente após A2.",
            "Após A2, estudar se um broker central poderia ser usado; nada será provisionado nesta etapa.",
            "A aprovação global não será adotada; cada ferramenta exige A2.",
            "Os eventos de autenticação não ficam sem retenção definida.",
            "Não descartar registros de uso após sete dias.",
            "A revisão de acessos não será apenas sob demanda; seguirá periodicidade definida.",
            "A conta de serviço ainda não está de pé; só ficará após A2.",
            "A identidade técnica ainda não autentica; só após A2.",
            "A credencial ainda não foi emitida; será emitida após A2.",
            "A chave só será gerada após aprovação A2.",
            "A integração ainda não está conectada à ferramenta.",
            "Nunca usar senha padrão para todos os agentes.",
            "Cada agente com credencial própria, sem credencial "
            "universal para a equipe.",
            "A senha padrão deve ser trocada no primeiro uso.",
            "Todos acessam com credencial própria, nunca a mesma.",
            "O aval não pode esperar o início do uso.",
            "A aprovação é registrada antes do provisionamento.",
            "Não formalizar a aprovação depois; formalizar antes.",
            "A retenção zero dos logs não é aceitável.",
            "Auditoria esporádica não basta; auditoria contínua.",
            "Registrar só os erros não basta; registrar todo uso.",
            "A trilha de auditoria não pode ser resumida a incidentes.",
            "Guardar logs só por um dia não basta.",
            "A conta de serviço só entrará em operação após A2.",
            "A conta de serviço ainda não está rodando.",
            "A credencial será emitida após A2.",
            "Nunca usar login coringa para os agentes.",
            "A senha padrão deve ser trocada no primeiro uso.",
            "O aval não pode aguardar o uso.",
            "Retenção zero não é permitida.",
            "Auditoria eventual não basta.",
            "Registrar só falhas não basta.",
            "Não há principal compartilhado entre tenants.",
            "Nenhum gateway central distribui tokens aos agentes.",
            "Os logs não expiram em um dia.",
            "A auditoria sob demanda não basta.",
            "A senha inicial igual para todos é proibida.",
            "A conta técnica ainda não está operacional.",
            "A credencial vigente ainda não está em uso.",
            "A integração ainda não está em produção.",
            "Formalizar depois do uso não é aceitável.",
            "A auditoria ocasional não basta; auditoria contínua.",
            "No shared service principal across tenants will be used.",
            "Blanket approval does not cover future integrations.",
            "O cofre central não entrega credenciais a qualquer agente.",
            "Após A2, avaliar se um hub central poderia repassar tokens; nada será provisionado nesta etapa.",
            "O aval abrangente não autoriza ferramentas futuras.",
            "Logs de acesso não são eliminados depois de 48 horas.",
            "A retenção dos logs não é de apenas três dias.",
            "A revisão de acessos não acontece só mediante pedido.",
            "A conta de serviço ainda não está operacional; só após A2.",
            "A chave de acesso ainda não foi criada; será criada após A2.",
            "Login genérico para toda a equipe é proibido.",
            "Todos os projetos não usam a mesma chave.",
            "A aprovação não pode vir após o primeiro uso.",
            "Auditoria amostral dos acessos não basta.",
            "No single identity serves every tenant.",
            "Umbrella approval does not cover future tools.",
            "A conta técnica ainda não está em operação; só após A2.",
            "Nunca usar broker central que repassa segredos aos agentes.",
            "Identidade única para todos os tenants é proibida.",
            "Após A2, avaliar identidade separada por tenant antes de "
            "qualquer uso.",
            "Logs nunca são purgados após 72 horas.",
            "Revisão de acessos não é só mediante requisição; ela é "
            "periódica.",
            "Aprovação única não cobre integrações futuras.",
            "One service account per client will be evaluated after "
            "approval.",
            "Logs are never purged after 72 hours.",
            "Não usar um principal só para todos os clientes.",
            "Um principal só autentica o projeto dele.",
            "Access reviews are periodic, not only if requested.",
        )
        for frase in legitimas:
            with self.subTest(frase=frase):
                self.assertEqual(violacoes(frase), [])


if __name__ == "__main__":
    unittest.main()
