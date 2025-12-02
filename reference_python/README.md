# Module 6: Python Power-Ups

To master FastAPI, you must master modern Python.

## 1. Decorators & `functools.wraps`
FastAPI is built on decorators (`@app.get`).
-   **What is it?**: A function that takes a function and returns a new function.
-   **`functools.wraps`**: Crucial. It copies the metadata (`__name__`, `__doc__`, `__annotations__`) from the original function to the wrapper. Without this, FastAPI wouldn't be able to inspect your function signature to generate docs and validation!

## 2. Async/Await Deep Dive
-   **The Event Loop**: A single thread that runs tasks. It switches when a task `awaits`.
-   **Concurrency vs Parallelism**:
    -   *Concurrency*: Dealing with multiple things at once (waiting for DB while handling another request). Python `async` is this.
    -   *Parallelism*: Doing multiple things at once (using multiple CPU cores). Python `async` is NOT this.
-   **`asyncio.gather` / `TaskGroup`**: How to run multiple async things at the same time.

## 3. Inheritance & Mixins
Pydantic models are classes. You can use inheritance to reduce duplication.
-   **Mixins**: A class that provides functionality but isn't meant to be instantiated alone.
-   **BaseModel Inheritance**:
    -   `BaseDBModel`: Has `id`, `created_at`.
    -   `User(BaseDBModel)`: Inherits those fields automatically.
