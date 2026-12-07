---
id: tech-edicao-semantica
titulo: Edição semântica
tipo: tecnica
categoria: edicao
descricao: Escolher o visual pelo que está sendo dito e sincronizá-lo com a transcrição.
tags:
- edicao
- semantica
- sincronizacao
ferramentas:
- Whisper
- Pillow
- FFmpeg
fontes:
- https://fernandods.com.br/centraldeMateriais/motion/
- https://fernandods.com.br/centraldeMateriais/efeitos/
criado_em: '2026-12-07'
ultima_revisao: '2026-12-07'
versao: 1.0.0
status: testado
dependencias:
- ref-fernando-ds
- tech-cortes-de-fala
projetos: []
testes:
- testes/test_editing.py
limitacoes:
- Não entende ironia nem sentido figurado.
- Transcrição errada vira texto errado na tela.
- Não detecta rostos; conferir frames.
agente_responsavel: claude
skills:
- semantic-video-editing
- motion-effects
efeitos:
- pasta-animada
- janela-de-app
- contador
- fluxograma
- passo-numerado
- transformacao
- cartoes-comparacao
- teclado
- barra-de-comentario
workflows:
- talking-head
- tutorial
- reels
---

# Edição semântica

Cada inserção precisa de um motivo que caiba numa frase. Regras locais cobrem menções explícitas; a interpretação é do agente, em marcas ancoradas num trecho literal da fala.

| Fala | Visual |
|---|---|
| Cita uma pasta | `pasta-animada` |
| Cita um aplicativo | `janela-de-app`, com captura real quando fornecida |
| Diz um valor | `contador` |
| Descreve etapas em ordem | `fluxograma`, com cada etapa no instante em que é dita |
| Anuncia um passo | `passo-numerado` |
| Diz que algo virou outra coisa | `transformacao` |
| Compara dois valores | `cartoes-comparacao` |
| Manda digitar | `teclado` |
| Pede comentário | `barra-de-comentario` |

Menções negadas são descartadas. Há uma inserção por vez, intervalo mínimo e limite por minuto, definidos na folha. O plano lista o que foi descartado e por quê. A legenda desvia do componente; se não houver espaço, pausa naquele trecho e o SRT continua completo.

Execução: `semantic-plan` e `edit-init`, skill `semantic-video-editing`, código em [semantic.py](../../core/studio/semantic.py) e [editing.py](../../core/studio/editing.py).

Conexões: [[tecnicas-de-edicao/CORTES-DE-FALA]] · [[efeitos-visuais/BIBLIOTECA]] · [[folhas-de-estilo/FOLHAS]] · [[motion-design/TECNICAS]] · [[analise-de-referencias/FERNANDO-DS]] · [[HOME]].
