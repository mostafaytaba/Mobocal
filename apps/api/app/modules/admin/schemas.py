from pydantic import BaseModel


class ScraperRunOut(BaseModel):
    id: int
    source: str
    status: str
    product: str | None = None
    queued: bool = False
