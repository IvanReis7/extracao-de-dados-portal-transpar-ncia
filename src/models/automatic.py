from pydantic import BaseModel

class Automatic(BaseModel):
    name: str
    description: str