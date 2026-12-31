import asyncio
import random
import time

# ==========================================================
# Asyncio Semaphore (Rate Limiting) + Timeout டெமோ
# Real-world பயன்பாடு: LLM / OpenAI / External API கால்களை
# ஒரே நேரத்தில் அதிகபட்சம் 3 மட்டும் அனுப்பி, மெதுவான கால்களை timeout செய்தல்
# ==========================================================

MAX_CONCURRENT_REQUESTS = 3
TIMEOUT_SECONDS = 1.5


async def call_external_api(request_id: int):
    delay = random.uniform(0.4, 2.0)  # 0.4s முதல் 2.0s வரை மாறுபடும் API நேரம்
    print(f"  [ஆரம்பம்] API Request #{request_id:02d} (எடுக்கும் நேரம்: {delay:.2f}s)")
    await asyncio.sleep(delay)
    print(f"  [முடிவு ] API Request #{request_id:02d} வெற்றிகரமாக முடிந்தது")
    return f"Result #{request_id}"


async def safe_api_call(sem: asyncio.Semaphore, request_id: int):
    # Semaphore: ஒரே நேரத்தில் 3 வேலைகளுக்கு மேல் உள்ளே விடாது
    async with sem:
        try:
            # Slot கிடைத்த பிறகு, API call-க்கு மட்டும் timeout கணக்கிடும்
            return await asyncio.wait_for(call_external_api(request_id), timeout=TIMEOUT_SECONDS)
        except asyncio.TimeoutError:
            print(f"  [TIMEOUT] API Request #{request_id:02d} ({TIMEOUT_SECONDS}s தாண்டியது!)")
            return f"Timeout #{request_id}"


async def main():
    random.seed(42)  # ஒரே மாதிரியான வெளியீட்டைப் பார்க்க
    sem = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)

    print(f"மொத்தம் 10 API கால்கள் | ஒரே நேரத்தில் அதிகபட்சம்: {MAX_CONCURRENT_REQUESTS} | Timeout: {TIMEOUT_SECONDS}s\n")
    start = time.perf_counter()

    tasks = [safe_api_call(sem, i) for i in range(1, 11)]
    results = await asyncio.gather(*tasks)

    success_count = sum(1 for r in results if r.startswith("Result"))
    timeout_count = sum(1 for r in results if r.startswith("Timeout"))

    print(f"\n--> மொத்த நேரம்: {time.perf_counter() - start:.2f} வினாடிகள்")
    print(f"--> வெற்றி: {success_count} | Timeout: {timeout_count}")


if __name__ == "__main__":
    asyncio.run(main())
