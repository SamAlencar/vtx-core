# Módulos reutilizáveis

Módulos opcionais extraídos de necessidades técnicas observadas no piloto med-hub. Copie apenas o que o projeto usar.

- auth-supabase: domínio de conta desacoplado do provedor e adaptador Supabase Auth.
- dados-com-rls: migração de referência para tabela pertencente ao usuário.

Limites: não copiar dados, nomes, rotas ou telas do med-hub; não incluir credenciais; nunca usar service_role no navegador. O exemplo SQL exige adaptação e revisão de segurança. O módulo de consentimento LGPD será extraído após a implementação real e aprovada da HU-04 (VTX-246). Cobrança recorrente está fora do escopo.
