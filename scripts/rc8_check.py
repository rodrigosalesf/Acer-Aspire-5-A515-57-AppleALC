"""Local, read-only comparison. Use python3 scripts/rc8_check.py live 1 Release.uuid"""
from pathlib import Path
import hashlib, re, sys, subprocess, json, statistics, datetime

PIN_SHA = 'a84270578c12a75e870b6395a8cfd25e1a767834a17420e55b959fe653ad1ae9'
PREFIX = '00170500002705000037050000970500014705000197050002170500'
UUID = r'(?i)\b[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\b'

def snapshot(data):
    ids = re.findall(r'<class IOHDACodecDevice, id (0x\w+),[^\n]*?retain (\d+)>', data)
    cfg = re.findall(r'"HDAConfigDefault" = .*?"CodecID"=283902550.*', data)
    row = cfg[0] if len(cfg)==1 else ''
    def field(key, text):
        m = re.search('"'+key+r'"\s*=\s*<([0-9a-f]+)>', text)
        return m[1] if m else None
    return dict(codec=ids[0][0] if len(ids)==1 else None,
                retain=int(ids[0][1]) if len(ids)==1 else None,
                hdef_afg=field('AFGLowPowerState',data.split('+-o AppleHDAController')[0]),
                codec_afg=field('AFGLowPowerState',row),
                policy='"AcerRC8Policy" = "afg-d0-route-restore"' in data,
                pin='"alc-pinconfig-status" = Yes' in data,
                engines=re.findall(r'"IOAudioEngineState" = (\d+)',data),
                boot=field('BootConfigData',row),wake=field('ConfigData',row))

def report(data, before, after, expected=300, mode=None):
    samples = re.split(r'(?m)^\*{3} Sampled system activity ',data)[1:]
    rates, watts, c2, streak, longest, complete = [], [], [], 0, 0, 0
    for s in samples:
        if 'Interrupt distribution' in s and re.search(r'Vector 0x\w+',s):
            complete += 1
        v = re.findall(r'Vector 0x\w+\(HDEF\):\s*([\d.]+) interrupts/sec',s)
        rate = sum(map(float,v)) if v else None
        if v:
            rates.append(rate)
        streak = streak+1 if rate is not None and rate>=1000 else 0
        longest = max(streak,longest)
        for pattern, values in [(r'package power \(CPUs\+GT\+SA\): ([\d.]+)W',watts),
                                (r'Package 0 C-state residency:.*?C2: ([\d.]+)%',c2)]:
            m = re.search(pattern,s)
            if m:
                values.append(float(m[1]))
    fail, missing = [], []
    if longest>=5:
        fail.append('HDEF sustained >=1000/s')
    if any((x['retain'] or 0)>=65534 for x in (before,after)):
        fail.append('codec saturated')
    if not before['codec'] or before['codec']!=after['codec']:
        missing.append('codec identity')
    elif after['retain']>before['retain']:
        missing.append('retain increased, check trend')
    if len(samples)!=expected or complete!=expected or len(watts)!=expected or len(c2)!=expected:
        missing.append('incomplete samples')
    if not rates:
        missing.append('HDEF never listed')
    elif max(rates)>=1000 and longest<5:
        missing.append('isolated IRQ burst')
    if mode is not None:
        for snap in (before,after):
            if not snap['pin'] or snap['engines']!=['0','0']:
                missing.append('check idle engines and pin status')
            pre = PREFIX if mode else ''
            if (snap['policy']!=bool(mode) or snap['codec_afg']!=('00000000' if mode else '03000000')
                or snap['wake']!=pre+'01470c02' or len(snap['boot'] or '')!=len(pre)+336
                or not (snap['boot'] or '').startswith(pre)
                or hashlib.sha256(bytes.fromhex(snap['boot'][len(pre):])).hexdigest()!=PIN_SHA):
                missing.append('policy mismatch')
    def avg(a):
        return round(statistics.mean(a),3) if a else None
    return dict(samples=len(samples),HDEF_listed=len(rates),IRQ_mean_when_listed=avg(rates),
                IRQ_peak=max(rates,default=None),longest_high_run=longest,package_W=avg(watts),
                package_C2_percent=avg(c2),failures=fail,review=sorted(set(missing)),
                result='FAIL' if fail else 'INCONCLUSIVE' if missing else 'NO_STORM_OBSERVED')

def run(*args):
    return subprocess.check_output(args,text=True)

def main(args):
    if len(args)==4 and args[0]=='replay':
        b,a,p = [Path(n).read_text(errors='replace') for n in args[1:]]
        before,after=snapshot(b),snapshot(a)
        output=report(p,before,after)
    elif len(args)==3 and args[0]=='live' and args[1] in ('0','1'):
        mode=int(args[1])
        uuid=re.findall(UUID,Path(args[2]).read_text())
        loaded=run('/usr/bin/kmutil','showloaded')
        actual=re.findall(UUID,'\n'.join(l for l in loaded.splitlines() if 'as.vit9696.AppleALC ' in l))
        if len(uuid)!=1 or [x.lower() for x in actual]!=[uuid[0].lower()]:
            sys.exit('UUID da AppleALC não confere')
        if re.findall(r'(?:^|\s)alcrc8=(\S+)',run('/usr/sbin/sysctl','-n','kern.bootargs'))!=[args[1]]:
            sys.exit('Confira alcrc8 no boot')
        def capture():
            return snapshot(run('/usr/sbin/ioreg','-r','-n','HDEF','-l','-w0'))
        subprocess.run(['/usr/bin/sudo','-v'],check=True)
        source=run('/usr/bin/pmset','-g','batt').splitlines()[0]
        before=capture()
        print('Coletando 300 amostras em repouso...',flush=True)
        p=run('/usr/bin/sudo','/usr/bin/powermetrics','--samplers','cpu_power,interrupts','-i','1000','-n','300')
        after=capture()
        output=report(p,before,after,mode=mode)
        output.update(mode=mode,uuid=uuid[0],source=run('/usr/bin/pmset','-g','batt').splitlines()[0])
        if source!=output['source']:
            output['review'].append('power source changed')
            if not output['failures']:
                output['result']='INCONCLUSIVE'
    else:
        sys.exit('live 0|1 Release.uuid   ou   replay beforeHDEF.txt afterHDEF.txt PowerMetrics.txt')
    for x in (before,after):
        x.pop('boot');x.pop('wake')
    output.update(before=before,after=after)
    print(json.dumps(output,indent=2))
    if args[0]=='live':
        path=Path.home()/datetime.datetime.now().strftime('RC8-%Y%m%d-%H%M%S.json')
        path.write_text(json.dumps(output,indent=2)+'\n')
        print(path)
    return {'FAIL':1,'INCONCLUSIVE':2,'NO_STORM_OBSERVED':0}[output['result']]

if __name__=='__main__':
    sys.exit(main(sys.argv[1:]))
