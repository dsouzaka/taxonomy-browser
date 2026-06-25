from database import Taxon, TaxonName, engine, create_db_and_tables #imports database models, engine, and table creation function from database.py
from sqlmodel import Session #import session to interact with database

def parse_nodes(filepath):
    """parse through small_nodes.dmp file and return a list of taxon objects"""
    taxa = [] #create an empty list to store taxa
    with open(filepath, 'r') as f: #open the nodes file and read it
        for line in f: #for every line in the file
            parts = [p.strip() for p in line.split('|')] #split line by | and remove the whitespaces
            tax_id = int(parts[0]) #column index 0 is the taxon id
            parent_tax_id = int(parts[1]) #column index 1 is the parent taxon id
            rank = parts[2] #column index 2 is the taxonomic rank
            
            #create a taxon object with the data
            taxon = Taxon( 
                tax_id=tax_id,
                parent_tax_id=parent_tax_id,
                rank=rank
            )
            taxa.append(taxon) #add the created taxon to the list
    return taxa #return the data

def parse_names(filepath):
    """parse small_names.dmp file and return a list of taxonname objects"""
    names = [] #create an empty list to store all the names
    with open(filepath, 'r') as f: #open the names file and read it
        for line in f: #for every line in the file
            parts = [p.strip() for p in line.split('|')] #split by | and remove whitespace
            tax_id = int(parts[0]) #column index 0 is taxon ID that links to the taxon table
            name_text = parts[1] #column index 1 is the actual name
            unique_name = parts[2] if parts[2] else None  #column index 2 for the unique name, can be none manytimes
            name_class = parts[3] #column index 3 is the name type (scientific, synonym)
            
            #create a taxon name object with the data
            name = TaxonName( 
                tax_id=tax_id,
                name_text=name_text,
                unique_name=unique_name,
                name_class=name_class
            )
            names.append(name) #add each to the list
    return names #return the list of name objects

def load_data():
    """the main function used to parse files and add data into database"""
    print("Creating database tables...")
    create_db_and_tables() #create Taxon and TaxonName tables 
    
    print("Parsing nodes...")
    taxa = parse_nodes('data/small_nodes.dmp') #parse the nodes file
    
    print("Parsing names...")
    names = parse_names('data/small_names.dmp') #parse the names file

    print("Loading into database...")
    with Session(engine) as session: #open database session
        session.add_all(taxa) #add all the Taxon objects to the session
        session.add_all(names) #add all the TaxonName objects to the session
        session.commit() #save everything to the database
    
    print(f"Loaded {len(taxa)} taxa and {len(names)} names!") 

if __name__ == "__main__": #run the load_data() function main code if the file is run directly
    load_data()