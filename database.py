from sqlmodel import SQLModel, Field, create_engine, Session
from typing import Optional

class Taxon(SQLModel, table=True):
    tax_id: int = Field(primary_key=True)
    parent_tax_id: Optional[int] = None
    rank: str

class TaxonName(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    tax_id: int = Field(foreign_key="taxon.tax_id")
    name_text: str
    unique_name: Optional[str] = None
    name_class: str

# Database setup
DATABASE_URL = "sqlite:///taxonomy.db"
engine = create_engine(DATABASE_URL, echo=True)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)