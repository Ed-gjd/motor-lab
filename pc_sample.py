import time, collections
from pyocd.core.helpers import ConnectHelper
from pyocd.core.target import Target
PACK = r"C:\Keil_v5\ARM\PACK\Keil\STM32F1xx_DFP\2.4.1"
R = {"ADC1_2_IRQHandler":(0x08000a94,0x08000aac),
     "ADC回调+控制":(0x08000e84,0x08001074),
     "set_pwm_duty":(0x08004878,0x08004914),
     "svpwm":(0x08004ad8,0x08004cfc),
     "HAL_Delay":(0x08001720,0x08001740),
     "HAL_UART_Transmit":(0x08002be8,0x08002c86),
     "HardFault":(0x08002c88,0x08002c8a)}
s = ConnectHelper.session_with_chosen_probe(target_override="stm32f103c8", options={"pack": PACK})
s.open()
t = s.board.target
t.reset()
time.sleep(2.0)
cnt = collections.Counter(); pcs=[]
faulted=False
for i in range(200):
    if t.get_state() == Target.State.RUNNING:
        t.halt()
    if t.read_core_register("pc") == 0x08002c88 or t.read32(0xE000ED28) & 0x400:
        faulted=True; break
    pc = t.read_core_register("pc")
    pcs.append(pc)
    label="其他"
    for k,(lo,hi) in R.items():
        if lo<=pc<=hi: label=k; break
    cnt[label]+=1
    t.resume()
print("故障:", faulted, " 样本:", len(pcs))
for k,v in cnt.most_common(): print("  %-18s %3d  %5.1f%%" % (k,v,100*v/max(1,len(pcs))))
if pcs: print("  PC 示例:", " ".join("%#010x"%p for p in pcs[:12]))
s.close()
