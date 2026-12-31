import threading
import time

# ==========================================================
# Race Condition vs threading.Lock டெமோ
# பல Threads ஒரே variable-ஐ மாற்றும்போது என்ன நடக்கும்?
# ==========================================================

balance_unsafe = 0
balance_safe = 0
lock = threading.Lock()


def deposit_unsafe(times):
    """Lock இல்லாமல் balance-ஐ அதிகரிக்கும் (தவறான விடை வரலாம்)."""
    global balance_unsafe
    for _ in range(times):
        # படித்து, சிறிது நேரம் கழித்து எழுதுவதால் race condition உருவாகும்
        current = balance_unsafe
        time.sleep(0.00001)
        balance_unsafe = current + 1


def deposit_safe(times):
    """threading.Lock பயன்படுத்தி பாதுகாப்பாக balance-ஐ அதிகரிக்கும்."""
    global balance_safe
    for _ in range(times):
        with lock:  # ஒரு நேரத்தில் ஒரு Thread மட்டுமே உள்ளே செல்ல முடியும்
            current = balance_safe
            time.sleep(0.00001)
            balance_safe = current + 1


if __name__ == "__main__":
    threads_count = 5
    deposits_per_thread = 1000
    expected = threads_count * deposits_per_thread

    print(f"எதிர்பார்க்கப்படும் மொத்த தொகை: {expected}\n")

    # 1. Lock இல்லாமல் ரன் செய்தல்
    t1_list = [threading.Thread(target=deposit_unsafe, args=(deposits_per_thread,)) for _ in range(threads_count)]
    start = time.perf_counter()
    for t in t1_list:
        t.start()
    for t in t1_list:
        t.join()
    print(f"[Lock இல்லை] கிடைத்த தொகை: {balance_unsafe} (தவறு/இழப்பு: {expected - balance_unsafe}) | நேரம்: {time.perf_counter() - start:.2f}s")

    # 2. Lock உடன் ரன் செய்தல்
    t2_list = [threading.Thread(target=deposit_safe, args=(deposits_per_thread,)) for _ in range(threads_count)]
    start = time.perf_counter()
    for t in t2_list:
        t.start()
    for t in t2_list:
        t.join()
    print(f"[Lock உள்ளது] கிடைத்த தொகை: {balance_safe} (தவறு/இழப்பு: {expected - balance_safe}) | நேரம்: {time.perf_counter() - start:.2f}s")
