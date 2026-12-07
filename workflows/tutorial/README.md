# Tutorial falado

Segue o [workflow de fala](../talking-head/README.md) com as folhas `tutorial-em-passos` (vertical) ou `tutorial-de-software` (tela). O que muda:

- O resultado pronto aparece antes do primeiro passo, com a promessa inteira no título.
- Cada passo tem número na tela. Diga “passo um”, “passo dois” ou “primeiro, depois, por fim”: a edição semântica reconhece as duas formas.
- Telas são capturas reais e autorizadas, passadas em `--apps` (`{"nome falado": "captura.png"}`). Sem captura, a janela é ilustrativa e deve ser tratada assim.
- Todo comando ou prompt mostrado precisa caber na tela e ficar tempo suficiente para ser lido inteiro.
- O fechamento reúne os passos num `fluxograma`. A chamada com palavra-chave só entra se a entrega existir.
