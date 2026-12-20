import sys, os, json, base64, urllib.request
model, out, prompt = sys.argv[1], sys.argv[2], sys.argv[3]; imgs = sys.argv[4:]
parts=[{"text":prompt}]+[{"inline_data":{"mime_type":"image/png","data":base64.b64encode(open(p,'rb').read()).decode()}} for p in imgs]
body={"contents":[{"parts":parts}],"generationConfig":{"responseModalities":["IMAGE"],"imageConfig":{"aspectRatio":"9:16"}}}
req=urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",data=json.dumps(body).encode(),headers={"Content-Type":"application/json","x-goog-api-key":os.environ["GEMINI_API_KEY"]})
try: r=json.load(urllib.request.urlopen(req,timeout=180))
except urllib.error.HTTPError as e: print(e.code, e.read()[:500]); sys.exit(1)
for c in r.get("candidates",[]):
  for p in c["content"]["parts"]:
    if "inlineData" in p: open(out,'wb').write(base64.b64decode(p["inlineData"]["data"])); print("saved",out, r.get("usageMetadata")); sys.exit(0)
print(json.dumps(r)[:800])
