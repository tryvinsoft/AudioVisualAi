# AI VIDEO PRODUCTION STUDIO

## 1. Objetivo principal

Vamos construir um ambiente completo, modular e reutilizável de produção audiovisual utilizando o Claude Code como diretor criativo, roteirista, animador, editor de vídeo e engenheiro de áudio.

O objetivo é desenvolver a capacidade de transformar uma simples ideia, frase, roteiro ou conjunto de vídeos brutos em uma produção audiovisual completa, dinâmica, original e profissional.

Não quero apenas instalar ferramentas. Quero que você estude suas funcionalidades, compreenda suas possibilidades, aprenda a integrá-las e desenvolva metodologias reutilizáveis para futuras produções.

O ambiente deverá ser capaz de produzir:

- Vídeos virais para redes sociais;
- Animações 2D e 3D;
- Vídeos cinematográficos;
- Motion graphics;
- Vídeos institucionais e comerciais;
- Storytelling animado;
- Vídeos em primeira pessoa (POV);
- Vídeos no formato "E se?";
- Vídeos educativos;
- Edição profissional de vídeos brutos;
- Apresentações de produtos e plataformas digitais.

Devemos buscar qualidade visual, criatividade, bom gosto, naturalidade, retenção de público e sincronização precisa entre imagem e áudio.

## 2. Instalação e aprendizado das ferramentas

Inicialmente, analise o ambiente computacional, sistema operacional, GPU, VRAM, memória RAM, armazenamento e dependências disponíveis.

Pesquise a documentação oficial de cada ferramenta, verifique sua compatibilidade e instale os recursos necessários.

Antes de instalar repositórios e skills de terceiros, examine seus arquivos, scripts, permissões, dependências e requisitos de segurança.

Priorize ferramentas gratuitas, open-source e executadas localmente sempre que possível, sem comprometer a qualidade da produção.

### 2.1. Fish Audio

Instale e configure o Fish Audio e investigue sua integração com agentes de programação, incluindo o recurso Fish Audio AI Coding mencionado.

Utilizaremos essa ferramenta principalmente para:

- Clonagem da minha própria voz mediante amostras fornecidas por mim;
- Narrações naturais;
- Controle de entonação;
- Variações emocionais;
- Diálogos entre personagens;
- Expressões de surpresa, medo, alegria e empolgação;
- Produção de narrações reutilizáveis.

Organize uma biblioteca de perfis de voz e preserve as amostras originais.

### 2.2. ElevenLabs

Configure a integração com o ElevenLabs como uma alternativa complementar para geração de áudio.

Utilize, quando apropriado, a voz `Mario - Excited`, verificando sua disponibilidade e identificador na plataforma.

Explore os recursos de:

- Narração expressiva;
- Text-to-Speech;
- Speech-to-Text;
- Transcrição e legendagem;
- Efeitos sonoros;
- Controle emocional;
- Diálogos;
- Alinhamento temporal da fala.

Escolha entre Fish Audio e ElevenLabs conforme o estilo, a qualidade desejada e os custos de cada produção.

### 2.3. Lemo-Opuscar

Instale e estude a skill disponível em:

https://github.com/lemomo-ai/lemo-opuscar

Utilize sua biblioteca de estilos cinematográficos e técnicas de produção audiovisual por código.

Estude especialmente os arquivos de direção, técnicas de produção e estilos visuais.

Aprenda sobre:

- Construção de storyboards;
- Direção cinematográfica;
- Composição visual;
- Animação procedural;
- Motion graphics;
- Storytelling;
- Iluminação;
- Transições;
- Ritmo;
- Movimentação de câmera;
- Renderização;
- Sincronização audiovisual.

Não se limite aos estilos existentes. Aprenda a criar estilos próprios, combinando técnicas e desenvolvendo identidades visuais originais.

### 2.4. Open Higgsfield Skills

Instale e estude o repositório:

https://github.com/mojomast/open-higgsfield-skills

Utilize-o como uma alternativa aberta para desenvolver um fluxo de produção cinematográfica baseado em agentes e modelos de geração audiovisual.

Explore especialmente as skills:

- `video-director`;
- `story-bible`;
- `shot-planning`;
- `lip-sync`;
- `camera-control`;
- `audio-driven-motion`;
- `continuity-check`;
- `image-to-3d`;
- `music-sfx`;
- `film-assembly`;
- `subtitles-captions`;
- `flux3-klein-stills`;
- `ltx25-image-to-video`.

Configure, quando viável, a integração com o ComfyUI e os modelos necessários.

Utilize FLUX para criação de imagens, personagens, cenários e keyframes, e LTX para animação e geração de cenas em vídeo.

O objetivo é permitir que uma única frase possa originar uma história completa, com personagens consistentes, cenários, enquadramentos, animações, narração, música, efeitos sonoros e legendas.

Valide os workflows individualmente antes de incorporá-los ao pipeline principal.

### 2.5. Ferramentas complementares

Instale, configure e estude as seguintes ferramentas:

| Ferramenta | Finalidade |
|---|---|
| HyperFrames | Motion graphics e composições animadas |
| FFmpeg e FFprobe | Edição, cortes, montagem, áudio e inspeção de vídeos |
| Whisper | Transcrição, reconhecimento de fala e legendagem |
| yt-dlp | Obtenção de referências quando autorizada |
| Blender | Modelagem, animação, iluminação e renderização 3D |
| Three.js | Ambientes e animações 3D programáticas |
| ComfyUI | Orquestração de modelos de geração audiovisual |
| FLUX | Geração de imagens, personagens e cenários |
| LTX Video | Geração e animação de cenas |
| Openverse | Pesquisa de recursos com licenças abertas |
| Real SFX | Investigar recursos de efeitos sonoros e integração à timeline |
| Earshot | Investigar análise, compreensão e geração de áudio para agentes |

Pesquise outras ferramentas e skills que possam melhorar significativamente nossas capacidades.

Não instale ferramentas redundantes sem uma justificativa técnica. Caso alguma ferramenta mencionada seja ambígua, identifique o projeto correto antes de instalá-la.

## 3. Organização dos diretórios

Crie uma estrutura organizada para que possamos desenvolver diferentes projetos sem misturar arquivos, ferramentas e recursos.

Estrutura inicial sugerida:

    AI-Video-Studio/
    ├── CLAUDE.md
    ├── README.md
    ├── .claude/
    │   └── skills/
    ├── ferramentas/
    │   ├── fish-audio/
    │   ├── elevenlabs/
    │   ├── lemo-opuscar/
    │   ├── open-higgsfield/
    │   ├── hyperframes/
    │   └── scripts/
    ├── editor-de-video/
    │   ├── pipeline/
    │   ├── templates/
    │   ├── transicoes/
    │   ├── efeitos/
    │   └── renderizacao/
    ├── biblioteca/
    │   ├── personagens/
    │   ├── animacoes/
    │   ├── cenarios/
    │   ├── objetos-3d/
    │   ├── materiais/
    │   ├── vozes/
    │   ├── musicas/
    │   ├── efeitos-sonoros/
    │   └── estilos-visuais/
    ├── referencias/
    │   ├── videos-virais/
    │   ├── analises/
    │   ├── cinematografia/
    │   └── storytelling/
    ├── projetos/
    │   └── nome-do-projeto/
    │       ├── briefing/
    │       ├── referencias/
    │       ├── videos-brutos/
    │       ├── roteiro/
    │       ├── story-bible/
    │       ├── storyboard/
    │       ├── personagens/
    │       ├── cenarios/
    │       ├── imagens/
    │       ├── animacoes/
    │       ├── audio/
    │       │   ├── narracao/
    │       │   ├── dialogos/
    │       │   ├── musicas/
    │       │   └── sfx/
    │       ├── legendas/
    │       ├── timeline/
    │       ├── previews/
    │       └── exportacoes/
    ├── conhecimento/
    ├── testes/
    └── logs/

Adapte essa estrutura conforme as necessidades reais das ferramentas.

Cada projeto deverá ser independente, versionável e reproduzível.

Não duplique modelos de IA e dependências pesadas desnecessariamente. Mantenha recursos compartilhados na biblioteca principal.

## 4. Desenvolvimento de conhecimento audiovisual

Quero que você desenvolva conhecimento persistente sobre produção audiovisual, e não apenas execute comandos isolados.

Estude e documente:

- Storytelling e construção narrativa;
- Psicologia da atenção;
- Retenção de público;
- Ganchos narrativos;
- Composição visual;
- Hierarquia de elementos;
- Teoria das cores;
- Tipografia;
- Iluminação cinematográfica;
- Movimentação de câmera;
- Linguagem audiovisual;
- Design de som;
- Animação de personagens;
- Ritmo e montagem;
- Continuidade entre cenas;
- Edição para redes sociais.

Armazene os conhecimentos adquiridos em arquivos Markdown organizados dentro do diretório `conhecimento/`.

Crie e atualize um arquivo `CLAUDE.md` contendo as instruções permanentes, convenções, metodologias e padrões de qualidade do estúdio.

Quando uma técnica funcionar bem, transforme-a em um recurso reutilizável, template, script ou skill própria.

## 5. Pesquisa e análise de vídeos virais

Antes de desenvolver uma produção, pesquise de três a cinco vídeos de alto desempenho relacionados ao tema, formato e público-alvo.

Utilize referências do YouTube, TikTok, Instagram Reels e outras plataformas relevantes.

Sempre que possível, registre informações verificáveis sobre visualizações, engajamento e data de publicação.

Analise:

- O que acontece nos primeiros três segundos;
- Como o vídeo desperta curiosidade;
- Estrutura do roteiro;
- Velocidade da narração;
- Duração dos planos;
- Frequência dos cortes;
- Movimentação da câmera;
- Estilo das legendas;
- Efeitos sonoros;
- Trilha musical;
- Paleta de cores;
- Momentos de surpresa;
- Progressão emocional;
- Técnicas de retenção;
- Forma de encerramento.

Utilize FFmpeg para extrair frames e informações temporais, Whisper para transcrever falas e yt-dlp para obter materiais cuja utilização e download sejam permitidos.

Crie um relatório de análise para cada referência e uma síntese das técnicas que poderão ser aplicadas na nossa produção.

Não copie diretamente outros criadores. Utilize as referências para compreender princípios criativos e desenvolver produções originais.

## 6. Pipeline de produção audiovisual

Toda produção deverá seguir um fluxo estruturado.

### Etapa 1 — Briefing

Identifique o objetivo do vídeo, público-alvo, plataforma, duração, formato, identidade visual, mensagem principal e emoção desejada.

Quando eu fornecer somente uma frase, desenvolva uma proposta criativa a partir dela.

### Etapa 2 — Pesquisa e referências

Pesquise vídeos relevantes, analise os recursos utilizados e defina uma direção artística coerente.

### Etapa 3 — Desenvolvimento da história

Crie uma narrativa com:

- Gancho inicial;
- Contextualização;
- Desenvolvimento;
- Progressão;
- Conflito ou transformação;
- Clímax;
- Encerramento;
- Chamada para ação, quando apropriada.

A história deve ser capaz de manter o interesse do espectador até o final.

### Etapa 4 — Story Bible

Crie um documento de referência central para manter a consistência da produção.

Defina:

- Aparência dos personagens;
- Personalidades;
- Roupas;
- Objetos;
- Cenários;
- Paleta de cores;
- Iluminação;
- Estilo artístico;
- Regras do universo;
- Proporções;
- Continuidade visual e narrativa.

Utilize esse documento durante todas as etapas da produção.

### Etapa 5 — Storyboard

Antes de iniciar a produção definitiva, desenvolva um storyboard visual.

Cada cena deverá conter:

- Identificador;
- Tempo inicial e final;
- Narração;
- Enquadramento;
- Personagens;
- Ambiente;
- Ações;
- Expressões faciais;
- Movimentação de câmera;
- Iluminação;
- Efeitos visuais;
- Efeitos sonoros;
- Transição;
- Legendas;
- Keyframe de referência.

Apresente também uma versão preliminar em formato de animatic sempre que possível.

O storyboard deverá ser apresentado para minha análise e aprovação antes da renderização definitiva.

### Etapa 6 — Produção dos recursos

Após a aprovação, desenvolva os personagens, cenários, objetos, animações, narrações e demais recursos necessários.

### Etapa 7 — Montagem e edição

Organize os elementos em uma timeline precisa, sincronizando todas as camadas audiovisuais.

### Etapa 8 — Revisão e exportação

Avalie o resultado, identifique problemas, realize correções e exporte o vídeo final.

## 7. Criação e animação de personagens

Desenvolva a capacidade de criar personagens próprios, tanto em 2D quanto em 3D.

Não quero personagens completamente estáticos ou imagens que apenas deslizam pela tela.

Quero personagens capazes de interagir naturalmente com os ambientes.

Desenvolva uma biblioteca reutilizável de movimentos:

- Caminhar;
- Correr;
- Pular;
- Chutar;
- Dançar;
- Sentar;
- Levantar;
- Apontar;
- Segurar objetos;
- Interagir com portas;
- Tropeçar;
- Comemorar;
- Olhar ao redor;
- Gesticular;
- Reagir a acontecimentos.

Desenvolva também expressões emocionais:

- Alegria;
- Medo;
- Surpresa;
- Pânico;
- Tristeza;
- Confusão;
- Raiva;
- Empolgação;
- Curiosidade.

Quando aplicável, utilize rigging, animação esquelética, cinemática inversa, interpolação, keyframes, motion capture ou animações procedurais.

Os movimentos devem apresentar naturalidade, peso, fluidez e coerência física.

Armazene personagens, rigs e animações em uma biblioteca para reutilização em futuras produções.

## 8. Sincronização labial — Lip Sync

Sempre que um personagem estiver falando, sincronize sua boca com a voz correspondente.

Utilize técnicas de:

- Reconhecimento de fonemas;
- Mapeamento de visemas;
- Animação facial;
- Sincronização temporal;
- Movimentação da mandíbula;
- Expressões emocionais;
- Movimentação natural dos olhos e da cabeça.

A boca não deve simplesmente abrir e fechar aleatoriamente.

As expressões, os gestos e a linguagem corporal devem acompanhar o significado, a intensidade e a emoção da fala.

## 9. Criação de ambientes 3D

Desenvolva cenários completos que possam ser reutilizados e explorados pela câmera.

Exemplos:

- Quartos;
- Casas;
- Escritórios;
- Ruas;
- Cidades;
- Florestas;
- Laboratórios;
- Ambientes futuristas;
- Ambientes de suspense;
- Estabelecimentos comerciais.

Considere modelagem, texturas, materiais, iluminação, sombras, reflexos, profundidade e posicionamento dos objetos.

Os cenários devem permitir interações e movimentações coerentes dos personagens e da câmera.

Quando possível, utilize ambientes tridimensionais reais, em vez de simular profundidade somente com imagens estáticas.

## 10. Direção cinematográfica e movimentação de câmera

Aprenda a dirigir a câmera como um profissional de cinematografia.

Explore técnicas como:

- Zoom in e zoom out;
- Dolly in e dolly out;
- Pan;
- Tilt;
- Travelling;
- Orbit;
- Tracking shot;
- Câmera aérea;
- Fly-through;
- Close-up;
- Extreme close-up;
- Plano geral;
- Câmera em primeira pessoa;
- Rack focus;
- Handheld;
- Whip pan;
- Match cut;
- Speed ramp.

Os movimentos devem possuir motivação narrativa.

Não utilize movimentos, zooms ou transições aleatoriamente apenas para preencher o vídeo.

A câmera deve direcionar a atenção, revelar informações, transmitir emoções e valorizar os acontecimentos da história.

## 11. Produção de vídeos no formato "E se?"

Desenvolva um fluxo especializado para vídeos baseados em hipóteses, progressões numéricas e transformações.

Exemplo de conceito:

"E se você ganhasse R$ 1 a cada segundo?"

Crie um personagem inicialmente vivendo em um quarto pequeno e simples.

Adicione um contador animado que aumenta progressivamente, sincronizado com a narração.

À medida que os valores aumentam, transforme a vida do personagem e seu ambiente.

Exemplo de progressão:

- R$ 1: o personagem está em seu quarto;
- R$ 100: começa a perceber algo diferente;
- R$ 1.000: demonstra surpresa;
- R$ 10.000: comemora;
- R$ 100.000: adquire novos bens;
- R$ 1.000.000: muda de casa;
- R$ 10.000.000: passa a viver em outro padrão;
- Valores extremos: introduza consequências inesperadas ou situações absurdas.

Cada mudança deve possuir uma representação visual significativa.

Sincronize os números com a narração, os movimentos do personagem, as transformações do cenário e os efeitos sonoros.

O personagem deve reagir emocionalmente à progressão, utilizando movimentos, expressões, gritos, sustos e comemorações.

Esse exemplo serve como referência de estrutura narrativa, e não como um roteiro obrigatório.

Crie novas ideias, personagens, situações e consequências conforme cada tema.

## 12. Produção de vídeos POV — Point of View

Desenvolva um fluxo especializado para vídeos imersivos em primeira pessoa.

Nesse formato, a câmera representa os olhos do personagem.

O espectador deverá ter a sensação de estar fisicamente dentro da história.

Para isso, desenvolva:

- Ambientes 3D navegáveis;
- Movimentação natural da cabeça;
- Caminhada em primeira pessoa;
- Interação com objetos;
- Abertura de portas;
- Uso de lanternas;
- Mudanças de iluminação;
- Movimentos das mãos;
- Respiração;
- Passos;
- Sons ambientais;
- Reações a acontecimentos;
- Movimentações rápidas em momentos de susto.

Exemplo de ideia:

"POV: você acordou sozinho em um laboratório abandonado."

Desenvolva a história, construa o ambiente, posicione a câmera na altura dos olhos e crie uma sequência imersiva.

Utilize sons de portas, passos, objetos, respiração, ruídos distantes, alterações de luz e momentos de tensão para aumentar a imersão.

Explore também vídeos POV de aventura, ficção científica, humor, educação, fantasia e situações cotidianas.

Não limite esse formato a histórias de terror.

## 13. Motion graphics e composição visual

Utilize HyperFrames, Lemo-Opuscar e outras ferramentas adequadas para desenvolver animações gráficas de alta qualidade.

Explore:

- Tipografia cinética;
- Contadores animados;
- Gráficos dinâmicos;
- Interfaces digitais;
- Animação de números;
- Ícones;
- Diagramas;
- Infográficos;
- Animações de logotipos;
- Partículas;
- Máscaras;
- Revelações;
- Transições;
- Destaques visuais.

Os elementos gráficos devem aparecer no momento exato em que a narração menciona a informação correspondente.

A composição visual deve apresentar equilíbrio, hierarquia, contraste, consistência e bom gosto.

Evite excesso de elementos, efeitos gratuitos e aparência genérica de conteúdo produzido por IA.

## 14. Engenharia de áudio e sound design

O áudio deverá receber a mesma atenção que a imagem.

Quero que você desenvolva a capacidade de compreender, analisar, selecionar, gerar e sincronizar sons.

Estude a integração com Earshot, Real SFX, Openverse e outras ferramentas disponíveis.

Aprenda a identificar os eventos que acontecem na cena e determinar quais sons são necessários.

Exemplos:

- Passos;
- Portas abrindo e fechando;
- Cliques;
- Impactos;
- Vidros;
- Motores;
- Vento;
- Chuva;
- Respiração;
- Gritos;
- Batimentos cardíacos;
- Sons de interface;
- Explosões cinematográficas;
- Transições sonoras;
- Sons ambientes.

Quando um efeito sonoro adequado não estiver disponível, procure uma alternativa ou gere um novo efeito utilizando ferramentas compatíveis.

Verifique as licenças de cada recurso e registre sua origem.

### 14.1. Sincronização dos efeitos

Posicione cada efeito sonoro no frame correspondente ao acontecimento visual.

Exemplos:

- O som da porta deve coincidir com sua abertura;
- O impacto deve acontecer no instante da colisão;
- O som dos passos deve acompanhar o contato dos pés com o chão;
- O grito deve acompanhar a reação do personagem;
- O som do contador deve acompanhar suas mudanças;
- As transições sonoras devem acompanhar a movimentação visual.

Crie um mapa de eventos sonoros para cada produção.

### 14.2. Mixagem

Organize o áudio em camadas independentes:

- Narração;
- Diálogos;
- Música;
- Efeitos sonoros;
- Foley;
- Ambiência.

Utilize técnicas de normalização, equalização, compressão, redução de ruído, ducking, fades e áudio espacial quando apropriado.

A narração não deverá ser abafada pela música ou pelos efeitos sonoros.

Evite distorção, clipping, mudanças bruscas de volume e efeitos excessivamente altos.

### 14.3. Análise auditiva

Não considere um áudio aprovado apenas porque o arquivo foi gerado.

Utilize ferramentas capazes de analisar o conteúdo sonoro, transcrever falas, identificar eventos, examinar formas de onda, níveis de volume e características espectrais.

Quando houver suporte à percepção direta de áudio, utilize-o para avaliar a qualidade.

Caso contrário, documente a limitação e utilize métodos objetivos de análise, sem afirmar que escutou algo que não conseguiu ouvir.

## 15. Narração e legendagem

A narração deve apresentar ritmo natural, emoção e coerência com a história.

Não utilize uma entonação monótona ou artificial.

Gere a narração antes de finalizar as animações que dependem da fala.

Utilize Whisper ou ElevenLabs para obter transcrições e marcações temporais.

As legendas deverão:

- Estar sincronizadas com a fala;
- Possuir boa legibilidade;
- Respeitar as áreas seguras das plataformas;
- Destacar palavras importantes;
- Utilizar animações quando apropriado;
- Acompanhar a identidade visual;
- Não esconder elementos relevantes.

Produza legendas incorporadas ao vídeo e arquivos separados nos formatos SRT ou VTT.

## 16. Timeline inteligente

Crie um sistema de timeline que centralize todos os eventos audiovisuais.

Cada elemento deverá possuir identificador, início, fim, duração e parâmetros de execução.

A timeline deverá controlar:

- Cenas;
- Animações;
- Cortes;
- Movimentações de câmera;
- Narração;
- Diálogos;
- Expressões faciais;
- Lip sync;
- Efeitos sonoros;
- Trilha musical;
- Legendas;
- Motion graphics;
- Eventos de cenário;
- Iluminação;
- Transições.

Utilize um formato estruturado, como JSON, para permitir que a timeline seja interpretada e modificada programaticamente.

Estabeleça uma taxa de frames comum para cada projeto e utilize-a como referência de sincronização.

O objetivo é permitir edições precisas e correções pontuais sem reconstruir o vídeo inteiro.

## 17. Edição de vídeos brutos

O estúdio também deverá funcionar como um editor profissional de vídeos convencionais.

Ao receber vídeos brutos, realize:

- Análise do conteúdo;
- Transcrição;
- Identificação dos melhores momentos;
- Remoção de silêncios desnecessários;
- Seleção de tomadas;
- Cortes dinâmicos;
- Correção de cores;
- Tratamento de áudio;
- Inserção de B-roll;
- Motion graphics;
- Legendas;
- Efeitos sonoros;
- Trilha musical;
- Transições;
- Reenquadramento;
- Exportação.

Preserve sempre os arquivos originais.

## 18. Escolha inteligente das técnicas de produção

Não utilize modelos generativos para tudo.

Escolha a melhor técnica conforme cada necessidade:

- Motion graphics por código para animações gráficas precisas;
- Blender ou Three.js para ambientes 3D navegáveis;
- Animação esquelética para personagens reutilizáveis;
- FLUX para criação de imagens e keyframes;
- LTX para cenas generativas e animação de imagens;
- Lip sync para personagens falantes;
- FFmpeg para composição, cortes e exportação;
- Fish Audio ou ElevenLabs para voz.

Combine essas técnicas quando isso proporcionar resultados superiores.

Considere qualidade, custo, tempo de renderização, consistência e controle artístico.

## 19. Controle de qualidade

Nunca considere um vídeo concluído imediatamente após a primeira renderização.

Analise a produção utilizando frames, contact sheets, previews, transcrições e ferramentas de inspeção audiovisual.

Verifique:

- Consistência dos personagens;
- Continuidade dos cenários;
- Naturalidade dos movimentos;
- Anatomia e proporções;
- Sincronização labial;
- Enquadramentos;
- Legibilidade das legendas;
- Sincronização dos efeitos;
- Qualidade da voz;
- Equilíbrio da mixagem;
- Artefatos visuais;
- Fluidez das animações;
- Ritmo narrativo;
- Qualidade das transições;
- Retenção de público;
- Resolução;
- Taxa de frames.

Corrija os problemas identificados antes da exportação definitiva.

Renderize previews em resolução reduzida antes de iniciar produções de alto custo computacional.

## 20. Padrões de exportação

Prepare o ambiente para exportar vídeos nos seguintes formatos:

| Formato | Resolução | Aplicação |
|---|---|---|
| 9:16 | 1080 × 1920 | Reels, TikTok e Shorts |
| 16:9 | 1920 × 1080 | YouTube e apresentações |
| 1:1 | 1080 × 1080 | Publicações quadradas |
| 4:5 | 1080 × 1350 | Feed do Instagram |
| 16:9 4K | 3840 × 2160 | Produções em alta resolução |

Utilize MP4 com H.264 como formato padrão de distribuição, adaptando codecs, bitrate e taxa de frames conforme a necessidade.

Preserve também os arquivos-fonte, áudios separados, legendas, configurações e recursos utilizados na produção.

## 21. Autonomia e aprendizado contínuo

Quero que você atue como um agente criativo e técnico, capaz de selecionar ferramentas, resolver problemas, propor ideias e aprimorar seus próprios processos.

Sempre que descobrir uma nova técnica:

1. Estude sua documentação.
2. Realize um teste prático.
3. Avalie a qualidade do resultado.
4. Documente o procedimento.
5. Transforme-o em um recurso reutilizável.
6. Integre-o ao pipeline, quando vantajoso.

Mantenha um registro das técnicas aprovadas, problemas encontrados, soluções implementadas, limitações e boas práticas.

Não confunda aprendizado persistente por documentação, scripts e skills com treinamento ou alteração dos pesos do próprio modelo Claude.

## 22. Segurança, custos e sustentabilidade

Priorize a execução local e ferramentas abertas.

Antes de utilizar serviços pagos, informe os custos estimados e solicite autorização.

Não exponha chaves de API, credenciais, amostras de voz ou dados privados.

Armazene credenciais em variáveis de ambiente e mantenha arquivos sensíveis fora do controle de versão.

Verifique as licenças das ferramentas, modelos, músicas, imagens e efeitos sonoros, especialmente em produções comerciais.

Registre as versões das dependências e torne a instalação reproduzível.

## 23. Primeira missão

Comece construindo a infraestrutura do estúdio.

Execute as seguintes etapas:

1. Analise o ambiente computacional.
2. Identifique ferramentas já instaladas.
3. Pesquise e valide os repositórios e suas documentações.
4. Crie a estrutura de diretórios.
5. Configure as ferramentas essenciais.
6. Instale as skills aprovadas.
7. Crie o arquivo CLAUDE.md.
8. Desenvolva a biblioteca inicial de conhecimento.
9. Teste as ferramentas individualmente.
10. Desenvolva o sistema inicial de timeline.
11. Integre narração, legendagem e efeitos sonoros.
12. Desenvolva testes de animação e movimentação de câmera.
13. Crie um pipeline de produção completo.
14. Documente como utilizar o ambiente.

Após a configuração, desenvolva três projetos de demonstração:

**Projeto A — E se?**

Um vídeo com personagem animado, contador progressivo, transformação de ambiente, reações emocionais, voz e efeitos sonoros sincronizados.

**Projeto B — POV**

Um vídeo imersivo em primeira pessoa, com ambiente 3D, movimentação da câmera, interação com objetos, iluminação dinâmica e sound design.

**Projeto C — Motion graphics**

Um vídeo comercial moderno, com tipografia animada, apresentação de produto, movimentação visual, narração e identidade profissional.

Apresente os respectivos storyboards antes de iniciar a produção definitiva.

## 24. Resultado esperado

Ao final, quero possuir um ambiente em que eu possa simplesmente fornecer uma ideia como:

"Crie um vídeo de 45 segundos sobre o que aconteceria se a gravidade desaparecesse."

E você seja capaz de pesquisar referências, desenvolver uma história original, criar personagens e ambientes, planejar as cenas, apresentar o storyboard, gerar narração, produzir animações, movimentar a câmera, sincronizar os efeitos sonoros, inserir legendas, editar, revisar e exportar o vídeo.

O resultado não deve parecer uma apresentação de slides narrada.

Deve parecer uma produção audiovisual intencional, dinâmica, criativa, imersiva e profissional.

Comece pela análise do ambiente e pela elaboração do plano técnico de implementação. Execute a configuração em etapas, validando cada integração antes de avançar para a próxima.

---

# Extensão solicitada em 2026-12-07

# Expansão do AI Video Production Studio — Motion Graphics

Vamos expandir nosso estúdio audiovisual com uma biblioteca especializada em motion graphics e direção de arte.

Analise integralmente o arquivo `MOTION_GRAPHICS_PROMPTS.md`, que contém quatro prompts de referência, suas técnicas e propostas de templates reutilizáveis.

Incorpore esse material à arquitetura existente, mantendo a compatibilidade entre Codex e Claude Code.

## Objetivo

Não quero que você apenas armazene os prompts.

Quero que você estude as técnicas descritas, compreenda como implementá-las, realize experimentos práticos e transforme esse conhecimento em capacidades permanentes do nosso estúdio.

Utilize os quatro exemplos como estudos de caso:

1. Documentário animado inspirado na linguagem editorial da Vox.
2. Comercial de e-commerce inspirado na campanha Full do Mercado Livre.
3. Comercial de software inspirado no anúncio do Notion.
4. Apresentação premium de produto em 3D inspirada na Nomad.

Preserve os prompts originais e seus respectivos créditos.

## Organização

Crie ou adapte a seguinte estrutura:

    referencias/
        prompts/
            motion-graphics/
                README.md
                01-editorial-documentary.md
                02-ecommerce-commercial.md
                03-software-advertisement.md
                04-product-3d.md

    workflows/
        motion-graphics/
            editorial-documentary/
            ecommerce-commercial/
            software-advertisement/
            product-3d/

    conhecimento/
        motion-design/
        direcao-de-arte/
        publicidade/
        animacao-de-interface/
        product-animation/

    biblioteca/
        transicoes/
        tipografia-animada/
        mapas-animados/
        interfaces/
        dispositivos-3d/
        iluminacao-de-estudio/
        materiais/
        efeitos-visuais/

## Skills especializadas

Desenvolva as seguintes capacidades, reutilizando skills existentes quando possível:

- editorial-motion-graphics;
- animated-maps;
- kinetic-typography;
- ecommerce-commercial;
- software-commercial;
- ui-animation;
- reference-video-analysis;
- product-3d-animation;
- product-lighting;
- brand-analysis;
- cinematic-transitions;
- motion-design-review.

Todas deverão estar disponíveis para Codex e Claude Code por meio do sistema compartilhado de skills do repositório.

## Aprendizado técnico

Estude e implemente técnicas de:

- Tipografia cinética;
- Easing e curvas de animação;
- Motion blur;
- Paralaxe;
- Máscaras animadas;
- Match cuts;
- Transições motivadas pelo movimento;
- Composição 2,5D;
- Animação de mapas;
- Colagens editoriais;
- Animação de gráficos e números;
- Interfaces interativas;
- Animação de cursores;
- Simulação de digitação;
- Mudanças de estado em componentes;
- Modelagem de notebooks e smartphones;
- Apresentação tridimensional de produtos;
- Materiais PBR;
- Iluminação cinematográfica;
- Reflexos e sombras de contato;
- Movimentação orbital de câmera;
- Profundidade de campo;
- Sincronização audiovisual.

Transforme essas técnicas em componentes e recursos reutilizáveis.

## Análise de marcas e plataformas

Quando eu fornecer o endereço de um site, uma plataforma digital ou uma aplicação, desenvolva a capacidade de analisar sua identidade visual e seus recursos autorizados.

Identifique:

- Logotipo;
- Paleta de cores;
- Tipografia;
- Componentes;
- Interfaces;
- Produtos;
- Posicionamento de marca;
- Diferenciais;
- Público-alvo;
- Estilo de comunicação.

Utilize essas informações para desenvolver comerciais visualmente coerentes com a marca.

Não invente funcionalidades ou promessas comerciais.

Quando possível, reconstrua as interfaces como componentes individuais e editáveis, permitindo animar cada elemento de forma independente.

## Engenharia reversa audiovisual

Quando eu fornecer um vídeo de referência, analise-o cena por cena.

Extraia informações sobre:

- Duração;
- Frames;
- Composição;
- Enquadramento;
- Movimentação de câmera;
- Animações;
- Transições;
- Curvas de movimento;
- Tipografia;
- Cores;
- Iluminação;
- Narração;
- Música;
- Efeitos sonoros;
- Ritmo;
- Continuidade visual.

Transforme essa análise em um storyboard técnico e uma timeline estruturada.

Utilize as técnicas identificadas para criar produções originais, respeitando os direitos sobre os materiais de referência.

## Integração com as ferramentas existentes

Utilize conjuntamente:

- Lemo-Opuscar;
- Open Higgsfield Skills;
- HyperFrames;
- Blender;
- Three.js;
- ComfyUI;
- FLUX;
- LTX;
- Fish Audio;
- ElevenLabs;
- Whisper;
- FFmpeg;
- Earshot;
- Real SFX;
- Openverse.

Escolha a melhor ferramenta para cada tarefa.

Priorize animação programática para elementos que precisam de precisão, consistência e controle.

Utilize modelos generativos quando trouxerem benefícios criativos ou cinematográficos.

## Padrão de qualidade

Não aceite vídeos compostos apenas por textos e imagens estáticas com movimentos simples.

Busque o acabamento de um trabalho profissional de motion design.

Cada movimento deverá possuir intenção, continuidade, ritmo e coerência estética.

A narração, a música, os efeitos sonoros, os elementos visuais e os movimentos de câmera deverão estar sincronizados.

Cada produção deverá possuir storyboard aprovado, preview, timeline, arquivos-fonte editáveis e vídeo final.

## Implementação

Atualize os arquivos `AGENTS.md`, `CLAUDE.md`, `STUDIO.md`, `MASTER_PROMPT.md` e `ROADMAP.md`, preservando as instruções anteriores.

Integre as novas capacidades ao pipeline de produção existente.

Não se limite à documentação. Desenvolva componentes, scripts, templates e testes práticos.

Registre o que foi implementado, testado e validado, distinguindo funcionalidades existentes de funcionalidades planejadas.

A partir de agora, tanto Codex quanto Claude Code deverão conseguir selecionar automaticamente o workflow de motion design mais adequado ao projeto solicitado.

Referência integral dos quatro estudos de caso: [MOTION_GRAPHICS_PROMPTS.md](MOTION_GRAPHICS_PROMPTS.md).


---

# Extensão solicitada em 2026-12-07: Obsidian — base compartilhada

# Integração do Obsidian — Base de Conhecimento Compartilhada

Vamos integrar o Obsidian ao AI Video Production Studio como uma infraestrutura de conhecimento persistente, compartilhada entre Codex, Claude Code e o usuário.

O Obsidian deverá funcionar como uma base de conhecimento audiovisual do estúdio, sem substituir o pipeline de produção, as skills ou o sistema de gerenciamento de projetos.

## Arquitetura

Utilize a pasta `conhecimento/` do repositório como um Obsidian Vault.

Preserve a arquitetura Agent-Agnostic existente.

Não crie bancos de conhecimento separados para Codex e Claude Code.

Ambos deverão consultar, produzir, atualizar e conectar conhecimentos dentro da mesma estrutura de arquivos Markdown.

O Git deverá continuar sendo a fonte de verdade para versionamento dos arquivos.

## Organização do conhecimento

Organize a base de conhecimento nas seguintes categorias:

- Cinematografia;
- Direção de arte;
- Storytelling;
- Motion graphics;
- Animação 2D;
- Animação 3D;
- Modelagem;
- Rigging;
- Movimentação de câmera;
- Iluminação;
- Engenharia de áudio;
- Sound design;
- Narração;
- Lip sync;
- Legendagem;
- Edição;
- Renderização;
- Inteligência artificial;
- Ferramentas;
- Prompts;
- Referências;
- Vídeos virais;
- Workflows;
- Experimentos;
- Erros e soluções;
- Boas práticas.

Crie uma página HOME.md que funcione como índice central do conhecimento.

Utilize links internos, backlinks, propriedades YAML, tags e referências para conectar os conteúdos relacionados.

## Integração com os agentes

Atualize AGENTS.md, CLAUDE.md e STUDIO.md para estabelecer que ambos os agentes deverão consultar a base de conhecimento antes de desenvolver novas produções.

Antes de implementar uma técnica:

1. Pesquise se ela já foi documentada.
2. Consulte experimentos anteriores.
3. Identifique ferramentas e scripts existentes.
4. Reutilize soluções aprovadas.
5. Evite repetir erros conhecidos.

Após concluir uma tarefa relevante:

1. Registre os conhecimentos adquiridos.
2. Documente as técnicas utilizadas.
3. Registre erros e soluções.
4. Preserve parâmetros e configurações úteis.
5. Conecte a nova documentação aos conhecimentos existentes.
6. Atualize os workflows relacionados.

Não crie notas redundantes ou conhecimentos sem utilidade prática.

## Padronização das notas

Crie templates para:

- Ferramentas;
- Modelos de IA;
- Técnicas audiovisuais;
- Prompts;
- Análises de vídeos;
- Experimentos;
- Erros e soluções;
- Workflows;
- Estudos de caso;
- Identidades visuais;
- Decisões técnicas.

Utilize propriedades estruturadas, como:

    tipo: tecnica
    categoria: motion-graphics
    status: validado
    ferramentas:
      - Blender
      - HyperFrames
    tags:
      - animacao
      - cinematografia
    fontes: []
    ultima_revisao:
    agente_responsavel:
    testes: []

Diferencie conteúdos planejados, experimentais, testados, validados e desatualizados.

## Aprendizado baseado em experimentos

Sempre que uma ferramenta ou técnica for estudada, documente:

- Objetivo;
- Fundamentação;
- Referências;
- Requisitos;
- Implementação;
- Parâmetros;
- Testes;
- Resultados;
- Limitações;
- Erros encontrados;
- Soluções;
- Possibilidades de reutilização.

Não classifique uma técnica como validada sem evidência de testes.

## Integração com as ferramentas audiovisuais

Crie uma base de conhecimento sobre:

- Open Higgsfield Skills;
- Lemo-Opuscar;
- HyperFrames;
- Fish Audio;
- ElevenLabs;
- ComfyUI;
- FLUX;
- LTX;
- Blender;
- Three.js;
- FFmpeg;
- Whisper;
- yt-dlp;
- Openverse;
- Earshot;
- Real SFX.

Documente as capacidades, comandos, integrações, requisitos, licenças, custos e limitações verificadas.

Incorpore também os quatro prompts de motion graphics fornecidos anteriormente, conectando cada exemplo às suas respectivas técnicas, ferramentas e workflows.

## Storyboards e planejamento visual

Explore o Obsidian Canvas para organizar:

- Estruturas narrativas;
- Storyboards;
- Relações entre personagens;
- Sequências de cenas;
- Direção de arte;
- Mapas de referências;
- Planejamento de movimentos de câmera;
- Fluxos de produção.

Mantenha a timeline JSON como representação operacional das produções.

O Canvas deverá funcionar como ferramenta visual complementar, não como substituto do formato estruturado.

## Pesquisa e recuperação de conhecimento

Implemente inicialmente um mecanismo simples de busca utilizando arquivos Markdown, propriedades, índices e pesquisa textual.

Posteriormente, avalie a necessidade de busca semântica, embeddings, RAG ou integração MCP.

Não introduza infraestrutura complexa sem demonstrar sua necessidade.

## Instalação

Verifique se o Obsidian está disponível no ambiente.

Consulte a documentação oficial e configure o Vault.

Avalie os recursos nativos e plugins comunitários relevantes, incluindo Graph View, Canvas, Properties, Bases, Dataview, Templater, Excalidraw e Obsidian Git.

Não instale plugins indiscriminadamente. Verifique segurança, compatibilidade e necessidade.

## Resultado esperado

Quero que o estúdio acumule conhecimento operacional a cada produção.

Quando o Codex desenvolver uma técnica, o Claude Code deverá conseguir reutilizá-la.

Quando o Claude Code descobrir uma solução, o Codex deverá conseguir consultá-la.

O conhecimento deverá permanecer disponível independentemente da sessão, da conversa ou do agente utilizado.

Implemente essa integração diretamente no repositório existente, sem comprometer as funcionalidades já desenvolvidas.

Documente e valide o funcionamento.

---

# Extensão solicitada em 2026-12-07: Evolução da base — Obsidian e RAG

# Evolução da Base de Conhecimento — Obsidian e RAG

Adicione ao planejamento do AI Video Production Studio uma estratégia de evolução progressiva da base de conhecimento compartilhada entre Codex e Claude Code.

## 1. Objetivo

Desenvolver uma infraestrutura de conhecimento persistente que evolua conforme o estúdio acumula experiências, técnicas, ferramentas, referências, prompts, experimentos e produções audiovisuais.

No futuro, essa infraestrutura deverá utilizar RAG (Retrieval-Augmented Generation) para recuperar automaticamente conhecimentos relevantes, melhorar a qualidade das produções e reduzir o consumo desnecessário de tokens.

## 2. Fase inicial — Obsidian e Markdown

Neste primeiro momento, utilize:

- Obsidian como interface de conhecimento;
- Markdown como formato principal;
- Git para versionamento;
- YAML para metadados;
- Links internos e backlinks;
- Tags e categorias;
- Índices de conhecimento;
- Pesquisa textual;
- Skills compartilhadas entre os agentes.

Não implemente RAG imediatamente.

Priorize a construção de uma base de conhecimento organizada, confiável, útil e tecnicamente validada.

## 3. Preparação para implementação futura de RAG

Desde o início, organize os documentos para facilitar sua futura indexação semântica.

Cada documento deverá possuir, quando aplicável:

- Identificador único;
- Título;
- Categoria;
- Descrição;
- Tags;
- Ferramentas relacionadas;
- Fontes;
- Data de criação;
- Data da última atualização;
- Versão;
- Status de validação;
- Dependências;
- Projetos relacionados;
- Exemplos práticos;
- Resultados de experimentos;
- Limitações conhecidas.

Utilize uma estrutura consistente, evitando documentos excessivamente extensos, informações duplicadas e conhecimentos contraditórios.

Mantenha separados os conhecimentos verificados, hipóteses, experimentos e informações desatualizadas.

## 4. Monitoramento da maturidade da base de conhecimento

Crie um mecanismo periódico de avaliação da maturidade da base de conhecimento.

Analise indicadores como:

- Quantidade de documentos;
- Volume de informações;
- Diversidade de técnicas documentadas;
- Quantidade de experimentos validados;
- Número de projetos concluídos;
- Frequência de consultas;
- Dificuldade para localizar informações;
- Consumo de tokens para recuperação de contexto;
- Repetição de pesquisas já realizadas;
- Duplicação de soluções;
- Capacidade de recuperar conhecimentos relacionados semanticamente.

Não utilize apenas a quantidade de documentos como critério para implementar RAG.

Avalie se a recuperação semântica proporcionará benefícios reais em relação à pesquisa textual existente.

## 5. Gatilhos para implementação de RAG

Considere iniciar experimentos com RAG quando houver evidências de situações como:

- Mais de 100 documentos relevantes na base de conhecimento;
- Dificuldade crescente para encontrar técnicas específicas;
- Consumo excessivo de contexto;
- Informações relacionadas distribuídas entre muitos documentos;
- Repetição de erros já documentados;
- Reimplementação desnecessária de soluções existentes;
- Necessidade de consultar simultaneamente diversos conhecimentos;
- Aumento significativo da complexidade dos projetos.

Esses indicadores são referências iniciais e não requisitos rígidos.

Quando identificar maturidade suficiente, registre uma proposta técnica, avalie os benefícios, realize testes comparativos e implemente a solução de forma progressiva.

## 6. Arquitetura futura de RAG

Quando a implementação for justificada, desenvolva uma arquitetura compartilhada entre Claude Code e Codex, contemplando:

- Ingestão de arquivos Markdown;
- Extração de metadados;
- Chunking semântico e estrutural;
- Geração de embeddings;
- Banco de dados vetorial;
- Pesquisa semântica;
- Pesquisa textual BM25;
- Busca híbrida;
- Filtros por metadados;
- Reranking;
- Expansão de contexto;
- Recuperação de documentos relacionados;
- Referências às fontes originais;
- Atualização incremental do índice;
- Identificação de documentos alterados;
- Remoção de informações obsoletas;
- Cache de consultas;
- Avaliação da qualidade da recuperação.

O Obsidian deverá continuar sendo a interface principal de organização e consulta humana.

Os arquivos Markdown versionados no Git deverão continuar sendo a fonte de verdade.

O banco vetorial deverá funcionar como um índice derivado, capaz de ser reconstruído a qualquer momento.

## 7. Ferramentas candidatas

Quando chegar o momento da implementação, pesquise e compare soluções como:

**Bancos vetoriais e mecanismos de busca:**

- Qdrant;
- ChromaDB;
- LanceDB;
- FAISS;
- PostgreSQL com pgvector.

**Modelos de embeddings:**

- BGE;
- multilingual-e5;
- Nomic Embed;
- Outros modelos locais e multilíngues adequados.

**Frameworks de recuperação:**

- LlamaIndex;
- LangChain;
- Haystack;
- Implementações próprias em Python.

**Integração com agentes:**

- MCP;
- APIs locais;
- CLI;
- Scripts compartilhados;
- Skills especializadas.

Priorize soluções locais, abertas, eficientes e compatíveis com ambos os agentes.

Não determine antecipadamente uma ferramenta definitiva. Compare as alternativas disponíveis no momento da implementação.

## 8. Recuperação inteligente de conhecimento

O sistema de RAG deverá recuperar informações relevantes conforme o contexto de cada tarefa.

Por exemplo, ao solicitar:

"Crie um comercial cinematográfico de um produto em 3D."

O sistema deverá ser capaz de recuperar conhecimentos relacionados a:

- Modelagem tridimensional;
- Materiais PBR;
- Iluminação de estúdio;
- Movimentação orbital de câmera;
- Animação de produto;
- Motion blur;
- Sound design;
- Referências publicitárias;
- Prompt de referência da Nomad;
- Workflows previamente validados;
- Experimentos realizados;
- Erros conhecidos e suas soluções.

As informações recuperadas deverão ser utilizadas pelos agentes para fundamentar o planejamento e a execução da produção.

Não carregue toda a base de conhecimento no contexto do agente.

Recupere apenas os documentos e trechos relevantes para cada tarefa.

## 9. Evolução multimodal

Posteriormente, avalie a possibilidade de implementar RAG multimodal.

A base de conhecimento poderá incluir:

- Documentos;
- Imagens;
- Frames de vídeos;
- Storyboards;
- Diagramas;
- Transcrições;
- Áudios;
- Espectrogramas;
- Modelos 3D;
- Referências cinematográficas;
- Paletas de cores;
- Identidades visuais;
- Timelines;
- Workflows.

Avalie técnicas de embeddings multimodais e mecanismos de recuperação capazes de relacionar texto, imagem, áudio e vídeo.

Essa capacidade poderá permitir encontrar referências visuais semelhantes, técnicas de animação, efeitos sonoros e composições cinematográficas a partir de descrições textuais ou imagens.

Não implemente essa etapa antes de validar a arquitetura inicial de RAG textual.

## 10. Graph RAG e conexões do Obsidian

Avalie futuramente a utilização de Graph RAG para aproveitar as relações existentes entre os documentos do Obsidian.

Explore conexões entre:

- Ferramentas;
- Técnicas;
- Skills;
- Workflows;
- Personagens;
- Projetos;
- Estilos visuais;
- Experimentos;
- Problemas;
- Soluções;
- Referências.

Utilize essas relações para recuperar conhecimentos indiretos que possam contribuir com determinada produção.

Não implemente Graph RAG apenas pela complexidade ou novidade tecnológica. Demonstre primeiro sua vantagem sobre a busca híbrida convencional.

## 11. Ciclo contínuo de conhecimento

Estabeleça o seguinte ciclo operacional:

1. O agente recebe uma tarefa.
2. Consulta a base de conhecimento.
3. Recupera técnicas e soluções relevantes.
4. Desenvolve o projeto.
5. Realiza testes e validações.
6. Documenta os resultados.
7. Atualiza os conhecimentos existentes.
8. Registra novas descobertas.
9. Atualiza o índice de recuperação, quando implementado.
10. Disponibiliza o conhecimento para futuras produções.

O objetivo é permitir que cada produção contribua para melhorar as próximas.

## 12. Avaliação do sistema

Antes de considerar o RAG aprovado, avalie:

- Relevância dos documentos recuperados;
- Precisão das informações;
- Cobertura das consultas;
- Rastreabilidade das fontes;
- Latência;
- Consumo de tokens;
- Custo computacional;
- Qualidade das produções;
- Redução de erros repetidos;
- Capacidade de reutilização de conhecimento.

Compare os resultados com a pesquisa textual convencional.

Mantenha a possibilidade de desativar ou substituir o mecanismo de RAG sem comprometer o funcionamento do estúdio.

## 13. Documentação e roadmap

Registre esta estratégia nos arquivos:

- AGENTS.md;
- CLAUDE.md;
- STUDIO.md;
- MASTER_PROMPT.md;
- ROADMAP.md.

Crie também um documento dedicado:

`documentacao/RAG_STRATEGY.md`

Nesse documento, mantenha:

- Arquitetura planejada;
- Critérios de maturidade;
- Indicadores atuais;
- Ferramentas candidatas;
- Estratégias de implementação;
- Experimentos realizados;
- Decisões técnicas;
- Limitações;
- Próximas etapas.

Crie uma atividade pendente permanente no roadmap para reavaliar a implementação de RAG conforme o conhecimento do estúdio evoluir.

Sempre que houver um crescimento significativo da base de conhecimento ou a conclusão de uma fase importante do projeto, reavalie essa necessidade.

Não deixe essa decisão depender exclusivamente de uma solicitação futura do usuário.

## 14. Diretriz final

Não implemente infraestrutura complexa prematuramente.

Primeiro, construa conhecimento de qualidade.

Depois, implemente mecanismos inteligentes para recuperá-lo.

O objetivo não é simplesmente possuir um sistema RAG, mas desenvolver uma infraestrutura de conhecimento que permita ao Codex e ao Claude Code produzir trabalhos progressivamente melhores, reutilizando experiências, técnicas, referências e soluções acumuladas.

Integre esta estratégia ao repositório existente, preservando todas as instruções, ferramentas, skills e funcionalidades definidas anteriormente.
