# usage : python emulate.py stock.so patched.so   (paquet unicorn requis)
# Exécute les fonctions modifiées des deux bibliothèques et affiche le résultat.
import struct,sys
from unicorn import *; from unicorn.arm64_const import *
def run_suite(path,label):
    data=open(path,'rb').read()
    phoff=struct.unpack_from('<Q',data,32)[0]
    # section table for rela.plt/.rela.dyn
    e_shoff=struct.unpack_from('<Q',data,40)[0]; n=struct.unpack_from('<H',data,60)[0]
    S=[struct.unpack_from('<IIQQQQIIQQ',data,e_shoff+64*i) for i in range(n)]
    dyn=next(s for s in S if s[1]==11); st=S[dyn[6]]
    def name(i):
        o=st[4]+struct.unpack_from('<I',data,dyn[4]+24*i)[0]; return data[o:data.index(b'\0',o)].decode()
    def value(i): return struct.unpack_from('<Q',data,dyn[4]+24*i+8)[0]
    BASE=0; EXT=0x20000000; STACK=0x30000000; HEAP=0x40000000
    def new():
        mu=Uc(UC_ARCH_ARM64,UC_MODE_ARM)
        mu.mem_map(0,0x1000000); mu.mem_write(0,data[:0x9b1aac]); mu.mem_write(0x9c2870,data[0x9b2870:0x9b2870+0x1b950])
        mu.mem_map(EXT,0x10000); mu.mem_map(STACK,0x100000); mu.mem_map(HEAP,0x100000)
        mu.mem_write(EXT,b'\xc0\x03\x5f\xd6'*0x4000)
        ext={}
        for s in S:
            if s[1]!=4: continue
            for k in range(s[5]//24):
                off,info,add=struct.unpack_from('<QQq',data,s[4]+24*k); sym=info>>32; ty=info&0xffffffff
                if ty==1027: v=add
                elif value(sym): v=value(sym)+(add if ty==257 else 0)
                else:
                    nm=name(sym)
                    if nm not in ext: ext[nm]=EXT+4*(len(ext)+1)
                    v=ext[nm]
                mu.mem_write(off,struct.pack('<Q',v))
        mu.reg_write(UC_ARM64_REG_TPIDR_EL0,HEAP+0xF0000); mu.reg_write(UC_ARM64_REG_SP,STACK+0x80000)
        cp=mu.reg_read(UC_ARM64_REG_CPACR_EL1); mu.reg_write(UC_ARM64_REG_CPACR_EL1,cp|(3<<20))
        return mu,{v:k for k,v in ext.items()}
    SYM={}
    for i in range(1,dyn[5]//24): SYM[name(i)]=value(i)
    f=lambda s: next(v for k,v in SYM.items() if s in k and v)
    GI=f('_ZN3acr8Settings11GetInstanceEv'); HW=f('_ZN3acr14SetLPFLevel2HW'); LG=f('_ZN3acr6Logger11GetInstance'); LL=f('_ZN3acr6Logger3Log')
    ISEN=f('TrackedDevice11IsEnableLPF')
    def appchange(prop,cur,connected=1,listed=0,b5=0):
        mu,ext=new(); calls=[]; dev=HEAP+0x1000; SETT=0xa29e40
        mu.mem_write(0xa29e38,b'\1'); mu.mem_write(SETT+0xb5,bytes([b5]))
        mu.mem_write(dev+0x1c0,bytes([connected])); mu.mem_write(dev+0x16a08,struct.pack('<I',cur))
        s=HEAP+0x40000; mu.mem_write(s,bytes([6])+b'abc'+b'\0'*20)
        mu.mem_write(dev+0x169f0,bytes([6])+b'abc'+b'\0'*20)
        n_isen=[0]
        def hook(m,a,size,_):
            ret=lambda v=None:(v is not None and m.reg_write(UC_ARM64_REG_X0,v),m.reg_write(UC_ARM64_REG_PC,m.reg_read(UC_ARM64_REG_LR)))
            if a==HW:
                calls.append(m.reg_read(UC_ARM64_REG_W2)); ret()
            elif a in(LG,LL): ret(HEAP)
            elif a==ISEN: n_isen[0]+=1; ret(1 if listed==n_isen[0] else 0)
            elif a==0x21bf44: # vector copy
                m.mem_write(m.reg_read(UC_ARM64_REG_X0),b'\0'*24); ret()
            elif a in ext:
                nm=ext[a]
                if nm=='__system_property_get':
                    k=bytes(m.mem_read(m.reg_read(UC_ARM64_REG_X0),64)).split(b'\0')[0].decode()
                    v=prop.encode() if (k.endswith('.hwlpf') and prop is not None) else b''
                    m.mem_write(m.reg_read(UC_ARM64_REG_X1),v+b'\0'); ret(len(v))
                elif nm=='atoi':
                    t=bytes(m.mem_read(m.reg_read(UC_ARM64_REG_X0),16)).split(b'\0')[0]; ret(int(t)&0xffffffff)
                elif nm=='_ZdlPv': ret()
                elif nm in('memmove','memcpy'):
                    n=m.reg_read(UC_ARM64_REG_X2)
                    if n: m.mem_write(m.reg_read(UC_ARM64_REG_X0),bytes(m.mem_read(m.reg_read(UC_ARM64_REG_X1),n)))
                    ret()
                else: raise Exception('ext '+nm)
        mu.hook_add(UC_HOOK_CODE,hook)
        STOP=EXT+0xff00; mu.reg_write(UC_ARM64_REG_LR,STOP); mu.reg_write(UC_ARM64_REG_X0,dev); mu.reg_write(UC_ARM64_REG_X1,s)
        cs={r:0x1111*(i+1) for i,r in enumerate([UC_ARM64_REG_X19,UC_ARM64_REG_X20,UC_ARM64_REG_X21,UC_ARM64_REG_X22,UC_ARM64_REG_X23,UC_ARM64_REG_X29])}
        for r,v in cs.items(): mu.reg_write(r,v)
        sp=mu.reg_read(UC_ARM64_REG_SP)
        mu.emu_start(f('TrackedDevice22SetLPFTimeCompensation'),STOP,count=200000)
        assert mu.reg_read(UC_ARM64_REG_PC)==STOP and mu.reg_read(UC_ARM64_REG_SP)==sp, 'stack'
        assert all(mu.reg_read(r)==v for r,v in cs.items()),'callee-saved'
        lvl=struct.unpack('<I',mu.mem_read(dev+0x16a08,4))[0]; imu=struct.unpack('<I',mu.mem_read(dev+0x16830,4))[0]
        return lvl,imu,calls
    print('==',label)
    for prop in (None,'0','1','2','3','9'):
        print(' prop',prop,{cur:appchange(prop,cur) for cur in (0,1,2)},'listed20:',appchange(prop,0,listed=1),'listed60:',appchange(prop,0,listed=2),'disconnected:',appchange(prop,1,connected=0),'b5:',appchange(prop,1,b5=1))
    def blend(hw,active,remain):
        mu,ext=new(); o=HEAP+0x1000; st=HEAP+0x20000; ts=HEAP+0x30000; fp=STACK+0x90000; sp=STACK+0x80000
        mu.mem_write(0xa29e40+0x148,struct.pack('<i',hw))
        mu.mem_write(o+0x37b0,bytes([active])); now=5_000_000
        mu.mem_write(ts,struct.pack('<Q',now)); mu.mem_write(o+0x37c0,struct.pack('<QQ',now+remain,now+remain-2000 if 0 else now-2000))
        mu.mem_write(o+0x3800,struct.pack('<6d',.02,.01,-.03,.1,.2,.3))
        mu.mem_write(fp-0xa0,struct.pack('<3d',1,2,3)); mu.mem_write(sp+0xa0,struct.pack('<3d',4,5,6))
        R=UC_ARM64_REG_X22; mu.reg_write(R,o); mu.reg_write(UC_ARM64_REG_X20,st); mu.reg_write(UC_ARM64_REG_X23,ts); mu.reg_write(UC_ARM64_REG_X29,fp); mu.reg_write(UC_ARM64_REG_SP,sp)
        mu.emu_start(0x19d22c,0x19d318,count=500)
        assert mu.reg_read(UC_ARM64_REG_PC)==0x19d318
        return [round(x,5) for x in struct.unpack('<3d',mu.mem_read(fp-0xa0,24))],[round(x,5) for x in struct.unpack('<3d',mu.mem_read(sp+0xa0,24))],mu.mem_read(o+0x37b0,1)[0],struct.unpack('<I',mu.mem_read(o+0x44a4,4))[0]
    for hw in (0,1,2,3):
        print(' hwlpf',hw,'inactive',blend(hw,0,80000),'| active',blend(hw,1,80000),'| expired',blend(hw,1,-5))
run_suite(sys.argv[1],'STOCK'); run_suite(sys.argv[2],'PATCHED')
