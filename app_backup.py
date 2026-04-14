import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import dash
from dash import dcc, html, dash_table
from dash.dependencies import Input, Output, State
import requests
import json

# Initialize the Dash app with external stylesheets
external_stylesheets = [
    'https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap',
    {
        'href': 'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css',
        'rel': 'stylesheet'
    }
]

app = dash.Dash(__name__, external_stylesheets=external_stylesheets)
app.title = "NBA Real-Time Analytics Dashboard"

# Load the dataset
file_path = 'regular.csv'
try:
    df = pd.read_csv(file_path, delimiter=';')
    print(f"Dataset '{file_path}' loaded successfully!")
except UnicodeDecodeError:
    print("UTF-8 encoding failed, trying ISO-8859-1 encoding...")
    df = pd.read_csv(file_path, delimiter=';', encoding='ISO-8859-1')
    print(f"Dataset '{file_path}' loaded successfully using ISO-8859-1 encoding!")

# Clean column names
df.columns = df.columns.str.strip()

# Get unique players for dropdowns
unique_players = sorted(df['Player'].unique().tolist()) if 'Player' in df.columns else []

# Check available columns
available_stats = ['FG', 'AST', 'TRB', '3P%', 'FT%', 'STL', 'BLK', 'TOV', 'PF', 'PTS']
available_stats = [col for col in available_stats if col in df.columns]

# API endpoints for predictions
API_BASE_URL = "http://127.0.0.1:5000"
API_PREDICT_URL = f"{API_BASE_URL}/predict"
API_MODELS_URL = f"{API_BASE_URL}/models"
API_MODEL_INFO_URL = f"{API_BASE_URL}/model/info"

# Custom CSS
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            body {
                font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
            }
            .navbar {
                background: rgba(255, 255, 255, 0.95);
                backdrop-filter: blur(10px);
                box-shadow: 0 4px 20px rgba(0,0,0,0.1);
                padding: 1rem 2rem;
                margin-bottom: 2rem;
            }
            .navbar-title {
                font-size: 1.8rem;
                font-weight: 700;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;
            }
            .main-container {
                max-width: 1400px;
                margin: 0 auto;
                padding: 0 2rem;
            }
            .card {
                background: white;
                border-radius: 16px;
                padding: 2rem;
                margin-bottom: 2rem;
                box-shadow: 0 8px 32px rgba(0,0,0,0.1);
                transition: transform 0.3s ease, box-shadow 0.3s ease;
            }
            .card:hover {
                transform: translateY(-4px);
                box-shadow: 0 12px 40px rgba(0,0,0,0.15);
            }
            .card-header {
                font-size: 1.5rem;
                font-weight: 600;
                color: #2d3748;
                margin-bottom: 1.5rem;
                display: flex;
                align-items: center;
                gap: 0.5rem;
            }
            .stat-card {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border-radius: 12px;
                padding: 1.5rem;
                text-align: center;
                margin: 0.5rem;
            }
            .stat-value {
                font-size: 2.5rem;
                font-weight: 700;
                margin: 0.5rem 0;
            }
            .stat-label {
                font-size: 0.9rem;
                opacity: 0.9;
                text-transform: uppercase;
                letter-spacing: 1px;
            }
            .input-group {
                margin-bottom: 1.5rem;
            }
            .input-label {
                display: block;
                margin-bottom: 0.5rem;
                font-weight: 500;
                color: #4a5568;
            }
            .tabs-container {
                background: white;
                border-radius: 16px;
                padding: 1rem;
                margin-bottom: 2rem;
                box-shadow: 0 4px 20px rgba(0,0,0,0.1);
            }
            .comparison-container {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 2rem;
            }
            .player-card {
                background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
                color: white;
                border-radius: 12px;
                padding: 2rem;
            }
            .prediction-result {
                background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
                color: white;
                border-radius: 12px;
                padding: 2rem;
                text-align: center;
                margin-top: 1rem;
            }
            .prediction-value {
                font-size: 3rem;
                font-weight: 700;
                margin: 1rem 0;
            }
            @media (max-width: 768px) {
                .comparison-container {
                    grid-template-columns: 1fr;
                }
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

# Main Layout
app.layout = html.Div([
    # Navbar
    html.Div([
        html.Div([
            html.H1([
                html.I(className="fas fa-basketball-ball", style={'marginRight': '10px'}),
                "NBA Real-Time Analytics Dashboard"
            ], className='navbar-title'),
            html.P("AI-Powered Performance Prediction & Analysis", style={
                'color': '#718096',
                'fontSize': '0.9rem',
                'marginTop': '0.5rem'
            })
        ], style={'display': 'flex', 'flexDirection': 'column'})
    ], className='navbar'),
    
    html.Div([
        # Tabs for different sections
        dcc.Tabs(id="main-tabs", value='overview', children=[
            dcc.Tab(label='📊 Overview', value='overview', style={'fontWeight': 500}),
            dcc.Tab(label='🔍 Player Analysis', value='player-analysis', style={'fontWeight': 500}),
            dcc.Tab(label='⚖️ Player Comparison', value='comparison', style={'fontWeight': 500}),
            dcc.Tab(label='🔮 Performance Prediction', value='prediction', style={'fontWeight': 500}),
            dcc.Tab(label='📈 Advanced Analytics', value='advanced', style={'fontWeight': 500}),
        ], colors={
            "border": "white",
            "primary": "#667eea",
            "background": "#f7fafc"
        }),
        
        html.Div(id='tab-content', style={'marginTop': '2rem'})
    ], className='main-container')
])

# Overview Tab Content
def create_overview_tab():
    # Top players by points
    top_players = df.nlargest(10, 'PTS') if 'PTS' in df.columns else df.head(10)
    
    # Summary statistics
    total_players = len(df['Player'].unique()) if 'Player' in df.columns else 0
    total_games = len(df)
    avg_points = df['PTS'].mean() if 'PTS' in df.columns else 0
    
    # Create visualizations
    fig_top_players = px.bar(
        top_players, 
        x='Player', 
        y='PTS',
        title='Top 10 Players by Points',
        color='PTS',
        color_continuous_scale='Viridis',
        labels={'PTS': 'Points', 'Player': 'Player Name'}
    )
    fig_top_players.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Inter', size=12),
        title_font_size=18
    )
    
    # Correlation heatmap
    if len(available_stats) > 1:
        corr_matrix = df[available_stats].corr()
        fig_corr = go.Figure(data=go.Heatmap(
            z=corr_matrix.values,
            x=corr_matrix.columns,
            y=corr_matrix.columns,
            colorscale='RdBu',
            zmid=0,
            text=corr_matrix.values,
            texttemplate='%{text:.2f}',
            textfont={"size": 10},
            colorbar=dict(title="Correlation")
        ))
        fig_corr.update_layout(
            title='Feature Correlation Matrix',
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(family='Inter', size=12),
            title_font_size=18
        )
    else:
        fig_corr = go.Figure()
    
    # Points distribution
    if 'PTS' in df.columns:
        fig_dist = px.histogram(
            df, 
            x='PTS',
            nbins=30,
            title='Points Distribution',
            labels={'PTS': 'Points', 'count': 'Frequency'},
            color_discrete_sequence=['#667eea']
        )
        fig_dist.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(family='Inter', size=12),
            title_font_size=18
        )
    else:
        fig_dist = go.Figure()
    
    return html.Div([
        # Summary Cards
        html.Div([
            html.Div([
                html.Div(str(total_players), className='stat-value'),
                html.Div('Total Players', className='stat-label')
            ], className='stat-card', style={'flex': '1'}),
            html.Div([
                html.Div(str(total_games), className='stat-value'),
                html.Div('Total Games', className='stat-label')
            ], className='stat-card', style={'flex': '1'}),
            html.Div([
                html.Div(f"{avg_points:.1f}", className='stat-value'),
                html.Div('Avg Points/Game', className='stat-label')
            ], className='stat-card', style={'flex': '1'}),
        ], style={'display': 'flex', 'gap': '1rem', 'marginBottom': '2rem'}),
        
        # Charts
        html.Div([
            html.Div([
                html.Div([
                    html.H3([html.I(className="fas fa-trophy"), " Top Performers"], className='card-header'),
                    dcc.Graph(figure=fig_top_players, style={'height': '400px'})
                ], className='card')
            ], style={'width': '48%', 'display': 'inline-block', 'verticalAlign': 'top'}),
            
            html.Div([
                html.Div([
                    html.H3([html.I(className="fas fa-chart-line"), " Points Distribution"], className='card-header'),
                    dcc.Graph(figure=fig_dist, style={'height': '400px'})
                ], className='card')
            ], style={'width': '48%', 'display': 'inline-block', 'verticalAlign': 'top', 'marginLeft': '4%'}),
        ]),
        
        html.Div([
            html.Div([
                html.H3([html.I(className="fas fa-project-diagram"), " Feature Correlation"], className='card-header'),
                dcc.Graph(figure=fig_corr, style={'height': '500px'})
            ], className='card')
        ])
    ])

# Player Analysis Tab
def create_player_analysis_tab():
    return html.Div([
        html.Div([
            html.H3([html.I(className="fas fa-user"), " Player Search & Analysis"], className='card-header'),
            html.Div([
                html.Div([
                    html.Label("Select Player:", className='input-label'),
                    dcc.Dropdown(
                        id='player-select',
                        options=[{'label': player, 'value': player} for player in unique_players],
                        placeholder="Search for a player...",
                        style={'width': '100%'}
                    )
                ], className='input-group'),
            ]),
            html.Div(id='player-details', style={'marginTop': '2rem'})
        ], className='card')
    ])

# Player Comparison Tab
def create_comparison_tab():
    return html.Div([
        html.Div([
            html.H3([html.I(className="fas fa-balance-scale"), " Compare Players"], className='card-header'),
            html.Div([
                html.Div([
                    html.Label("Player 1:", className='input-label'),
                    dcc.Dropdown(
                        id='player1-select',
                        options=[{'label': player, 'value': player} for player in unique_players],
                        placeholder="Select first player...",
                        style={'width': '100%'}
                    )
                ], className='input-group', style={'flex': '1', 'marginRight': '1rem'}),
                html.Div([
                    html.Label("Player 2:", className='input-label'),
                    dcc.Dropdown(
                        id='player2-select',
                        options=[{'label': player, 'value': player} for player in unique_players],
                        placeholder="Select second player...",
                        style={'width': '100%'}
                    )
                ], className='input-group', style={'flex': '1'})
            ], style={'display': 'flex', 'gap': '1rem'}),
            html.Div(id='comparison-results', style={'marginTop': '2rem'})
        ], className='card')
    ])

# Prediction Tab
def create_prediction_tab():
    return html.Div([
        html.Div([
            html.H3([html.I(className="fas fa-magic"), " AI Performance Prediction"], className='card-header'),
            html.P("Enter player statistics to predict points per game using our ML model", 
                   style={'color': '#718096', 'marginBottom': '2rem'}),
            html.Div([
                html.Div([
                    html.Label("Field Goals (FG):", className='input-label'),
                    dcc.Input(id='pred-fg', type='number', placeholder='e.g., 10', style={'width': '100%', 'padding': '0.75rem'})
                ], className='input-group', style={'flex': '1', 'marginRight': '1rem'}),
                html.Div([
                    html.Label("Assists (AST):", className='input-label'),
                    dcc.Input(id='pred-ast', type='number', placeholder='e.g., 5', style={'width': '100%', 'padding': '0.75rem'})
                ], className='input-group', style={'flex': '1', 'marginRight': '1rem'}),
                html.Div([
                    html.Label("Total Rebounds (TRB):", className='input-label'),
                    dcc.Input(id='pred-trb', type='number', placeholder='e.g., 8', style={'width': '100%', 'padding': '0.75rem'})
                ], className='input-group', style={'flex': '1'})
            ], style={'display': 'flex', 'gap': '1rem', 'marginBottom': '1rem'}),
            html.Div([
                html.Div([
                    html.Label("3-Point % (3P%):", className='input-label'),
                    dcc.Input(id='pred-3p', type='number', placeholder='e.g., 35', step='0.1', style={'width': '100%', 'padding': '0.75rem'})
                ], className='input-group', style={'flex': '1', 'marginRight': '1rem'}),
                html.Div([
                    html.Label("Free Throw % (FT%):", className='input-label'),
                    dcc.Input(id='pred-ft', type='number', placeholder='e.g., 85', step='0.1', style={'width': '100%', 'padding': '0.75rem'})
                ], className='input-group', style={'flex': '1', 'marginRight': '1rem'}),
                html.Div([
                    html.Label("Steals (STL):", className='input-label'),
                    dcc.Input(id='pred-stl', type='number', placeholder='e.g., 2', style={'width': '100%', 'padding': '0.75rem'})
                ], className='input-group', style={'flex': '1'})
            ], style={'display': 'flex', 'gap': '1rem', 'marginBottom': '1rem'}),
            html.Div([
                html.Div([
                    html.Label("Blocks (BLK):", className='input-label'),
                    dcc.Input(id='pred-blk', type='number', placeholder='e.g., 1', style={'width': '100%', 'padding': '0.75rem'})
                ], className='input-group', style={'flex': '1', 'marginRight': '1rem'}),
                html.Div([
                    html.Label("Turnovers (TOV):", className='input-label'),
                    dcc.Input(id='pred-tov', type='number', placeholder='e.g., 3', style={'width': '100%', 'padding': '0.75rem'})
                ], className='input-group', style={'flex': '1', 'marginRight': '1rem'}),
                html.Div([
                    html.Label("Personal Fouls (PF):", className='input-label'),
                    dcc.Input(id='pred-pf', type='number', placeholder='e.g., 2', style={'width': '100%', 'padding': '0.75rem'})
                ], className='input-group', style={'flex': '1'})
            ], style={'display': 'flex', 'gap': '1rem', 'marginBottom': '2rem'}),
            html.Button(
                [html.I(className="fas fa-crystal-ball"), " Predict Points"],
                id='predict-button',
                n_clicks=0,
                style={
                    'background': 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
                    'color': 'white',
                    'border': 'none',
                    'padding': '1rem 2rem',
                    'borderRadius': '8px',
                    'fontSize': '1.1rem',
                    'fontWeight': '600',
                    'cursor': 'pointer',
                    'width': '100%',
                    'transition': 'transform 0.2s'
                }
            ),
            html.Div(id='prediction-result', style={'marginTop': '2rem'})
        ], className='card')
    ])

# Advanced Analytics Tab
def create_advanced_tab():
    # Scatter matrix
    if len(available_stats) >= 3:
        fig_scatter = px.scatter_matrix(
            df[available_stats[:5]], 
            dimensions=available_stats[:5],
            title='Multi-Dimensional Analysis'
        )
        fig_scatter.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(family='Inter', size=10),
            title_font_size=18,
            height=800
        )
    else:
        fig_scatter = go.Figure()
    
    # Points vs various stats
    if 'PTS' in df.columns and 'FG' in df.columns:
        fig_pts_fg = px.scatter(
            df, 
            x='FG', 
            y='PTS',
            color='PTS',
            size='PTS',
            hover_data=['Player'] if 'Player' in df.columns else [],
            title='Points vs Field Goals',
            labels={'FG': 'Field Goals', 'PTS': 'Points'},
            color_continuous_scale='Viridis'
        )
        fig_pts_fg.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(family='Inter', size=12),
            title_font_size=18
        )
    else:
        fig_pts_fg = go.Figure()
    
    if 'PTS' in df.columns and 'AST' in df.columns:
        fig_pts_ast = px.scatter(
            df, 
            x='AST', 
            y='PTS',
            color='PTS',
            size='PTS',
            hover_data=['Player'] if 'Player' in df.columns else [],
            title='Points vs Assists',
            labels={'AST': 'Assists', 'PTS': 'Points'},
            color_continuous_scale='Plasma'
        )
        fig_pts_ast.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font=dict(family='Inter', size=12),
            title_font_size=18
        )
    else:
        fig_pts_ast = go.Figure()
    
    return html.Div([
        html.Div([
            html.H3([html.I(className="fas fa-chart-area"), " Scatter Matrix Analysis"], className='card-header'),
            dcc.Graph(figure=fig_scatter, style={'height': '800px'})
        ], className='card'),
        html.Div([
            html.Div([
                html.H3([html.I(className="fas fa-scatter-plot"), " Points vs Field Goals"], className='card-header'),
                dcc.Graph(figure=fig_pts_fg, style={'height': '400px'})
            ], className='card', style={'width': '48%', 'display': 'inline-block', 'verticalAlign': 'top'}),
            html.Div([
                html.H3([html.I(className="fas fa-scatter-plot"), " Points vs Assists"], className='card-header'),
                dcc.Graph(figure=fig_pts_ast, style={'height': '400px'})
            ], className='card', style={'width': '48%', 'display': 'inline-block', 'verticalAlign': 'top', 'marginLeft': '4%'}),
        ])
    ])

# Tab content callback
@app.callback(
    Output('tab-content', 'children'),
    Input('main-tabs', 'value')
)
def render_content(tab):
    if tab == 'overview':
        return create_overview_tab()
    elif tab == 'player-analysis':
        return create_player_analysis_tab()
    elif tab == 'comparison':
        return create_comparison_tab()
    elif tab == 'prediction':
        return create_prediction_tab()
    elif tab == 'advanced':
        return create_advanced_tab()
    return html.Div("Select a tab")

# Player details callback
@app.callback(
    Output('player-details', 'children'),
    Input('player-select', 'value')
)
def update_player_details(player_name):
    if not player_name:
        return html.Div("Select a player to view detailed statistics", style={'textAlign': 'center', 'color': '#718096', 'padding': '2rem'})
    
    player_data = df[df['Player'].str.contains(player_name, case=False, na=False)]
    if player_data.empty:
        return html.Div(f"No data found for '{player_name}'", style={'textAlign': 'center', 'color': '#e53e3e', 'padding': '2rem'})
    
    player_data = player_data.iloc[0]
    
    # Create radar chart for player stats
    categories = ['PTS', 'AST', 'TRB', 'STL', 'BLK']
    categories = [cat for cat in categories if cat in df.columns]
    values = [player_data[cat] for cat in categories]
    
    # Normalize values for radar chart (0-100 scale)
    max_values = [df[cat].max() for cat in categories]
    normalized_values = [(v/max_v)*100 if max_v > 0 else 0 for v, max_v in zip(values, max_values)]
    
    fig_radar = go.Figure()
    fig_radar.add_trace(go.Scatterpolar(
        r=normalized_values,
        theta=categories,
        fill='toself',
        name=player_name,
        line_color='#667eea'
    ))
    fig_radar.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100]
            )),
        showlegend=True,
        title=f'Performance Radar Chart - {player_name}',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Inter', size=12),
        title_font_size=18
    )
    
    # Create stats cards
    stats_cards = []
    for stat in available_stats:
        if stat in player_data:
            stats_cards.append(
                html.Div([
                    html.Div(f"{player_data[stat]:.1f}", className='stat-value', style={'fontSize': '1.8rem'}),
                    html.Div(stat, className='stat-label')
                ], className='stat-card', style={'flex': '1', 'minWidth': '150px'})
            )
    
    return html.Div([
        html.Div([
            html.H2(player_name, style={'color': 'white', 'marginBottom': '1rem', 'fontSize': '2rem'}),
            html.Div(stats_cards, style={'display': 'flex', 'flexWrap': 'wrap', 'gap': '1rem'})
        ], className='player-card', style={'marginBottom': '2rem'}),
        html.Div([
            html.H3([html.I(className="fas fa-chart-radar"), " Performance Radar"], className='card-header'),
            dcc.Graph(figure=fig_radar, style={'height': '500px'})
        ], className='card')
    ])

# Comparison callback
@app.callback(
    Output('comparison-results', 'children'),
    [Input('player1-select', 'value'),
     Input('player2-select', 'value')]
)
def update_comparison(player1, player2):
    if not player1 or not player2:
        return html.Div("Select both players to compare", style={'textAlign': 'center', 'color': '#718096', 'padding': '2rem'})
    
    if player1 == player2:
        return html.Div("Please select two different players", style={'textAlign': 'center', 'color': '#e53e3e', 'padding': '2rem'})
    
    p1_data = df[df['Player'].str.contains(player1, case=False, na=False)]
    p2_data = df[df['Player'].str.contains(player2, case=False, na=False)]
    
    if p1_data.empty or p2_data.empty:
        return html.Div("One or both players not found", style={'textAlign': 'center', 'color': '#e53e3e', 'padding': '2rem'})
    
    p1_data = p1_data.iloc[0]
    p2_data = p2_data.iloc[0]
    
    # Comparison radar chart
    categories = ['PTS', 'AST', 'TRB', 'STL', 'BLK']
    categories = [cat for cat in categories if cat in df.columns]
    
    max_values = [df[cat].max() for cat in categories]
    p1_values = [(p1_data[cat]/max_v)*100 if max_v > 0 else 0 for cat, max_v in zip(categories, max_values)]
    p2_values = [(p2_data[cat]/max_v)*100 if max_v > 0 else 0 for cat, max_v in zip(categories, max_values)]
    
    fig_comp = go.Figure()
    fig_comp.add_trace(go.Scatterpolar(
        r=p1_values,
        theta=categories,
        fill='toself',
        name=player1,
        line_color='#667eea'
    ))
    fig_comp.add_trace(go.Scatterpolar(
        r=p2_values,
        theta=categories,
        fill='toself',
        name=player2,
        line_color='#f5576c'
    ))
    fig_comp.update_layout(
        polar=dict(
            radialaxis=dict(
                visible=True,
                range=[0, 100]
            )),
        showlegend=True,
        title=f'{player1} vs {player2}',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Inter', size=12),
        title_font_size=18
    )
    
    # Comparison table
    comparison_data = []
    for stat in available_stats:
        if stat in p1_data and stat in p2_data:
            diff = p1_data[stat] - p2_data[stat]
            comparison_data.append({
                'Statistic': stat,
                player1: f"{p1_data[stat]:.2f}",
                player2: f"{p2_data[stat]:.2f}",
                'Difference': f"{diff:+.2f}"
            })
    
    comparison_table = dash_table.DataTable(
        data=comparison_data,
        columns=[{'name': col, 'id': col} for col in ['Statistic', player1, player2, 'Difference']],
        style_cell={
            'textAlign': 'center',
            'padding': '10px',
            'fontFamily': 'Inter'
        },
        style_header={
            'backgroundColor': '#667eea',
            'color': 'white',
            'fontWeight': 'bold'
        },
        style_data_conditional=[
            {
                'if': {'filter_query': '{Difference} < 0'},
                'backgroundColor': '#fed7d7',
                'color': 'black',
            },
            {
                'if': {'filter_query': '{Difference} > 0'},
                'backgroundColor': '#c6f6d5',
                'color': 'black',
            }
        ]
    )
    
    return html.Div([
        html.Div([
            html.H3([html.I(className="fas fa-chart-radar"), " Performance Comparison"], className='card-header'),
            dcc.Graph(figure=fig_comp, style={'height': '500px'})
        ], className='card'),
        html.Div([
            html.H3([html.I(className="fas fa-table"), " Statistical Comparison"], className='card-header'),
            comparison_table
        ], className='card')
    ])

# Prediction callback
@app.callback(
    Output('prediction-result', 'children'),
    Input('predict-button', 'n_clicks'),
    [State('pred-fg', 'value'),
     State('pred-ast', 'value'),
     State('pred-trb', 'value'),
     State('pred-3p', 'value'),
     State('pred-ft', 'value'),
     State('pred-stl', 'value'),
     State('pred-blk', 'value'),
     State('pred-tov', 'value'),
     State('pred-pf', 'value')]
)
def make_prediction(n_clicks, fg, ast, trb, p3, ft, stl, blk, tov, pf):
    if n_clicks == 0:
        return html.Div()
    
    # Validate inputs
    inputs = {
        'FG': fg or 0,
        'AST': ast or 0,
        'TRB': trb or 0,
        '3P%': p3 or 0,
        'FT%': ft or 0,
        'STL': stl or 0,
        'BLK': blk or 0,
        'TOV': tov or 0,
        'PF': pf or 0
    }
    
    try:
        # Call enhanced API
        response = requests.post(API_PREDICT_URL, json=inputs, timeout=5)
        if response.status_code == 200:
            result = response.json()
            prediction = result.get('prediction', 0)
            model_used = result.get('model_used', 'unknown')
            
            # Handle different prediction formats
            if isinstance(prediction, list):
                prediction = prediction[0] if len(prediction) > 0 else 0
            
            return html.Div([
                html.Div([
                    html.Div("Predicted Points", style={'fontSize': '1.2rem', 'opacity': '0.9'}),
                    html.Div(f"{float(prediction):.1f}", className='prediction-value'),
                    html.Div("points per game", style={'fontSize': '1rem', 'opacity': '0.9'}),
                    html.Div(f"Model: {model_used}", style={'fontSize': '0.9rem', 'opacity': '0.7', 'marginTop': '0.5rem'})
                ], className='prediction-result')
            ])
        else:
            error_msg = response.json().get('error', 'Unknown error') if response.status_code != 200 else 'Connection failed'
            return html.Div([
                html.Div([
                    html.I(className="fas fa-exclamation-triangle", style={'fontSize': '2rem', 'marginBottom': '1rem'}),
                    html.P(f"API Error: {error_msg}", style={'fontSize': '1.1rem'})
                ], style={'textAlign': 'center', 'color': '#e53e3e', 'padding': '2rem'})
            ])
    except requests.exceptions.RequestException as e:
        # Fallback: Use simple linear estimation if API is not available
        estimated_pts = (inputs['FG'] * 2.2) + (inputs['AST'] * 0.5) + (inputs['TRB'] * 0.3) + (inputs['STL'] * 1.5) + (inputs['BLK'] * 1.2) - (inputs['TOV'] * 0.5)
        estimated_pts = max(0, estimated_pts)  # Ensure non-negative
        return html.Div([
            html.Div([
                html.Div("Estimated Points", style={'fontSize': '1.2rem', 'opacity': '0.9'}),
                html.Div(f"{estimated_pts:.1f}", className='prediction-value'),
                html.Div("points per game (estimated)", style={'fontSize': '1rem', 'opacity': '0.9'}),
                html.P("Note: API not available. Using estimation formula.", style={'fontSize': '0.9rem', 'opacity': '0.7', 'marginTop': '1rem'})
            ], className='prediction-result')
        ])

if __name__ == '__main__':
    app.run(debug=True, port=8050, host='127.0.0.1')
