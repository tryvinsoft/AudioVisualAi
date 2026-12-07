---
name: character-animation
description: "Planeja e anima ações, gestos e expressões de personagens existentes; use quando houver interação corporal e continuidade de movimentos."
---

Leia a Story Bible, os recursos reais do personagem, storyboard e voz medida. Reutilize clips/poses compatíveis da biblioteca e confira escala, orientação, rig e licença antes de retargeting.

Decomponha a ação em intenção, antecipação, execução, contato, reação e acomodação quando esses momentos forem úteis. Planeje deslocamento do centro de massa, pés/mãos em contato, olhar, respiração e expressão; mover uma imagem pela tela não implementa caminhada ou interação física. Gestos e emoção acompanham o significado da fala.

Use keyframes, animação esquelética, IK ou procedimentos do motor efetivamente disponível. Preserve a trajetória e o estado entre planos. Mapeie contatos em frames globais na timeline para passos, impactos e objetos; registre fonte editável e curvas/clips, não apenas o MP4. A skill lip-sync trata fonemas/visemas; não simular fala aleatoriamente.

Teste ciclo curto e ação de contato, observando pé deslizando, interpenetração, amplitude, timing e cortes antes de produzir o plano completo. Renderize preview leve pelo adaptador ou importe um clip gerado por motor validado. Tipos de evento character/movement/expression podem representar planejamento, mas precisam de backend antes da renderização; falhar explicitamente se ausente. Atualize biblioteca, decisões e pendências com os testes reais.
