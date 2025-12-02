# tiny_fastapi.py
import inspect
import json
from typing import Callable, Any, Type
from starlette.applications import Starlette
from starlette.responses import JSONResponse
from starlette.routing import Route
from starlette.requests import Request
from pydantic import BaseModel

class TinyFastAPI:
    def __init__(self):
        self.routes = []

    def get(self, path: str):
        """Decorator to register a GET route."""
        def decorator(func: Callable):
            self.add_route(path, func, methods=["GET"])
            return func
        return decorator

    def post(self, path: str):
        """Decorator to register a POST route."""
        def decorator(func: Callable):
            self.add_route(path, func, methods=["POST"])
            return func
        return decorator

    def add_route(self, path: str, func: Callable, methods: list[str]):
        """
        The Magic: Wrap the user's function to handle validation.
        """
        async def endpoint(request: Request):
            # 1. Inspect the function signature
            sig = inspect.signature(func)
            kwargs = {}

            # 2. Extract Body (if a Pydantic model is typed)
            body_bytes = await request.body()
            body_data = {}
            if body_bytes:
                body_data = json.loads(body_bytes)

            for param_name, param in sig.parameters.items():
                # Check if the type hint is a Pydantic model
                if issubclass(param.annotation, BaseModel):
                    # 3. Validate & Parse
                    try:
                        model_instance = param.annotation(**body_data)
                        kwargs[param_name] = model_instance
                    except Exception as e:
                        return JSONResponse({"error": str(e)}, status_code=422)
            
            # 4. Call the user's function
            if inspect.iscoroutinefunction(func):
                result = await func(**kwargs)
            else:
                result = func(**kwargs)

            # 5. Return JSON
            return JSONResponse(result)

        # Register with Starlette
        self.routes.append(Route(path, endpoint, methods=methods))

    def as_app(self):
        """Return the Starlette app."""
        return Starlette(routes=self.routes)
