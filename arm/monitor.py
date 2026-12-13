"""Read-only macOS telemetry. Missing or invalid metrics stay None."""
import json, math, os, platform, re, shutil, subprocess, time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

GIB = 1024**3

def command(args, timeout=4):
    try:
        p = subprocess.run(args, capture_output=True, text=True, timeout=timeout,
                           env={**os.environ, 'LC_ALL':'C', 'LANG':'C'}, check=True)
        return p.stdout
    except (OSError, subprocess.SubprocessError, UnicodeError):
        return ''

def number(v, lo=0, hi=math.inf):
    try:
        if isinstance(v, bool): return None
        n = float(str(v).replace(',', '.'))
        return n if math.isfinite(n) and lo <= n <= hi else None
    except (TypeError, ValueError): return None

def swap_bytes(s):
    m = re.search(r'\bused\s*=\s*(\d+(?:[.,]\d+)?)\s*([BKMGT])(?:i?B)?\b', s, re.I)
    if not m: return None
    n = number(m[1]); return int(n * 1024**'BKMGT'.index(m[2].upper())) if n is not None else None

def vm_memory(s, total):
    # Activity Monitor-style estimate: anonymous active/inactive via internal pages,
    # minus purgeable + wired + compressed physical pages. Not a kernel guarantee.
    page = re.search(r'page size of (\d+) bytes', s)
    values = {k.lower():int(v) for k,v in re.findall(r'^([^:\n]+):\s*(\d+)\.?\s*$',s,re.M)}
    keys = ['anonymous pages','pages purgeable','pages wired down','pages occupied by compressor']
    if not page or not total or not all(k in values for k in keys): return None
    used = (max(0,values[keys[0]]-values[keys[1]]) + values[keys[2]] + values[keys[3]]) * int(page[1])
    return min(total, used)

def pressure_level(s):
    return {'1':'normal','2':'warning','4':'critical'}.get(s.strip())

def cpu_top(s):
    rows = re.findall(r'CPU usage:.*?([\d.,]+)% idle',s)
    n = number(rows[-1],0,100) if rows else None
    return round(100-n,2) if n is not None else None

def parse_processes(s):
    out=[]
    for line in s.splitlines():
        parts=line.strip().split(None,3)
        if len(parts)!=4 or not parts[0].isdigit(): continue
        cpu,rss=number(parts[1]),number(parts[2]); name=os.path.basename(parts[3].strip())
        if cpu is None or rss is None: continue
        out.append({'pid':int(parts[0]),'name':name[:100],'cpu_percent':cpu,'rss_bytes':int(rss*1024),'ai_candidate':bool(re.search(r'llama|ollama|qwen|comfy|python|mlx|ltx|torch|wan|diffusion',name,re.I))})
    return sorted(out,key=lambda p:p['rss_bytes'],reverse=True)[:20]

def parse_macmon(s):
    for line in reversed(s.splitlines()):
        try:
            d=json.loads(line)
            if isinstance(d,dict): return d
        except ValueError: pass
    return {}

def obj(d,k):
    v=d.get(k); return v if isinstance(v,dict) else {}

def macmon_metrics(d):
    t=obj(d,'temp'); m=obj(d,'memory'); fans=d.get('fans'); fans=fans if isinstance(fans,list) else []
    cpu=number(d.get('cpu_active_ratio'),0,1); gpu=number(d.get('gpu_active_ratio'),0,1)
    temps=[number(t.get(k),1,125) for k in ('cpu_temp_avg','gpu_temp_avg')]
    valid=[x for x in temps if x is not None]
    return {'cpu_percent':cpu*100 if cpu is not None else None,'gpu_percent':gpu*100 if gpu is not None else None,
            'temperature_c':max(valid) if valid else None,'temperature_kind':'max of CPU/GPU averages' if valid else None,
            'fans_rpm':[n for f in fans if isinstance(f,dict) and (n:=number(f.get('rpm'),0,20000)) is not None],
            'ram_total_bytes':number(m.get('ram_total'),1),'ram_used_bytes':number(m.get('ram_usage')),
            'swap_used_bytes':number(m.get('swap_usage')),
            'pressure':{0:'normal',1:'warning',2:'critical'}.get(number(m.get('pressure_level'),0,2))}

def policy(s, previous=None):
    reasons=[]; level=0
    pressure=s.get('pressure'); temp=s.get('temperature_c'); swap=s.get('swap_used_bytes')
    if pressure=='critical': level=3; reasons.append('Critical memory pressure')
    elif pressure=='warning': level=2; reasons.append('Memory pressure warning')
    if temp is not None and temp>=95: level=max(level,3); reasons.append('Reported average temperature >= 95 C')
    elif temp is not None and temp>=85: level=max(level,2); reasons.append('Reported average temperature >= 85 C')
    if previous is not None and swap is not None and swap-previous>=256*1024**2: level=max(level,2); reasons.append('Swap grew by at least 256 MiB since last sample')
    missing=[k for k in ('pressure','temperature_c','swap_used_bytes') if s.get(k) is None]
    if missing: level=max(level,1); reasons.append('Unavailable: '+', '.join(missing))
    state=['GREEN','UNKNOWN','YELLOW','RED'][level]
    action=['Continue monitoring; not a safety guarantee','Verify missing sensors before increasing load','Recommend reducing concurrency or workload at next safe boundary','Recommend checkpointing and stopping new jobs; operator action required'][level]
    return {'state':state,'reasons':reasons,'recommendation':action,'enforced':False}

class Collector:
    def __init__(self): self.previous=None
    def collect(self):
        if platform.system()!='Darwin': raise RuntimeError('Live collection requires macOS; use --demo explicitly.')
        jobs={'total':['/usr/sbin/sysctl','-n','hw.memsize'],'swap':['/usr/sbin/sysctl','-n','vm.swapusage'],
              'pressure':['/usr/sbin/sysctl','-n','kern.memorystatus_vm_pressure_level'],'vm':['/usr/bin/vm_stat'],
              'cpu':['/usr/bin/top','-l','2','-s','1','-n','0'],'ps':['/bin/ps','-axo','pid=,pcpu=,rss=,comm=']}
        macmon=shutil.which('macmon') or ('/opt/homebrew/bin/macmon' if os.path.isfile('/opt/homebrew/bin/macmon') else None)
        if macmon: jobs['macmon']=[macmon,'pipe','-s','1','-i','1000']
        with ThreadPoolExecutor(max_workers=7) as ex:
            results=dict(zip(jobs,ex.map(command,jobs.values())))
        total=number(results['total'].strip(),1)
        s={'cpu_percent':cpu_top(results['cpu']),'gpu_percent':None,'temperature_c':None,'temperature_kind':None,'fans_rpm':[],
           'ram_total_bytes':total,'ram_used_bytes':vm_memory(results['vm'],total),'swap_used_bytes':swap_bytes(results['swap']),
           'pressure':pressure_level(results['pressure']),'processes':parse_processes(results['ps']),'source':'macOS native commands','memory_kind':'vm_stat estimate'}
        mm=macmon_metrics(parse_macmon(results.get('macmon','')))
        if any(v is not None and v!=[] for v in mm.values()):
            for k,v in mm.items():
                if v is not None and v!=[]: s[k]=v
            s['source']+=' + macmon'
            if mm['ram_used_bytes'] is not None: s['memory_kind']='macmon estimate'
        if s['ram_used_bytes'] is not None and s['ram_total_bytes'] is not None and s['ram_used_bytes']>s['ram_total_bytes']: s['ram_used_bytes']=None
        return self.finish(s,False)
    def finish(self,s,demo):
        s.update({'timestamp':datetime.now(timezone.utc).isoformat(),'demo':demo,'version':'0.1.0'})
        s['policy']=policy(s,self.previous); self.previous=s.get('swap_used_bytes')
        return s
    def demo(self):
        x=time.monotonic(); return self.finish({'cpu_percent':42+10*math.sin(x/8),'gpu_percent':72+8*math.sin(x/6),'temperature_c':76+4*math.sin(x/10),'temperature_kind':'synthetic','fans_rpm':[3600,3700], 'ram_total_bytes':48*GIB,'ram_used_bytes':30*GIB,'swap_used_bytes':0,'pressure':'normal','source':'SYNTHETIC DEMO','memory_kind':'synthetic','processes':[{'pid':0,'name':'demo-model','cpu_percent':84,'rss_bytes':12*GIB,'ai_candidate':True}]},True)
