"""Local multilingual E5 features. Mean pooling and L2 normalization per model card."""
from pathlib import Path
from functools import lru_cache
import numpy as np
BASE=Path(__file__).resolve().parent/'e5'
def norm(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1e-9)
@lru_cache(maxsize=1)
def encoder():
    if not all((BASE/n).is_file() for n in ('model_int8.onnx','tokenizer.json')):
        raise FileNotFoundError('Optional encoder missing. Run tools/fetch_encoder.py to install it.')
    import onnxruntime as ort
    from tokenizers import Tokenizer
    cfg=ort.SessionOptions()
    cfg.intra_op_num_threads=3
    cfg.inter_op_num_threads=1
    cfg.add_session_config_entry("session.intra_op.allow_spinning", "0")
    cfg.graph_optimization_level=ort.GraphOptimizationLevel.ORT_ENABLE_ALL
    sess=ort.InferenceSession(str(BASE/'model_int8.onnx'),sess_options=cfg,providers=['CPUExecutionProvider'])
    tok=Tokenizer.from_file(str(BASE/'tokenizer.json'))
    tok.enable_truncation(max_length=512)
    tok.enable_padding(pad_id=tok.token_to_id('<pad>'),pad_token='<pad>')
    return sess,tok

def embed(texts,kind='query',batch=1):
    sess,tok=encoder()
    result=[]
    for start in range(0,len(texts),batch):
        enc=tok.encode_batch([kind+': '+s for s in texts[start:start+batch]])
        ids=np.array([item.ids for item in enc],dtype=np.int64)
        mask=np.array([item.attention_mask for item in enc],dtype=np.int64)
        inputs={'input_ids':ids,'attention_mask':mask,'token_type_ids':np.zeros_like(ids)}
        out=sess.run(['last_hidden_state'],inputs)[0]
        pooled=(out*mask[...,None].astype('float32')).sum(1)/mask.sum(1)[:,None]
        result.extend(norm(pooled).astype('float32'))
    return np.stack(result)

def multi_embed(text):
    chunks=[]
    for start in range(0,min(len(text),9300),1450):
        s=text[start:start+1640].strip()
        if len(s)<130 and chunks:break
        if s:chunks.append(s)
    em=embed(chunks or [text])
    return norm(.65*em[0]+.35*em.mean(0))
