---
id: experimento-objeto-continuo-v1
titulo: Comercial vertical com objeto contínuo
tipo: experimento
categoria: experimentos
descricao: Reel de marca em que um rascunho vira protótipo e software no mesmo plano, com voz local e legendas da biblioteca.
tags:
- motion-design
- sincronizacao
- marca
ferramentas:
- Canvas 2D
- Piper
- Whisper
- FFmpeg
fontes:
- ../projetos/tryvin-da-gaveta-ao-ar/PROJECT.md
criado_em: '2026-12-07'
ultima_revisao: '2026-12-07'
versao: 1.0.0
status: testado
dependencias: []
projetos:
- tryvin-da-gaveta-ao-ar
testes:
- Render de 915 frames, QC técnico e inspeção de frames em 2026-12-07.
limitacoes:
- Sem audição humana nem aprovação do usuário.
- Exportação final em 1080×1920 ainda não executada.
agente_responsavel: claude
folhas:
- comercial-saas
efeitos:
- legenda-palavra
- transicao-iris
- transicao-painel
---

# Comercial vertical com objeto contínuo

## Resultado

Seis cenas, 30,5 s. O visual saiu em 68 s no Chrome, com Canvas em CPU; o preview 360×640, com efeitos e mixagem, em 7 s.

## O que reaproveitar

- Desenhar o objeto com um parâmetro de 0 a 1 entre traço à mão e traço reto permite a transformação sem corte.
- O texto da legenda vem do roteiro; o Whisper tiny só fornece os tempos. Palavras não reconhecidas são interpoladas. Ver `fonte/voz.py` da produção.
- As animações usam o frame da palavra falada, então trocar a voz reajusta a cena.

## Erros encontrados

- Canvas em GPU deixou linhas finas nas bordas das sombras sobre fundo claro. `willReadFrequently: true` resolveu.
- O contorno preto de `legenda-palavra` pesava em fundo claro; agora há o parâmetro `contorno`.
- O Piper lê "software" de um jeito que o Whisper transcreveu como "sofrer"; a grafia "sóftuér" foi reconhecida.

Conexões: [[efeitos-visuais/BIBLIOTECA]] · [[ferramentas/whisper]] · [[HOME]].
