---
name: ecommerce-commercial
description: Planeja e produz comerciais de loja ou produto de e-commerce a partir de identidade, imagens e condições comerciais comprovadas.
---

Use `shared-skills/video-director/SKILL.md`, `shared-skills/storyboard/SKILL.md` e `STUDIO.md` para continuidade e aprovação. Leia `referencias/prompts/motion-graphics/02-ecommerce-commercial.md`, preservando o crédito a @o.bonatti na biblioteca de referência.

Reúna produtos autorizados, identidade, mensagem, CTA e prova das condições anunciadas. Use `brand-analysis` quando os materiais vierem de um site. Não invente prazo, preço, estoque, frete ou abrangência. Não transfira benefícios da campanha de referência para outra marca.

```bash
python3 -m studio motion-select --idea "Comercial para a loja e produtos fornecidos"
python3 -m studio motion-init NOME --title "Campanha" --idea "Produto, diferencial comprovado e CTA" --template ecommerce-commercial
```

Adapte a sequência seleção → interação → percurso ou transformação → revelação e CTA. Mantenha o produto escolhido reconhecível entre cenas. Quando houver somente foto frontal, use recorte em 2,5D e profundidade coerente; não invente laterais como representação fiel do produto. Texto, objeto ou embalagem devem motivar a próxima transição.

Na configuração `motion` das cenas `source: motion` em timeline.json, mantenha os dados editáveis de produto, paleta, textos e condições comprovadas. Separe visualmente produto, sombra, embalagem, textos, selos e componentes conforme as capacidades do adaptador. Use `kinetic-typography`, `ui-animation` e `cinematic-transitions` para seus trechos específicos. O padrão de referência de 15s/9:16/60fps é um ponto de partida: confirme formato, duração e orçamento no briefing e na configuração gerada.

Prepare as cenas com `motion-prepare`, valide e renderize o preview pela skill `rendering`. Revise continuidade do produto, fidelidade visual, sombras, legibilidade móvel, leitura do CTA e sincronização das interações. O vídeo precisa comunicar a oferta também sem áudio. Use `motion-design-review` e registre fontes editáveis, direitos, condições e pendências antes da aprovação definitiva.
