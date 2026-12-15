#include <cstdint>
#include <cassert>
#include <cstring>
#include <thread>
#include <vector>
#include "../rc8/route_power.hpp"

static void check() {
    using namespace AcerRC8;
    Identity id{0x10ec0256,0x100002,0x10251616,58,0x8086,0x51c8,0x1025,0x1616,1};
    assert(matches(id));
    for (auto p : {&id.codec,&id.rev,&id.subsystem,&id.layout,&id.vendor,&id.device,
                   &id.subvendor,&id.subdevice,&id.group}) {
        for (unsigned b=0; b<32; ++b) {
            *p ^= 1U<<b;
            assert(!matches(id));
            *p ^= 1U<<b;
        }
    }
    const uint8_t expected[] = {0x00,0x17,0x05,0, 0x00,0x27,0x05,0, 0x00,0x37,0x05,0,
        0x00,0x97,0x05,0, 0x01,0x47,0x05,0, 0x01,0x97,0x05,0, 0x02,0x17,0x05,0};
    static_assert(sizeof(power)==sizeof(expected),"Wrong route count");
    assert(!memcmp(power,expected,sizeof(power)));
    uint8_t wake[]={1,0x47,0x0c,2}, afg[]={3,0,0,0};
    assert(valid(afg,4,wake,4));
    assert(!valid(nullptr,4,wake,4) && !valid(afg,4,nullptr,4));
    for (unsigned n=0;n<9;n++) {
        if (n!=4) assert(!valid(afg,n,wake,4) && !valid(afg,4,wake,n));
    }
    for (int i=0;i<4;i++) {
        wake[i]^=1; assert(!valid(afg,4,wake,4)); wake[i]^=1;
        afg[i]^=1; assert(!valid(afg,4,wake,4)); afg[i]^=1;
    }
}
int main() {
    std::vector<std::thread> workers;
    for(int n=0;n<8;n++)workers.emplace_back(check);
    for(auto &w:workers)w.join();
}
