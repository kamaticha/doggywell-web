from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/", include_in_schema=False)
def root():
    return {"service": "DoggyWell", "status": "ok"}


@router.get("/health")
def health():
    return {"ok": True}
