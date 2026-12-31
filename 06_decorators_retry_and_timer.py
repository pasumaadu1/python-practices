import functools
import time

# ==========================================================
# Custom Decorators: Execution Timer + Exponential Backoff Retry
# Real-world பயன்பாடு: Network / API / Database call தோல்வியடைந்தால்
# தானாகவே சிறிது நேரம் காத்திருந்து மறுமுயற்சி (Retry) செய்தல்
# ==========================================================


def timer(func):
    """ஒரு function எவ்வளவு நேரம் எடுக்கிறது என்பதை அளவிடும் Decorator."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"  [Timer] {func.__name__}() மொத்த நேரம்: {elapsed:.2f}s")
        return result
    return wrapper


def retry(max_attempts=4, base_delay=0.5):
    """தோல்வியடைந்தால் 0.5s, 1.0s, 2.0s என காத்திருந்து retry செய்யும் Decorator."""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as exc:
                    if attempt == max_attempts:
                        print(f"  [Retry] {max_attempts} முயற்சிகளும் தோல்வி!")
                        raise
                    wait_time = base_delay * (2 ** (attempt - 1))  # Exponential backoff
                    print(f"  [Retry] முயற்சி #{attempt} தோல்வி ({exc}). {wait_time:.1f}s கழித்து மறுமுயற்சி...")
                    time.sleep(wait_time)
        return wrapper
    return decorator


call_count = 0


@timer
@retry(max_attempts=4, base_delay=0.4)
def fetch_customer_data(customer_id: int):
    """முதல் 2 முறை தோல்வியடைந்து, 3-வது முறை வெற்றி பெறும் API போல நடிக்கும்."""
    global call_count
    call_count += 1
    print(f"Customer #{customer_id} தரவைப் பெறுகிறது (முயற்சி {call_count})...")
    if call_count < 3:
        raise ConnectionError("API Server தற்காலிகமாகப் பதிலளிக்கவில்லை")
    return {"id": customer_id, "status": "active"}


if __name__ == "__main__":
    data = fetch_customer_data(101)
    print(f"\n--> கிடைத்த தரவு: {data}")
