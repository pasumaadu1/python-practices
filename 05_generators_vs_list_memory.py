import sys
import time
import tracemalloc

# ==========================================================
# List vs Generator (yield) - Memory & வேகம் ஒப்பீடு
# Real-world பயன்பாடு: பெரிய Log Files, CSV/JSON ETL,
# லட்சக்கணக்கான DB records-ஐ RAM நிறையாமல் செயலாக்குதல்
# ==========================================================

COUNT = 1_000_000  # 10 லட்சம் எண்கள்


def create_squares_list(n):
    """அனைத்து எண்களையும் ஒரே நேரத்தில் RAM-ல் சேமிக்கும்."""
    return [i * i for i in range(n)]


def create_squares_generator(n):
    """தேவைப்படும்போது ஒரு எண்ணாக மட்டும் உருவாக்கும் (Lazy evaluation)."""
    for i in range(n):
        yield i * i


if __name__ == "__main__":
    print(f"மொத்த தரவுகள்: {COUNT:,}\n")

    # 1. List முறை
    tracemalloc.start()
    start = time.perf_counter()

    sq_list = create_squares_list(COUNT)
    list_obj_size = sys.getsizeof(sq_list)
    total_list = sum(sq_list)

    current_mem, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print("=== 1. LIST முறை ===")
    print(f"  Object அளவு : {list_obj_size / (1024 * 1024):.2f} MB")
    print(f"  Peak RAM    : {peak_mem / (1024 * 1024):.2f} MB")
    print(f"  நேரம்       : {time.perf_counter() - start:.3f} வினாடிகள்")
    print(f"  கூட்டுத்தொகை : {total_list}\n")

    # 2. Generator முறை
    tracemalloc.start()
    start = time.perf_counter()

    sq_gen = create_squares_generator(COUNT)
    gen_obj_size = sys.getsizeof(sq_gen)
    total_gen = sum(sq_gen)

    current_mem, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print("=== 2. GENERATOR (yield) முறை ===")
    print(f"  Object அளவு : {gen_obj_size} bytes (மிகக் குறைவு!)")
    print(f"  Peak RAM    : {peak_mem / 1024:.2f} KB")
    print(f"  நேரம்       : {time.perf_counter() - start:.3f} வினாடிகள்")
    print(f"  கூட்டுத்தொகை : {total_gen}\n")
