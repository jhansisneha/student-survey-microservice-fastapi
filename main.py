from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import SessionLocal, engine
import models
import crud
from datetime import date
from pydantic import BaseModel, ConfigDict


class SurveyInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    first_name: str | None = None
    last_name: str | None = None
    street_address: str | None = None
    city: str | None = None
    state: str | None = None
    zip: str | None = None
    telephone: str | None = None
    email: str | None = None
    date_of_survey: date | None = None
    liked_most: str | None = None
    interest_source: str | None = None
    recommendation_likelihood: str | None = None

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Campus Feedback API")

# Dependency to get DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/api/surveys")
def create_survey(data: SurveyInput, db: Session = Depends(get_db)):
    survey = models.StudentSurvey(**data.model_dump(exclude_unset=True))
    return crud.create_survey(db, survey)

@app.get("/api/surveys")
def read_surveys(db: Session = Depends(get_db)):
    return crud.get_all_surveys(db)

@app.get("/api/surveys/{survey_id}")
def read_survey(survey_id: int, db: Session = Depends(get_db)):
    survey = crud.get_survey(db, survey_id)
    if not survey:
        raise HTTPException(status_code=404, detail="Survey not found")
    return survey

@app.delete("/api/surveys/{survey_id}")
def delete_survey(survey_id: int, db: Session = Depends(get_db)):
    if not crud.get_survey(db, survey_id):
        raise HTTPException(status_code=404, detail="Survey not found")
    crud.delete_survey(db, survey_id)
    return {"message": "Deleted"}

@app.put("/api/surveys/{survey_id}")
def update_survey(survey_id: int, data: SurveyInput, db: Session = Depends(get_db)):
    existing = crud.get_survey(db, survey_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Survey not found")

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(existing, key, value)
    
    db.commit()
    db.refresh(existing)
    return existing
