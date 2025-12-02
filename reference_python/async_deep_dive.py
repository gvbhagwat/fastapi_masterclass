# async_deep_dive.py
import asyncio
import time

async def fetch_data(name: str, delay: int):
    print(f"Start fetching {name}...")
    await asyncio.sleep(delay) # Simulates Network I/O
    print(f"Done fetching {name}")
    return {name: "data"}

async def main():
    start = time.time()
    
    # --- Sequential (Slow) ---
    print("--- Sequential ---")
    await fetch_data("A", 1)
    await fetch_data("B", 1)
    print(f"Sequential took: {time.time() - start:.2f}s")

    # --- Concurrent (Fast) ---
    print("\n--- Concurrent ---")
    start = time.time()
    # Runs both at the same time!
    results = await asyncio.gather(
        fetch_data("A", 1),
        fetch_data("B", 1)
    )
    print(f"Results: {results}")
    print(f"Concurrent took: {time.time() - start:.2f}s")

if __name__ == "__main__":
    asyncio.run(main())
