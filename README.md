# Python Practices (WSL Ubuntu) 🐍🐧

**WSL Ubuntu** சூழலில் வெளியில் இருந்து எந்த library-யும் (`pip install`) தேவையில்லாமல், Python-ன் standard library மட்டுமே பயன்படுத்தி **Concurrency**, **Memory Optimization**, மற்றும் **Production Design Patterns**-ஐ நேரடியாக ரன் செய்து கற்றுக்கொள்வதற்கான முழுமையான practice தொகுப்பு.

---

## 🎯 நோக்கம்

Forward Deployed Engineer (FDE) / Backend / AI Engineer வேலைகளில் தினமும் எதிர்கொள்ளும் கீழ்க்கண்ட சவால்களைச் சிறிய, தெளிவான Python கோடுகள் மூலம் நடைமுறையில் புரிந்துகொள்வது:

- I/O-bound vs CPU-bound வேலைகளுக்கு எதைத் தேர்ந்தெடுப்பது? (`asyncio` vs `threading` vs `multiprocessing`)
- Shared memory-ல் வரும் **Race Condition**-ஐ எப்படித் தடுப்பது?
- External API / LLM கால்களில் **Rate Limiting** மற்றும் **Timeout** எப்படி அமைப்பது?
- Background worker queue (**Producer-Consumer**) எப்படி வடிவமைப்பது?
- பெரிய தரவுகளை (ETL / Logs) RAM நிறையாமல் **Generator (`yield`)** மூலம் எப்படிச் செயலாக்குவது?
- தோல்வியடையும் API / DB கால்களுக்கு **Retry with Exponential Backoff** மற்றும் **Timer Decorator** எப்படி எழுதுவது?

---

## 🛠️ முன் தேவைகள் & WSL Ubuntu Setup

- **OS**: Windows WSL 2 (Ubuntu 22.04+)
- **Python**: Python 3.10+ (External packages எதுவும் தேவையில்லை)

### WSL Ubuntu-ல் Python சரிபார்த்தல்
```bash
python3 --version
```

### Best Practice குறிப்பு (WSL)
> [!TIP]
> எப்போதும் உங்கள் Python projects-ஐ Windows drive (`/mnt/c/...`) உள்ளே வைக்காமல், Linux filesystem-ல் (`~/projects/...`) வைத்து இயக்குங்கள். இதனால் file access வேகமாக இருக்கும் மற்றும் permission சிக்கல்கள் வராது.

### Repository-ஐ Clone செய்து இயக்குவது
```bash
mkdir -p ~/projects
cd ~/projects
git clone https://github.com/pasumaadu1/python-practices.git
cd python-practices
```

---

## 📂 Practice கோப்புகளின் பட்டியல்

| எண் | கோப்பு | தலைப்பு | முக்கிய Python Modules |
| --- | --- | --- | --- |
| 1 | `01_concurrency_demo.py` | Concurrency ஒப்பீடு (Sequential / Threading / Asyncio / Multiprocessing) | `asyncio`, `threading`, `concurrent.futures` |
| 2 | `02_race_condition_and_lock.py` | Race Condition vs Thread Safety (`Lock`) | `threading.Lock` |
| 3 | `03_asyncio_semaphore_rate_limit.py` | Asyncio Rate Limiting & Timeout கையாளுதல் | `asyncio.Semaphore`, `asyncio.wait_for` |
| 4 | `04_producer_consumer_queue.py` | Producer-Consumer Background Worker Pipeline | `queue.Queue`, `threading` |
| 5 | `05_generators_vs_list_memory.py` | List vs Generator (`yield`) — RAM & வேகம் ஒப்பீடு | `tracemalloc`, `sys.getsizeof` |
| 6 | `06_decorators_retry_and_timer.py` | Custom Decorators (Execution Timer + Exponential Backoff Retry) | `functools.wraps`, `time` |
| 7 | `07_multiprocessing_error_recovery.py` | Multiprocessing Error Handling & `BrokenProcessPool` Recovery | `concurrent.futures`, `BrokenProcessPool` |
| 8 | `08_production_logging.py` | Production Structured JSON Logging + Rotating File Handler | `logging`, `RotatingFileHandler`, `json` |
| 9 | `09_unit_testing_demo.py` | Unit Testing (Sync, Exception, `unittest.mock.patch`, Async Tests) | `unittest`, `unittest.mock` |

---

## 📘 ஒவ்வொரு கோப்பின் விரிவான விளக்கம்

### 1. `01_concurrency_demo.py` — Sequential vs Multithreading vs Asyncio vs Multiprocessing

- **கருத்து**: ஒரே நேரத்தில் பல வேலைகளைச் செய்யும்போது I/O-bound (Network/API) மற்றும் CPU-bound (கணக்கீடு) வேலைகளில் Python எப்படிச் செயல்படுகிறது என்பதை நேரடியாக ஒப்பிடுகிறது.
- **ரன் செய்யும் கமாண்ட்**:
  ```bash
  python3 01_concurrency_demo.py
  ```
- **அவுட்புட்டில் கவனிக்க வேண்டியவை**:

| முறை | I/O-Bound (3 × 1.5s) | CPU-Bound (3 × 1 கோடி squares) | PID & Thread வித்தியாசம் |
| --- | --- | --- | --- |
| **Sequential** | ~4.5 வினாடிகள் | மெதுவாகும் | ஒரே PID, ஒரே `MainThread` |
| **Multithreading** | **~1.5 வினாடிகள்** | Sequential போலவே இருக்கும் (GIL தடை) | ஒரே PID, வெவ்வேறு Threads (`_0`, `_1`, `_2`) |
| **Asyncio** | **~1.5 வினாடிகள்** | பொருந்தாது | ஒரே PID, ஒரே `MainThread` (குறைந்த memory) |
| **Multiprocessing** | சிறிய I/O-க்கு தேவையில்லை | **மிக வேகமாகும்** (GIL-ஐத் தாண்டும்) | **வெவ்வேறு PID & OS TID-கள்** (ஒவ்வொரு Process-க்கும் தனி `MainThread`) |

> [!TIP]
> `01_concurrency_demo.py` இப்போது `PID`, `Parent PID`, உண்மையான Linux OS Thread ID (`TID` — `threading.get_native_id()`), `Master TID`, மற்றும் `Active Threads` எண்ணிக்கையையும் காட்டும். இதன் மூலம் Multithreading-ல் `Active Threads: 1 → 4 → 1` மாறுவதையும், Multiprocessing-ல் ஒவ்வொரு worker process-க்கும் **வெவ்வேறு PID மற்றும் வெவ்வேறு OS TID** உருவாவதையும் நேரடியாகப் பார்க்கலாம்.

---

### 2. `02_race_condition_and_lock.py` — Race Condition vs `threading.Lock`

- **கருத்து**: 5 Threads ஒரே `balance` variable-ஐ தலா 1000 முறை (மொத்தம் 5000) அதிகரிக்கும்போது, Lock இல்லாவிட்டால் எப்படித் தரவு இழப்பு (**Race Condition**) ஏற்படுகிறது, `with lock:` சேர்த்தால் எப்படித் துல்லியமான 5000 கிடைக்கிறது என்பதைக் காட்டுகிறது.
- **Real-world பயன்பாடு**: வங்கிப் பரிவர்த்தனைகள், inventory count update, shared cache updates.
- **ரன் செய்யும் கமாண்ட்**:
  ```bash
  python3 02_race_condition_and_lock.py
  ```
- **எதிர்பார்க்கப்படும் அவுட்புட் (WSL சரிபார்ப்பு)**:
  - `[Lock இல்லை]` → ~1002 (சுமார் 3998 இழப்பு!)
  - `[Lock உள்ளது]` → **5000 (0 இழப்பு)**

---

### 3. `03_asyncio_semaphore_rate_limit.py` — Asyncio Rate Limiting & Timeout

- **கருத்து**: 10 API கால்களை ஒரே நேரத்தில் அனுப்பாமல், `asyncio.Semaphore(3)` மூலம் ஒரு நேரத்தில் அதிகபட்சம் 3 கால்களை மட்டும் அனுமதிக்கும். மேலும், `asyncio.wait_for(..., timeout=1.5)` மூலம் 1.5 வினாடிகளுக்கு மேல் எடுக்கும் மெதுவான கால்களை மட்டும் பாதுகாப்பாக timeout செய்யும்.
- **Real-world பயன்பாடு**: OpenAI / Gemini LLM API rate-limit (RPM/TPM) கையாளுதல், Web scraping, Microservice API calls.
- **ரன் செய்யும் கமாண்ட்**:
  ```bash
  python3 03_asyncio_semaphore_rate_limit.py
  ```
- **எதிர்பார்க்கப்படும் அவுட்புட்**:
  - 10 கால்களில் 8 வெற்றி, 2 timeout (மொத்த நேரம் ~3.76 வினாடிகள்).

---

### 4. `04_producer_consumer_queue.py` — Producer-Consumer Pattern (`queue.Queue`)

- **கருத்து**: Producer புதிய வேலைகளை (8 Documents) `queue.Queue(maxsize=4)`-ல் சேர்க்கும்; 3 Worker Threads அந்த Queue-விலிருந்து வேலைகளை எடுத்து இணையாக முடிக்கும். வேலைகள் முடிந்ததும் `STOP_SIGNAL` (`None`) அனுப்பி அனைத்து worker-களையும் பாதுகாப்பாக நிறுத்தும்.
- **Real-world பயன்பாடு**: ETL pipelines, PDF/Document ingestion, Background job workers (Celery / RabbitMQ போன்றவற்றின் அடிப்படைக் கருத்து).
- **ரன் செய்யும் கமாண்ட்**:
  ```bash
  python3 04_producer_consumer_queue.py
  ```
- **எதிர்பார்க்கப்படும் அவுட்புட்**:
  - 8 வேலைகளும் 3 workers மூலம் ~1.65 வினாடிகளில் முழுமையாக முடியும்.

---

### 5. `05_generators_vs_list_memory.py` — List vs Generator (`yield`) Memory ஒப்பீடு

- **கருத்து**: 10 லட்சம் (1,000,000) எண்களின் வர்க்கங்களைக் கணக்கிடும்போது, `List` அனைத்து எண்களையும் ஒரே நேரத்தில் RAM-ல் சேமிக்கும்; ஆனால் `Generator (yield)` தேவைப்படும்போது ஒரு எண்ணாக மட்டும் உருவாக்கும் (Lazy Evaluation).
- **Real-world பயன்பாடு**: பெரிய Log files படித்தல், GB அளவிலான CSV/JSON ETL, Database streaming queries (OOM crash-ஐத் தவிர்க்க).
- **ரன் செய்யும் கமாண்ட்**:
  ```bash
  python3 05_generators_vs_list_memory.py
  ```
- **எதிர்பார்க்கப்படும் அவுட்புட் (WSL சரிபார்ப்பு)**:
  - **List முறை**: Peak RAM **~38.45 MB**, Object அளவு **~8.06 MB**
  - **Generator முறை**: Peak RAM **~1.34 KB**, Object அளவு **104 bytes**

---

### 6. `06_decorators_retry_and_timer.py` — Custom Decorators (Timer + Exponential Backoff Retry)

- **கருத்து**: இரண்டு custom decorators-ஐ (`@timer` மற்றும் `@retry`) ஒன்றாக இணைத்துப் பயன்படுத்துகிறது. ஒரு API/DB call தோல்வியடைந்தால் உடனடியாக crash ஆகாமல், `0.4s → 0.8s → 1.6s` என நேரத்தை இரட்டிப்பாக்கி (**Exponential Backoff**) மறுமுயற்சி செய்யும்.
- **Real-world பயன்பாடு**: Unstable network calls, Cloud API throttling (AWS/GCP/LLM), Database connection recovery.
- **ரன் செய்யும் கமாண்ட்**:
  ```bash
  python3 06_decorators_retry_and_timer.py
  ```
- **எதிர்பார்க்கப்படும் அவுட்புட்**:
  - முயற்சி #1 தோல்வி (0.4s காத்திருப்பு) → முயற்சி #2 தோல்வி (0.8s காத்திருப்பு) → முயற்சி #3 வெற்றி → மொத்த நேரம் `~1.20s`.

---

### 7. `07_multiprocessing_error_recovery.py` — Multiprocessing Error Handling & Worker Recovery

- **கருத்து**: Multiprocessing-ல் ஒரு task-ல் சாதாரண Exception (`ValueError`) வந்தால் அதை `as_completed()` மூலம் பிடித்து மற்ற tasks-ஐத் தொடர்வது, மற்றும் ஒரு worker process திடீரென crash (`os._exit` / OOM) ஆகி `BrokenProcessPool` வந்தால் அந்த poison-pill task-ஐத் தனிமைப்படுத்தி (isolate) recover ஆவது எப்படி என்பதைக் காட்டுகிறது.
- **ரன் செய்யும் கமாண்ட்**:
  ```bash
  python3 07_multiprocessing_error_recovery.py
  ```

---

### 8. `08_production_logging.py` — Production Structured JSON Logging

- **கருத்து**: Production-ல் `print()` பயன்படுத்துவதற்குப் பதிலாக, `logging` module மூலம் JSON வடிவத்தில் (`timestamp`, `level`, `service`, `request_id`, `duration_ms`, `exception`) logs எழுதி, Console மற்றும் `RotatingFileHandler` (disk நிறையாமல் auto-rotate ஆகும்) ஆகிய இரண்டிலும் சேமிக்கும் முறை.
- **ரன் செய்யும் கமாண்ட்**:
  ```bash
  python3 08_production_logging.py
  ```

---

### 9. `09_unit_testing_demo.py` — Unit Testing (Sync, Mock, Async)

- **கருத்து**: External API-ஐ நிஜமாக அழைக்காமல் `@patch` (Mocking) மூலம் சோதனை செய்வது, தவறான input-களுக்கு `assertRaises` சரிபார்ப்பது, மற்றும் `IsolatedAsyncioTestCase` மூலம் `async` function-ஐ test செய்வது.
- **ரன் செய்யும் கமாண்ட்**:
  ```bash
  python3 09_unit_testing_demo.py
  ```

---

## 🧠 Concurrency ஆழமான கோட்பாடுகள் (Interview Guide)

### 1. எதை எப்போது தேர்ந்தெடுப்பது? (Decision Flowchart)

```mermaid
flowchart TD
    Start["உங்கள் வேலை எந்த வகை?"] --> CheckType{"I/O-Bound ஆ அல்லது CPU-Bound ஆ?"}
    CheckType -->|"CPU-Bound (கணக்கீடு, ML, Image/PDF)"| MP["Multiprocessing / ProcessPoolExecutor"]
    CheckType -->|"I/O-Bound (API, DB, Network, LLM)"| CheckScale{"எத்தனை Concurrent வேலைகள்?"}
    CheckScale -->|"நூற்றுக்கணக்கான / ஆயிரக்கணக்கான (Async Libraries உள்ளன)"| Async["Asyncio (Event Loop + Semaphore)"]
    CheckScale -->|"குறைவான வேலைகள் / Blocking Library (requests, legacy DB)"| Thread["Multithreading (ThreadPoolExecutor)"]
```

---

### 2. Python GIL (Global Interpreter Lock) — வரம்புகள் & தீர்வுகள்

**GIL என்றால் என்ன?**
CPython-ல் ஒரே நேரத்தில் **ஒரு Thread மட்டுமே** Python bytecode-ஐ இயக்க அனுமதிக்கும் ஒரு Mutex (Lock) தான் GIL. Memory management (Reference Counting) பாதுகாப்பாக இருக்க இது உருவாக்கப்பட்டது.

```mermaid
flowchart LR
    subgraph MT["Multithreading (ஒரே Process - GIL தடை)"]
        T1["Thread 1"] --> GIL["Python GIL (ஒரு நேரத்தில் 1 மட்டும்)"]
        T2["Thread 2"] --> GIL
        GIL --> Core1["CPU Core 1"]
    end

    subgraph MP["Multiprocessing (தனித்தனி Process - GIL இல்லை)"]
        P1["Process 1 (தனி GIL)"] --> C1["CPU Core 1"]
        P2["Process 2 (தனி GIL)"] --> C2["CPU Core 2"]
    end
```

- **GIL எப்போது பிரச்சனையாகும்?**: CPU-bound வேலைகளில் (loops, math, JSON parsing, encryption) 4 Threads போட்டாலும், ஒரே ஒரு CPU Core மட்டுமே வேலை செய்யும் — வேகம் கூடாது.
- **GIL எப்போது தடையாக இருக்காது?**:
  - **I/O-bound வேலைகள்**: `time.sleep()`, Network/API call, File read/write நடக்கும்போது Python தானாக GIL-ஐ விடுவிக்கும் (release). எனவே மற்ற Threads வேலை செய்யலாம்.
  - **C Extensions**: `NumPy`, `Pandas`, `OpenCV` போன்றவை C/C++ அளவில் GIL-ஐ விடுவித்து பல cores-ஐப் பயன்படுத்தும்.
- **GIL-ஐத் தாண்டும் வழிகள்**:
  1. `multiprocessing` / `ProcessPoolExecutor` பயன்படுத்துதல்.
  2. `NumPy` / `Cython` / `Rust (PyO3)` extensions பயன்படுத்துதல்.
  3. **Python 3.13+ Free-Threaded Mode (`--disable-gil` / PEP 703)** பயன்படுத்துதல்.

#### Python 3.13+ Free-Threaded Mode ஒப்பீடு (Interview Highlight!)

Python 3.13-ல் அறிமுகமான **Free-Threaded build (`python3.13t`)** GIL-ஐ நீக்கி, Multithreading மூலமே பல CPU cores-ஐப் பயன்படுத்த வழி செய்கிறது.

| அம்சம் | Standard Python (GIL உள்ளது) | Python 3.13+ Free-Threaded (`--disable-gil`) | Multiprocessing |
| --- | --- | --- | --- |
| **CPU-Bound வேகம் (Threads)** | 1 Core மட்டும் (மெதுவு) | **பல Cores-ல் இணையாக ஓடும்** | **பல Cores-ல் இணையாக ஓடும்** |
| **Memory பயன்பாடு** | குறைவு (Shared RAM) | குறைவு (Shared RAM) | அதிகம் (ஒவ்வொரு Process-க்கும் தனி RAM) |
| **Data Sharing** | நேரடி Shared Memory | நேரடி Shared Memory (ஆனால் Locks மிக அவசியம்) | IPC (`Queue`, `Pipe`, `SharedMemory`) தேவை |
| **Single-Thread வேகம்** | மிக வேகமானது | ~5%–10% சற்றுக் குறைவாக இருக்கலாம் (fine-grained locks) | மிக வேகமானது |
| **Production தயார்நிலை** | 100% Stable | Experimental (3.13) → வேகமாக வளர்கிறது (சில C-extensions இன்னும் update ஆக வேண்டும்) | 100% Stable |

> [!NOTE]
> நேர்முகத் தேர்வில்: *"Python 3.13 Free-Threaded mode இருந்தாலும், crash isolation தேவைப்படும் இடங்களிலும் legacy C-extensions பயன்படுத்தும் இடங்களிலும் Multiprocessing இன்னும் மிக முக்கியம்"* என்று குறிப்பிடுவது உங்கள் ஆழமான புரிதலைக் காட்டும்.

---

### 3. Race Conditions & Deadlocks (சிக்கல்கள் & தடுப்பு முறைகள்)

#### அ) Race Condition
இரண்டு அல்லது அதற்கு மேற்பட்ட Threads ஒரே நேரத்தில் shared variable-ஐப் படித்து மாற்றும்போது, இயக்க வரிசையைப் (timing) பொறுத்து தவறான விடை வருவதே **Race Condition** (இதை `02_race_condition_and_lock.py`-ல் நேரடியாகப் பார்க்கலாம்).
- **தீர்வு**: `threading.Lock()`, `threading.RLock()`, அல்லது thread-safe `queue.Queue` பயன்படுத்துதல்.

#### ஆ) Deadlock (முட்டுக்கட்டை)
Thread A, `Lock 1`-ஐப் பிடித்துக்கொண்டு `Lock 2`-க்காகக் காத்திருக்கும்; அதே நேரத்தில் Thread B, `Lock 2`-ஐப் பிடித்துக்கொண்டு `Lock 1`-க்காகக் காத்திருக்கும். இருவரும் எப்போதும் விடுவிக்க மாட்டார்கள் — ப்ரோக்ராம் அப்படியே நின்றுவிடும் (**Deadlock**).

```mermaid
flowchart LR
    TA["Thread A"] -->|"வைத்திருக்கிறது"| L1["Lock 1"]
    TB["Thread B"] -->|"வைத்திருக்கிறது"| L2["Lock 2"]
    TA -.->|"காத்திருக்கிறது"| L2
    TB -.->|"காத்திருக்கிறது"| L1
```

- **Deadlock-ஐத் தடுக்கும் 4 முக்கிய வழிகள்**:
  1. **Consistent Lock Ordering**: அனைத்து Threads-ம் எப்போதும் ஒரே வரிசையில் (`Lock 1` → `Lock 2`) மட்டும் Lock எடுக்க வேண்டும்.
  2. **Timeout பயன்படுத்துதல்**: `lock.acquire(timeout=2.0)` கொடுத்து குறிப்பிட்ட நேரத்தில் கிடைக்காவிட்டால் விலகிவிடுதல்.
  3. **Context Manager (`with lock:`)**: Exception வந்தாலும் Lock தானாக release ஆவதை உறுதிசெய்தல்.
  4. **Queue Architecture**: Shared memory + Locks-க்குப் பதிலாக `queue.Queue` மூலம் message passing செய்தல்.

---

### 4. Multiprocessing: Process-களுக்கு இடையேயான தகவல் தொடர்பு (IPC) & Memory Sharing

Multiprocessing-ல் ஒவ்வொரு Process-க்கும் **தனி Memory space** இருக்கும் (global variable-ஐ நேரடியாக share செய்ய முடியாது). Process-களுக்கு இடையே தரவைப் பரிமாற (IPC) Python கீழ்க்கண்ட முறைகளைத் தருகிறது:

```mermaid
flowchart LR
    P1["Process 1 (Producer)"] -->|"put(data)"| Q["multiprocessing.Queue / Pipe"]
    Q -->|"get()"| P2["Process 2 (Consumer)"]
    P1 <-->|"Direct Read/Write (Zero-Copy)"| SHM["shared_memory.SharedMemory"]
    P2 <-->|"Direct Read/Write (Zero-Copy)"| SHM
```

| IPC / Sharing முறை | எப்படி வேலை செய்கிறது? | எப்போது பயன்படுத்த வேண்டும்? |
| --- | --- | --- |
| **`multiprocessing.Queue`** | Process-safe FIFO வரிசை (Pickle மூலம் data அனுப்பும்) | பல Producers & பல Consumers இருக்கும்போது (மிகவும் பாதுகாப்பானது) |
| **`multiprocessing.Pipe`** | இரு Process-களுக்கு இடையே நேரடி இருவழி இணைப்பு | 2 Process-களுக்கு இடையில் மட்டும் மிக வேகமாக data அனுப்ப |
| **`Value` / `Array`** | Shared memory-ல் ஒரே ஒரு எண்/மதிப்பு அல்லது fixed array | சின்ன counters, flags (Lock உடன் பாதுகாப்பாகப் பயன்படுத்தலாம்) |
| **`multiprocessing.Manager`** | Server process மூலம் `dict`, `list` போன்றவற்றை share செய்தல் | Python `dict`/`list` share செய்ய வேண்டும்போது (ஆனால் சற்று மெதுவானது) |
| **`shared_memory.SharedMemory`** | Raw RAM block-ஐ copy இல்லாமல் (Zero-Copy) share செய்தல் (Python 3.8+) | பெரிய NumPy arrays, Images, ML embeddings share செய்ய மிக வேகமானது |

---

### 5. Multiprocessing Error Handling & Worker Failure Recovery Patterns

Multiprocessing-ல் ஒரு worker process-ல் பிழை ஏற்பட்டால் அது இரண்டு வகைப்படும்:

```mermaid
flowchart TD
    Submit["Master Process: Task அனுப்புகிறது"] --> Run["Worker Process இயங்குகிறது"]
    Run -->|"சாதாரண Python Exception (ValueError, KeyError)"| Catch["Future.result() மூலம் பிடித்து Log / DLQ-ல் சேர்த்தல்"]
    Run -->|"Process Crash (OOM Kill, Segfault, os._exit)"| Broken["BrokenProcessPool பிழை!"]
    Broken --> Isolate["Poison-Pill Task-ஐத் தனிமைப்படுத்துதல்"]
    Isolate --> Recreate["புதிய ProcessPoolExecutor உருவாக்கி மீதமுள்ள Tasks தொடர்தல்"]
```

**Production Recovery Patterns (நேர்முகத் தேர்வுக்கு மிக முக்கியம்)**:
1. **Task-Level Isolation (`as_completed`)**: `executor.map()`-க்குப் பதிலாக `executor.submit()` + `as_completed()` பயன்படுத்தினால், ஒரு task-ல் exception வந்தாலும் மற்ற tasks-ன் முடிவுகளை இழக்காமல் சேகரிக்கலாம்.
2. **Dead-Letter Queue (DLQ)**: தோல்வியடைந்த record IDs மற்றும் error விவரங்களைத் தனியாக log/DB-ல் சேமித்து பிறகு மறுஆய்வு செய்தல்.
3. **Worker Crash Recovery (`BrokenProcessPool`)**: ஒரு worker process திடீரென செத்துவிட்டால் (OOM/segfault), அந்த pool மீண்டும் பயன்படுத்த முடியாது. `BrokenProcessPool`-ஐ catch செய்து, அந்த task-ஐ *poison-pill* எனத் தனிமைப்படுத்திவிட்டு புதிய pool உருவாக்க வேண்டும் (பார்க்க: `07_multiprocessing_error_recovery.py`).
4. **Timeout + `max_tasks_per_child`**: Python 3.11+ `ProcessPoolExecutor(max_tasks_per_child=100)` கொடுத்தால், குறிப்பிட்ட வேலைகளுக்குப் பிறகு worker process தானாக restart ஆகி memory leak-ஐத் தடுக்கும்.

---

## 🌍 Real-World FDE / Production Use Cases

| துறை / சூழல் | பயன்படுத்தப்படும் முறை | நடைமுறை எடுத்துக்காட்டு |
| --- | --- | --- |
| **AI / LLM / RAG Pipelines** | `asyncio` + `Semaphore` + `Retry` | ஒரே நேரத்தில் 50 documents-க்கு OpenAI/Gemini Embedding API கால் அனுப்புதல் (rate-limit & exponential backoff உடன்) |
| **Web Backends (Django / FastAPI)** | `asyncio` / Background Queue | பயனர் request-ஐத் தடுக்காமல் Email அனுப்புதல், Webhook கால் செய்தல், PDF report உருவாக்குதல் |
| **Data Engineering / ETL** | `Generators (yield)` + `queue.Queue` | 10 GB Log/CSV கோப்புகளை RAM நிறையாமல் streaming செய்து PostgreSQL-ல் batch insert செய்தல் |
| **Document / Image / ML Processing** | `ProcessPoolExecutor` + `SharedMemory` | நூற்றுக்கணக்கான PDF-களில் OCR எடுத்தல், Image resize, வீடியோ transcoding, CPU-heavy model inference |
| **FinTech / E-Commerce** | `Lock` / DB Row Locking | ஒரே நேரத்தில் இருவர் கடைசிப் பொருளை வாங்கும்போது (inventory update) Race Condition வராமல் தடுத்தல் |

---

## 🎤 நேர்முகத் தேர்வு விரைவுக் குறிப்புகள் (Quick Interview Q&A)

1. **Multithreading vs Asyncio முக்கிய வித்தியாசம்?**
   - Multithreading-ல் **OS** எந்த thread ஓட வேண்டும் என முடிவு செய்யும் (*Preemptive multitasking*). Asyncio-ல் கோடில் உள்ள `await` இடத்தில் மட்டும் control மாறும் (*Cooperative multitasking*) — எனவே குறைந்த RAM-ல் ஆயிரக்கணக்கான I/O வேலைகளைக் கையாள முடியும்.
2. **Asyncio-வில் ஏன் `time.sleep()` பயன்படுத்தக் கூடாது?**
   - `time.sleep()` முழு Event Loop-ஐயும் நிறுத்திவிடும் (blocking). அதற்குப் பதிலாக `await asyncio.sleep()` பயன்படுத்த வேண்டும்.
3. **Multiprocessing-ல் `if __name__ == "__main__":` ஏன் அவசியம்?**
   - Windows மற்றும் macOS (`spawn` start method) சூழலில், புதிய child process இந்தக் கோப்பை மீண்டும் import செய்யும். இந்த guard இல்லாவிட்டால் முடிவில்லாமல் புதிய process-கள் உருவாகி crash ஆகும்.

---

## 🗺️ அடுத்தகட்ட Practice திட்டம்

- [x] Production Logging (`08_production_logging.py` — JSON logs & `RotatingFileHandler`)
- [x] Unit Testing (`09_unit_testing_demo.py` — `unittest`, `Mock`, `Async` tests)
- [ ] Context Managers (`with` statement & `contextlib`)
- [ ] Dataclasses, Enums & Strict Type Hints (`typing`)
- [ ] File / CSV / JSON ETL Pipelines
- [ ] SQLite / PostgreSQL CRUD & Transactions

