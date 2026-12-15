import base64, re
from pathlib import Path
from rc8_check import snapshot, report, PREFIX

patch=(Path(__file__).resolve().parents[1]/'ALC256-Acer-Layout58-RC2.patch').read_text()
pins=base64.b64decode(re.search(r'ConfigData</key>\s*\+\s*<data>(.*?)</data>',patch)[1]).hex()
def make(mode):
    pre=PREFIX if mode else ''
    marker='"AcerRC8Policy" = "afg-d0-route-restore"' if mode else ''
    afg='00000000' if mode else '03000000'
    return snapshot(f'''
"AFGLowPowerState" = <03000000>
+-o AppleHDAController
<class IOHDACodecDevice, id 0x10, active, retain 7>
{marker}
"alc-pinconfig-status" = Yes
"HDAConfigDefault" = ({{"AFGLowPowerState"=<{afg}>,"CodecID"=283902550,"ConfigData"=<{pre}01470c02>,"BootConfigData"=<{pre}{pins}>}})
"IOAudioEngineState" = 0
"IOAudioEngineState" = 0
''')

one='''*** Sampled system activity (test)
****  Interrupt distribution ****
CPU 0:
 Vector 0x76(HDEF): 25.00 interrupts/sec
CPU 1:
 Vector 0x76(HDEF): 16.00 interrupts/sec
Package 0 C-state residency: 50.00% (C2: 50.00%)
Intel energy model derived package power (CPUs+GT+SA): 5.20W
'''
for mode in (0,1):
    x=make(mode)
    assert x['hdef_afg']=='03000000'
    def check(sample=one,n=5,**kw):
        return report(sample*n,x,dict(x,**kw),5,mode)
    assert check()['result']=='NO_STORM_OBSERVED'
    assert check()['IRQ_peak']==41
    assert check(n=4)['result']=='INCONCLUSIVE'
    assert check(one.replace('HDEF','XHCI'))['result']=='INCONCLUSIVE'
    assert check(one.replace('25.00','990.00'))['result']=='FAIL'
    assert check(retain=65534)['result']=='FAIL'
    assert check(retain=8)['result']=='INCONCLUSIVE'
    assert check(policy=not mode)['result']=='INCONCLUSIVE'
    assert check(boot=x['boot'][:-2]+'ff')['result']=='INCONCLUSIVE'
    assert check(engines=['1','0'])['result']=='INCONCLUSIVE'
