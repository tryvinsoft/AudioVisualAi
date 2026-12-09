# Decisões

2026-12-09, Claude:

- **Roteiro enxuto, a partir da proposta da sessão do projeto.** A proposta tinha cerca de 180 palavras, mais de 70s; cortei para cerca de 150, mantendo os fatos. "Teu/pra ti" virou "você", pelo tom semiformal do estúdio.
- **Citações como cartões próprios**, com original em inglês e tradução, autor, "no X" e data. Sem logo da Cloudflare nem interface do X. O post sobre o RSA-2048 leva a etiqueta "post depois apagado".
- **Fecho com calma:** a cena 8 clareia para Paper e lista as duas ressalvas (sem prova pública; governo diz que não há ameaça imediata), para não soar alarmista.
- **Voz Piper na r1, sem custo.** O `voice-generate` exige storyboard aprovado antes da Fish, e só o usuário pode aprovar. Com a aprovação, a voz Eduardo (Fish, `2f96b87e7bc14a85a6a26a8bdcc045af`, `s3-pro`) custa cerca de US$ 0,03 (estimativa de `voice-estimate`, 1.029 bytes). Saldo em 2026-12-09: US$ 0,90.
- **Canvas 2D no Chrome**, na mesma base da `tryvin-da-gaveta-ao-ar` (Outfit, Ink/Paper/Coral); legendas pelo efeito `legenda-palavra`; trilha e efeitos sintetizados.
- **Voz Eduardo na r2 (aprovada às 20:43 UTC, teto US$ 0,05).** A primeira geração usou por engano um rascunho antigo do roteiro; as falas 2 a 6 e 9 foram geradas de novo com o texto aprovado (`voz-r2-correcao`). Estimativa total: US$ 0,049 (0,03087 + 0,01827), dentro do teto. A fala 8 manteve o áudio da primeira geração; só a pontuação do texto mudou ("caiu, e" em vez de "caiu. E").
- **Ajuste da voz:** pausas acima de 0,3s reduzidas a 0,2s e `atempo=1.12`, como no Bolicho; mesmo assim a r2 tem 66,1s. No início da fala 5, o Whisper omitiu "Dia dois"; os tempos foram corrigidos a partir da transcrição do primeiro 1,5s.
