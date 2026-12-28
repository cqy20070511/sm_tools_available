"""Read-only image analysis. Save CLIP descriptors for local private crops."""
from paper_scan import *
from tokenizers import Tokenizer
import hashlib
V=D/'vectors';V.mkdir(exist_ok=True)
def prep(im):
 w,h=im.size
 if w/h>1.8 or w/h<.56:
  nw,nh=(224,134) if w>h else (134,224)
  b=Image.new('RGB',(224,224),'white');b.paste(im.resize((nw,nh)),((224-nw)//2,(224-nh)//2));im=b
 return ((np.asarray(im.resize((224,224),Image.Resampling.BICUBIC),np.float32)/255-[.48145466,.4578275,.40821073])/[.26862954,.26130258,.27577711]).transpose(2,0,1).astype('f')
def embed(paths,model):
 out=[]
 for i in range(0,len(paths),10):
  xx=[]
  for path in paths[i:i+10]:
   with Image.open(path) as im:
    if im.mode!='RGB':
     im=im.convert('RGBA');buf=Image.new('RGB',im.size,'white');buf.paste(im,mask=im.getchannel('A'));im=buf
    xx.append(prep(im))
  out.extend(model.run(None,{'pixel_values':np.stack(xx)})[0])
 return normal(np.array(out))
def normal(y):return y/np.linalg.norm(y,axis=-1,keepdims=True).clip(1e-6)
def textemb(names):
 tokenizer=Tokenizer.from_file(str(M/'tokenizer.json'));tokenizer.enable_padding(pad_id=49407,pad_token='<|endoftext|>')
 net=model('text_model_quantized.onnx',3)
 out=[]
 for i in range(0,len(names),24):
  inputs=tokenizer.encode_batch(names[i:i+24])
  out.extend(net.run(None,{'input_ids':np.array([x.ids for x in inputs],dtype=np.int64)})[0])
 return normal(np.array(out))
def filenames(f):
 return [i['file'] for p in json.loads(f.read_text('utf8')) for i in p['figs']]
if __name__=='__main__':
 net=model('vision_model_quantized.onnx',3)
 if not (V/'ref.npy').exists():
  paths=[ROOT/r[4] for r in json.load(open(ROOT/'tmp/mt/atlas.json',encoding='utf8'))['rows']]
  np.save(V/'ref.npy',embed(paths,net))
 while True:
  todo=[p for p in BOX.glob('*.json') if not (V/(p.stem+'.npy')).exists()]
  for f in todo:
   try:
    paths=[IMG/(x+'.png') for x in filenames(f)]
    mat=embed(paths,net) if paths else np.empty((0,512))
    np.save(V/(f.stem+'.temp.npy'),mat);(V/(f.stem+'.temp.npy')).replace(V/(f.stem+'.npy'))
    print(f.stem,len(paths),flush=True)
   except Exception as e:print('ERROR',f.stem,str(e)[:180],flush=True)
  if not todo:
   if (D/'analyzed').exists():break
   time.sleep(4)
