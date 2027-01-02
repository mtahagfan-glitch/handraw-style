"""Timing rehearsal before the recording: rehearsal/align.json + a silent voice at the owner's usual pace (1.88 words/s)."""
import json,re,wave,sys; import numpy as np
FPS=25; sc=json.load(open('scenes.json')); EP=json.load(open('episode.json')); H={(h['scene'],):h for h in EP.get('holds', [])}
t=.1; words=[]; sents=[]; cuts=[0]
for i,s in enumerate(sc):
    for snt in re.split(r'(?<=[.!؟?…:])\s+',s['ar']):
        a=t
        for w in snt.split():
            h=H.get((i+1,))
            if h and h['word'] in w: t+=h['len']
            d=.13+.065*len(w); words.append(dict(text=w,start=round(t,3),end=round(t+d-.03,3))); t+=d
        sents.append(dict(scene=i,text=snt,start=a,end=t)); t+=.3
    cuts.append(round((t-.1)*FPS)); 
tot=cuts[-1]/FPS
import os; os.makedirs('rehearsal',exist_ok=True)
json.dump(dict(sentences=sents,cuts=cuts,words=words,total=tot),open('rehearsal/align.json','w'),ensure_ascii=False)
w=wave.open('rehearsal/voice.wav','wb'); w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000);w.writeframes(b'\0\0'*int(tot*48000));w.close(); print('minutes',round(tot/60,2))
