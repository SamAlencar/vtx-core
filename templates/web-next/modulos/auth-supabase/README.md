# auth-supabase

Módulo opcional para cadastro, login, recuperação e redefinição de senha usando Supabase Auth, extraído da HU-01 do med-hub.

## Instalação

1. Copie o conteúdo inteiro de `modulos/auth-supabase/src/` para `lib/auth-supabase/` no projeto consumidor, preservando os dois arquivos lado a lado:
   - `lib/auth-supabase/conta.ts`
   - `lib/auth-supabase/adaptador.ts`
2. O import relativo `./conta` do adaptador resolve porque os arquivos permanecem no mesmo diretório. Não mova o adaptador isoladamente para `lib/`.
3. Instancie `criarPortaAuthSupabase(cliente.auth)`, usando o cliente criado por `lib/supabase.ts`.
4. Conecte os casos de uso às telas/rotas do projeto; o destino após login deve ser uma rota interna definida pelo projeto, nunca uma URL fornecida diretamente pelo usuário — o domínio recusa destino externo (open redirect), URL de retorno relativa ou HTTP externa (localhost liberado), senha só de espaços ou acima de 72 bytes UTF-8, e normaliza o e-mail antes do provedor.
5. Configure confirmação de e-mail, senha mínima de 8 caracteres e expiração de recuperação no painel Supabase. 3600 s é referência, não substitui configuração e teste.

O domínio valida entradas com Zod e não acessa rede, env ou Next.js. A porta traduz erros conhecidos sem expor mensagens internas; rejeições (por exemplo, falhas de rede) retornam somente `{ ok: false, erro: "indisponivel" }`. Recuperação responde sucesso também para e-mail inexistente, evitando enumeração. Sem cliente, o adaptador falha fechado com `indisponivel`, como também faz com código de erro desconhecido do provedor. Este módulo não implementa autorização por papel nem políticas RLS; combine com dados-com-rls.

O teste de instalação em `tests/unit/modulos-auth.test.ts` copia os dois arquivos para o destino documentado e executa TypeScript sobre o adaptador instalado. Testes funcionais usam somente dados sintéticos.
