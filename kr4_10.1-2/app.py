from fastapi import FastAPI, HTTPException, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, constr, conint, EmailStr
from typing import Optional

app = FastAPI(title="Custom Exception Demo")

class User(BaseModel):
    username: str
    age: conint(gt=18)
    email: EmailStr
    password: constr(min_length=8, max_length=16)
    phone: Optional[str] = "Unknown"

class ErrorResponse(BaseModel):
    detail: str
    status_code: int
    error_type: str

class CustomExceptionA(Exception):
    """Исключение, которое будет обрабатываться с кодом 400"""
    pass

class CustomExceptionB(Exception):
    """Исключение, которое будет обрабатываться с кодом 404"""
    pass

@app.exception_handler(CustomExceptionA)
async def custom_exception_a_handler(request, exc: CustomExceptionA):
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content=ErrorResponse(
            detail="Ошибка типа A: недопустимое значение",
            status_code=400,
            error_type="CustomExceptionA"
        ).model_dump()
    )

@app.exception_handler(CustomExceptionB)
async def custom_exception_b_handler(request, exc: CustomExceptionB):
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content=ErrorResponse(
            detail="Ошибка типа B: ресурс не найден",
            status_code=404,
            error_type="CustomExceptionB"
        ).model_dump()
    )

@app.get("/resource/{item_id}")
def get_resource(item_id: int):
    if item_id <= 0:
        raise CustomExceptionA("invalid ID <= 0)")
    if item_id > 100:
        raise CustomExceptionB("Resource not found")
    return {"item_id": item_id, "message": "OK"}

@app.post("/validate")
def validate_date(value: int):
    if value < 0:
        raise CustomExceptionA("Negative value is not allowed")
    return {"result": f"Valid value: {value}"}

@app.get("/")
def root():
    return {
        "message": "Custom exceptions demo. Try /resource/0, /resource/200, /validate?value=-5",
        "docs": "/docs"
    }

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc: RequestValidationError):
    errors = []
    for error in exc.errors():
        field = ".".join(error["loc"][1:])
        msg = error["msg"]
        errors.append({field:msg})
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content={"detail":"Validation error","errors": errors}
    )

@app.post("/users", status_code=status.HTTP_201_CREATED)
async def create_user(user: User):
    return {"message": "User created successfully", "user": user.dict()}

