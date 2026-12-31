import queue
import threading
import time

# ==========================================================
# Producer-Consumer Pattern (queue.Queue)
# Real-world பயன்பாடு: ETL Pipeline, Background Job Workers,
# கோப்புகளைப் பிரித்து பல worker-களுக்குக் கொடுத்து செயலாக்குதல்
# ==========================================================

task_queue = queue.Queue(maxsize=4)  # ஒரு நேரத்தில் அதிகபட்சம் 4 வேலைகள் வரிசையில் நிற்கலாம்
STOP_SIGNAL = None  # Worker-களை நிறுத்துவதற்கான சிக்னல்


def producer(total_jobs: int):
    """புதிய வேலைகளை உருவாக்கி Queue-வில் சேர்க்கும்."""
    for job_id in range(1, total_jobs + 1):
        job = f"Document-{job_id:02d}"
        print(f"[Producer] Queue-வில் சேர்க்கப்பட்டது: {job}")
        task_queue.put(job)  # Queue நிரம்பியிருந்தால் தானாகக் காத்திருக்கும்
        time.sleep(0.15)


def worker(worker_id: int):
    """Queue-விலிருந்து வேலைகளை எடுத்து முடிக்கும்."""
    while True:
        job = task_queue.get()
        if job is STOP_SIGNAL:
            task_queue.task_done()
            print(f"  [Worker-{worker_id}] வேலை முடிந்தது, நிறுத்தப்படுகிறது.")
            break

        print(f"  [Worker-{worker_id}] செயலாக்குகிறது: {job}")
        time.sleep(0.5)  # வேலை நடக்கும் நேரம் (எ.கா: PDF parse / DB insert)
        print(f"  [Worker-{worker_id}] முடித்தது: {job}")
        task_queue.task_done()


if __name__ == "__main__":
    num_workers = 3
    total_jobs = 8

    start = time.perf_counter()

    # Worker threads-ஐ ஆரம்பித்தல்
    workers = []
    for i in range(1, num_workers + 1):
        t = threading.Thread(target=worker, args=(i,))
        t.start()
        workers.append(t)

    # Producer-ஐ இயக்குதல்
    producer(total_jobs)

    # ஒவ்வொரு worker-க்கும் நிறுத்தச் சிக்னல் அனுப்புதல்
    for _ in range(num_workers):
        task_queue.put(STOP_SIGNAL)

    # அனைத்து வேலைகளும் முடியும் வரை காத்திருத்தல்
    task_queue.join()
    for t in workers:
        t.join()

    print(f"\n--> மொத்த {total_jobs} வேலைகளும் {num_workers} workers மூலம் {time.perf_counter() - start:.2f}s-ல் முடிந்தன.")
