# Module 5: Under the Hood

## Goal
To truly understand FastAPI, we will build a tiny version of it (`TinyFastAPI`) that sits on top of Starlette and adds Pydantic validation.

## What we will build
1.  **`TinyFastAPI` class**: Inherits from Starlette.
2.  **`@app.get` decorator**: Registers routes.
3.  **Request Handler**:
    -   Inspects the user's function signature.
    -   Extracts Pydantic models.
    -   Reads the JSON body.
    -   Validates data.
    -   Calls the function.
    -   Returns a JSON response.

This exercise demystifies the "magic" of FastAPI. It's just Python introspection (`inspect.signature`) + Pydantic + Starlette.
