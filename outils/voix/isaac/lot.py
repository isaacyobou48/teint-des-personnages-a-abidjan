from modele import *; import torch.nn.functional as F; from transformers import cache_utils as CU
from transformers.cache_utils import DynamicCache
from chatterbox.models.t3.modules.cond_enc import T3Cond
SIL={6486,4299,6405,4218,6406,1545,6487,1707,2032,6081,2031,4134,6324,2112,6078,1701,4135,3894,1708,1950,6162,3975,4137,3915,3651,3645,1222,3732,1458,3648,3891,1491,6090,5838,2040,4138,1951,3888,5835,4131,1528,1974,1339,1947,729}
def fini(q,n):
    """un demi-seconde de silence après presque toute la phrase : elle est dite"""
    return len(q)>25*(.056*n+.3) and sum(k in SIL for k in q[-12:])>=10
def charge():
    M=X.ChatterboxMultilingualTTS.from_local(H+'chat','cpu',t3_model='v3'); M.t3.tfmr.to(torch.bfloat16); return M
def condi(M,ref,ex): M.prepare_conditionals(ref,exaggeration=ex); return M.conds
@torch.inference_mode()
def jetons(M,L,cfg=.5,temp=.8,rep=2.0,min_p=.05,top_p=1.0):
    """L : [(texte, conds, exagération)] -> liste de suites de jetons ; toutes les phrases avancent ensemble"""
    t3=M.t3; hp=t3.hp; dt=torch.bfloat16; n=len(L); E=[]; mx=[]
    pos0=t3.speech_pos_emb.get_fixed_embedding(0)[0]; bos=t3.speech_emb(torch.tensor([hp.start_speech_token]))+pos0
    for t,c,ex in L:
        c3=T3Cond(speaker_emb=c.t3.speaker_emb,cond_prompt_speech_tokens=c.t3.cond_prompt_speech_tokens,emotion_adv=ex*torch.ones(1,1,1)); ce=t3.prepare_conditioning(c3)[0]
        tk=M.tokenizer.text_to_tokens(X.punc_norm(t),language_id='fr'); tk=F.pad(F.pad(tk,(1,0),value=hp.start_text_token),(0,1),value=hp.stop_text_token); te=t3.text_emb(tk)[0]; tp=t3.text_pos_emb(tk); tp=tp[0] if tp.ndim==3 else tp
        E.append((torch.cat((ce,te+tp,bos,bos)),torch.cat((ce,torch.zeros_like(te)+tp,bos,bos)))); mx.append(int(25*(1.0+len(t)*.088)))
    K=max(e.shape[0] for e,_ in E); D=E[0][0].shape[1]; R=[e for e,_ in E]+[u for _,u in E]; x=torch.zeros(2*n,K,D); am=torch.zeros(2*n,K,dtype=torch.long)
    for i,e in enumerate(R): x[i,K-e.shape[0]:]=e; am[i,K-e.shape[0]:]=1
    CU.PAS=max(mx)+4; po=(am.cumsum(1)-1).clamp(min=0); C=DynamicCache(); o=t3.tfmr(inputs_embeds=x.to(dt),attention_mask=am,position_ids=po,past_key_values=C,use_cache=True).last_hidden_state[:,-1]
    seq=[[] for _ in L]; viv=list(range(n)); vu=torch.zeros(n,t3.speech_head.out_features,dtype=torch.bool); vu[:,hp.start_speech_token]=True; p=po[:,-1:]; mx=torch.tensor(mx)
    for s in range(int(mx.max())):
        lg=t3.speech_head(o.float()); m=len(viv); lg=lg[:m]+cfg*(lg[:m]-lg[m:]); v=vu[viv]; lg=torch.where(v,torch.where(lg<0,lg*rep,lg/rep),lg)/temp
        pr=torch.softmax(lg,-1); pr=pr*(pr>=min_p*pr.max(-1,keepdim=True).values); tk=torch.multinomial(pr/pr.sum(-1,keepdim=True),1)[:,0]; g=[]
        for j,(i,k) in enumerate(zip(viv,tk.tolist())):
            vu[i,k]=True
            if k==hp.stop_speech_token or s>=mx[i]: continue
            seq[i].append(k)
            if not fini(seq[i],len(L[i][0])): g.append(j)
        if not g: break
        if len(g)<m: ix=torch.tensor(g+[j+m for j in g]); C.batch_select_indices(ix); am=am[ix]; p=p[ix]; tk=tk[g]; viv=[viv[j] for j in g]
        e=t3.speech_emb(tk[:,None])+t3.speech_pos_emb.get_fixed_embedding(s+1); am=torch.cat((am,torch.ones(am.shape[0],1,dtype=torch.long)),1); p=p+1
        o=t3.tfmr(inputs_embeds=torch.cat((e,e)).to(dt),attention_mask=am,position_ids=p,past_key_values=C,use_cache=True).last_hidden_state[:,-1]
    return seq,[len(q)>=int(b) for q,b in zip(seq,mx)]
@torch.inference_mode()
def son(M,seq,c,pas=None):
    q=X.drop_invalid_tokens(torch.tensor(seq,dtype=torch.long)); 
    with torch.autocast('cpu',dtype=torch.bfloat16): mel=M.s3gen.flow_inference(q,ref_dict=c.gen,n_cfm_timesteps=pas,finalize=True)
    w,_=M.s3gen.hift_inference(mel.float(),None); w[:,:len(M.s3gen.trim_fade)]*=M.s3gen.trim_fade; w=w.squeeze(0).numpy(); return M.watermarker.apply_watermark(w,sample_rate=M.sr)
# mémoire d’attention réservée d’avance : sans cela, tout est recopié à chaque pas
from transformers import cache_utils as CU
def _maj(self,k,v,*a,**kw):
    if not self.is_initialized: self.lazy_initialization(k,v) if CU.DynamicLayer.lazy_initialization.__code__.co_argcount==3 else self.lazy_initialization(k)
    n0=getattr(self,'_n',0); n1=n0+k.shape[-2]; B=getattr(self,'_K',None)
    if B is None or B.shape[2]<n1 or B.shape[0]!=k.shape[0]:
        cap=n1+(getattr(CU,'PAS',384) if n0==0 else 96); K=k.new_zeros(k.shape[0],k.shape[1],cap,k.shape[3]); V=v.new_zeros(v.shape[0],v.shape[1],cap,v.shape[3])
        if n0: K[:,:,:n0]=self.keys; V[:,:,:n0]=self.values
        self._K,self._V=K,V
    self._K[:,:,n0:n1]=k; self._V[:,:,n0:n1]=v; self._n=n1; self.keys=self._K[:,:,:n1]; self.values=self._V[:,:,:n1]; return self.keys,self.values
def _choix(self,ix):
    n=self._n; self._K=self._K[ix]; self._V=self._V[ix]; self.keys=self._K[:,:,:n]; self.values=self._V[:,:,:n]
CU.DynamicLayer.update=_maj; CU.DynamicLayer.batch_select_indices=_choix
