import time
from pyocd.core.helpers import ConnectHelper
PACK = r"C:\Keil_v5\ARM\PACK\Keil\STM32F1xx_DFP\2.4.1"
s = ConnectHelper.session_with_chosen_probe(target_override="stm32f103c8", options={"pack": PACK})
with s:
    t = s.board.target
    t.halt()
    print("NVIC ISER0 (启用) =", hex(t.read32(0xE000E100)))
    print("NVIC ISPR0 (挂起) =", hex(t.read32(0xE000E200)))
    print("NVIC IABR0 (活动) =", hex(t.read32(0xE000E300)))
    print("DMA1_ISR  =", hex(t.read32(0x40020000)))
    for ch in (1,2,3):
        base = 0x40020008 + 0x14*(ch-1)
        print(f"  CH{ch} CCR={t.read32(base):#010x} CNDTR={t.read32(base+4)} CPAR={t.read32(base+8):#010x} CMAR={t.read32(base+12):#010x}")
    print("TIM1 SR  =", hex(t.read32(0x40012C10)), " DIER=", hex(t.read32(0x40012C0C)), " CR1=", hex(t.read32(0x40012C00)))
    print("TIM3 SR  =", hex(t.read32(0x40000410)))
    print("ADC1 SR  =", hex(t.read32(0x40012400)), " ADC2 SR =", hex(t.read32(0x40012800)))
    print("EXTI PR  =", hex(t.read32(0x40010414)))
    # PC 快速采样直方图
    import collections
    hist = collections.Counter()
    for i in range(200):
        t.halt()
        pc = t.read_core_register("pc")
        t.resume()
        hist[pc >> 8] += 1
    print("---- PC 采样直方图 (按 256 字节段) ----")
    for k, v in hist.most_common(10):
        print(f"  0x{k<<8:08x} : {v}")
