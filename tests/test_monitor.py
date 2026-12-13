import json, unittest, threading, urllib.request, urllib.error
from http.server import ThreadingHTTPServer
from arm.monitor import *
from arm.server import State, handler

class TelemetryTests(unittest.TestCase):
    def test_swap_dot(self): self.assertEqual(swap_bytes('total = 2048.00M used = 12.50M free = 2035.50M'),13107200)
    def test_swap_comma(self): self.assertEqual(swap_bytes('total = 2048,00M used = 12,50M free = 2035,50M'),13107200)
    def test_swap_zero(self): self.assertEqual(swap_bytes('used = 0,00M'),0)
    def test_swap_invalid(self): self.assertIsNone(swap_bytes('unavailable'))
    def test_swap_gib(self): self.assertEqual(swap_bytes('used = 1.5G'),int(1.5*GIB))
    def test_cpu(self): self.assertEqual(cpu_top('CPU usage: 5.0% user, 10.0% sys, 85.0% idle\nCPU usage: 10,0% user, 15,0% sys, 75,0% idle'),25)
    def test_pressure(self): self.assertEqual([pressure_level(x) for x in ('1','2','4','3','')],['normal','warning','critical',None,None])
    def test_memory(self): self.assertEqual(vm_memory('Mach Virtual Memory Statistics: (page size of 16384 bytes)\nAnonymous pages: 100.\nPages purgeable: 10.\nPages wired down: 20.\nPages occupied by compressor: 30.',GIB),140*16384)
    def test_memory_missing(self): self.assertIsNone(vm_memory('',GIB))
    def test_macmon(self):
        x=macmon_metrics(parse_macmon('bad\n'+json.dumps({'cpu_active_ratio':.42,'gpu_active_ratio':.5,'temp':{'cpu_temp_avg':54,'gpu_temp_avg':60},'fans':[{'rpm':0}],'memory':{'pressure_level':0,'swap_usage':0}})))
        self.assertEqual((x['cpu_percent'],x['gpu_percent'],x['temperature_c'],x['fans_rpm'],x['pressure'],x['swap_used_bytes']),(42,50,60,[0],'normal',0))
    def test_invalid_macmon(self):
        x=macmon_metrics({'temp':{'cpu_temp_avg':'NaN','gpu_temp_avg':0},'gpu_active_ratio':2,'fans':[None,{'rpm':-1}]}); self.assertIsNone(x['temperature_c']); self.assertIsNone(x['gpu_percent']); self.assertEqual(x['fans_rpm'],[])
    def test_process_privacy(self):
        x=parse_processes('123 12.3 1000 /private/path/llama-server\n45 5 2000 /path/other'); self.assertEqual(x[1]['name'],'llama-server'); self.assertTrue(x[1]['ai_candidate']); self.assertNotIn('/private',str(x))
    def test_policy_normal(self): self.assertEqual(policy({'pressure':'normal','temperature_c':50,'swap_used_bytes':0})['state'],'GREEN')
    def test_policy_missing(self): self.assertEqual(policy({'pressure':'normal','swap_used_bytes':0})['state'],'UNKNOWN')
    def test_policy_critical(self): self.assertEqual(policy({'pressure':'critical'})['state'],'RED')
    def test_policy_temp(self): self.assertEqual(policy({'temperature_c':95})['state'],'RED')
    def test_policy_swap(self): self.assertEqual(policy({'pressure':'normal','temperature_c':50,'swap_used_bytes':GIB},0)['state'],'YELLOW')
    def test_policy_advisory(self): self.assertFalse(policy({'pressure':'critical'})['enforced'])
    def test_demo_label(self): self.assertTrue(Collector().demo()['demo'])

class APITests(unittest.TestCase):
    def setUp(self):
        self.state=State(True); self.state.history.append(Collector().demo()); self.server=ThreadingHTTPServer(('127.0.0.1',0),handler(self.state,'secret')); self.t=threading.Thread(target=self.server.serve_forever,daemon=True); self.t.start(); self.url=f'http://127.0.0.1:{self.server.server_port}'
    def tearDown(self): self.server.shutdown(); self.server.server_close(); self.t.join()
    def get(self,path,headers=None,method='GET'):
        return urllib.request.urlopen(urllib.request.Request(self.url+path,headers=headers or {},method=method),timeout=2)
    def test_auth(self):
        with self.assertRaises(urllib.error.HTTPError) as e: self.get('/api/v1/status')
        self.assertEqual(e.exception.code,401)
    def test_host(self):
        with self.assertRaises(urllib.error.HTTPError) as e: self.get('/',{'Host':'other.example'})
        self.assertEqual(e.exception.code,403)
    def test_readonly(self):
        with self.assertRaises(urllib.error.HTTPError) as e: self.get('/api/v1/status',{'Authorization':'Bearer secret'},'POST')
        self.assertEqual(e.exception.code,405)
    def test_api(self):
        with self.get('/api/v1/status',{'Authorization':'Bearer secret'}) as f: self.assertTrue(json.load(f)['demo'])
    def test_history(self):
        with self.get('/api/v1/history',{'Authorization':'Bearer secret'}) as f: self.assertEqual(len(json.load(f)['history']),1)
    def test_ui(self):
        with self.get('/') as f: self.assertIn(b'AI Resource Monitor',f.read())
if __name__=='__main__': unittest.main()
