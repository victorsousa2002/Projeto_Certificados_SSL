from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    USERNAME: str
    PASSWORD: str
    BASE_URL: str
    QUERY_URL: str
    MSSLPROFILEID: str
    VETTING_LEVEL: str
    VETTING_TYPE: str

    CONTACT_FIRST_NAME: str
    CONTACT_LAST_NAME: str
    CONTACT_PHONE: str
    CONTACT_EMAIL: str

    COUNTRY: str
    STATE: str
    CITY: str
    ORG_NAME: str
    ORG_UNIT: str

    DOMAIN_ID: str
    BASE_OPTION: str
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"



