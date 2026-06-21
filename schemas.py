from pydantic import BaseModel, AnyUrl, Field


class TourCreateSchema(BaseModel):
    title: str = Field(default='Туреччина 5*')
    place: str = Field(default='Beldibi, Kemer,Turkey')
    price_for_one: float = Field(ge=50000)
    transport: str = Field(default='plane')
    meal: str = Field(default='AI')
    beach: str = Field(default='150 m')

class TourImageSchema(BaseModel):
    image: str = Field(examples=['https://dynamic-media-cdn.tripadvisor.com/media/photo-o/1d/1e/6d/38/ng-phaselis-bay.jpg?w=1200&h=-1&s=1'])

class TourSavedSchema(TourCreateSchema):
    id: str