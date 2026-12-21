from pyocd.core.helpers import ConnectHelper
PACK = r"C:\Keil_v5\ARM\PACK\Keil\STM32F1xx_DFP\2.4.1"
BASE, TOP = 0x20000348, 0x20000748
PAINT = 0xDEADBEEF
s = ConnectHelper.session_with_chosen_probe(target_override="stm32f103c8", options={"pack": PACK})
with s:
    t = s.board.target
    t.halt()
    sp = t.read_core_register("sp"); pc = t.read_core_register("pc")
    words = t.read_memory_block32(BASE, (TOP-BASE)//4)
    # 从低往高找第一个"仍是涂毒值"的字 -> 再往高就是真正被用到的
    first_intact = None
    for i, w in enumerate(words):
        if w == PAINT:
            first_intact = i; break
    painted_low, painted_high = 0x20000388, 0x20000548
    # 被踩坏的最低地址
    lowest_dirty = None
    for i, w in enumerate(words):
        a = BASE + 4*i
        if painted_low <= a < painted_high and w != PAINT:
            lowest_dirty = a
    intact = sum(1 for i,w in enumerate(words)
                 if painted_low <= BASE+4*i < painted_high and w == PAINT)
    total  = (painted_high - painted_low)//4
    print(f"停机 PC={pc:#010x} SP={sp:#010x}")
    print(f"栈区      : {BASE:#010x} .. {TOP:#010x}  ({TOP-BASE} 字节)")
    print(f"涂毒区    : {painted_low:#010x} .. {painted_high:#010x}  ({total} 字)")
    print(f"未被动过  : {intact} / {total} 字")
    if lowest_dirty is None:
        print(f">>> 最高水位: 低于 {painted_low:#010x} —— 本轮用栈从未低于涂毒区底, 余量 > {(painted_low-BASE)//1} 字节")
    else:
        print(f">>> 最高水位: {lowest_dirty:#010x}  (= 从栈底起用了 {lowest_dirty-BASE} 字节, 全栈 {TOP-BASE} 字节, 余量 {lowest_dirty-BASE} 字节)")
    print("逐字(低->高, 前 24 字):")
    for i in range(24):
        a = BASE + 4*i
        print(f"  {a:#010x}: {words[i]:#010x} {'PAINT' if words[i]==PAINT else 'USED'}")
    t.resume()
