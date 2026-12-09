import argparse
import base64
import mimetypes
from pathlib import Path
from openai import OpenAI

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--image",required=True)
    p.add_argument("--audio")
    p.add_argument("--speak",action="store_true")
    a=p.parse_args()
    client=OpenAI()
    mime=mimetypes.guess_type(a.image)[0] or "image/jpeg"
    encoded=base64.b64encode(Path(a.image).read_bytes()).decode()
    history=[{"role":"system","content":"Answer questions about the supplied scene. State uncertainty when details are unclear."}]
    question=None
    if a.audio:
        with open(a.audio,"rb") as f:
            question=client.audio.transcriptions.create(model="whisper-1",file=f).text
    while True:
        question=question or input("Question (quit to exit): ")
        if question.lower()=="quit": break
        history.append({"role":"user","content":[{"type":"text","text":question},{"type":"image_url","image_url":{"url":f"data:{mime};base64,{encoded}"}}]})
        answer=client.chat.completions.create(model="gpt-4o-mini",messages=history).choices[0].message.content
        print(answer)
        history.append({"role":"assistant","content":answer})
        if a.speak:
            import pyttsx3
            engine=pyttsx3.init()
            engine.say(answer)
            engine.runAndWait()
        question=None

if __name__=="__main__": main()
