"""RC5: remove analog capture from RC4; preserve both playback paths and pin verbs."""
import copy
import plistlib
import sys
from pathlib import Path
from rc3 import read_layout, HEADER, FOOTER

def require(condition, message):
    if not condition:
        raise ValueError(message)

def load_pair(layout):
    return read_layout(layout), read_layout(layout.with_name('Platforms58.xml'))

def refs(layout, platform):
    require(layout['LayoutID'] == 58 and len(layout['PathMapRef']) == 1, 'Unexpected layout')
    ref = layout['PathMapRef'][0]
    require(ref['CodecID'] == [0x10ec0256] and ref['PathMapID'] == 256
            and ref['Outputs'] == ['Headphone', 'IntSpeaker']
            and ref['IdleTimeout'] == 5000, 'Unexpected RC4 output topology')
    maps = platform['PathMaps']
    require(len(maps) == 1 and maps[0]['PathMapID'] == 256, 'Unexpected path map')
    return ref, maps[0]

def nodes(group):
    return [[n['NodeID'] for n in route] for endpoint in group for route in endpoint]

def verify_output_only(layout, platform):
    ref, pm = refs(layout, platform)
    require(not ref.get('Inputs') and 'LineIn' not in ref, 'Analog capture remains')
    require([nodes(g) for g in pm['PathMap']] == [[[20, 2], [33, 3]]],
            'Unexpected playback paths or capture remains')
    require(platform['CommonPeripheralDSP'] == [{'DeviceID': 0, 'DeviceType': 'Headphone'}],
            'Unexpected peripheral DSP')

def transform(layout, platform):
    ref, pm = refs(layout, platform)
    require(ref['Inputs'] == ['LineIn'] and 'SignalProcessing' not in ref['LineIn'],
            'Expected RC4 analog capture without DSP')
    require([nodes(g) for g in pm['PathMap']] == [[[9, 34, 25]], [[20, 2], [33, 3]]],
            'Unexpected RC4 node routes')
    require(platform['CommonPeripheralDSP'] == [
        {'DeviceID': 0, 'DeviceType': 'Headphone'},
        {'DeviceID': 0, 'DeviceType': 'Microphone'}], 'Unexpected RC4 peripheral DSP')
    out_layout, out_platform = copy.deepcopy(layout), copy.deepcopy(platform)
    out_ref, out_pm = refs(out_layout, out_platform)
    del out_ref['Inputs']
    del out_ref['LineIn']
    del out_pm['PathMap'][0]
    del out_platform['CommonPeripheralDSP'][1]
    verify_output_only(out_layout, out_platform)
    return out_layout, out_platform

def fragment(obj):
    xml = plistlib.dumps(obj, sort_keys=False)
    result = xml[xml.index(b'<dict>'):xml.rindex(b'</dict>')+len(b'</dict>')] + b'\n'
    require(plistlib.loads(HEADER + result + FOOTER) == obj, 'Serialization changed data')
    return result

def main():
    layout = Path(sys.argv[1])
    platform = layout.with_name('Platforms58.xml')
    before = load_pair(layout)
    if len(sys.argv) == 3 and sys.argv[2] == '--check':
        verify_output_only(*before)
        print('RC5 topology check passed')
        return
    require(len(sys.argv) == 2, 'Invalid arguments')
    after = transform(*before)
    # Verify exact delta by reconstructing the original topology.
    restored = copy.deepcopy(after)
    old_ref, old_pm = refs(*before)
    new_ref, new_pm = refs(*restored)
    new_ref['Inputs'] = copy.deepcopy(old_ref['Inputs'])
    new_ref['LineIn'] = copy.deepcopy(old_ref['LineIn'])
    new_pm['PathMap'].insert(0, copy.deepcopy(old_pm['PathMap'][0]))
    restored[1]['CommonPeripheralDSP'].insert(1, copy.deepcopy(before[1]['CommonPeripheralDSP'][1]))
    require(restored == before, 'Unexpected changes outside analog capture')
    a, b = map(fragment, after)
    layout.write_bytes(a)
    platform.write_bytes(b)
    require(load_pair(layout) == after, 'Round-trip mismatch')
    print('RC5: analog capture removed; playback and IdleTimeout preserved')

if __name__ == '__main__':
    main()
