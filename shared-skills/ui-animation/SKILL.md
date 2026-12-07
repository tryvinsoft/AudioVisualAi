---
name: ui-animation
description: Anima componentes editáveis de interfaces, cursores, digitação e mudanças de estado para demonstrações audiovisuais de software ou produtos.
---

Leia `STUDIO.md`, a análise de marca e o storyboard existentes. Reutilize `shared-skills/video-director/SKILL.md` para continuidade. Para um comercial novo, use o procedimento de `software-commercial`; não crie outro workflow apenas para uma interação.

Separe estrutura e conteúdo: fundo, painel, texto, campo, botão, ícone, menu, cartão, cursor e contadores. Cada componente precisa de ID estável, tamanho, hierarquia, estado inicial, evento e estado final. Confirme o comportamento na aplicação ou em capturas autorizadas. Descreva uma interação ilustrativa como simulação, sem alegar que o estúdio automatizou a aplicação real.

Planeje a sequência causal: o cursor se aproxima, ocorre clique ou toque, o componente responde e o novo estado se estabiliza. Evite resposta anterior ao gesto, cursores atravessando alvos ou alterações incoerentes entre contadores e cartões. Simule digitação preservando grafemas, acentos, pausas e cursor visível; não revele caracteres inválidos no meio de uma palavra.

Registre eventos em frames na timeline comum. A configuração editável de motion fica em timeline.json, nas cenas `source: motion`; não duplique a fonte em outro arquivo JSON. Use curvas de movimento coerentes entre componentes e sobreposição de ações que preserve a leitura. Perspectiva ou paralaxe deve transformar os filhos junto ao painel, preservando alinhamento e hit targets ilustrados.

Somente propriedades implementadas pelo adaptador devem seguir para `python3 -m studio motion-prepare projetos/NOME`. Se um comportamento não tiver componente disponível, produza seu adaptador ou registre a pendência; não o reduza silenciosamente a uma captura estática.

Valide e renderize a cena pela skill `rendering`. Inspecione frames antes do gesto, durante a resposta e após a acomodação; confira dados, menus, alinhamento, contraste e leitura móvel. Vincule cliques e confirmações aos mesmos marcos visuais. Passe os resultados a `motion-design-review` com a fonte funcional de comparação.
