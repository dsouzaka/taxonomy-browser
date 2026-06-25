# Taxonomy Database Explorer

A full-stack web application for searching and exploring taxonomic data, similar to NCBI Taxonomy. Built with SQLModel, FastAPI, and Dash.

## Project Overview

This application allows users to:
- Search for taxonomic organisms by name using flexible search modes
- Browse detailed information about each taxon including parent-child relationships
- Navigate through a hierarchical taxonomy tree
- View all names associated with each taxon (scientific names, synonyms, etc.)

## Technologies Used

- **Database**: SQLModel with SQLite
- **Backend API**: FastAPI
- **Frontend**: Dash 
- **Python Version**: 3.13

## Project Structure
```
taxonomy_project/
├── database.py          # Database models and setup
├── load_data.py         # Scripts to parse and load taxonomy data
├── api.py               # FastAPI backend with REST endpoints
├── app.py               # Dash frontend application
├── data/                # Data directory
│   ├── small_nodes.dmp  # Taxonomy nodes file
│   └── small_names.dmp  # Taxonomy names file
├── taxonomy.db          # SQLite database (generated)
├── venv/                # Virtual environment
└── README.md            # This file
```

## Installation & Setup

### 1. Clone or Download the Project

Navigate to the project directory:
```bash
cd taxonomy_project
```

### 2. Create a Virtual Environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Mac/Linux
```

### 3. Install Dependencies
```bash
pip install sqlmodel fastapi uvicorn dash requests
```

### 4. Load the Database

Make sure your data files (`small_nodes.dmp` and `small_names.dmp`) are in the `data/` folder, then run:
```bash
python load_data.py
```

This will create `taxonomy.db` and populate it with taxonomy data.

## Running the Application

The application requires two servers running simultaneously: the FastAPI backend and the Dash frontend.

### Terminal 1: Start the API Server
```bash
source venv/bin/activate
python api.py
```

The API will run at `http://localhost:8000`

You can view the API documentation at `http://localhost:8000/docs`

### Terminal 2: Start the Dash Application

Open a **new terminal window**, then:
```bash
cd taxonomy_project
source venv/bin/activate
python app.py
```

The web application will run at `http://127.0.0.1:8050`

### Access the Application

Open your web browser and navigate to:
```
http://127.0.0.1:8050
```

## Features

### Database Schema

- **Taxon Table**: Stores taxonomic information including tax_id, parent_tax_id, and rank
- **TaxonName Table**: Stores multiple names per taxon with name_text, unique_name, and name_class

### API Endpoints

#### GET /taxa
- **Input**: `?tax_id=<taxon_id>`
- **Output**: Detailed taxon information including parent, children, and all associated names
- **Error Handling**: Returns 404 if taxon not found

#### GET /search
- **Input**: 
  - `keyword`: Search term
  - `mode`: Search mode (contains, starts_with, ends_with)
  - `page`: Page number
  - `per_page`: Results per page
- **Output**: Paginated search results with tax_id, name_text, and name_class

### Frontend Pages

1. **Landing Page**: Search interface with keyword input and search mode selection
2. **Search Results**: Paginated table of matching taxa with clickable links
3. **Taxon Details**: Complete information about a taxon including parent, children, and all names

## Usage Example

1. Navigate to the home page
2. Enter a search term (e.g., "Homo")
3. Select a search mode (contains, starts with, or ends with)
4. Click "Search"
5. Browse results and click on any taxon ID to view details
6. Navigate through the taxonomy tree using parent and child links
7. Use pagination controls to browse through search results

## Design Decisions

- **SQLModel**: Chosen for its combination of SQLAlchemy and Pydantic, providing type safety and easy validation
- **FastAPI**: Selected for its automatic API documentation, async support, and modern Python features
- **Dash**: Used for building an interactive single-page application entirely in Python
- **Pagination**: Set to 10 results per page for optimal user experience
- **URL Routing**: Implemented to preserve search state and enable direct linking to specific taxa

## Stopping the Application

To stop the servers:
- Press `CTRL+C` in each terminal window

## Troubleshooting

### Port Already in Use
If you get a port error, another process might be using port 8000 or 8050. You can change the ports in `api.py` and `app.py`.

### Database Not Found
Make sure you've run `python load_data.py` to create the database before starting the servers.

### Module Not Found
Ensure your virtual environment is activated and all dependencies are installed.

## Author

Katelyn D'Souza  
BINF 6200: Introduction to Bioinformatics