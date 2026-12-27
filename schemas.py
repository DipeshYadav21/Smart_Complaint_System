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
         "in progress": "In Progress",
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

class LoginResponse(BaseModel):
    message: str
    access_token: str
    token_type: str
    role: str



class RegisterResponse(BaseModel):
   message: str
   user_id: int

class ComplaintCreateResponse(BaseModel):
    message: str
    complaint_id: int


class ComplaintResponse(BaseModel):
    id: int
    student_name: str
    title: str
    description: str
    category: str
    status: str


class ComplaintListResponse(BaseModel):
    page: int
    limit: int
    total_records: int
    total_pages: int
    complaints: list[ComplaintResponse]



class ComplaintUpdateResponse(BaseModel):
    message: str

class ComplaintDeleteResponse(BaseModel):
     message: str 
     complaint_id : int  


class AdminStatusUpdateResponse(BaseModel):
    message: str

class AdminDeleteResponse(BaseModel):
    message: str
    complaint_id: int




