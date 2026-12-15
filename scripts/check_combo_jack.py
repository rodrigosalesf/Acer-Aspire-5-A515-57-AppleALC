"""Combo jack regression gate: reject output-only topology and retain RC4 resources."""
import sys
from pathlib import Path
from rc3 import read_layout
from rc5 import nodes

def check(layout, platform):
    def require(condition, message):
        if not condition:
            raise ValueError(message)
    require(layout['LayoutID'] == 58 and len(layout['PathMapRef']) == 1, 'Expected layout 58')
    ref = layout['PathMapRef'][0]
    require(ref.get('Inputs') == ['LineIn'] and 'LineIn' in ref, 'Headset capture route missing')
    require(ref['CodecID'] == [0x10ec0256] and ref['PathMapID'] == 256, 'Wrong codec/map')
    require(ref['Outputs'] == ['Headphone', 'IntSpeaker'], 'Playback endpoints changed')
    require(ref['IdleTimeout'] == 5000, 'RC4 timeout lost')
    require('SignalProcessing' not in ref['LineIn'], 'Inherited input DSP restored')
    require(ref['LineIn'].get('HeadsetMic_dBV') == 1088421888 and
            ref['LineIn'].get('MuteGPIO') == 1342242841, 'Headset controls changed')
    require(len(platform['PathMaps']) == 1 and platform['PathMaps'][0]['PathMapID'] == 256,
            'Wrong platform map')
    require([nodes(g) for g in platform['PathMaps'][0]['PathMap']] ==
            [[[9, 34, 25]], [[20, 2], [33, 3]]], 'Combo jack path ordering changed')
    require(platform['CommonPeripheralDSP'] == [
        {'DeviceID': 0, 'DeviceType': 'Headphone'}, {'DeviceID': 0, 'DeviceType': 'Microphone'}],
        'Peripheral declarations changed')

if __name__ == '__main__':
    p = Path(sys.argv[1])
    check(read_layout(p), read_layout(p.with_name('Platforms58.xml')))
    print('Combo jack topology gate passed (hardware detection not tested)')
