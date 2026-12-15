#include "../rc7/policy.hpp"
#include <cassert>
#include <thread>
#include <vector>

static void sequence() {
    using namespace AcerRC7;
    assert(target(0x10ec0256, 0x10251616, 58, 0x51c88086, 0x16161025));
    for (unsigned i=0; i<32; ++i) {
        unsigned bit=1U<<i;
        assert(!target(0x10ec0256^bit,0x10251616,58,0x51c88086,0x16161025));
        assert(!target(0x10ec0256,0x10251616^bit,58,0x51c88086,0x16161025));
        assert(!target(0x10ec0256,0x10251616,58^bit,0x51c88086,0x16161025));
    }
    // RC6 consumes a pending replay even on sleep -> idle.
    for (unsigned mode=0; mode<8; ++mode)
        for (unsigned from=0; from<4; ++from)
            for (unsigned to=0; to<4; ++to) {
                bool skip=defer(mode,from,to,true,true);
                if (skip) assert((mode==1 || mode==3) && from==0 && to==1);
                assert(!defer(mode,from,to,false,true));
                assert(!defer(mode,from,to,true,false));
            }
    assert(defer(1,0,1,true,true));
    assert(defer(3,0,1,true,true));
    assert(!defer(2,0,1,true,true));
    assert(!defer(~0U,0,1,true,true));
    assert(!defer(1,1,2,true,true)); // first engine, capture or playback
}
int main() {
    std::vector<std::thread> workers;
    for(int i=0;i<8;++i) workers.emplace_back(sequence);
    for(auto &w:workers) w.join();
}
