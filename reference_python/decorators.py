# decorators.py
import functools
import inspect

# --- 1. A Bad Decorator ---
def bad_logger(func):
    def wrapper(*args, **kwargs):
        print(f"Calling {func.__name__}")
        return func(*args, **kwargs)
    return wrapper

@bad_logger
def add_bad(a: int, b: int) -> int:
    """Adds two numbers."""
    return a + b

# --- 2. A Good Decorator ---
def good_logger(func):
    @functools.wraps(func) # <--- THIS IS KEY
    def wrapper(*args, **kwargs):
        print(f"Calling {func.__name__}")
        return func(*args, **kwargs)
    return wrapper

@good_logger
def add_good(a: int, b: int) -> int:
    """Adds two numbers."""
    return a + b

if __name__ == "__main__":
    print("--- Bad Decorator ---")
    print(f"Name: {add_bad.__name__}") # 'wrapper' (Lost original name)
    print(f"Doc: {add_bad.__doc__}")   # None (Lost docstring)
    # FastAPI would fail here because it can't see the type hints properly on the wrapper!
    
    print("\n--- Good Decorator ---")
    print(f"Name: {add_good.__name__}") # 'add_good' (Preserved)
    print(f"Doc: {add_good.__doc__}")   # 'Adds two numbers.' (Preserved)
    print(f"Sig: {inspect.signature(add_good)}") # (a: int, b: int) -> int (Preserved)
