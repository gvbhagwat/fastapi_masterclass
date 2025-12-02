# Deep Dive: How FastAPI Actually Works

## The Full Request Lifecycle

```mermaid
sequenceDiagram
    participant Client
    participant Uvicorn as Uvicorn (ASGI Server)
    participant Starlette as Starlette (Framework)
    participant FastAPI
    participant Handler as Your Route Handler
    participant EventLoop as Python Event Loop

    Client->>Uvicorn: HTTP GET /users/123
    Note over Uvicorn: Receives TCP packet
    Uvicorn->>EventLoop: asyncio.create_task(handle_request)
    EventLoop->>Starlette: app(scope, receive, send)
    Starlette->>Starlette: Parse path, match route
    Starlette->>FastAPI: Validate query params (Pydantic)
    FastAPI->>FastAPI: Run Dependencies (DB connection)
    FastAPI->>Handler: await get_user(user_id="123")
    Handler->>Handler: await db.query(...)
    Note over Handler: Blocks HERE waiting for Postgres
    Handler-->>EventLoop: Yields control (await)
    Note over EventLoop: Handles OTHER requests
    EventLoop->>Handler: DB result ready
    Handler-->>FastAPI: User(id=123, name="Alice")
    FastAPI->>FastAPI: Serialize to JSON (Pydantic)
    FastAPI-->>Starlette: Response(status=200, body="{...}")
    Starlette-->>Uvicorn: HTTP/1.1 200 OK
    Uvicorn-->>Client: Send TCP packet
```

## Step-by-Step Breakdown

### Step 1: Uvicorn (ASGI Server)
```python
# uvicorn/main.py (simplified)
import asyncio

async def handle_request(reader, writer):
    # Read HTTP request from socket
    data = await reader.read(4096)
    
    # Parse HTTP headers
    method, path, headers = parse_http(data)
    
    # Call ASGI app (Starlette/FastAPI)
    scope = {
        "type": "http",
        "method": method,
        "path": path,
        "headers": headers
    }
    
    # ✅ KEY POINT: This is async, so it doesn't block the event loop
    await app(scope, receive, send)
```

**What happens?**
- Uvicorn listens on port 8000 (TCP socket).
- When a request comes in, it calls `asyncio.create_task(handle_request)`.
- This creates a **coroutine** (not a thread!).

### Step 2: Starlette (Routing)
```python
# starlette/routing.py (simplified)
class Router:
    def __init__(self):
        self.routes = []
    
    async def __call__(self, scope, receive, send):
        path = scope["path"]
        
        # Match the route
        for route in self.routes:
            if route.path == path:
                # ✅ Execute the handler
                response = await route.handler(scope, receive, send)
                return response
        
        # 404 if no match
        await send_404(send)
```

### Step 3: FastAPI (Dependency Injection & Validation)
```python
# fastapi/routing.py (simplified)
class APIRoute:
    def __init__(self, path, handler, dependencies):
        self.path = path
        self.handler = handler
        self.dependencies = dependencies
    
    async def __call__(self, scope, receive, send):
        # 1. Run dependencies (e.g., get DB connection)
        db = await self.dependencies["db"]()
        
        # 2. Validate query params using Pydantic
        user_id = scope["query"]["user_id"]
        validated_id = UserIdModel(user_id=user_id)  # Pydantic validation
        
        # 3. Call your handler
        result = await self.handler(user_id=validated_id.user_id, db=db)
        
        # 4. Serialize response
        json_response = result.json()  # Pydantic serialization
        
        # 5. Send HTTP response
        await send({
            "type": "http.response.start",
            "status": 200,
            "headers": [[b"content-type", b"application/json"]]
        })
        await send({
            "type": "http.response.body",
            "body": json_response.encode()
        })
```

## The Python GIL Problem

### What is the GIL?
The **Global Interpreter Lock** is a mutex that protects Python objects.
**Rule**: Only ONE thread can execute Python bytecode at a time.

### Bad Code (Threads - GIL Bottleneck)
```python
import threading
import time

def cpu_bound_task():
    # This is CPU-intensive
    total = sum(i * i for i in range(10_000_000))
    return total

# Spawn 4 threads
threads = [threading.Thread(target=cpu_bound_task) for _ in range(4)]
start = time.time()
for t in threads:
    t.start()
for t in threads:
    t.join()
print(f"Time: {time.time() - start}s")  # ⚠️ ~8 seconds (NO speedup!)
# WHY? The GIL serializes the threads!
```

### Good Code (Async - No Threads)
```python
import asyncio

async def io_bound_task():
    # This is I/O-bound (network call)
    await asyncio.sleep(1)  # Simulates DB query
    return "result"

async def main():
    # Run 1000 tasks concurrently
    tasks = [io_bound_task() for _ in range(1000)]
    results = await asyncio.gather(*tasks)
    print(len(results))  # 1000 results in ~1 second!

asyncio.run(main())
# ✅ WHY? We're not using threads. We're using a SINGLE thread event loop.
```

## How Async Works (Event Loop Internals)

```python
# asyncio/base_events.py (simplified)
class EventLoop:
    def __init__(self):
        self.tasks = []
    
    def run_until_complete(self, coro):
        task = Task(coro)
        self.tasks.append(task)
        
        while self.tasks:
            for task in self.tasks:
                if task.is_ready():
                    # ✅ Resume the coroutine
                    task.step()
                    
                    if task.done():
                        self.tasks.remove(task)
                        
                # If the task is waiting (await db.query), skip it
                # and move to the next task
```

**Key Insight**: `await` is like saying "I'm waiting for something, run other tasks meanwhile".

## GET vs POST Handling

### GET Request
```python
@app.get("/users/{user_id}")
async def get_user(user_id: str):
    # 1. Uvicorn reads HTTP headers (small, fast)
    # 2. Starlette parses path parameter
    # 3. FastAPI validates user_id (Pydantic)
    # 4. Handler runs
    return await db.query("SELECT * FROM users WHERE id = $1", user_id)
```

**Timeline**: ~5ms (most of it is DB query time)

### POST Request
```python
@app.post("/users")
async def create_user(user: UserCreate):  # UserCreate is a Pydantic model
    # 1. Uvicorn reads HTTP body (could be large!)
    # 2. Starlette buffers the body
    # 3. FastAPI parses JSON and validates with Pydantic
    #    ⚠️ If the JSON is 10MB, this could take 50ms
    # 4. Handler runs
    return await db.execute("INSERT INTO users ...")
```

**Timeline**: Variable (depends on body size)

## Citations
1. **ASGI Spec**: [asgi.readthedocs.io](https://asgi.readthedocs.io/en/latest/) - "Asynchronous Server Gateway Interface".
2. **Python GIL**: [David Beazley: GIL Talk](https://www.dabeaz.com/python/UnderstandingGIL.pdf) - The definitive explanation.
3. **Event Loop**: [Real Python: Async IO](https://realpython.com/async-io-python/) - "How does the event loop work?".
