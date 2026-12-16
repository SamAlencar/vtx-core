# Golden path 2 — Formulário acessível

> VTX-268 · Padrão 2 de 5 · Autocontido: leia só este arquivo para adaptar.

## Entrada

Pedido típico: "formulário de contato/cadastro que qualquer pessoa
consiga preencher, inclusive com leitor de tela e só teclado".
Pré-condições: validação no servidor é a fonte da verdade; o cliente
só antecipa o erro. Saída esperada: envio válido, erro ligado ao
campo, foco gerenciado e nenhum dado pessoal em log ou URL.

## Arquivos

- `app/formulario.html` (ou componente equivalente) — marcação.
- `app/formulario.py` — validação no servidor, mensagens por campo.
- `tests/test_formulario.py` — válido, inválido por campo, sem JS.

## Código mínimo

Cada campo tem `label` ligado por `for`/`id`, ajuda e erro ligados
por `aria-describedby`, `autocomplete` correto e `aria-invalid` só
quando há erro. Erro nunca é só cor.

```html
<form method="post" action="/contato" novalidate>
  <label for="email">E-mail</label>
  <p id="email-ajuda">Usamos só para responder a esta mensagem.</p>
  <input id="email" name="email" type="email" autocomplete="email"
         aria-describedby="email-ajuda email-erro" required>
  <p id="email-erro" role="alert"></p>
  <label for="mensagem">Mensagem</label>
  <textarea id="mensagem" name="mensagem" rows="5" required
            aria-describedby="mensagem-erro"></textarea>
  <p id="mensagem-erro" role="alert"></p>
  <button type="submit">Enviar</button>
</form>
```

```python
def validar(dados):
    """Retorna dict campo -> mensagem; vazio significa válido."""
    erros = {}
    if not isinstance(dados, dict):
        dados = {}
    bruto = dados.get("email")
    email = bruto.strip() if isinstance(bruto, str) else ""
    partes = email.split("@")
    if (len(partes) != 2 or not all(partes) or "." not in partes[1]
            or any(c.isspace() for c in email) or len(email) > 254):
        erros["email"] = "Informe um e-mail válido, como nome@exemplo.com."
    bruto = dados.get("mensagem")
    mensagem = bruto.strip() if isinstance(bruto, str) else ""
    if not 1 <= len(mensagem) <= 2000:
        erros["mensagem"] = "Escreva a mensagem (até 2000 caracteres)."
    return erros
```

Ao reexibir com erro: preserve o que a pessoa digitou (exceto senha),
marque `aria-invalid="true"` nos campos com erro, ponha a mensagem no
elemento de erro correspondente e mova o foco para um resumo de erros
com links para cada campo. Sucesso confirma o que aconteceu e o
próximo passo, sem ecoar dado pessoal.

## Testes

- Envio válido grava e confirma; inválido não grava nada.
- Cada erro aparece ligado ao campo (`aria-describedby` resolve) e a
  mensagem diz como corrigir, não só "inválido".
- Sem JavaScript o formulário ainda envia e valida no servidor.
- Navegação só por teclado alcança todos os campos na ordem visual,
  com foco visível.
- Campo de senha nunca volta preenchido nem aparece em log/URL.

## Comandos

```bash
python -m pytest tests/test_formulario.py -q
```

## Erros comuns

- `placeholder` como único rótulo: some ao digitar e leitor de tela
  pode não anunciar.
- Erro genérico no topo sem dizer qual campo nem como corrigir.
- Limpar o formulário inteiro quando um campo falha.
- Validação só no cliente: requisição direta grava lixo.

## Anti-padrões

- Captcha ou desafio que bloqueia leitor de tela sem alternativa.
- Pedir dado que não será usado (minimização também é acessibilidade).
- `div` clicável no lugar de `button`/`label` nativos.

## Adaptação

Troque os campos mantendo o trio label/ajuda/erro por campo,
`autocomplete` semântico e a validação no servidor com mensagens por
campo. Campo novo entra com teste de erro próprio. Referência quando
precisar aprofundar: UX/UI e acessibilidade na base; este exemplo
basta para começar.
