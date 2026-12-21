import time, collections
from pyocd.core.helpers import ConnectHelper
from pyocd.core.target import Target
PACK = r"C:\Keil_v5\ARM\PACK\Keil\STM32F1xx_DFP\2.4.1"
HF = 0x08002C88
s = ConnectHelper.session_with_chosen_probe(target_override="stm32f103c8", options={"pack": PACK})
s.open()
t = s.board.target
t.reset_and_halt()
t.write32(0xE000ED28, 0xFFFFFFFF)      # 清 CFSR
t.write32(0x40012C44, t.read32(0x40012C44) & ~0x8000)  # 关 MOE, 别让电机发热
t.set_breakpoint(HF)
t0 = time.time()
t.resume()
hit = False
while time.time() - t0 < 6:
    if t.get_state() == Target.State.HALTED:
        hit = True; break
    time.sleep(0.02)
print("HardFault 断点命中: %s  用时 %.2fs" % (hit, time.time()-t0))
if hit:
    sp = t.read_core_register("sp")
    cfsr = t.read32(0xE000ED28)
    print("  sp=%#010x CFSR=%#010x HFSR=%#010x BFAR=%#010x" % (sp, cfsr, t.read32(0xE000ED2C), t.read32(0xE000ED38)))
    print("  stacked pc=%#010x xpsr=%#010x" % (t.read_memory_block32(sp,8)[6], t.read_memory_block32(sp,8)[7]))
    t.remove_breakpoint(HF)
else:
    # 没炸: 采样 PC 看 CPU 在干什么
    R = {"ADC1_2_IRQHandler":(0x08000a94,0x08000aac),"ADC回调+控制":(0x08000e84,0x08001074),
         "set_pwm_duty":(0x08004878,0x08004914),"svpwm":(0x08004ad8,0x08004cfc),
         "HAL_Delay":(0x08001720,0x08001740),"HAL_UART_Transmit":(0x08002be8,0x08002c86)}
    cnt=collections.Counter(); pcs=[]
    for i in range(150):
        t.halt(); pc=t.read_core_register("pc"); t.resume(); pcs.append(pc)
        lab="其他"
        for k,(lo,hi) in R.items():
            if lo<=pc<=hi: lab=k; break
        cnt[lab]+=1
    print("  PC 分布(150 次采样):")
    for k,v in cnt.most_common(): print("    %-18s %3d  %5.1f%%" % (k,v,100*v/len(pcs)))
    print("  示例:", " ".join("%#010x"%p for p in pcs[:10]))
s.close()
