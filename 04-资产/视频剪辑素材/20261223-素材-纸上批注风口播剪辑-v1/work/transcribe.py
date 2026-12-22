from faster_whisper import WhisperModel
import json,time,sys
from pathlib import Path
m=next(Path(r'C:\Users\Administrator\.cache\huggingface\hub\models--Systran--faster-whisper-small\snapshots').iterdir())
print(m,flush=True)
model=WhisperModel(str(m),device="cpu",compute_type="int8",cpu_threads=6,local_files_only=True)
s,_=model.transcribe(__import__('numpy').fromfile('work/speech.wav',dtype='<i2',offset=78).astype('float32')/32768,language='zh',beam_size=4,word_timestamps=True,condition_on_previous_text=False,initial_prompt='AI，智能体，不要重复造轮子。',vad_filter=True,vad_parameters=dict(min_silence_duration_ms=440,speech_pad_ms=170))
with open('work/words.jsonl','w',encoding='utf8') as f:
 for t in s:
  print(f'{t.start:.2f} {t.end:.2f} {t.text}',flush=True)
  f.write(json.dumps([[w.start,w.end,w.word] for w in t.words],ensure_ascii=False)+'\n');f.flush()


