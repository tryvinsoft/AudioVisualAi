# Biblioteca de motion graphics — AI Video Production Studio

## Instrução de integração para Codex e Claude Code

Incorpore este documento ao repositório existente, sem substituir o MASTER_PROMPT.md, STUDIO.md, AGENTS.md ou CLAUDE.md. Preserve a autoria dos quatro exemplos originais de @o.bonatti. A seção de templates e integração abaixo é uma adaptação para o estúdio, não parte do PDF original.

Crie uma biblioteca compartilhada em `referencias/prompts/motion-graphics/` para os exemplos originais e `workflows/motion-graphics/` para os templates parametrizados. Adapte os caminhos à arquitetura já existente, evitando duplicações. Atualize o índice de skills e as instruções de ambos os agentes. Utilize as skills existentes de direção, storyboard, motion graphics e edição; só crie novas skills quando houver necessidade operacional.

Cada template deverá definir entradas, direção de arte, sequência temporal, elementos animáveis, transições, câmera, áudio, critérios de qualidade, arquivos editáveis e formato de exportação. Registre os assets e suas licenças. Use referências externas apenas quando autorizado e não invente funcionalidades, dados históricos ou promessas comerciais.

Para cada produção: analise três a cinco referências relevantes, quando acessíveis; proponha direção original; gere a narração quando aplicável; monte storyboard e animatic para aprovação; construa recursos editáveis; sincronize os eventos em uma timeline comum; produza preview; revise e exporte. A produção generativa com Open Higgsfield/ComfyUI (FLUX, LTX) complementa o motion design programático com HyperFrames, Lemo-Opuscar, Blender, Three.js e FFmpeg, conforme a necessidade da cena. Valide a disponibilidade e a integração de cada ferramenta antes de utilizá-la.

## Templates derivados (proposta para o estúdio)

### 01 — Editorial documental
- Identificador: `editorial-documentary`.
- Entradas: tema, fatos e fontes, mapas e retratos autorizados, idioma, duração, proporção.
- Padrão de referência: 15 s, 1080 × 1920, 9:16.
- Estrutura: 0–4 s contexto geográfico; 4–9 s personagem ou evento central; 9–15 s transformação e conclusão, com quadro final estável.
- Técnicas: colagens, papel texturizado, paralaxe, mapas vetoriais, contornos, marca-texto, datas, tipografia editorial, som de papel.
- Validar datas, fronteiras e informações antes da renderização. Separar áreas territoriais de rotas em mapas históricos.

### 02 — Comercial de e-commerce
- Identificador: `ecommerce-commercial`.
- Entradas: URL ou capturas autorizadas, identidade visual, produtos, diferencial, CTA, condições comerciais comprovadas.
- Padrão de referência: 15 s, 1080 × 1920, 9:16, 60 fps.
- Estrutura: 0–3 s seleção de produtos; 3–6 s interação de compra; 6–11 s percurso ou transformação; 11–15 s revelação e CTA.
- Técnicas: recortes 2,5D, tipografia cinética, máscaras, easing, motion blur, continuidade de objeto, cortes musicais e efeitos de interação.
- Funcionar também sem áudio e preservar legibilidade móvel. Não inventar prazo, preço, frete ou benefícios.

### 03 — Comercial de software baseado em referência
- Identificador: `software-reference-ad`.
- Entradas: vídeo de referência autorizado, site ou capturas do software, funcionalidades reais, idioma, textos, CTA.
- Padrão de referência: aproximadamente 28,5 s, 1920 × 1080, 16:9.
- Estrutura: 0–4 s problema; 4–7 s convergência para solução; 7–16 s demonstração; 16–22 s dispositivo 3D e benefício; 22–28,5 s mensagem e CTA.
- Técnicas: interface reconstruída em componentes editáveis, digitação, cursores, menus, cartões, mudanças de estado, notebook 3D, tipografia em movimento e adaptação ao português brasileiro.
- Usar referências para estudar gramática visual; reproduzir diretamente elementos específicos apenas com autorização. Não simular funcionalidades inexistentes como reais.

### 04 — Produto em 3D
- Identificador: `premium-product-3d`.
- Entradas: fotos, dimensões, materiais, identidade, modelo 3D se disponível, interface e funcionalidades reais, mensagem final.
- Padrão de referência: 15 s, 1080 × 1920, 9:16, 60 fps.
- Estrutura: 0–3 s macro e revelação do produto; 3–7 s conexão entre produto e dispositivo; 7–11 s interação e componentes flutuantes; 11–15 s recomposição e hero shot.
- Técnicas: geometria real, materiais, iluminação de estúdio, reflexos, sombras de contato, movimentos orbitais, profundidade de campo e transições contínuas.
- Preservar proporções, legibilidade e acabamento; adaptar a estrutura a produtos que não tenham aplicativo, sem inventar funcionalidades.

## Critérios de aceitação compartilhados

- Storyboard com tempos, keyframes, câmera, narração, textos e SFX; aprovação antes da renderização final.
- Timeline validada com frames, duração, dependências e sincronização de áudio.
- Entrega de MP4, projeto-fonte editável e instruções para reproduzir a renderização; locução e legendas separadas quando aplicável.
- Preview e inspeção de frames; revisão de identidade, legibilidade, continuidade, mixagem e artefatos.
- Testes de execução dos templates em ambos os agentes, sem declarar compatibilidade que não tenha sido validada.
- Manter a biblioteca disponível para continuidade via AGENTS.md, CLAUDE.md e STUDIO.md, com registro das decisões nos arquivos do projeto.

## Exemplos de acionamento

- Crie um explicativo documental de 30 segundos sobre [tema], usando editorial-documentary.
- Crie um anúncio de [loja], usando ecommerce-commercial.
- Crie um comercial da MakerPrint, usando software-reference-ad, a partir das telas reais da plataforma.
- Apresente [produto físico] em 3D, usando premium-product-3d.

Os exemplos abaixo são transcrições dos prompts do material fornecido. Eles são referências de direção, não campanhas já produzidas pelo estúdio. As marcas, sites e vídeos mencionados são insumos que precisam ser fornecidos ou obtidos legitimamente para executar os respectivos exemplos.

# Anexo — quatro prompts originais


## História estilo Vox — Gêngis Khan

Fonte: @o.bonatti, PDF, p. 3. Transcrição do prompt, com ajustes de quebras de linha e formatação.

Crie um vídeo de motion design de no máximo 15 segundos, inspirado na linguagem visual dos vídeos explicativos da Vox, usando Gêngis Khan como tema. Formato vertical 9:16, 1080 × 1920. Priorize a qualidade da direção de arte, dos mapas animados, das colagens e das transições editoriais.

Use fundo de papel claro com textura sutil, tipografia preta forte, marcações amarelas e vermelho para destacar territórios. Combine mapas reais, retratos históricos recortados, setas desenhadas, datas e sobreposições de documentos. Crie profundidade com camadas, pequenas sombras e paralaxe.

De 0 a 4 segundos: abra com um enquadramento próximo de um mapa, com textura e detalhes cartográficos. A câmera recua rapidamente e se desloca até a Mongólia. Um contorno destaca a região, uma linha aponta sua localização e aparece “1206” em tamanho grande. Os elementos entram em sequência, sincronizados com pequenos efeitos sonoros.

De 4 a 9 segundos: um retrato histórico recortado de Gêngis Khan desliza sobre o mapa, como uma peça de papel colocada na composição. O nome “TEMÜJIN” aparece e é substituído por “GÊNGIS KHAN” com uma transição tipográfica. Uma faixa amarela percorre o nome como marca-texto. A câmera atravessa as camadas e retorna ao mapa.

De 9 a 15 segundos: anime a expansão territorial durante seu governo, com áreas vermelhas surgindo progressivamente e setas indicando o avanço das campanhas. Use uma base histórica correta, mantendo separados os territórios controlados e as rotas militares. A câmera recua para revelar a escala da expansão. Finalize com o retrato em primeiro plano e o título “O início de um império”. Segure a composição nos últimos 2 segundos.

Use esta narração curta: “Em 1206, Temüjin unificou os mongóis e se tornou Gêngis Khan. Suas conquistas mudariam o mapa da Ásia.”

Faça as cenas se conectarem pelo movimento dos elementos. Varie enquadramentos, escala e profundidade, mantendo as informações legíveis. Sincronize a animação com a voz, uma trilha documental discreta e efeitos de papel, marcações e deslocamentos.

Entregue o vídeo final em MP4 e o projeto editável. Ajuste a montagem e a narração para respeitar rigorosamente o limite de 15 segundos.

---

## Sua loja em comercial — Mercado Livre Full

Fonte: @o.bonatti, PDF, p. 4–5. Transcrição do prompt, com ajustes de quebras de linha e formatação.

Crie um vídeo de motion design profissional para uma campanha conceitual do Mercado Livre, com foco em produtos de e-commerce e na agilidade da entrega Full. Formato vertical 9:16, resolução 1080 × 1920, duração de 15 segundos e 60 fps. O conceito criativo é: “Do clique à sua porta, com Full.”

Use o site do Mercado Livre que estou enviando como referência visual e fonte de assets. Analise os arquivos para identificar fontes, cores, logotipo, selo Full, imagens dos produtos e elementos da interface. Construa uma direção de arte com amarelo predominante, tipografia forte, fundos limpos e o verde do Full como destaque. Os produtos precisam aparecer grandes, bem recortados e com sombras que criem profundidade.

De 0 a 3 segundos: abra com três produtos entrando em sequência, ocupando o centro da tela. Use categorias diferentes, como fone de ouvido, tênis e cafeteira, conforme os assets disponíveis. Cada produto aparece com um movimento próprio, acompanhado de uma mudança de escala e um corte sincronizado com a trilha. A tipografia entra em composição com os objetos: “Seu próximo favorito.” Termine destacando um único produto, que será acompanhado até a entrega.

De 3 a 6 segundos: o produto se encaixa em um anúncio inspirado na interface do Mercado Livre. Mostre apenas os elementos essenciais, com o selo Full claramente visível. Uma interação de compra dispara a animação: o selo ganha destaque e a câmera se aproxima dele. Entra o texto “Escolha com Full.” Use o movimento do símbolo do Full para conduzir a transição à próxima cena, preservando o desenho original da marca.

De 6 a 11 segundos: o produto sai visualmente do anúncio e entra em uma caixa do Mercado Livre. As abas se fecham, a etiqueta aparece e a caixa acelera por uma composição gráfica que sugere o percurso da entrega. Trabalhe com enquadramentos próximos, mudanças de perspectiva, linhas de movimento e transições conectadas. A câmera acompanha a mesma caixa durante o percurso. Divida a frase “Do clique” e “à sua porta” entre dois momentos, integrando as palavras ao movimento.

De 11 a 15 segundos: a caixa desacelera e chega a uma composição que sugere a entrada de uma casa, representada por poucos elementos gráficos. Ela se abre e revela o produto escolhido. Finalize com o produto, a embalagem, o logotipo do Mercado Livre e o selo Full em uma composição equilibrada. Texto principal: “Seu próximo pedido vai de Full.” Chamada menor: “Procure pelo selo Full.” Reserve os últimos 2 segundos para leitura.

Dê acabamento de campanha publicitária: tipografia cinética, transições por máscaras, movimentos com aceleração e desaceleração bem definidas, sobreposição de animações, sombras consistentes e motion blur nos deslocamentos rápidos. Mantenha continuidade entre as cenas, fazendo um elemento da composição iniciar a próxima. Use imagens dos produtos em alta qualidade; quando houver apenas fotos frontais, trabalhe com recortes e profundidade em 2,5D para preservar sua aparência.

Crie uma trilha instrumental energética e sincronize efeitos sonoros discretos com a seleção do produto, a confirmação da compra, o fechamento da caixa e a chegada. O vídeo deve funcionar também sem áudio, com mensagens curtas e legíveis no celular.

Destaque a entrega rápida sem prometer entrega no mesmo dia, em 24 horas ou frete grátis para todos os pedidos. Os prazos dependem das condições exibidas na compra. mercadolivre.com.br

Execute o projeto e entregue o MP4 final e os arquivos editáveis. Antes de finalizar, revise a continuidade do produto, a fidelidade das marcas, a legibilidade dos textos e a fluidez das transições.

---

## Recrie um anúncio — Notion

Fonte: @o.bonatti, PDF, p. 6–7. Transcrição do prompt, com ajustes de quebras de linha e formatação.

Recrie o vídeo de referência como uma campanha do Notion voltada ao público brasileiro. Preserve a sequência visual, o ritmo, as transições, a tipografia em movimento, as demonstrações de interface e o notebook em 3D. Entregue em 16:9, 1920 × 1080, com aproximadamente 28,5 segundos.

Analise o vídeo cena por cena antes de implementar. Observe como os elementos entram, ganham escala, mudam de perspectiva e conduzem à próxima composição. Reproduza esse nível de acabamento com elementos reconstruídos e editáveis.

A direção de arte deve manter os fundos brancos e pretos, os detalhes azuis, as sombras suaves e os gradientes discretos da referência. Use tipografia sem serifa com peso forte e bastante espaço livre. Os ícones coloridos, os cartões flutuantes e a interface devem ter profundidade, movimentos precisos e continuidade entre as cenas.

De 0 a 4 segundos: reproduza a abertura com frases curtas, centralizadas e sincronizadas com a voz: “Arquivos aqui.”, “Tarefas ali.” e “Tudo espalhado.” Alterne os fundos claros e escuros como na referência. Na terceira frase, a câmera recua e revela ícones de ferramentas distribuídos pelas bordas, reforçando a sensação de informações dispersas.

Locução: “Arquivos aqui. Tarefas ali. Tudo espalhado.”

De 4 a 7 segundos: use palavras em escala muito grande atravessando o enquadramento, com desfoque de movimento, para fazer a transição. Os ícones se organizam em uma composição circular e convergem para o símbolo do Notion. Termine com a marca centralizada sobre o fundo claro e um brilho azulado discreto.

Locução: “E se tudo ficasse junto?”

De 7 a 16 segundos: reproduza a criação de uma página. O título provisório dá lugar a “Campanha Black Friday”, digitado com cursor visível. Mostre a abertura do menu de blocos e a construção de um quadro de tarefas. A câmera recua para revelar a interface completa. Cursores identificados com nomes brasileiros se movimentam, e uma tarefa passa de “Em andamento” para “Concluído”, atualizando os contadores das colunas.

Locução: “Organize sua próxima campanha, distribua as tarefas e acompanhe cada etapa com o seu time.”

A interface deve apresentar um projeto coerente de uma equipe brasileira. Use estas adaptações:

| Elemento | Versão brasileira |
| --- | --- |
| Nome do espaço | Estúdio Aurora |
| Título do projeto | Campanha Black Friday |
| Colunas do quadro | A fazer, Em andamento, Concluído |
| Pessoas | Ana, Lucas e Bruno |
| Tarefas | Criar as artes, Revisar os textos, Programar os e-mails |
| Datas | 19/11, 21/11 e 27/11 |
| Comentário | Tudo pronto para publicar? |
| Notificação | Lucas comentou |
| Botão de colaboração | Compartilhar |

Traduza também menus, propriedades, mensagens e textos secundários. Ajuste a largura dos componentes ao português, preservando a hierarquia e a legibilidade.

De 16 a 22 segundos: a interface se encaixa na tela de um notebook 3D. Reproduza o movimento de câmera da referência, mostrando perspectiva, espessura da tela, teclado e acabamento metálico. Cartões relacionados ao projeto flutuam ao redor do computador. À esquerda, entram as palavras “Crie.”, “Planeje.” e “Faça acontecer.”, com a última expressão em azul. A câmera se aproxima da tela e revela uma interação entre os integrantes da equipe.

Locução: “Crie. Planeje. Faça acontecer. Todo mundo na mesma página.”

De 22 a 28,5 segundos: retome a tipografia em tela cheia. Mostre “Um só lugar.” sobre fundo claro, destacando “só lugar” em azul. Depois, “Todo o seu time.” sobre fundo escuro. Finalize com o símbolo e o nome Notion, seguidos do botão “Comece grátis” e da aproximação de um cursor.

Locução: “Um só lugar. Todo o seu time. Notion. Comece grátis.”

Grave uma voz brasileira natural, segura e próxima, com entonação de publicidade de tecnologia. Respeite as pausas entre as frases e sincronize as palavras com os acontecimentos visuais. Gere a voz primeiro para ajustar a montagem à sua duração, mantendo o ritmo da referência.

Reconstrua a interface com componentes individuais para animar digitação, cursores, menus, cartões, comentários e mudanças de estado. Modele o notebook com geometria e iluminação tridimensionais. Aplique sombras de contato, perspectiva consistente e desfoque de movimento nas transições rápidas.

Use trilha instrumental e efeitos sonoros licenciados ou originais, com cliques, movimentos e confirmações sincronizados. Entregue o MP4, o projeto editável e a locução separada. Revise todos os textos para garantir uma experiência inteiramente em português brasileiro.

---

## Seu produto em 3D — Nomad

Fonte: @o.bonatti, PDF, p. 8–9. Transcrição do prompt, com ajustes de quebras de linha e formatação.

Refaça o vídeo da Nomad com uma direção de arte mais moderna, elegante e sofisticada, combinando animação de produto em 3D, interfaces do aplicativo em movimento e transições cinematográficas. Mantenha os 15 segundos, formato vertical 1080 × 1920 e 60 fps.

Use o site enviado como referência para preservar a identidade da marca. Construa uma experiência visual em que o cartão físico, o cartão digital e a interface estejam conectados. A sofisticação deve aparecer nos materiais, na iluminação, na composição e na precisão dos movimentos.

O cartão precisa ser um objeto 3D real, com espessura, bordas arredondadas, textura fiel à referência, acabamento de superfície e reflexos controlados. Monte uma iluminação de estúdio com fontes grandes e suaves, luz de recorte e sombras de contato. Explore detalhes do chip e da superfície em enquadramentos próximos. Mantenha as proporções corretas e os elementos da marca perfeitamente legíveis.

Desenvolva também um smartphone 3D com uma interface baseada nas telas e funcionalidades presentes na referência. A interface deve funcionar como parte da narrativa: botões respondem ao toque, componentes mudam de estado, informações aparecem progressivamente e painéis se desprendem da tela para ocupar diferentes planos de profundidade. Use cantos arredondados, tipografia bem hierarquizada e transparências discretas.

De 0 a 3 segundos: comece com um macro extremo do cartão. Uma luz percorre sua superfície, revelando material, chip e detalhes da marca. A câmera desliza lateralmente e recua enquanto o cartão gira suavemente, revelando sua espessura. O fundo recebe um gradiente sutil da paleta da Nomad, com iluminação coerente com o produto.

De 3 a 7 segundos: o cartão se desloca e revela um smartphone em perspectiva. A câmera acompanha os dois objetos em um pequeno movimento orbital. O cartão físico se alinha à sua representação digital dentro da tela, criando uma transição contínua. A interface responde com uma interação clara: seleção, mudança de estado e abertura de um painel relacionado ao cartão.

De 7 a 11 segundos: aproxime a câmera da interface. Dois ou três componentes se desprendem da tela e flutuam em profundidades diferentes, como uma visualização das camadas do aplicativo. Anime uma sequência curta de interação baseada em uma funcionalidade real da referência, terminando em uma confirmação visual. Sincronize o preenchimento do botão, a mudança do ícone e a acomodação dos painéis. Preserve a leitura e mantenha o cartão visível como elemento principal.

De 11 a 15 segundos: os componentes retornam à interface em uma sequência coordenada. O smartphone recua e o cartão avança para a composição final, com uma última rotação suave e reflexos acompanhando o movimento. Finalize com o cartão, o smartphone e o logotipo, acompanhados de uma frase curta retirada do site. Mantenha os últimos 2 segundos estáveis.

Dê peso e continuidade aos movimentos. Use aceleração e desaceleração cuidadosas, sobreposição entre ações, motion blur nos deslocamentos rápidos e profundidade de campo discreta. Faça a câmera conduzir o olhar entre produto e interface. Reserve as áreas de maior contraste para o elemento principal de cada cena.

Inclua trilha eletrônica elegante e efeitos sonoros sutis para as interações, passagens de câmera e encaixes dos componentes. Revise especialmente os materiais do cartão, a qualidade das interfaces, a iluminação e a continuidade das transições. Entregue o MP4 final e o projeto editável.
