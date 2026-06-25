from fastapi import FastAPI, HTTPException, Query
from sqlmodel import Session, select
from database import Taxon, TaxonName, engine
from typing import Optional

app = FastAPI()

@app.get("/taxa")
def get_taxon(tax_id: int = Query(..., description="Taxon ID")):
    """Get detailed information for a specific taxon"""
    with Session(engine) as session:
        # Get the taxon
        taxon = session.get(Taxon, tax_id)
        if not taxon:
            raise HTTPException(status_code=404, detail="Taxon not found")
        
        # Get all names for this taxon
        statement = select(TaxonName).where(TaxonName.tax_id == tax_id)
        names = session.exec(statement).all()
        
        # Get children (taxa where parent_tax_id = this tax_id)
        statement = select(Taxon).where(Taxon.parent_tax_id == tax_id)
        children = session.exec(statement).all()
        
        # Format the response
        return {
            "tax_id": taxon.tax_id,
            "parent_tax_id": taxon.parent_tax_id,
            "rank": taxon.rank,
            "names": [
                {
                    "name_text": name.name_text,
                    "name_class": name.name_class
                }
                for name in names
            ],
            "children": [
                {
                    "tax_id": child.tax_id,
                    "rank": child.rank
                }
                for child in children
            ]
        }

@app.get("/search")
def search_taxa(
    keyword: str = Query(..., description="Search keyword"),
    mode: str = Query("contains", description="Search mode: contains, starts_with, ends_with"),
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(10, ge=1, le=100, description="Items per page")
):
    """Search for taxa by name"""
    with Session(engine) as session:
        # Build the search query based on mode
        if mode == "contains":
            statement = select(TaxonName).where(TaxonName.name_text.contains(keyword))
        elif mode == "starts_with":
            statement = select(TaxonName).where(TaxonName.name_text.startswith(keyword))
        elif mode == "ends_with":
            statement = select(TaxonName).where(TaxonName.name_text.endswith(keyword))
        else:
            raise HTTPException(status_code=400, detail="Invalid search mode")
        
        # Get all matching results
        all_results = session.exec(statement).all()
        total_results = len(all_results)
        
        # Calculate pagination
        start_idx = (page - 1) * per_page
        end_idx = start_idx + per_page
        paginated_results = all_results[start_idx:end_idx]
        
        return {
            "total_results": total_results,
            "page": page,
            "per_page": per_page,
            "results": [
                {
                    "tax_id": result.tax_id,
                    "name_text": result.name_text,
                    "name_class": result.name_class
                }
                for result in paginated_results
            ]
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)