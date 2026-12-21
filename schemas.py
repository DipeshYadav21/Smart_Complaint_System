from pydantic import BaseModel, Field , field_validator, EmailStr
from typing import Annotated, Literal, Optional, Literal
from enum import Enum


class ComplaintCategory(str, Enum):
    Technical = "Technical"
    Maintenance = "Maintenance"
    Academic = "Academic"
    Other = "Other"

class ComplaintCreate(BaseModel):


  title : Annotated[str,Field(..., min_length=4, description='Title of the Complaint')]

  description: Annotated[str, Field(...,min_length=4,description="Detail Complaint Description")]

  category: ComplaintCategory

  

class ComplaintUpdate(BaseModel):
  title : Annotated[Optional[str],Field(default=None)]
  description: Annotated[Optional[str],Field(default=None)]
  category : Annotated[Optional[str],Field(default=None)]


class ComplaintStatusUpdate(BaseModel):
  status : Literal["Pending", "In Progress", "Resolved"] 

  @field_validator("status", mode = "before")
  @classmethod

  def validate_status(clas, val):
    if isinstance(val,str):
      val = val.strip().lower()

      allowed_status = {
         "pending": "Pending",
         "In progress": "In Progress",
         "resolved": "Resolved"
      }

      if val in allowed_status:
        return allowed_status[val]

    return val  


class UserRegister(BaseModel):
     name: Annotated[str,Field(..., min_length=2, description= "Name of the Student")]
     email:EmailStr
     password:str = Field(min_length=8)



class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(
        min_length=8,
        
        description="Enter your account password"
    )
    




