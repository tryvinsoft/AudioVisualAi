"""Registro CLI separado para os backends locais de transcrição."""
from pathlib import Path
from .local_tools import whisper_transcribe
from .whisper_cpp import whisper_cpp_transcribe


def register(subparsers):
    parser=subparsers.add_parser("transcribe",help="Transcrever áudio local sem API paga ou download implícito")
    parser.add_argument("audio",type=Path)
    parser.add_argument("output_dir",type=Path,help="Diretório novo para JSON/TXT/SRT/VTT")
    parser.add_argument("--backend",choices=["whisper-cpp","openai-whisper"],default="whisper-cpp")
    parser.add_argument("--model",type=Path,help="Checkpoint local; padrão ggml tiny instalado para whisper-cpp")
    parser.add_argument("--language",default="pt")
    parser.add_argument("--threads",type=int,default=2)
    parser.add_argument("--timeout",type=float,default=300)
    return parser


def execute(args):
    if args.backend=="whisper-cpp":
        result=whisper_cpp_transcribe(args.audio,args.output_dir,model_path=args.model,
            language=args.language,threads=args.threads,timeout=args.timeout)
    else:
        if args.model is None:
            raise ValueError("openai-whisper exige --model apontando checkpoint .pt local")
        if args.threads!=2:
            raise ValueError("Adaptador openai-whisper inicial suporta 2 threads")
        result=whisper_transcribe(args.audio,args.model,args.output_dir,language=args.language,timeout=args.timeout)
    return {"output":str(result),"backend":args.backend,"language":args.language,
        "note":"Transcrição e timestamps estimados; revisar antes de usar como legendas definitivas."}
