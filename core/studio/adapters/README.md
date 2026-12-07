# Adaptadores essenciais

Camada Python 3.10+ com biblioteca padrão. Importar o pacote não instala software,
carrega modelos ou faz chamadas de rede. Não há SDK de agente nem dependência de
Codex/Claude. Execute no repositório:

```python
from core.studio.adapters import fish_tts_spec, eleven_tts_spec, installed_tools

plan = fish_tts_spec("Olá, estúdio.", "ID_CONFIRMADO_DA_VOZ")
print(plan)  # sem credenciais; o texto da narração está presente
print(installed_tools())
```

`fish_tts_spec(text, voice_id, model="s3-pro", max_chars=2000)` e
`eleven_tts_spec(text, voice_id, model="eleven_multilingual_v2", max_chars=2000)`
criam contratos para revisão sem rede. A síntese
`synthesize(provider, text, voice_id, output, model=None, allow_paid=False,
max_chars=2000, timeout=60)` requer `allow_paid=True` **somente após aprovação
explícita do usuário para custo, voz e texto**. Essa opção é uma declaração do
caller, não registra aprovação no projeto. O pipeline deve consultar
`approvals.json` e registrar o asset gerado. Não há retry faturável automático.

Credenciais: `FISH_API_KEY` e `ELEVENLABS_API_KEY` no ambiente. A saída deve ser
`.mp3` em pasta existente; nunca sobrescreve. Há limite de 50 MB por resposta e
de caracteres por pedido. Não existe garantia de custo por esse limite; consulte
preço/modelo da conta antes de autorizar. Exceções omitem corpos de erro e segredos;
redirecionamentos HTTP são recusados. Geração recebida ainda exige FFprobe e QC.

### Narração por roteiro

```bash
python3 -m studio voice-status --provider fish --env-file .env        # chave e saldo, sem gerar
python3 -m studio voice-list --provider elevenlabs --env-file .env    # vozes em português
python3 -m studio voice-estimate --provider fish --script falas.json  # custo, sem rede
python3 -m studio voice-generate projetos/NOME --provider fish --script falas.json \
  --voice-id ID --output-dir .cache/NOME/voz --max-usd 0.01 --allow-paid --env-file .env
```

`falas.json` é uma lista de textos. `voice-generate` exige projeto com aprovação atual,
teto em dólar e `--allow-paid`, usados só após o usuário autorizar custo, voz e texto.
Cria `vN.mp3`, `vN.wav` (48 kHz mono) e `voz.json` com a proveniência. Se falhar no meio,
repetir o comando reaproveita as falas já recebidas. Trocar texto, voz ou modelo exige
pasta nova. `--env-file` lê somente as variáveis de voz, e o ambiente prevalece.
Preços ficam em `voice.py`, com fonte e data; modelos sem preço conferido são recusados.
A estimativa não inclui plano, impostos ou câmbio. Na Fish, soma US$ 15 por milhão de bytes
à tabela, conforme o débito observado com vozes licenciadas. O teto compara a estimativa,
não o débito real: confira `voice-status` cerca de um minuto depois.

`--provider chatterbox` e `--provider voicestudio` usam um servidor de voz no próprio
computador, sem tarifa, `--max-usd` ou `--allow-paid`. A aprovação do projeto continua
obrigatória. Instalação, licenças e limites em [INTEGRACOES](../../../documentacao/INTEGRACOES.md).
Nenhum dos dois foi testado com modelo real.

`eleven_voices(search="Mario - Excited", timeout=20)` consulta a primeira página
da conta em `/v2/voices`; preserve `has_more`/`next_page_token` e verifique a
disponibilidade. O adaptador não assume identificador, timbre, licença ou preço
para esse nome. Não implementa clonagem nem faz upload de amostras.

`openverse_search(query, kind="audio", page_size=10, timeout=20)` consulta
metadados anônimos de áudio ou imagem; não baixa o recurso. Guarde autor, origem,
licença, versão, atribuição e data em `assets.json`. Confirme os termos na origem.
Pode retornar 429; sem retry automático. `page_size` fica limitado a 20.

`ytdlp_metadata(url, timeout=30)` consulta uma URL HTTPS explícita, sem mídia.
`ytdlp_download(url, output_dir, authorized=False, timeout=120,
max_filesize="50M")` exige direito de download/uso confirmado e diretório novo.
Executa o binário existente, ignora configuração pessoal, não usa shell nem
playlists. O sistema mantém2022.04.08; adaptadores agora preferem o binário oficial2026.12.06
fixado em vendor, ou YT_DLP_BIN explícito. Um download local autorizado passou;
extractors de plataformas externas permanecem pendentes. O limite
de tamanho depende de metadados do servidor e não é quota rígida para streams.
Downloads interrompidos podem deixar `.part` no diretório exclusivo para revisão.

`whisper_transcribe(audio, model_path, output_dir, language="pt", timeout=600)`
exige binário `whisper` instalado e checkpoint `.pt` local confiável. Passa caminho
absoluto ao modelo para evitar download implícito por nome; executa em CPU com
dois threads e FP16 desativado. A pasta de saída deve ser nova. Produz os formatos
do CLI (`all`) e retorna o caminho JSON; valide transcrição e sincronismo antes
de importar SRT/VTT. Não instala PyTorch, não baixa pesos e não converte modelos.

Validação desta camada: testes de contrato HTTP com respostas simuladas, limites,
segredos, arquivos existentes, falhas e argumentos dos CLIs. Nenhuma síntese paga foi executada. A expansão posterior validou Whisper.cpp
em fixture humana PT mínima e yt-dlp em MP4 autoral via loopback; veja a seção abaixo.
`installed_tools()` executa somente `yt-dlp --version` e consulta metadados locais.

Fontes oficiais consultadas em 2026-12-07:

- [Fish Audio TTS](https://docs.fish.audio/api-reference/endpoint/openapi-v1/text-to-speech):
  `POST https://api.fish.audio/v1/tts`, bearer e header de modelo explícito.
- [ElevenLabs TTS](https://elevenlabs.io/docs/api-reference/text-to-speech/convert)
  e [consulta de vozes](https://elevenlabs.io/docs/api-reference/voices/search):
  `xi-api-key`, `POST /v1/text-to-speech/{voice_id}` e `GET /v2/voices`.
- [Openverse API](https://docs.openverse.org/api/) e
  [proxy/limites anônimos](https://docs.openverse.org/projects/proposals/proxy_frontend_api_requests/20241202-implementation_plan_proxy_frontend_api_requests_ip.html).
- [yt-dlp, opções oficiais](https://github.com/yt-dlp/yt-dlp#usage-and-options).
- [Whisper CLI](https://github.com/openai/whisper/blob/main/whisper/transcribe.py)
  e [carregamento de checkpoint](https://github.com/openai/whisper/blob/main/whisper/__init__.py).

Licenças dos serviços não são licenças dos recursos produzidos ou encontrados.
Termos da conta, consentimento de voz e direitos comerciais devem acompanhar cada
produção. Os adaptadores não substituem a política operacional em `STUDIO.md`.


## Whisper.cpp e runtimes fixados

`whisper_cpp_transcribe(audio, output_dir, model_path=None, language="pt", threads=2,
timeout=300)` usa whisper.cpp1.9.6 compilado CPU e tiny multilíngue local, sem
PyTorch. Retorna `transcript.json` normalizado com `text`, `language`, `segments`
(id/start/end/text), `duration`, backend e referência ao JSON bruto; também gera
TXT/SRT/VTT. Modelos não são baixados implicitamente. Limites:100MiB/600s áudio,
1–4threads, timeout máximo600s; saída em diretório novo. O tiny padrão passa por
SHA256 conhecido. `.en` é recusado para português.

Instalação reproduzível: `python3 scripts/install_essential_tools.py --download --build`.
O lock `ferramentas/essential-tools.lock.json` fixa URLs, bytes e SHA256 de source,
modelo e yt-dlp Linuxx86_64; nenhum software do sistema é substituído. Overrides
explícitos de binário: `WHISPER_CPP_BIN`, `YT_DLP_BIN`.

`python3 scripts/validate_essential_tools.py --download-cc0 --report /tmp/prova.json`
executa a transcrição da pronúncia CC0 “bom dia”, de AndréKoehne, e download de
MP4 sintético local. A prova completa exige permissão de sockets127.0.0.1 no
sandbox. Métodos yt-dlp aceitam `allow_loopback=True` para esse teste; HTTP externo
continua recusado. Prova registrada em `documentacao/essential-tools-live.json`.

Whisper reconheceu exatamente duas palavras humanas em0,855s; isso não comprova
acurácia de narrações longas. O experimento eSpeakPT11,6s falhou (WER1,4286),
registrado em `documentacao/whisper-tiny-synthetic-experiment.json`. Timestamps de
segmentos são estimativas. Nenhum áudio foi escutado pelo agente.
