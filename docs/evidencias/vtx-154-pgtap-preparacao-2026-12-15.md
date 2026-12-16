# VTX-154 — ensaio PostgreSQL/RLS preparado

Data: 15/12/2026

## Incremento

Foi adicionado o contrato pgTAP `templates/api/supabase/tests/vtx154_storage.test.sql`, destinado a executar depois da aplicação das migrações em um Supabase local ou projeto de desenvolvimento autorizado.

O ensaio verifica:
- existência das quatro tabelas de metadados;
- RLS habilitada e forçada em todas elas;
- bucket privado com limite máximo de 50.000.000 bytes;
- presença das quatro políticas de leitura por projeto/solicitante;
- privilégio de confirmação exclusivamente para `service_role`;
- reserva autenticada e expiração em lote restritas aos papéis previstos.

Execução local, a partir de `templates/api`, quando Supabase CLI e Docker já estiverem disponíveis:

```sh
supabase start
supabase db reset
supabase test db
```

Esses comandos são instruções para execução futura; não foram executados nesta entrega. Não instalaram ferramentas, iniciaram containers, criaram projetos remotos ou consumiram recursos externos.

## Limites e pendências

O ensaio é uma primeira camada de contrato do schema e dos privilégios; não substitui testes comportamentais com dois usuários e dois projetos, concorrência real de reservas, upload/download físico, checksum, expiração sob worker concorrente ou reconciliação de objetos órfãos. Não declara persistência real comprovada.

A migração continua não aplicada a qualquer projeto remoto. Nenhuma chave, credencial, URL de projeto, conta, bucket remoto ou dado pessoal foi recebido ou usado. Nenhum custo, deploy ou publicação foi realizado. VTX-154 permanece em andamento.

## Identificadores externos ainda necessários

1. **Projeto Supabase Free de desenvolvimento:** nome do projeto e `project_ref`, para Samuel confirmar que é ambiente de desenvolvimento e autorizar a aplicação da migração. O identificador pode ser configurado diretamente no ambiente autorizado; não enviar credenciais ao chat.
2. **Projeto Cloudflare Pages:** nome exato do projeto, somente para a etapa posterior de validar a aplicação hospedada. Não é necessário para aplicar/testar a persistência Supabase nem para a prova de upload/download no ambiente dev.

Nenhuma chave ou valor secreto é necessário nesta etapa preparatória. Não criar projeto, bucket, conta ou recurso externo para preencher essas lacunas.
