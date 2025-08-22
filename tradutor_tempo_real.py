import sounddevice as sd
import queue
import json
from vosk import Model, KaldiRecognizer
from deep_translator import GoogleTranslator

# === CONFIGURAÇÕES ===
SAMPLE_RATE = 16000
MODEL_PATH = "model"  # pasta onde você extraiu o modelo Vosk

# Carregar modelo
print("🔄 Carregando modelo de voz...")
model = Model(MODEL_PATH)
rec = KaldiRecognizer(model, SAMPLE_RATE)

# Fila para capturar blocos de áudio
q = queue.Queue()

def callback(indata, frames, time, status):
    if status:
        print("⚠️", status, flush=True)
    q.put(bytes(indata))

# Captura de áudio em loop
with sd.RawInputStream(samplerate=SAMPLE_RATE, blocksize=8000, dtype="int16",
                       channels=1, callback=callback):
    print("🎧 Ouvindo em tempo real... (Ctrl+C para parar)")
    try:
        while True:
            data = q.get()
            if rec.AcceptWaveform(data):
                result = json.loads(rec.Result())
                text = result.get("text", "")
                if text:
                    translated = GoogleTranslator(source="en", target="pt").translate(text)
                    print(f"\n[Áudio]: {text}")
                    print(f"[Tradução]: {translated}")
            else:
                partial = json.loads(rec.PartialResult())
                if partial.get("partial"):
                    print(f"... {partial['partial']}", end="\r")
    except KeyboardInterrupt:
        print("\n✅ Encerrado.")
