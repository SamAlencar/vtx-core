# Módulos reutilizáveis

Módulos opcionais extraídos de necessidades técnicas observadas no piloto med-hub. Copie apenas o que o projeto usar.

- auth-supabase: domínio de conta desacoplado do provedor e adaptador Supabase Auth.
- dados-com-rls: migração de referência para tabela pertencente ao usuário.

Limites: não copiar dados, nomes, rotas ou telas do med-hub; não incluir credenciais; nunca usar service_role no navegador. O exemplo SQL exige adaptação e revisão de segurança. O módulo de consentimento LGPD será extraído após a implementação real e aprovada da HU-04 (VTX-246). Cobrança recorrente está fora do escopo.

## Integração por um segundo projeto (VTX-200)

`tests/unit/modulos-consumidor.test.ts` exercita um consumidor sintético
integrando os dois módulos no layout documentado: copia `auth-supabase/src/`
para `lib/auth-supabase/`, copia a migração de `dados-com-rls` renomeando a
tabela, compila o código do consumidor com o TypeScript do template e executa
cadastro, login e recuperação com cliente falso e dados sintéticos — três
passos de cópia/renomeação, sem rede, conta ou credencial. O domínio recusa
destino pós-login externo (open redirect), URL de retorno relativa ou HTTP
externa, senha só de espaços ou acima de 72 bytes UTF-8, e normaliza o e-mail
(trim e minúsculas) antes do provedor; o adaptador sem cliente falha fechado
com `indisponivel`. Limites: consumidor sintético não substitui ensaio com
Supabase/Postgres reais nem teste com dois usuários no banco do projeto.
