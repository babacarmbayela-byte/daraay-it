import sys, numpy as np, onnxruntime as ort
from PIL import Image
S=sys.argv[1]; src=Image.open(sys.argv[2]).convert('RGB')
so=ort.SessionOptions(); so.enable_cpu_mem_arena=False
m=ort.InferenceSession(S+'/models/birefnet.onnx',so,providers=['CPUExecutionProvider'])
xs=[(8,268),(276,537),(539,806),(808,1073),(1076,1342)]
mean=np.array([.485,.456,.406]);std=np.array([.229,.224,.225])
for i,(a,b) in enumerate(xs):
    im=src.crop((a,0,b,756))
    sq=Image.new('RGB',(756,756),(0,0,0)); ox=(756-im.width)//2; sq.paste(im,(ox,0))
    x=((np.asarray(sq.resize((1024,1024),Image.LANCZOS))/255.-mean)/std).transpose(2,0,1)[None].astype(np.float32)
    y=m.run(None,{m.get_inputs()[0].name:x})[-1][0,0]
    y=1/(1+np.exp(-y))
    al=Image.fromarray((y*255).astype(np.uint8)).resize((756,756),Image.LANCZOS).crop((ox,0,ox+im.width,756))
    out=im.copy(); out.putalpha(al); out.save(f'{S}/build/assets/p{i+1}.png'); print(i,flush=True)
