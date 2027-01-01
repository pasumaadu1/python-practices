import time
import os
import threading
import asyncio
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

# ==========================================================
# Helper: தற்போதைய Process மற்றும் Thread விவரங்களை அச்சிடுதல்
# - os.getpid()             -> Process ID (PID)
# - os.getppid()            -> Parent (Master) Process ID
# - threading.get_native_id() -> உண்மையான Linux OS Thread ID (TID)
# - threading.main_thread().native_id -> Master Thread-ன் OS TID
# - threading.active_count() -> இந்த Process-ல் இப்போது உள்ள மொத்த Threads
# ==========================================================
def thread_info():
    curr = threading.current_thread()
    master = threading.main_thread()
    return (
        f"PID: {os.getpid()} (Parent: {os.getppid()}) | "
        f"Thread: {curr.name} (TID: {threading.get_native_id()}) | "
        f"Master TID: {master.native_id} | "
        f"Active Threads: {threading.active_count()}"
    )


# ==========================================
# 1. I/O-BOUND டாஸ்க் (Network / API கால் மாதிரி)
# ==========================================
def io_task(task_id):
    print(f"  [I/O] Task {task_id} ஆரம்பம் | {thread_info()}")
    time.sleep(1.5)  # 1.5 வினாடி காத்திருப்பு (API ரெஸ்பான்ஸ் வருவது போல)
    return f"Task {task_id} முடிந்தது"


async def async_io_task(task_id):
    print(f"  [Async] Task {task_id} ஆரம்பம் | {thread_info()}")
    await asyncio.sleep(1.5)  # 1.5 வினாடி காத்திருப்பு (மற்ற வேலைகளைத் தடுக்காது)
    return f"Task {task_id} முடிந்தது"


async def run_asyncio():
    tasks = [async_io_task(i) for i in range(1, 4)]
    return await asyncio.gather(*tasks)


# ==========================================
# 2. CPU-BOUND டாஸ்க் (அதிக கணக்கீடு கொண்ட வேலை)
# ==========================================
def cpu_task(n):
    print(f"  [CPU] கணக்கீடு ஆரம்பம் | {thread_info()}")
    # 1 கோடி எண்களின் வர்க்கங்களைக் (squares) கூட்டுதல்
    total = sum(i * i for i in range(n))
    return total


# ==========================================
# மெயின் ப்ரோக்ராம்
# ==========================================
if __name__ == "__main__":
    print(f"=== MASTER PROCESS ஆரம்பம் | {thread_info()} ===\n")

    # ------------------------------------------
    # பகுதி 1: I/O-Bound ஒப்பீடு (3 வேலைகள், தலா 1.5 வினாடி)
    # ------------------------------------------
    print("=== 1. I/O-BOUND (நெட்வொர்க் / ஃபைல் வேலைகள்) ===")

    # அ) சாதாரண முறை (Sequential)
    start = time.perf_counter()
    for i in range(1, 4):
        io_task(i)
    print(f"--> Sequential நேரம்: {time.perf_counter() - start:.2f} வினாடிகள்\n")

    # ஆ) Multithreading (1 Master Thread + 3 Worker Threads = மொத்தம் 4)
    print(f"[Multithreading முன் ] {thread_info()}")
    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=3) as executor:
        list(executor.map(io_task, range(1, 4)))
    print(f"[Multithreading பின் ] {thread_info()}")
    print(f"--> Multithreading நேரம்: {time.perf_counter() - start:.2f} வினாடிகள்\n")

    # இ) Asyncio (ஒரே Master Thread, Active Threads = 1 மட்டுமே!)
    start = time.perf_counter()
    asyncio.run(run_asyncio())
    print(f"--> Asyncio நேரம்: {time.perf_counter() - start:.2f} வினாடிகள்\n")

    # ------------------------------------------
    # பகுதி 2: CPU-Bound ஒப்பீடு (3 கனமான கணக்கீடுகள்)
    # ------------------------------------------
    print("=== 2. CPU-BOUND (கணக்கீடு சார்ந்த வேலைகள்) ===")
    numbers = [10_000_000, 10_000_000, 10_000_000]

    # அ) சாதாரண முறை (Sequential)
    start = time.perf_counter()
    for n in numbers:
        cpu_task(n)
    print(f"--> Sequential நேரம்: {time.perf_counter() - start:.2f} வினாடிகள்\n")

    # ஆ) Multithreading (இங்கு GIL தடையாக இருக்கும்)
    start = time.perf_counter()
    with ThreadPoolExecutor(max_workers=3) as executor:
        list(executor.map(cpu_task, numbers))
    print(f"--> Multithreading நேரம்: {time.perf_counter() - start:.2f} வினாடிகள்\n")

    # இ) Multiprocessing (ஒவ்வொரு Process-க்கும் தனி PID மற்றும் தனி OS TID!)
    print(f"[Multiprocessing முன்] {thread_info()}")
    start = time.perf_counter()
    with ProcessPoolExecutor(max_workers=3) as executor:
        list(executor.map(cpu_task, numbers))
    print(f"[Multiprocessing பின்] {thread_info()}")
    print(f"--> Multiprocessing நேரம்: {time.perf_counter() - start:.2f} வினாடிகள்\n")
