---
id: effects-library
titulo: Biblioteca de efeitos
tipo: guia
categoria: efeitos-visuais
descricao: Efeitos programáticos por categoria, com inspiração, preview e limites.
tags:
- efeitos-visuais
- transicoes
- componentes
ferramentas:
- Python
- Pillow
- FFmpeg
fontes:
- https://fernandods.com.br/centraldeMateriais/estilos/
- https://fernandods.com.br/centraldeMateriais/efeitos/
- https://app.kairogen.ai/blog/video-parado-vira-dinamico-varios-angulos
criado_em: '2026-12-07'
ultima_revisao: '2026-12-07'
versao: 1.0.0
status: testado
dependencias:
- ref-fernando-ds
- tech-motion-design
projetos: []
testes:
- testes/test_effects.py
- testes/test_angles.py
limitacoes:
- Testado em cena sintética; acabamento em gravação real é avaliado por produção.
- Máscaras de sujeito não são geradas pelo estúdio.
- Rastreamento perde o objeto em oclusão, giro ou mudança forte de escala.
- Composição limitada a 1080p.
agente_responsavel: claude
skills:
- motion-effects
efeitos:
- titulo-fixo
- passo-numerado
- maquina-de-escrever
- marca-texto
- lista-progressiva
- legenda-palavra
- palavras-cineticas
- janela-de-letras
- texto-atras
- orbita-de-letras
- cartao-informativo
- cartoes-comparacao
- etiquetas-empilhadas
- colagem-de-imagens
- pasta-animada
- janela-de-app
- cursor-selecao
- teclado
- barra-de-comentario
- audio-mensagem
- contador
- grafico-barras
- grafico-linha
- ranking
- fluxograma
- transformacao
- barra-de-progresso
- vinheta-e-grao
- aproximacao
- tremor
- vertigem
- angulo-virtual
- camera-na-mao
- camera-segue
- mudanca-de-luz
- troca-de-cenario
- troca-de-foco
- clones
- adesivo-congelado
- antes-depois
- gravura
- gibi
- retrato-de-codigo
- lamina
- desintegrar
- transicao-clarao
- transicao-empurrar
- transicao-chicote
- transicao-painel
- transicao-iris
- transicao-atravessar
- transicao-papel-rasgado
- rotulo-rastreado
---

# Biblioteca de efeitos

São 53 efeitos programáticos. Parâmetros, limitações e status: `effect-show ID`. Código em [effects](../../core/studio/effects/), previews e `catalogo.json` em `biblioteca/{efeitos-visuais,transicoes,componentes-animados}/`. O mesmo efeito roda isolado ou como evento da timeline.

## Animações de entrada e saída

- [`titulo-fixo`](../../biblioteca/componentes-animados/titulo-fixo.webp): Promessa do vídeo em até três linhas, com sete entradas possíveis e saída simétrica.

## Efeitos de texto

- [`passo-numerado`](../../biblioteca/componentes-animados/passo-numerado.webp): Número do passo em destaque e o nome do passo ao lado. Inspiração: Passo numerado da folha de tutorial de Fernando DS.
- [`maquina-de-escrever`](../../biblioteca/componentes-animados/maquina-de-escrever.webp): Texto digitado letra por letra, com cursor e painel legível.
- [`marca-texto`](../../biblioteca/componentes-animados/marca-texto.webp): Uma faixa de destaque atravessa a frase na velocidade da leitura.

## Cards animados

- [`cartao-informativo`](../../biblioteca/componentes-animados/cartao-informativo.webp): Cartão com título, apoio e filete de destaque.
- [`cartoes-comparacao`](../../biblioteca/componentes-animados/cartoes-comparacao.webp): Dois cartões de vidro, um de cada lado; o segundo conta do valor anterior ao novo e mostra a variação. Inspiração: Cartões no ombro, de Fernando DS.
- [`etiquetas-empilhadas`](../../biblioteca/componentes-animados/etiquetas-empilhadas.webp): Etiquetas entram voando com rastro, pousam tortas e empilham. Inspiração: Cabeça empilhada, de Fernando DS.
- [`colagem-de-imagens`](../../biblioteca/componentes-animados/colagem-de-imagens.webp): Prints e fotos reais entram um a um, levemente tortos e com sombra. Inspiração: Colagem de prints, de Fernando DS.

## Tipografia cinética

- [`palavras-cineticas`](../../biblioteca/componentes-animados/palavras-cineticas.webp): Palavras em tela cheia, empilhadas e escaladas pela ênfase.

## Efeitos de profundidade

- [`texto-atras`](../../biblioteca/efeitos-visuais/texto-atras.webp): Palavra ou número gigante entre o fundo e o sujeito, subindo letra por letra. Inspiração: Texto atrás e Número atrás, de Fernando DS. Exige máscara.
- [`orbita-de-letras`](../../biblioteca/efeitos-visuais/orbita-de-letras.webp): Letras giram num anel que passa na frente e atrás do sujeito. Inspiração: Órbita, de Fernando DS. Exige máscara.
- [`troca-de-foco`](../../biblioteca/efeitos-visuais/troca-de-foco.webp): O foco sai do sujeito e vai para o fundo, ou o contrário. Inspiração: Foco, de Fernando DS. Exige máscara.
- [`clones`](../../biblioteca/efeitos-visuais/clones.webp): Cópias do sujeito abrem do centro para fora, menores e mais escuras. Inspiração: Clones, de Fernando DS. Exige máscara.

## Máscaras

- [`janela-de-letras`](../../biblioteca/efeitos-visuais/janela-de-letras.webp): Papel cobre a tela e o vídeo aparece só dentro da palavra; no fim a câmera atravessa a letra. Inspiração: Letras, de Fernando DS.
- [`transformacao`](../../biblioteca/efeitos-visuais/transformacao.webp): O estado inicial é varrido e vira o estado final, no mesmo lugar.
- [`adesivo-congelado`](../../biblioteca/efeitos-visuais/adesivo-congelado.webp): O vídeo congela num gesto, o fundo fica cinza e o sujeito vira um adesivo com nome. Inspiração: Adesivo congelado, de Fernando DS. Exige máscara.
- [`antes-depois`](../../biblioteca/efeitos-visuais/antes-depois.webp): Uma linha atravessa o quadro e revela a versão tratada. Inspiração: Antes e depois da cor, de Fernando DS.
- [`troca-de-cenario`](../../biblioteca/efeitos-visuais/troca-de-cenario.webp): O ambiente atrás da pessoa é trocado por outro, revelado em onda a partir dela. Inspiração: artigo de Gabriel Adamuchi. Exige máscara.

## Transições

- [`transicao-clarao`](../../biblioteca/transicoes/transicao-clarao.webp): Clarão curto que esconde o corte e decai.
- [`transicao-empurrar`](../../biblioteca/transicoes/transicao-empurrar.webp): O plano novo empurra o anterior para fora.
- [`transicao-chicote`](../../biblioteca/transicoes/transicao-chicote.webp): Arrasto horizontal borrado que liga dois planos.
- [`transicao-painel`](../../biblioteca/transicoes/transicao-painel.webp): Faixas na cor da identidade cobrem o corte e saem.
- [`transicao-iris`](../../biblioteca/transicoes/transicao-iris.webp): Um círculo abre a partir do objeto de interesse e revela o plano novo.
- [`transicao-atravessar`](../../biblioteca/transicoes/transicao-atravessar.webp): A câmera avança pelo plano antigo e chega ao novo.
- [`transicao-papel-rasgado`](../../biblioteca/transicoes/transicao-papel-rasgado.webp): O plano anterior rasga ao meio numa linha irregular e cai para os lados. Inspiração: Papel rasgado, de Fernando DS.

## Animações de interface

- [`pasta-animada`](../../biblioteca/componentes-animados/pasta-animada.webp): Uma pasta abre e mostra folhas com o nome citado na fala. Inspiração: Regra do objeto nomeado, de Fernando DS.
- [`janela-de-app`](../../biblioteca/componentes-animados/janela-de-app.webp): Janela com barra de título e captura real da interface; aproxima uma região quando pedido.
- [`cursor-selecao`](../../biblioteca/componentes-animados/cursor-selecao.webp): Um cursor arrasta a alça e abre uma caixa de seleção com medidas. Inspiração: Cursor, de Fernando DS.
- [`teclado`](../../biblioteca/componentes-animados/teclado.webp): Teclado de celular sobe, acende cada tecla e digita a palavra. Inspiração: Teclado, de Fernando DS.
- [`barra-de-comentario`](../../biblioteca/componentes-animados/barra-de-comentario.webp): A palavra do CTA é digitada numa barra de comentário e a resposta chega. Inspiração: Comentário, de Fernando DS.
- [`audio-mensagem`](../../biblioteca/componentes-animados/audio-mensagem.webp): Pílula de áudio com onda que é preenchida enquanto toca. Inspiração: Áudio, de Fernando DS.

## Efeitos de câmera

- [`aproximacao`](../../biblioteca/efeitos-visuais/aproximacao.webp): Zoom lento ou rápido para um ponto do quadro.
- [`tremor`](../../biblioteca/efeitos-visuais/tremor.webp): Deslocamento curto que decai, para marcar um impacto.
- [`vertigem`](../../biblioteca/efeitos-visuais/vertigem.webp): O fundo se aproxima enquanto o sujeito mantém o tamanho. Inspiração: Vertigem, de Fernando DS. Exige máscara.
- [`angulo-virtual`](../../biblioteca/efeitos-visuais/angulo-virtual.webp): Gira a perspectiva do quadro para sugerir câmera de lado, de cima ou de baixo, parada ou em arco. Inspiração: artigo de Gabriel Adamuchi.
- [`camera-na-mao`](../../biblioteca/efeitos-visuais/camera-na-mao.webp): Balanço lento e irregular que tira a rigidez do tripé.
- [`camera-segue`](../../biblioteca/efeitos-visuais/camera-segue.webp): O recorte acompanha a pessoa ou o objeto, com atraso suave de operador. Inspiração: artigo de Gabriel Adamuchi.

## Contadores

- [`contador`](../../biblioteca/componentes-animados/contador.webp): Número conta até o valor falado, desacelera e assenta.

## Gráficos

- [`grafico-barras`](../../biblioteca/componentes-animados/grafico-barras.webp): Barras sobem em sequência a partir do zero dentro de um painel fosco. Inspiração: Gráfico de vidro, de Fernando DS.
- [`grafico-linha`](../../biblioteca/componentes-animados/grafico-linha.webp): A linha é traçada pela ordem dos dados e termina no valor final.
- [`ranking`](../../biblioteca/componentes-animados/ranking.webp): Itens entram nas faixas S a D, do pior para o melhor. Inspiração: Ranking, de Fernando DS.
- [`fluxograma`](../../biblioteca/componentes-animados/fluxograma.webp): Cada etapa do processo surge na hora da fala e a seta liga à próxima.

## Sobreposições

- [`barra-de-progresso`](../../biblioteca/efeitos-visuais/barra-de-progresso.webp): Linha fina mostra quanto falta do trecho, com marcas por capítulo.
- [`vinheta-e-grao`](../../biblioteca/efeitos-visuais/vinheta-e-grao.webp): Escurece as bordas e adiciona grão determinístico.

## Rastreamento de objetos

- [`rotulo-rastreado`](../../biblioteca/efeitos-visuais/rotulo-rastreado.webp): Anel e etiqueta acompanham um objeto em movimento.

## Animações sincronizadas com a fala

- [`lista-progressiva`](../../biblioteca/componentes-animados/lista-progressiva.webp): Cada item aparece no instante em que é falado e fica até o fim. Inspiração: Lista à mão, de Fernando DS.
- [`legenda-palavra`](../../biblioteca/componentes-animados/legenda-palavra.webp): Grupos de uma a quatro palavras, com a palavra falada em evidência. Inspiração: Legenda de 1 a 3 palavras da folha de tutorial de Fernando DS.

## Tratamentos de imagem

- [`mudanca-de-luz`](../../biblioteca/efeitos-visuais/mudanca-de-luz.webp): A mesma gravação passa de dia para noite, lâmpada ou azul frio nos tempos marcados. Inspiração: artigo de Gabriel Adamuchi.
- [`gravura`](../../biblioteca/efeitos-visuais/gravura.webp): A imagem vira linhas horizontais que engrossam nas sombras, como em papel impresso. Inspiração: Cédula e Manchete, de Fernando DS.
- [`gibi`](../../biblioteca/efeitos-visuais/gibi.webp): Sombras chapadas, contorno e raios atrás da cabeça, com uma onomatopeia. Inspiração: Gibi, de Fernando DS.
- [`retrato-de-codigo`](../../biblioteca/efeitos-visuais/retrato-de-codigo.webp): A imagem é redesenhada com caracteres, mais claros onde há luz. Inspiração: Matrix, de Fernando DS.
- [`lamina`](../../biblioteca/efeitos-visuais/lamina.webp): Um risco diagonal divide o quadro e a parte de cima escorrega. Inspiração: Lâminas, de Fernando DS.
- [`desintegrar`](../../biblioteca/efeitos-visuais/desintegrar.webp): O sujeito vira partículas com as próprias cores e some, deixando o fundo. Inspiração: Thanos, de Fernando DS. Exige máscara.

## O que aprendemos ao testar

- Preenchimento translúcido sobre vídeo perde leitura; componentes de interface usam cor opaca.
- Componentes no centro cobriam o rosto; os padrões foram para as faixas superior e inferior.
- Linhas de gravura abaixo de 6 px apagam a imagem na compressão.

Conexões: [[motion-design/TECNICAS]] · [[animacao-de-interface/ESTADOS]] · [[tecnicas-de-edicao/EDICAO-SEMANTICA]] · [[tecnicas-de-edicao/UMA-CAMERA-VARIOS-ANGULOS]] · [[analise-de-referencias/FERNANDO-DS]] · [[ferramentas/hyperframes]] · [[ferramentas/threejs]] · [[HOME]].
