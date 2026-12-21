"""
串口调速验证: 边发指令边收回报。

用法:
  python serial-cmd-test.py COM7                # 默认序列 0.5 / 0 / -2 / 1.5
  python serial-cmd-test.py COM7 0.3            # 只发一个转速 0.3
  python serial-cmd-test.py COM7 0.3 1.0 0 -1   # 依次发多个转速, 每档停 6 秒

设备回的数据行是三列: 实际转速(rad/s), 角度(度), 目标转速(rad/s)
"""
import sys
import time
import serial

PORT = sys.argv[1] if len(sys.argv) > 1 else "COM7"

if len(sys.argv) > 2:
    SPEEDS = sys.argv[2:]
    HOLD = 6.0
    PLAN = [(2.0 + i * HOLD, s) for i, s in enumerate(SPEEDS)]
    END = PLAN[-1][0] + HOLD + 2.0
else:
    PLAN = [(2.0, "0.5"), (8.0, "0"), (14.0, "-2"), (20.0, "1.5")]
    END = 26.0

ser = serial.Serial(PORT, 115200, timeout=0.05)
t0 = time.time()
idx = 0
buf = ""

print(f"[open] {PORT} 115200")

while True:
    now = time.time() - t0
    if now > END:
        break

    if idx < len(PLAN) and now >= PLAN[idx][0]:
        cmd = PLAN[idx][1]
        ser.write((cmd + "\n").encode())
        print(f"\n>>> [{now:5.2f}s] SEND  {cmd!r}")
        idx += 1

    chunk = ser.read(256)
    if chunk:
        buf += chunk.decode("utf-8", "replace")
        while "\n" in buf:
            line, buf = buf.split("\n", 1)
            line = line.strip()
            if line:
                print(f"[{now:5.2f}s] {line}")

ser.close()
print("\n[close]")
