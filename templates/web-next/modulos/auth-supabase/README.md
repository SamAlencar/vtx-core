# auth-supabase

Módulo opcional para cadastro, login, recuperação e redefinição de senha usando Supabase Auth, extraído da HU-01 do med-hub.

## Instalação

1. Copie src/conta.ts para src/dominio/auth/conta.ts.
2. Copie src/adaptador.ts para lib/auth-supabase.ts.
3. Instancie criarPortaAuthSupabase(cliente.auth), usando o cliente criado por lib/supabase.ts.
4. Conecte os casos de uso às telas/rotas do projeto; destino após login é parâmetro.
5. Configure confirmação de e-mail, senha mínima de 8 caracteres e expiração de recuperação no painel Supabase. 3600 s é referência, não substitui configuração e teste.

O domínio valida entradas com Zod e não acessa rede, env ou Next.js. A porta traduz erros conhecidos sem expor mensagens internas. Recuperação responde sucesso também para e-mail inexistente, evitando enumeração. O chamador deve falhar fechado sem cliente. Este módulo não implementa autorização por papel nem políticas RLS; combine com dados-com-rls.

Testes em tests/unit/modulos-auth.test.ts; use somente dados sintéticos.
