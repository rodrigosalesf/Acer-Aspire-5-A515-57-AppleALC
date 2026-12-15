"""Run locally as root in a trusted directory. Keeps private traces local."""
import argparse
import json
import os
import platform
import re
import shutil
import subprocess as sp
import time
from pathlib import Path

def save(name, cmd, timeout=40, required=False):
    with (out/name).open('wb') as f:
        try:
            rc=sp.run(cmd,stdout=f,stderr=errors,timeout=timeout).returncode
        except (OSError,sp.TimeoutExpired) as e:
            print(str(e),file=errors)
            rc=-1
    if rc:
        print(name,rc,file=errors)
        if required:
            raise RuntimeError(name)

def mac_snapshot(tag):
    for key, args in [('HDEF',['-n','HDEF']),('AudioDevices',['-c','IOAudioDevice']),
                      ('AudioEngines',['-c','IOAudioEngine'])]:
        save(tag+key+'.txt',['ioreg','-r','-w0']+args)
    save(tag+'PowerAssertions.txt',['pmset','-g','assertions'])
    save(tag+'Battery.txt',['pmset','-g','batt'])

def linux_snapshot(tag,codec=False):
    root=Path('/')
    paths=['proc/interrupts','proc/asound/cards','proc/asound/pcm','proc/asound/card*/pcm*/sub*/status',
           'sys/module/snd_hda_intel/parameters/power_save*','sys/class/sound/hw*/power/runtime*',
           'sys/bus/pci/devices/*/power/runtime*','sys/bus/pci/devices/*/power/control',
           'sys/class/power_supply/BAT*/uevent','sys/class/powercap/intel-rapl:*/energy_uj',
           'sys/class/powercap/intel-rapl:*/name','sys/class/drm/card*/gt_cur_freq_mhz',
           'sys/bus/hdaudio/devices/*/power/runtime*']
    if codec:
        paths.append('proc/asound/card*/codec#*')
    with (out/(tag+'linux.txt')).open('w') as f:
        for pat in paths:
            for p in sorted(root.glob(pat)):
                try:
                    print(p,p.read_text(errors='replace'),file=f)
                except OSError as e:
                    print(e,file=errors)
        print(Path('/sys/bus/pci/devices/0000:00:1f.3/driver').resolve(),file=f)

def battery():
    if mac:
        raw=sp.check_output(['ioreg','-rc','AppleSmartBattery','-d','1'],timeout=3,text=True)
        data=dict(re.findall(r'^\s*"(ExternalConnected|Voltage|InstantAmperage)" = (-?\d+|Yes|No)$',raw,re.M))
        ma=int(data['InstantAmperage'])
        if ma>=2**63:
            ma-=2**64
        if data['ExternalConnected']=='No' and ma<0 and int(data['Voltage'])>0:
            return -ma*int(data['Voltage'])/1e6
    else:
        bat,=Path('/sys/class/power_supply').glob('BAT*')
        if (bat/'status').read_text().strip()=='Discharging':
            if (bat/'power_now').exists():
                return abs(int((bat/'power_now').read_text()))/1e6
            return abs(int((bat/'current_now').read_text())*int((bat/'voltage_now').read_text()))/1e12
    return None

def measure(n):
    if mac:
        helptext=sp.run(['powermetrics','-h'],stdout=sp.PIPE,stderr=sp.STDOUT,text=True).stdout
        options=['cpu_power','gpu_power','tasks','interrupts','thermal','battery']
        supported=[s for s in options if re.search(r'^\s*'+s+r'\s+',helptext,re.M)]
        if 'cpu_power' not in supported:
            raise RuntimeError('cpu_power unavailable')
        cmd=['powermetrics','--samplers',','.join(supported),'-i','1000','-n',str(n)]
        if 'tasks' in supported and '--show-process-energy' in helptext:
            cmd.append('--show-process-energy')
        name='PowerMetrics.txt'
    else:
        cmd=['turbostat','--quiet','--Summary','--show','PkgWatt,Avg_MHz,Pkg%pc2,Pkg%pc6,GFX%rc6,IRQ','--interval','1','--num_iterations',str(n)]
        name='turbostat.txt'
        if not shutil.which('turbostat'):
            raise RuntimeError('Install turbostat for package sampling. See linux snapshots for raw counters.')
    (out/'command.json').write_text(json.dumps(cmd))
    samples=[]
    with (out/name).open('wb') as f:
        with sp.Popen(cmd,stdout=f,stderr=sp.STDOUT if not mac else errors) as proc:
            try:
                start=time.monotonic()
                for k in range(0,n,5):
                    if proc.poll() is not None:
                        break
                    try:
                        samples.append(battery())
                    except (KeyError,ValueError,OSError,sp.SubprocessError) as e:
                        print(e,file=errors)
                        samples.append(None)
                    time.sleep(max(0,start+min(k+5,n)-time.monotonic()))
                if proc.wait(timeout=60):
                    raise RuntimeError(name)
            finally:
                if proc.poll() is None:
                    proc.kill()
    if samples and None not in samples:
        (out/'battery.json').write_text(json.dumps(samples))
    else:
        print('Battery unavailable or AC detected. Battery series rejected.',file=errors)

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('directory',type=Path)
    ap.add_argument('seconds',type=int,choices=range(60,601),metavar='60..600')
    ap.add_argument('conditions',help='build, brightness, radios, scenario, resolution')
    args=ap.parse_args()
    if os.geteuid()!=0:
        ap.error('Use sudo')
    os.umask(0o077)
    out=args.directory
    out.mkdir()
    mac=platform.system()=='Darwin'
    (out/'conditions.txt').write_text(platform.platform()+'\n'+args.conditions)
    def capture():
        global errors
        with (out/'errors.txt').open('w') as errors:
            if mac:
                save('Kexts.txt',['kmutil','showloaded'])
                mac_snapshot('before')
            else:
                save('pci.txt',['lspci','-nnk'])
                linux_snapshot('before')
            measure(args.seconds)
            if mac:
                mac_snapshot('after')
                save('AudioProfile.txt',['system_profiler','SPAudioDataType'])
                save('events.txt',['log','show','--last','20m','--predicate','eventMessage CONTAINS "AcerRC7"'])
            else:
                linux_snapshot('after')
                linux_snapshot('probe',True)
                tool=shutil.which('alsa-info.sh') or shutil.which('alsa-info')
                if tool:
                    save('alsa.txt',[tool,'--no-upload','--stdout'])
    try:
        capture()
        (out/'complete.json').write_text(json.dumps(dict(seconds=args.seconds)))
    finally:
        if 'SUDO_UID' in os.environ:
            for p in [*out.iterdir(),out]:
                os.chown(p,int(os.environ['SUDO_UID']),int(os.environ['SUDO_GID']),follow_symlinks=False)
