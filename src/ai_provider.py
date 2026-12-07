"""Optional OpenAI adapter; disabled by default, no retries or persistent storage."""
import json
import os
from datetime import datetime, timezone
from threading import Lock
from urllib.request import Request, urlopen

class OpenAIProvider:
    def __init__(self, key, model="gpt-5.4-mini", daily_limit=3, transport=urlopen):
        self.key=key
        self.model=model
        self.limit=daily_limit
        self.transport=transport
        self.lock=Lock()
        self.day=None
        self.count=0
    def __call__(self,prompt,context):
        # Byte limit is a conservative payload bound, not a token count.
        if len((prompt+context).encode("utf-8"))>48000:
            raise ValueError("AI input too large")
        with self.lock:
            day=datetime.now(timezone.utc).date()
            if day!=self.day:
                self.day,self.count=day,0
            if self.count>=self.limit:
                raise RuntimeError("AI daily process limit")
            self.count+=1
        payload={"model":self.model,"instructions":prompt,"input":context,
                 "max_output_tokens":2200,"store":False,"text":{"format":{"type":"json_object"}}}
        req=Request("https://api.openai.com/v1/responses",data=json.dumps(payload).encode(),
                    headers={"Authorization":"Bearer "+self.key,"Content-Type":"application/json"},method="POST")
        with self.transport(req,timeout=25) as res:
            raw=res.read(262145)
        if len(raw)>262144:
            raise ValueError("AI response too large")
        result=json.loads(raw)
        if result.get("status")!="completed":
            raise ValueError("AI response incomplete")
        return "".join(c["text"] for item in result.get("output",[]) if item.get("type")=="message"
                       for c in item.get("content",[]) if c.get("type")=="output_text")

def configured_provider():
    if os.getenv("AI_ENABLED","0")!="1":
        return None
    key=os.getenv("OPENAI_API_KEY","")
    if not key:
        return None
    return OpenAIProvider(key,os.getenv("OPENAI_MODEL","gpt-5.4-mini"))
