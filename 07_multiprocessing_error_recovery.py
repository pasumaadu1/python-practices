import os
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from concurrent.futures.process import BrokenProcessPool

# ==========================================================
# Multiprocessing Error Handling & Worker Recovery டெமோ
# Real-world பயன்பாடு: ஒரு worker process-ல் error வந்தாலோ
# அல்லது process திடீரென crash ஆனாலோ (OOM/segfault/os._exit),
# முழு pipeline-ம் நின்றுவிடாமல் பாதுகாப்பாக recover ஆகுதல்
# ==========================================================


def process_record(record_id: int):
    """சாதாரணமாக இயங்கும், ஆனால் குறிப்பிட்ட record-ல் error கொடுக்கும் worker."""
    pid = os.getpid()
    time.sleep(0.2)
    if record_id == 3:
        raise ValueError(f"Record #{record_id} தரவு தவறானது (Invalid payload)")
    return {"record_id": record_id, "pid": pid, "status": "ok"}


def unstable_worker(task_id: int):
    """task_id == 2 வரும்போது worker process திடீரென crash ஆவது போல் நடிக்கும்."""
    time.sleep(0.15)
    if task_id == 2:
        # இது OOM Killer அல்லது C-extension segfault போல் process-ஐ உடனே நிறுத்தும்
        os._exit(1)
    return f"Task #{task_id} வெற்றி (PID: {os.getpid()})"


def demo_task_level_errors():
    """முறை 1: ஒரு task-ல் Exception வந்தாலும் மற்ற tasks தொடர்ந்து இயங்கும்."""
    print("=== 1. Task-Level Exception Handling (as_completed) ===")
    records = [1, 2, 3, 4, 5]
    succeeded, failed = [], []

    with ProcessPoolExecutor(max_workers=2) as executor:
        future_map = {executor.submit(process_record, r): r for r in records}
        for future in as_completed(future_map):
            rec_id = future_map[future]
            try:
                res = future.result(timeout=2.0)
                succeeded.append(res)
                print(f"  [வெற்றி] Record #{rec_id} -> PID {res['pid']}")
            except Exception as exc:
                failed.append((rec_id, str(exc)))
                print(f"  [தோல்வி] Record #{rec_id} -> {exc} (Dead-Letter Queue-வில் சேர்க்கப்பட்டது)")

    print(f"--> சுருக்கம்: வெற்றி={len(succeeded)} | தோல்வி={len(failed)}\n")


def demo_broken_pool_recovery():
    """முறை 2: Worker Process Crash (BrokenProcessPool) ஆனால் புதிய Pool உருவாக்கி Recover ஆகுதல்."""
    print("=== 2. Worker Crash (BrokenProcessPool) Recovery Pattern ===")
    tasks = [1, 2, 3, 4]
    results = {}

    for task_id in tasks:
        try:
            # தனித்தனி batch/task-க்கு pool crash ஆனால் catch செய்து அடுத்த task-க்கு புதிய pool உருவாக்கலாம்
            with ProcessPoolExecutor(max_workers=2) as executor:
                future = executor.submit(unstable_worker, task_id)
                results[task_id] = future.result(timeout=2.0)
                print(f"  [வெற்றி] {results[task_id]}")
        except BrokenProcessPool:
            results[task_id] = "WORKER_CRASHED_ISOLATED"
            print(f"  [RECOVERED] Task #{task_id}-ல் Worker Process திடீரென crash ஆனது! Poison-pill எனக் குறித்துவிட்டு அடுத்த task-க்குச் செல்கிறது.")
        except Exception as exc:
            results[task_id] = f"ERROR: {exc}"
            print(f"  [பிழை] Task #{task_id}: {exc}")

    print(f"--> இறுதி முடிவுகள்: {results}\n")


if __name__ == "__main__":
    demo_task_level_errors()
    demo_broken_pool_recovery()
