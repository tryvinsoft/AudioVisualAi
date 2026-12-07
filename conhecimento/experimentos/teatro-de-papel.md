---
id: experimento-teatro-de-papel
titulo: Teatro de papel recortado em Three.js
tipo: experimento
categoria: experimentos
descricao: Cenário em camadas com sombra real, bonecos articulados 2D e som preso a falas curtas.
tags:
- animacao-2d
- personagem
- papel-recortado
- infantil
- sincronizacao
ferramentas:
- Three.js
- Piper
- FFmpeg
fontes:
- ../../biblioteca/teatro-de-papel/README.md
- ../../projetos/bolota-e-a-lua-da-poca/fonte/cena.html
criado_em: '2026-12-07'
ultima_revisao: '2026-12-07'
versao: 1.0.0
status: testado
dependencias:
- experimento-personagem-threejs
projetos:
- bolota-e-a-lua-da-poca
testes:
- 3351 frames 1920x1080 renderizados na RTX 3050 em cerca de 12 minutos; QC técnico do preview e folhas de contato inspecionados em 2026-12-07
limitacoes:
- Bonecos de perfil em três quartos, sem giro de corpo nem vista frontal
- Sem lip sync; a emoção vem de olhos, sobrancelhas, orelhas e postura
- Áudio sem audição humana
- O montador aceita até 120s por vídeo
agente_responsavel: claude
---

# Teatro de papel recortado em Three.js

Módulo reutilizável em `biblioteca/teatro-de-papel/papel.js`.

## Receita visual

- Cada forma é extrudada em cerca de 0,035 unidade, com a lateral 32% mais clara que a face. É o que faz ler como papel.
- Contornos com 1% a 3% de irregularidade e textura de fibras como cor e relevo.
- Luz direcional única com sombra e luz hemisférica azulada. A poça é um furo real no chão, com a água atrás.
- Bonecos em "dois", 15 poses por segundo, e câmera em "um", 30 por segundo: parece feito à mão sem a câmera engasgar.
- Câmera que só desloca, sem girar: a profundidade das camadas cria a paralaxe.

## Sincronização

- **Uma fala por marco.** "Plim!" é um arquivo próprio; seu começo audível aciona pose, letras, gotas e som. Dispensa transcrição, que erra em onomatopeias.
- Medir o silêncio de borda do WAV e cortá-lo, senão a animação sai atrasada.
- Pausas ficam em `narracao.json`, em frames. Trocar a voz refaz os tempos sem mexer na coreografia.
- A respiração é uma curva só, lida pelos corpos, pela roda de vaga-lumes, pela água e pela harmonia.

## Erros e correções

| Observado | Correção |
| --- | --- |
| Lua e título projetavam sombras enormes no céu | Desligar a sombra de objetos distantes; sombra falsa atrás das letras |
| Estilhaços abriam um buraco no centro | Deslocar cada pedaço em proporção à distância do centro |
| Sobrancelha triste lia como brava | Ponta de dentro sobe na tristeza e desce na determinação |
| Pata não alcançava a água | Inclinar o corpo, aproximar os pés e esticar o braço até 1,46 vez |
| A voz definitiva durou 21% a mais que a provisória e passou do limite de 120s | Medir a voz antes do render; acelerar até 1,14 vez e encurtar pausas |
| Com a fala mais longa, o recuo do personagem saía do quadro | Calcular a velocidade pela distância e pelo tempo da fala, sem valor fixo |
| Folha cobria o rosto na preparação | Preparar o golpe para trás, com silhueta limpa |

Conexões: [[storytelling/HISTORIA-INFANTIL]] · [[experimentos/personagem-threejs]] · [[ferramentas/threejs]] · [[HOME]].
