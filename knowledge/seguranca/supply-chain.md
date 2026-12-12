# Supply chain de dependências

Dependência é código de terceiro rodando com o nosso nome. Esta página é o portão.

## Antes de adotar

- Protocolo search-first cumprido, com licença, pin e riscos registrados no catálogo.
- Origem oficial conferida; nome parecido com projeto famoso é sinal de alerta.
- Scripts de instalação lidos; instalador opaco não roda.
- Telemetria desligada ou recurso fora.

## No projeto

- Versão pinada e lockfile commitado; upgrade em tarefa própria com teste.
- SBOM gerado na entrega quando o cliente pedir ou o risco justificar, listando componente, versão e licença.
- Arquivo NOTICE com atribuições exigidas pelas licenças adotadas.
- Varredura de vulnerabilidade e de segredo no CI quando houver ferramenta adotada no catálogo; achado crítico para a entrega.

## Na manutenção

- Revisão periódica do catálogo: manutenção, licença e vulnerabilidade nova.
- Recurso abandonado ou com licença mudada sai do adotado e ganha substituto registrado.
- Remoção planejada desde a adoção: quem sabe tirar, pode adotar.

## Classificação

Uso adotado e pinado é A0. Biblioteca nova reversível é A1 com registro. Custo, licença restritiva, credencial ou escrita externa é A2. Copiar sem licença e executar código opaco é A3.
