import pickle, torch, types
OK={('collections','OrderedDict'),('torch._utils','_rebuild_tensor'),('torch._utils','_rebuild_tensor_v2'),('torch._utils','_rebuild_parameter'),('torch','device'),('torch.serialization','_get_layout')}
class U(pickle.Unpickler):
    def find_class(self,m,n):
        if (m,n) in OK or (m=='torch' and n.endswith('Storage')) or (m=='torch' and n.endswith('Tensor')): return super().find_class(m,n)
        raise pickle.UnpicklingError(f'blocked {m}.{n}')
mod=types.ModuleType('rp'); mod.Unpickler=U; mod.load=lambda f,**k:U(f,**k).load(); mod.__dict__.update({k:getattr(pickle,k) for k in('UnpicklingError','HIGHEST_PROTOCOL')})
def load(p): return torch.load(p,map_location='cpu',weights_only=False,pickle_module=mod)
