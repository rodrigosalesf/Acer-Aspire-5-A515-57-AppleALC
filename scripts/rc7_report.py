"""Local power report. No conversion between battery, RAPL and model domains."""
import re
import sys
import math
import json
import statistics as st
from pathlib import Path

def stats(v):
    if not v:
        return None
    return dict(n=len(v), mean=st.mean(v), median=st.median(v), min=min(v),
                max=max(v), sd=st.pstdev(v), p95=sorted(v)[math.ceil(.95*len(v))-1])

def parse(text):
    blocks = text.split('*** Sampled system activity')[1:]
    if not blocks:
        raise ValueError("No powermetrics samples")
    watts, irq, mhz, gpu, c2, wake = [], [], [], [], [], []
    invalid = 0
    for b in blocks:
        def one(pattern):
            m = re.search(pattern, b, re.M)
            return float(m[1]) if m else None
        w = one(r'^Intel energy model derived package power \(CPUs\+GT\+SA\):\s*([\d.]+)W')
        if w is None:
            raise ValueError("Incomplete Intel package series")
        watts.append(w)
        hits = re.findall(r'Vector \w+\(HDEF\):\s*([\d.]+) interrupts/sec', b)
        irq.append(sum(map(float, hits)) if hits else None)
        for dest, pattern in [(mhz,r'^System Average frequency.*?\(([\d.]+) Mhz'),
                              (gpu,r'^GPU Active: ([\d.]+)%'),
                              (c2,r'^Package 0 C-state residency: .*?C2: ([\d.]+)%'),
                              (wake,r'^kernel_task\s+0\s+(?:[\d.]+\s+){4}([\d.]+)')]:
            x = one(pattern)
            if x is not None and (dest is mhz or dest is wake or 0 <= x <= 100):
                dest.append(x)
        invalid += sum(float(x)>100 for x in re.findall(r'\bC6: ([\d.]+)%', b))
    return dict(model_W=stats(watts), MHz=stats(mhz), GPU_pct=stats(gpu), C2_pct=stats(c2),
                invalid_C6=invalid, kernel_intr_wake=stats(wake),
                HDEF_visible=stats([x for x in irq if x is not None]),
                missing_HDEF=irq.count(None),
                HDEF_if_absent_zero=sum(x or 0 for x in irq)/len(irq) if any(irq) else None,
                W_HDEF_ge_500=stats([w for w,x in zip(watts,irq) if x and x>=500]),
                W_other=stats([w for w,x in zip(watts,irq) if not x or x<500]))

def report(path):
    p = Path(path)
    if p.is_file():
        return parse(p.read_text(errors='replace'))
    out = {}
    expected = None
    if (p/'conditions.txt').exists():
        expected = json.loads((p/'complete.json').read_text())['seconds']
    if (p/'PowerMetrics.txt').exists():
        out = parse((p/'PowerMetrics.txt').read_text(errors='replace'))
    if (p/'turbostat.txt').exists():
        values = []
        col = None
        for line in (p/'turbostat.txt').read_text().splitlines():
            fields = line.split()
            if 'PkgWatt' in fields:
                col = fields.index('PkgWatt')
            elif col is not None and len(fields)>col and re.fullmatch(r'[0-9]+(?:\.[0-9]+)?',fields[col]):
                values.append(float(fields[col]))
        if values:
            out['RAPL_W'] = stats(values)
    if (p/'battery.json').exists():
        out['battery_W'] = stats(json.loads((p/'battery.json').read_text()))
    if expected is not None:
        series = out.get('model_W') or out.get('RAPL_W')
        if not series or series['n'] != expected:
            raise ValueError("Incomplete package trace")
        if out.get('battery_W') and out['battery_W']['n'] != math.ceil(expected/5):
            raise ValueError("Incomplete battery trace")
    return out

def compare(domain, groups):
    if domain not in ('model_W','RAPL_W','battery_W'):
        raise ValueError("Use one common domain")
    if min(map(len,groups)) < 3:
        raise ValueError("Three runs per group required")
    if len({str(Path(p).resolve()) for g in groups for p in g}) != sum(map(len,groups)):
        raise ValueError("Repeated input")
    runs = [[report(p)[domain] for p in g] for g in groups]
    if len({s['n'] for g in runs for s in g}) != 1:
        raise ValueError("Unequal sample counts")
    a,b = [stats([s['mean'] for s in g]) for g in runs]
    d = b['mean']-a['mean']
    return dict(domain=domain, baseline=a, candidate=b, delta_W=d,
                delta_pct=100*d/a['mean'] if a['mean'] else None)

if __name__ == '__main__':
    args=sys.argv[1:]
    if '--' in args:
        j=args.index('--')
        result=compare(args[0],[args[1:j],args[j+1:]])
    else:
        result=[report(p) for p in args]
    print(json.dumps(result, indent=2, allow_nan=False))
