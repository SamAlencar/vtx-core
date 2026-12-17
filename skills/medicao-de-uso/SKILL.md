---
name: medicao-de-uso
description: Use para medir frequência de acesso a arquivos e uso do arsenal de scripts na coleta da VTX-076, separando manutenção Git, invocações registradas e comparações de tokens.
---

# Medição de uso

## Quando usar

Relatório de frequência de acesso, revisão de lacunas do fluxo ou
fechamento do período de coleta da VTX-076 (até 2027-01-13).
Registro por execução fica em `registro/frequencia-acesso/`, com
esquema e regras no README daquele diretório.

## Comandos (na raiz do repositório)

```bash
python scripts/arsenal/medir_uso.py --formato markdown
python scripts/arsenal/medir_uso.py --inicio 2026-12-15 --fim 2027-01-13
```

## Como ler a saída

- As séries são separadas de propósito: commits que tocam um
  arquivo medem manutenção, não invocação; frequência de uso só vem
  de eventos e registros declarados com fonte versionada.
- Ausência de amostra é métrica indisponível, nunca zero nem
  estimativa: sem comparação válida de tokens, economia é
  "não mensurável".
- Linha inválida no registro é contada e excluída pelo validador;
  corrija o registro na fonte em vez de ajustar o agregador.
- Nenhum dado pessoal, segredo ou texto de prompt entra no
  registro: só caminho, tipo, uso, utilidade, lacuna e desfecho.

## Limites

- A receita mede; não decide sozinha aposentar arquivo ou mudar
  prompt. Lacuna recorrente vira tarefa ou decisão registrada.
- Não reconstrua acesso passado sem evidência versionada.
