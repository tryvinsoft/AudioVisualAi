---
id: tech-aprender-estilo
titulo: Aprender um estilo por referências
tipo: tecnica
categoria: referencias
descricao: Medir de três a cinco vídeos e transformar padrões em uma folha original.
tags:
- referencias
- folhas-de-estilo
ferramentas:
- FFmpeg
- Whisper
fontes:
- ../shared-skills/style-learning/SKILL.md
criado_em: '2026-12-07'
ultima_revisao: '2026-12-07'
versao: 1.0.0
status: experimental
dependencias:
- style-sheets
projetos: []
testes:
- testes/test_editing.py
limitacoes:
- Movimento forte e fade confundem a contagem de cortes.
- Som medido não é som ouvido.
agente_responsavel: claude
skills:
- style-learning
---

# Aprender um estilo por referências

Medida e interpretação ficam separadas. `style-learn` mede cortes candidatos, duração dos planos, movimento, cor, pausas, volume e fala. O agente olha os frames, cita tempos e escreve princípios próprios.

1. Reunir três a cinco arquivos locais, de uso permitido para estudo.
2. Medir e transcrever.
3. Marcar o que se repete na maioria; o que varia não é padrão.
4. Para cada aspecto: onde foi visto, qual princípio, como será diferente.
5. Completar a folha sem nome, paleta, bordão ou combinação que identifique o criador.
6. Apresentar folha e storyboard do demonstrativo; produzir depois da aprovação.
7. Avaliar, ajustar e publicar com `style-save`.

Cores dominantes servem ao estudo e não entram na folha. Campos sem interpretação impedem a publicação.

Foi executado em três clipes de estudo curtos e sem áudio, só até a medição, e com três gravações sintéticas nos testes. O ciclo completo, com demonstrativo aprovado, ainda não aconteceu.

Conexões: [[folhas-de-estilo/FOLHAS]] · [[analise-de-referencias/FERNANDO-DS]] · [[retencao/PRINCIPIOS]] · [[ferramentas/yt-dlp]] · [[ferramentas/whisper]] · [[HOME]].
