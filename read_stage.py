import time
from pyocd.core.helpers import ConnectHelper
PACK = r"C:\Keil_v5\ARM\PACK\Keil\STM32F1xx_DFP\2.4.1"
STAGE = {0:"未进入控制环",1:"ADC中断入口",2:"电流样本已读",3:"Clarke/Park/低通已完成, 即将分发",
         4:"刚进 lib_torque_control",5:"d轴环已算完",6:"q轴环已算完",7:"foc_forward 已返回",
         8:"刚进 svpwm",9:"逆Park已算完",11:"扇区已选出",12:"t_m/t_n/t_0 已算完",
         13:"svpwm 三个占空比已写完",14:"刚进 set_pwm_duty",15:"0.9 限幅已做完",
         16:"已关中断, 即将写TIM1",17:"set_pwm_duty 已返回"}
s = ConnectHelper.session_with_chosen_probe(target_override="stm32f103c8", options={"pack": PACK})
s.open(); t = s.board.target
t.halt()
st = t.read32(0x20000000); cnt = t.read32(0x20000004)
pc = t.read_core_register("pc"); sp = t.read_core_register("sp")
cfsr = t.read32(0xE000ED28)
print("==================== 探针读数 ====================")
print("dbg_stage = %d  ->  %s" % (st, STAGE.get(st, "??")))
print("ADC 中断累计 = %d 次" % cnt)
print("当前 PC = %#010x   (0x08002ddc = HardFault_Handler)" % pc)
print("CFSR = %#010x  -> %s" % (cfsr, "发生了总线错误" if cfsr & 0xF00 else "无"))
if pc == 0x08002ddc:
    f = t.read_memory_block32(sp, 8)
    print("异常现场: 出错时在中断号 %d 里" % (f[7] & 0x1FF))
    print("  stacked pc = %#010x" % f[6])
b = t.read32(0x40012C44); t.write32(0x40012C44, b & ~0x8000)
t.resume()
s.close()
