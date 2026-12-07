---
name: character-creator
description: "Cria ou especifica personagens originais 2D/3D reutilizáveis com identidade consistente, fontes editáveis e limites de rig; use antes da animação."
---

Consulte Story Bible, referências autorizadas e personagens existentes na biblioteca. Defina silhueta, proporções, materiais/cores, roupa, personalidade e função narrativa. Não alterar personagem reutilizado sem registrar nova versão e impacto.

Prepare folha de referência com vistas necessárias, escala, expressões e poses de leitura clara. Gere ou modele apenas com ferramentas presentes/validadas; imagem generativa é referência até existir sprite/mesh/rig utilizável. Modelos FLUX/ComfyUI dependem de pesos, nodes, licença e recursos; não os baixar por inferência da tarefa. Recursos privados ficam fora do Git.

Para 2D, separar partes ou frames conforme o motor real. Para 3D, definir geometria, topologia útil à deformação, materiais, pivôs e convenções do rig; não declarar personagem animável só porque existe uma imagem ou mesh. Salvar fontes, parâmetros, autoria/licença e versão na biblioteca, cadastrando apenas os recursos efetivamente usados em assets.json.

Faça teste de identidade em enquadramentos e iluminação distintos, silhueta em tamanho pequeno e poses exigidas pelo roteiro. Passe à character-animation uma lista concreta de movimentos possíveis e ausentes. Registre limitações e revisão visual; no backend atual, personagens/rigs completos ainda exigem integração específica, sem substituição silenciosa por card estático.
