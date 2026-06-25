import dash
from dash import dcc, html, Input, Output, State, callback_context
import requests
from urllib.parse import urlencode, parse_qs

# Initialize Dash app
app = dash.Dash(__name__, suppress_callback_exceptions=True)

API_BASE = "http://localhost:8000"

# Basic CSS styling
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            body {
                font-family: Arial, sans-serif;
                max-width: 1200px;
                margin: 0 auto;
                padding: 20px;
                background-color: #f5f5f5;
            }
            .container {
                background: white;
                padding: 30px;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                text-align: center;
            }
            h1 {
                color: #2c3e50;
                border-bottom: 3px solid #3498db;
                padding-bottom: 10px;
            }
            h2 {
                color: #34495e;
                margin-top: 30px;
            }
            table {
                width: 100%;
                border-collapse: collapse;
                margin: 20px 0;
                margin-left: auto;
                margin-right: auto;
            }
            th {
                background-color: #3498db;
                color: white;
                padding: 12px;
                text-align: left;
            }
            td {
                padding: 10px;
                border-bottom: 1px solid #ddd;
            }
            tr:hover {
                background-color: #f5f5f5;
            }
            a {
                color: #3498db;
                text-decoration: none;
            }
            a:hover {
                text-decoration: underline;
            }
            button {
                background-color: #3498db;
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 4px;
                cursor: pointer;
                font-size: 16px;
                margin: 5px;
            }
            button:hover {
                background-color: #2980b9;
            }
            button:disabled {
                background-color: #95a5a6;
                cursor: not-allowed;
            }
            input, select {
                padding: 8px;
                margin: 5px;
                border: 1px solid #ddd;
                border-radius: 4px;
                font-size: 14px;
            }
            .search-box input, search-box select {
                display: block;
                margin-left: auto;
                margin-right: auto;
            }
            .search-box {
                margin: 20px 0;
            }
            .pagination {
                margin: 20px 0;
                text-align: center;
            }
        </style>
    </head>
    <body>
        {%app_entry%}
        <footer>
            {%config%}
            {%scripts%}
            {%renderer%}
        </footer>
    </body>
</html>
'''

# App layout
app.layout = html.Div([
    dcc.Location(id='url', refresh=False),
    html.Div(id='page-content', className='container')
])

# Landing page layout
def landing_page():
    return html.Div([
        html.H1("NCBI Taxonomy Search"),
        html.Div([
            html.Label("Search for a taxon name:"),
            html.Br(),
            dcc.Input(id='search-input', type='text', placeholder='Enter keyword...', style={'width': '300px'}),
            html.Br(),
            html.Label("Search mode:"),
            html.Br(),
            dcc.Dropdown(
                id='search-mode',
                options=[
                    {'label': 'Contains', 'value': 'contains'},
                    {'label': 'Starts with', 'value': 'starts_with'},
                    {'label': 'Ends with', 'value': 'ends_with'}
                ],
                value='contains',
                style={'width': '200px', 'margin': '0 auto'}
            ),
            html.Br(),
            html.Button('Search', id='search-button', n_clicks=0)
        ], className='search-box')
    ])

# Search results page layout
def search_results_page(keyword, mode, page):
    # Call API
    params = {
        'keyword': keyword,
        'mode': mode,
        'page': page,
        'per_page': 10
    }
    response = requests.get(f"{API_BASE}/search", params=params)
    
    if response.status_code != 200:
        return html.Div([
            html.H1("Error"),
            html.P("Could not retrieve search results."),
            dcc.Link("Home", href="/")
        ])
    
    data = response.json()
    results = data['results']
    total = data['total_results']
    current_page = data['page']
    
    # Create results table
    table_rows = [
        html.Tr([
            html.Th("Taxon ID"),
            html.Th("Name"),
            html.Th("Name Class")
        ])
    ]
    
    for result in results:
        table_rows.append(
            html.Tr([
                html.Td(dcc.Link(result['tax_id'], href=f"/taxon/{result['tax_id']}?back_keyword={keyword}&back_mode={mode}&back_page={page}")),
                html.Td(result['name_text']),
                html.Td(result['name_class'])
            ])
        )
    
    # Pagination
    total_pages = (total + 9) // 10  # Round up
    prev_disabled = current_page <= 1
    next_disabled = current_page >= total_pages
    
    return html.Div([
        html.H1("Search Results"),
        html.P(f"Found {total} results for '{keyword}' (mode: {mode})"),
        html.P(f"Page {current_page} of {total_pages}"),
        
        html.Table(table_rows),
        
        html.Div([
            dcc.Link(
                html.Button('Previous', disabled=prev_disabled),
                href=f"/search?keyword={keyword}&mode={mode}&page={current_page-1}" if not prev_disabled else "#"
            ),
            dcc.Link(
                html.Button('Next', disabled=next_disabled),
                href=f"/search?keyword={keyword}&mode={mode}&page={current_page+1}" if not next_disabled else "#"
            )
        ], className='pagination') if total_pages > 1 else html.Div(),
        
        html.Br(),
        dcc.Link("Back to search", href="/")
    ])

# Taxon detail page layout
def taxon_detail_page(tax_id, back_keyword=None, back_mode=None, back_page=None):
    # Call API
    response = requests.get(f"{API_BASE}/taxa", params={'tax_id': tax_id})
    
    if response.status_code != 200:
        return html.Div([
            html.H1("Error"),
            html.P(f"Taxon {tax_id} not found."),
            dcc.Link("Back to search", href="/")
        ])
    
    taxon = response.json()
    
    # Get parent info if exists
    parent_info = None
    if taxon['parent_tax_id'] and taxon['parent_tax_id'] != tax_id:
        parent_response = requests.get(f"{API_BASE}/taxa", params={'tax_id': taxon['parent_tax_id']})
        if parent_response.status_code == 200:
            parent_data = parent_response.json()
            # Find scientific name
            parent_sci_name = next((n['name_text'] for n in parent_data['names'] if n['name_class'] == 'scientific name'), 'Unknown')
            parent_info = {
                'tax_id': parent_data['tax_id'],
                'name': parent_sci_name
            }
    
    # Get scientific name for this taxon
    sci_name = next((n['name_text'] for n in taxon['names'] if n['name_class'] == 'scientific name'), 'Unknown')
    
 # Children table
    children_rows = [html.Tr([html.Th("Taxon ID"), html.Th("Scientific Name"), html.Th("Rank")])]
    for child in taxon['children']:
        # Get child's scientific name
        child_response = requests.get(f"{API_BASE}/taxa", params={'tax_id': child['tax_id']})
        child_sci_name = 'Unknown'  # Default value
        if child_response.status_code == 200:
            child_data = child_response.json()
            child_sci_name = next((n['name_text'] for n in child_data['names'] if n['name_class'] == 'scientific name'), 'Unknown')
    
        children_rows.append(
            html.Tr([
                html.Td(dcc.Link(child['tax_id'], href=f"/taxon/{child['tax_id']}")),
                html.Td(child_sci_name),
                html.Td(child['rank'])
            ])
        )
    # Names table
    names_rows = [html.Tr([html.Th("Name"), html.Th("Name Class")])]
    for name in taxon['names']:
        names_rows.append(
            html.Tr([
                html.Td(name['name_text']),
                html.Td(name['name_class'])
            ])
        )
    
    # Build page
    content = [
        html.H1(f"Taxon Details: {tax_id}"),
        html.P(f"Scientific Name: {sci_name}"),
        html.P(f"Rank: {taxon['rank']}"),
        
        html.H2("Parent"),
    ]
    
    if parent_info:
        content.append(html.P([
            "Parent: ",
            dcc.Link(f"{parent_info['name']} (ID: {parent_info['tax_id']})", href=f"/taxon/{parent_info['tax_id']}")
        ]))
    else:
        content.append(html.P("No parent (this is the root)"))
    
    content.extend([
        html.H2("Children"),
        html.Table(children_rows) if len(children_rows) > 1 else html.P("No children"),
        
        html.H2("All Names"),
        html.Table(names_rows),
        
        html.Br()
    ])
    
    # Back link
    if back_keyword and back_mode and back_page:
        content.append(dcc.Link("Back to search results", href=f"/search?keyword={back_keyword}&mode={back_mode}&page={back_page}"))
    else:
        content.append(dcc.Link("Back to search", href="/"))
    
    return html.Div(content)

# Router callback
@app.callback(
    Output('page-content', 'children'),
    Input('url', 'pathname'),
    Input('url', 'search')
)
def display_page(pathname, search):
    # Parse query parameters
    params = parse_qs(search.lstrip('?')) if search else {}
    
    if pathname == '/' or pathname is None:
        return landing_page()
    elif pathname == '/search':
        keyword = params.get('keyword', [''])[0]
        mode = params.get('mode', ['contains'])[0]
        page = int(params.get('page', [1])[0])
        return search_results_page(keyword, mode, page)
    elif pathname.startswith('/taxon/'):
        tax_id = int(pathname.split('/')[-1])
        back_keyword = params.get('back_keyword', [None])[0]
        back_mode = params.get('back_mode', [None])[0]
        back_page = params.get('back_page', [None])[0]
        return taxon_detail_page(tax_id, back_keyword, back_mode, back_page)
    else:
        return html.Div([
            html.H1("404: Page not found"),
            dcc.Link("Go home", href="/")
        ])

# Search button callback
@app.callback(
    Output('url', 'pathname'),
    Output('url', 'search'),
    Input('search-button', 'n_clicks'),
    State('search-input', 'value'),
    State('search-mode', 'value')
)
def perform_search(n_clicks, keyword, mode):
    if n_clicks > 0 and keyword:
        return '/search', f'?keyword={keyword}&mode={mode}&page=1'
    return dash.no_update, dash.no_update

if __name__ == '__main__':
    app.run(debug=True, port=8050)
