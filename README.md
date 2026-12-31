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
| **Multiprocessing** | சிறிய I/O-க்கு தேவையில்லை | **மிக வேகமாகும்** (GIL-ஐத் தாண்டும்) | **வெவ்வேறு PID-கள்** (தனித்தனி CPU cores) |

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

## 🗺️ அடுத்தகட்ட Practice திட்டம்

- [ ] Context Managers (`with` statement & `contextlib`)
- [ ] Dataclasses, Enums & Strict Type Hints (`typing`)
- [ ] Production Logging (`logging` module & JSON logs)
- [ ] File / CSV / JSON ETL Pipelines
- [ ] SQLite / PostgreSQL CRUD & Transactions
- [ ] Unit Testing (`unittest` / `pytest`)
