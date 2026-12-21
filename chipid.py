from pyocd.core.helpers import ConnectHelper
PACK = r"C:\Keil_v5\ARM\PACK\Keil\STM32F1xx_DFP\2.4.1"
s = ConnectHelper.session_with_chosen_probe(target_override="stm32f103c8", options={"pack": PACK})
with s:
    t = s.board.target
    t.halt()
    def r(a):
        try: return t.read32(a)
        except Exception as e: return f"ERR {e}"
    print("DBGMCU_IDCODE 0xE0042000 =", hex(r(0xE0042000)))
    print("FLASH_SIZE    0x1FFFF7E0 =", hex(r(0x1FFFF7E0)))
    print("UID0 0x1FFFF7E8 =", hex(r(0x1FFFF7E8)))
    print("UID1 0x1FFFF7EC =", hex(r(0x1FFFF7EC)))
    print("UID2 0x1FFFF7F0 =", hex(r(0x1FFFF7F0)))
    print("CPUID 0xE000ED00 =", hex(r(0xE000ED00)))
    print("ACTLR 0xE000E008 =", hex(r(0xE000E008)))
    print("MMFAR 0xE000ED34 =", hex(r(0xE000ED34)))
    print("BFAR  0xE000ED38 =", hex(r(0xE000ED38)))
    print("CCR   0xE000ED14 =", hex(r(0xE000ED14)))
    print("SHCSR 0xE000ED24 =", hex(r(0xE000ED24)))
    t.resume()
