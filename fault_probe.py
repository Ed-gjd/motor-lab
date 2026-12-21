#!/usr/bin/env python3
"""在 HardFault_Handler 入口下断点，抓异常栈帧。

用法: python motor-lab\\fault_probe.py <HardFault地址> [超时秒]
"""
import sys
import time

from pyocd.core.helpers import ConnectHelper
from pyocd.core.target import Target

PACK = r"C:\Keil_v5\ARM\PACK\Keil\STM32F1xx_DFP\2.4.1"
TARGET = "stm32f103c8"


def main():
    addr = int(sys.argv[1], 16) if len(sys.argv) > 1 else 0x08002DBC
    timeout = float(sys.argv[2]) if len(sys.argv) > 2 else 5.0

    session = ConnectHelper.session_with_chosen_probe(
        target_override=TARGET, options={"pack": PACK}
    )
    with session:
        target = session.board.target
        target.reset_and_halt()
        target.set_breakpoint(addr)
        target.resume()

        t0 = time.time()
        hit = False
        while time.time() - t0 < timeout:
            if target.get_state() == Target.State.HALTED:
                hit = True
                break
            time.sleep(0.02)

        if not hit:
            print(f"NOT HIT in {timeout}s (PC={target.read_core_register('pc'):#010x})")
            target.resume()
            return

        pc = target.read_core_register("pc")
        sp = target.read_core_register("sp")
        print(f"BP HIT: pc={pc:#010x} sp={sp:#010x}")

        frame = target.read_memory_block32(sp, 8)
        names = ["r0", "r1", "r2", "r3", "r12", "lr", "pc", "xpsr"]
        for n, v in zip(names, frame):
            print(f"  stacked {n:5s} = {v:#010x}")

        cfsr = target.read32(0xE000ED28)
        hfsr = target.read32(0xE000ED2C)
        mmfar = target.read32(0xE000ED34)
        bfar = target.read32(0xE000ED38)
        shcsr = target.read32(0xE000ED24)
        print(f"  CFSR={cfsr:#010x} HFSR={hfsr:#010x} SHCSR={shcsr:#010x}")
        print(f"  MMFAR={mmfar:#010x} BFAR={bfar:#010x}")

        target.remove_breakpoint(addr)
        target.resume()


if __name__ == "__main__":
    main()
