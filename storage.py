from pymongo import MongoClient
from pymongo.server_api import ServerApi
from datetime import datetime
from bson import ObjectId
from bson.errors import InvalidId
from fastapi import HTTPException, status

from schemas import TourCreateSchema, TourSavedSchema, TourImageSchema
from settings import settings


class MongoDBStorage:
    def __init__(self):
        client = MongoClient(settings.MONGO_URI, server_api=ServerApi('1'))
        db = client[settings.MONGO_DB]
        self.collection = db[settings.MONGO_COLLECTION]

    def create_tour(self, tour: TourCreateSchema) -> TourSavedSchema:
        tour_dict = tour.model_dump()
        tour_dict["created_at"] = datetime.now()

        saved_tour_in_db = self.collection.insert_one(tour_dict)

        return self.get_tour(str(saved_tour_in_db.inserted_id))

    def _get_object_id_query(self, tour_id: str) -> dict:
        try:
            return {"_id": ObjectId(tour_id)}
        except InvalidId:
            raise HTTPException(
                detail=f"Invalid tour id {tour_id}",
                status_code=status.HTTP_400_BAD_REQUEST
            )

    def get_tour(self, tour_id: str) -> TourSavedSchema:
        tour = self.collection.find_one(
            self._get_object_id_query(tour_id)
        )
        if not tour:
            raise HTTPException(
                detail=f"Tour with id={tour_id} not found",
                status_code=status.HTTP_404_NOT_FOUND
            )
        return self.transform_tour(tour)
    def update_tour(
        self,
        tour_id: str,
        new_tour_data: TourImageSchema | TourCreateSchema
    ) -> TourSavedSchema:
        payload = {"$set": new_tour_data.model_dump()}
        result = self.collection.update_one(
            self._get_object_id_query(tour_id),
            payload
        )
        if not result.matched_count:
            raise HTTPException(
                detail=f"Tour with id={tour_id} not found",
                status_code=status.HTTP_404_NOT_FOUND
            )

        return self.get_tour(tour_id)

    def delete_tour(self, tour_id: str) -> None:
        self.get_tour(tour_id)
        self.collection.delete_one(
            self._get_object_id_query(tour_id)
        )
    def transform_tour(self, tour: dict) -> TourSavedSchema:
        return TourSavedSchema(
            title=tour["title"],
            place=tour["place"],
            price_for_one=tour["price_for_one"],
            transport=tour["transport"],
            meal=tour["meal"],
            beach=tour["beach"],
            id=str(tour["_id"])
        )
    def get_tours(
        self,
        q: str = "",
        page: int = 1
    ) -> list[TourSavedSchema]:
        query = {}
        if q:
            query_words = [word.lower() for word in q.split() if len(word) > 1]

            if query_words:
                query = {
                    "$and": [
                        {"title": {"$regex": word, "$options": "i"}}
                        for word in query_words
                    ]
                }

        skip = (page - 1) * settings.PAGE_SIZE

        tours = (
            self.collection
            .find(query)
            .limit(settings.PAGE_SIZE)
            .skip(skip)
        )
        return [self.transform_tour(tour) for tour in tours]

storage = MongoDBStorage()