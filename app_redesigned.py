import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import dash
from dash import dcc, html, dash_table
from dash.dependencies import Input, Output, State
import requests
import json
import numpy as np

# Initialize the Dash app
external_stylesheets = [
    'https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;500;700;900&display=swap',
    {
        'href': 'https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css',
        'rel': 'stylesheet'
    }
]

app = dash.Dash(__name__, external_stylesheets=external_stylesheets)
app.title = "NBA Analytics Dashboard"

# Load the dataset
file_path = 'regular.csv'
try:
    df = pd.read_csv(file_path, delimiter=';')
except UnicodeDecodeError:
    df = pd.read_csv(file_path, delimiter=';', encoding='ISO-8859-1')

df.columns = df.columns.str.strip()

# Calculate advanced metrics if not present
def calculate_advanced_metrics(df):
    """Calculate modern NBA advanced metrics"""
    df = df.copy()
    
    # True Shooting Percentage
    if 'FGA' in df.columns and 'FTA' in df.columns and 'PTS' in df.columns:
        df['TS%'] = df['PTS'] / (2 * (df['FGA'] + 0.44 * df['FTA']) + 0.001) * 100
    elif 'FG%' in df.columns:
        df['TS%'] = df['FG%'] * 100
    
    # Effective Field Goal Percentage (if not present)
    if 'eFG%' not in df.columns and 'FG%' in df.columns:
        if '3P' in df.columns and 'FGA' in df.columns:
            df['eFG%'] = ((df['FG'] + 0.5 * df['3P']) / (df['FGA'] + 0.001)) * 100
        else:
            df['eFG%'] = df['FG%'] * 100
    
    # Usage Rate (simplified)
    if 'FGA' in df.columns and 'FTA' in df.columns and 'TOV' in df.columns:
        df['USG%'] = ((df['FGA'] + 0.44 * df['FTA'] + df['TOV']) / 100) * 100
    
    # Player Efficiency Rating (simplified)
    if all(col in df.columns for col in ['PTS', 'TRB', 'AST', 'STL', 'BLK', 'TOV', 'PF']):
        df['PER'] = (df['PTS'] + df['TRB'] + df['AST'] + df['STL'] + df['BLK'] - df['TOV'] - df['PF']) / 10
    
    # Assist to Turnover Ratio
    if 'AST' in df.columns and 'TOV' in df.columns:
        df['AST/TO'] = df['AST'] / (df['TOV'] + 0.001)
    
    return df

df = calculate_advanced_metrics(df)

unique_players = sorted(df['Player'].unique().tolist()) if 'Player' in df.columns else []

# API endpoints
API_BASE_URL = "http://127.0.0.1:5000"
API_PREDICT_URL = f"{API_BASE_URL}/predict"

# Helper function to format percentages
def format_percentage(value, is_percentage=True):
    """Format value as percentage"""
    if pd.isna(value):
        return "N/A"
    if is_percentage:
        # If value is already a decimal (0.481), convert to percentage
        if value < 1:
            return f"{value * 100:.1f}%"
        else:
            return f"{value:.1f}%"
    return f"{value:.1f}"

# Helper function to format regular stats
def format_stat(value, decimals=1):
    """Format regular stat"""
    if pd.isna(value):
        return "N/A"
    return f"{value:.{decimals}f}"

# NBA-themed CSS
app.index_string = '''
<!DOCTYPE html>
<html>
    <head>
        {%metas%}
        <title>{%title%}</title>
        {%favicon%}
        {%css%}
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body {
                font-family: 'Roboto', sans-serif;
                background: #1a1a2e;
                color: #eee;
                min-height: 100vh;
            }
            .navbar {
                background: linear-gradient(135deg, #c8102e 0%, #1d428a 100%);
                padding: 1.5rem 2rem;
                box-shadow: 0 4px 20px rgba(0,0,0,0.3);
                margin-bottom: 2rem;
            }
            .navbar-title {
                font-size: 2rem;
                font-weight: 900;
                color: white;
                text-transform: uppercase;
                letter-spacing: 2px;
            }
            .main-container {
                max-width: 1600px;
                margin: 0 auto;
                padding: 0 2rem;
            }
            .card {
                background: #16213e;
                border-radius: 12px;
                padding: 2rem;
                margin-bottom: 2rem;
                box-shadow: 0 8px 32px rgba(0,0,0,0.4);
                border: 1px solid #0f3460;
            }
            .card-header {
                font-size: 1.5rem;
                font-weight: 700;
                color: #ff6b35;
                margin-bottom: 1.5rem;
                text-transform: uppercase;
                letter-spacing: 1px;
            }
            .stat-grid {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 1rem;
                margin: 1rem 0;
            }
            .stat-box {
                background: linear-gradient(135deg, #0f3460 0%, #16213e 100%);
                padding: 1.5rem;
                border-radius: 8px;
                border-left: 4px solid #ff6b35;
            }
            .stat-label {
                font-size: 0.85rem;
                color: #aaa;
                text-transform: uppercase;
                letter-spacing: 1px;
                margin-bottom: 0.5rem;
            }
            .stat-value {
                font-size: 2rem;
                font-weight: 700;
                color: #fff;
            }
            .stat-subvalue {
                font-size: 1.2rem;
                color: #ff6b35;
                font-weight: 600;
            }
            .player-header {
                background: linear-gradient(135deg, #c8102e 0%, #1d428a 100%);
                padding: 2rem;
                border-radius: 12px;
                margin-bottom: 2rem;
                text-align: center;
            }
            .player-name {
                font-size: 2.5rem;
                font-weight: 900;
                color: white;
                margin-bottom: 0.5rem;
            }
            .player-info {
                color: rgba(255,255,255,0.9);
                font-size: 1.1rem;
            }
            .input-group {
                margin-bottom: 1.5rem;
            }
            .input-label {
                display: block;
                margin-bottom: 0.5rem;
                font-weight: 500;
                color: #ff6b35;
                text-transform: uppercase;
                font-size: 0.9rem;
            }
            .tabs-container {
                background: #16213e;
                border-radius: 12px;
                padding: 1rem;
                margin-bottom: 2rem;
            }
            .comparison-grid {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 2rem;
            }
            .prediction-result {
                background: linear-gradient(135deg, #1d428a 0%, #c8102e 100%);
                padding: 2rem;
                border-radius: 12px;
                text-align: center;
                margin-top: 2rem;
            }
            .prediction-value {
                font-size: 4rem;
                font-weight: 900;
                color: white;
                margin: 1rem 0;
            }
            @media (max-width: 768px) {
                .comparison-grid { grid-template-columns: 1fr; }
                .stat-grid { grid-template-columns: 1fr; }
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
    html.Div([
        html.Div([
            html.H1([
                html.I(className="fas fa-basketball-ball", style={'marginRight': '15px'}),
                "NBA Analytics Dashboard"
            ], className='navbar-title'),
            html.P("Advanced Performance Analysis & Prediction System", style={
                'color': 'rgba(255,255,255,0.9)',
                'fontSize': '1rem',
                'marginTop': '0.5rem'
            })
        ])
    ], className='navbar'),
    
    html.Div([
        dcc.Tabs(id="main-tabs", value='player-analysis', children=[
            dcc.Tab(label='🏀 Player Analysis', value='player-analysis', style={'fontWeight': 600, 'color': '#ff6b35'}),
            dcc.Tab(label='⚖️ Compare Players', value='comparison', style={'fontWeight': 600, 'color': '#ff6b35'}),
            dcc.Tab(label='🔮 AI Prediction', value='prediction', style={'fontWeight': 600, 'color': '#ff6b35'}),
            dcc.Tab(label='📊 Advanced Stats', value='advanced', style={'fontWeight': 600, 'color': '#ff6b35'}),
        ], colors={
            "border": "#0f3460",
            "primary": "#ff6b35",
            "background": "#16213e"
        }),
        
        html.Div(id='tab-content', style={'marginTop': '2rem'})
    ], className='main-container')
])

# Player Analysis Tab
def create_player_analysis_tab():
    return html.Div([
        html.Div([
            html.H3([html.I(className="fas fa-user"), " Player Search & Analysis"], className='card-header'),
            html.Div([
                html.Label("Search Player:", className='input-label'),
                dcc.Dropdown(
                    id='player-select',
                    options=[{'label': player, 'value': player} for player in unique_players],
                    placeholder="Type to search for a player...",
                    style={'width': '100%', 'backgroundColor': '#0f3460', 'color': '#fff'}
                )
            ], className='input-group'),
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
                        style={'width': '100%', 'backgroundColor': '#0f3460'}
                    )
                ], className='input-group', style={'flex': '1', 'marginRight': '1rem'}),
                html.Div([
                    html.Label("Player 2:", className='input-label'),
                    dcc.Dropdown(
                        id='player2-select',
                        options=[{'label': player, 'value': player} for player in unique_players],
                        placeholder="Select second player...",
                        style={'width': '100%', 'backgroundColor': '#0f3460'}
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
            html.P("Enter player statistics to predict points per game", 
                   style={'color': '#aaa', 'marginBottom': '2rem'}),
            html.Div([
                html.Div([
                    html.Label("Field Goals Made (FG):", className='input-label'),
                    dcc.Input(id='pred-fg', type='number', placeholder='e.g., 10', 
                             style={'width': '100%', 'padding': '0.75rem', 'backgroundColor': '#0f3460', 'color': '#fff', 'border': '1px solid #1d428a', 'borderRadius': '6px'})
                ], className='input-group', style={'flex': '1', 'marginRight': '1rem'}),
                html.Div([
                    html.Label("Assists (AST):", className='input-label'),
                    dcc.Input(id='pred-ast', type='number', placeholder='e.g., 5',
                             style={'width': '100%', 'padding': '0.75rem', 'backgroundColor': '#0f3460', 'color': '#fff', 'border': '1px solid #1d428a', 'borderRadius': '6px'})
                ], className='input-group', style={'flex': '1', 'marginRight': '1rem'}),
                html.Div([
                    html.Label("Total Rebounds (TRB):", className='input-label'),
                    dcc.Input(id='pred-trb', type='number', placeholder='e.g., 8',
                             style={'width': '100%', 'padding': '0.75rem', 'backgroundColor': '#0f3460', 'color': '#fff', 'border': '1px solid #1d428a', 'borderRadius': '6px'})
                ], className='input-group', style={'flex': '1'})
            ], style={'display': 'flex', 'gap': '1rem', 'marginBottom': '1rem'}),
            html.Div([
                html.Div([
                    html.Label("3-Point % (enter as decimal, e.g., 0.35 for 35%):", className='input-label'),
                    dcc.Input(id='pred-3p', type='number', placeholder='0.35', step='0.01', min=0, max=1,
                             style={'width': '100%', 'padding': '0.75rem', 'backgroundColor': '#0f3460', 'color': '#fff', 'border': '1px solid #1d428a', 'borderRadius': '6px'})
                ], className='input-group', style={'flex': '1', 'marginRight': '1rem'}),
                html.Div([
                    html.Label("Free Throw % (enter as decimal, e.g., 0.85 for 85%):", className='input-label'),
                    dcc.Input(id='pred-ft', type='number', placeholder='0.85', step='0.01', min=0, max=1,
                             style={'width': '100%', 'padding': '0.75rem', 'backgroundColor': '#0f3460', 'color': '#fff', 'border': '1px solid #1d428a', 'borderRadius': '6px'})
                ], className='input-group', style={'flex': '1', 'marginRight': '1rem'}),
                html.Div([
                    html.Label("Steals (STL):", className='input-label'),
                    dcc.Input(id='pred-stl', type='number', placeholder='e.g., 2',
                             style={'width': '100%', 'padding': '0.75rem', 'backgroundColor': '#0f3460', 'color': '#fff', 'border': '1px solid #1d428a', 'borderRadius': '6px'})
                ], className='input-group', style={'flex': '1'})
            ], style={'display': 'flex', 'gap': '1rem', 'marginBottom': '1rem'}),
            html.Div([
                html.Div([
                    html.Label("Blocks (BLK):", className='input-label'),
                    dcc.Input(id='pred-blk', type='number', placeholder='e.g., 1',
                             style={'width': '100%', 'padding': '0.75rem', 'backgroundColor': '#0f3460', 'color': '#fff', 'border': '1px solid #1d428a', 'borderRadius': '6px'})
                ], className='input-group', style={'flex': '1', 'marginRight': '1rem'}),
                html.Div([
                    html.Label("Turnovers (TOV):", className='input-label'),
                    dcc.Input(id='pred-tov', type='number', placeholder='e.g., 3',
                             style={'width': '100%', 'padding': '0.75rem', 'backgroundColor': '#0f3460', 'color': '#fff', 'border': '1px solid #1d428a', 'borderRadius': '6px'})
                ], className='input-group', style={'flex': '1', 'marginRight': '1rem'}),
                html.Div([
                    html.Label("Personal Fouls (PF):", className='input-label'),
                    dcc.Input(id='pred-pf', type='number', placeholder='e.g., 2',
                             style={'width': '100%', 'padding': '0.75rem', 'backgroundColor': '#0f3460', 'color': '#fff', 'border': '1px solid #1d428a', 'borderRadius': '6px'})
                ], className='input-group', style={'flex': '1'})
            ], style={'display': 'flex', 'gap': '1rem', 'marginBottom': '2rem'}),
            html.Button(
                [html.I(className="fas fa-crystal-ball"), " Predict Points"],
                id='predict-button',
                n_clicks=0,
                style={
                    'background': 'linear-gradient(135deg, #c8102e 0%, #1d428a 100%)',
                    'color': 'white',
                    'border': 'none',
                    'padding': '1.5rem 3rem',
                    'borderRadius': '8px',
                    'fontSize': '1.2rem',
                    'fontWeight': '700',
                    'cursor': 'pointer',
                    'width': '100%',
                    'textTransform': 'uppercase',
                    'letterSpacing': '1px'
                }
            ),
            html.Div(id='prediction-result', style={'marginTop': '2rem'})
        ], className='card')
    ])

# Advanced Stats Tab
def create_advanced_tab():
    # Top players by various advanced metrics
    top_pts = df.nlargest(10, 'PTS') if 'PTS' in df.columns else df.head(10)
    
    fig_top_pts = px.bar(
        top_pts, 
        x='Player', 
        y='PTS',
        title='Top 10 Scorers',
        color='PTS',
        color_continuous_scale='Reds',
        labels={'PTS': 'Points Per Game', 'Player': 'Player'}
    )
    fig_top_pts.update_layout(
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='#16213e',
        font=dict(color='#fff', family='Roboto'),
        title_font_size=20,
        title_font_color='#ff6b35'
    )
    
    return html.Div([
        html.Div([
            html.H3([html.I(className="fas fa-chart-bar"), " Top Performers"], className='card-header'),
            dcc.Graph(figure=fig_top_pts, style={'height': '500px'})
        ], className='card')
    ])

# Tab content callback
@app.callback(
    Output('tab-content', 'children'),
    Input('main-tabs', 'value')
)
def render_content(tab):
    if tab == 'player-analysis':
        return create_player_analysis_tab()
    elif tab == 'comparison':
        return create_comparison_tab()
    elif tab == 'prediction':
        return create_prediction_tab()
    elif tab == 'advanced':
        return create_advanced_tab()
    return html.Div("Select a tab")

# Player details callback with proper formatting
@app.callback(
    Output('player-details', 'children'),
    Input('player-select', 'value')
)
def update_player_details(player_name):
    if not player_name:
        return html.Div("Select a player to view detailed statistics", 
                       style={'textAlign': 'center', 'color': '#aaa', 'padding': '3rem', 'fontSize': '1.2rem'})
    
    player_data = df[df['Player'].str.contains(player_name, case=False, na=False)]
    if player_data.empty:
        return html.Div(f"No data found for '{player_name}'", 
                       style={'textAlign': 'center', 'color': '#c8102e', 'padding': '2rem'})
    
    player_data = player_data.iloc[0]
    
    # Player header
    player_header = html.Div([
        html.Div(player_data.get('Player', 'Unknown'), className='player-name'),
        html.Div([
            f"Position: {player_data.get('Pos', 'N/A')} | ",
            f"Team: {player_data.get('Tm', 'N/A')} | ",
            f"Age: {player_data.get('Age', 'N/A')} | ",
            f"Games: {player_data.get('G', 'N/A')}"
        ], className='player-info')
    ], className='player-header')
    
    # Main stats grid
    main_stats = [
        ('PTS', 'Points', False),
        ('AST', 'Assists', False),
        ('TRB', 'Rebounds', False),
        ('STL', 'Steals', False),
        ('BLK', 'Blocks', False),
        ('TOV', 'Turnovers', False),
    ]
    
    main_stats_html = []
    for stat_key, stat_label, is_pct in main_stats:
        if stat_key in player_data:
            value = player_data[stat_key]
            main_stats_html.append(
                html.Div([
                    html.Div(stat_label, className='stat-label'),
                    html.Div(format_stat(value), className='stat-value')
                ], className='stat-box')
            )
    
    # Shooting percentages
    shooting_stats = [
        ('FG%', 'Field Goal %', True),
        ('3P%', '3-Point %', True),
        ('FT%', 'Free Throw %', True),
        ('eFG%', 'Effective FG %', True),
        ('TS%', 'True Shooting %', True),
    ]
    
    shooting_html = []
    for stat_key, stat_label, is_pct in shooting_stats:
        if stat_key in player_data:
            value = player_data[stat_key]
            shooting_html.append(
                html.Div([
                    html.Div(stat_label, className='stat-label'),
                    html.Div(format_percentage(value, is_pct), className='stat-value')
                ], className='stat-box')
            )
    
    # Advanced metrics
    advanced_stats = [
        ('PER', 'Player Efficiency', False),
        ('USG%', 'Usage Rate', True),
        ('AST/TO', 'Assist/Turnover', False),
    ]
    
    advanced_html = []
    for stat_key, stat_label, is_pct in advanced_stats:
        if stat_key in player_data:
            value = player_data[stat_key]
            if not pd.isna(value):
                advanced_html.append(
                    html.Div([
                        html.Div(stat_label, className='stat-label'),
                        html.Div(format_percentage(value, is_pct) if is_pct else format_stat(value), 
                                className='stat-value')
                    ], className='stat-box')
                )
    
    # Radar chart
    categories = ['PTS', 'AST', 'TRB', 'STL', 'BLK']
    categories = [cat for cat in categories if cat in df.columns and cat in player_data]
    values = [player_data[cat] for cat in categories]
    
    max_values = [df[cat].max() for cat in categories]
    normalized_values = [(v/max_v)*100 if max_v > 0 else 0 for v, max_v in zip(values, max_values)]
    
    fig_radar = go.Figure()
    fig_radar.add_trace(go.Scatterpolar(
        r=normalized_values,
        theta=categories,
        fill='toself',
        name=player_name,
        line_color='#ff6b35'
    ))
    fig_radar.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=True,
        title=f'Performance Profile - {player_name}',
        plot_bgcolor='rgba(0,0,0,0)',
        paper_bgcolor='#16213e',
        font=dict(color='#fff', family='Roboto'),
        title_font_color='#ff6b35'
    )
    
    return html.Div([
        player_header,
        html.Div([
            html.H3([html.I(className="fas fa-chart-line"), " Main Statistics"], className='card-header'),
            html.Div(main_stats_html, className='stat-grid')
        ], className='card'),
        html.Div([
            html.H3([html.I(className="fas fa-bullseye"), " Shooting Percentages"], className='card-header'),
            html.Div(shooting_html, className='stat-grid')
        ], className='card'),
        html.Div([
            html.H3([html.I(className="fas fa-star"), " Advanced Metrics"], className='card-header'),
            html.Div(advanced_html, className='stat-grid')
        ], className='card'),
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
        return html.Div("Select both players to compare", 
                       style={'textAlign': 'center', 'color': '#aaa', 'padding': '2rem'})
    
    if player1 == player2:
        return html.Div("Please select two different players", 
                       style={'textAlign': 'center', 'color': '#c8102e', 'padding': '2rem'})
    
    p1_data = df[df['Player'].str.contains(player1, case=False, na=False)]
    p2_data = df[df['Player'].str.contains(player2, case=False, na=False)]
    
    if p1_data.empty or p2_data.empty:
        return html.Div("One or both players not found", 
                       style={'textAlign': 'center', 'color': '#c8102e', 'padding': '2rem'})
    
    p1_data = p1_data.iloc[0]
    p2_data = p2_data.iloc[0]
    
    # Comparison stats
    comparison_stats = [
        ('PTS', 'Points', False),
        ('AST', 'Assists', False),
        ('TRB', 'Rebounds', False),
        ('FG%', 'FG%', True),
        ('3P%', '3P%', True),
        ('FT%', 'FT%', True),
        ('STL', 'Steals', False),
        ('BLK', 'Blocks', False),
    ]
    
    comparison_data = []
    for stat_key, stat_label, is_pct in comparison_stats:
        if stat_key in p1_data and stat_key in p2_data:
            p1_val = p1_data[stat_key]
            p2_val = p2_data[stat_key]
            diff = p1_val - p2_val
            
            comparison_data.append({
                'Statistic': stat_label,
                player1: format_percentage(p1_val, is_pct) if is_pct else format_stat(p1_val),
                player2: format_percentage(p2_val, is_pct) if is_pct else format_stat(p2_val),
                'Difference': f"{diff:+.2f}" if not is_pct else f"{diff*100:+.1f}%"
            })
    
    comparison_table = dash_table.DataTable(
        data=comparison_data,
        columns=[{'name': col, 'id': col} for col in ['Statistic', player1, player2, 'Difference']],
        style_cell={
            'textAlign': 'center',
            'padding': '12px',
            'fontFamily': 'Roboto',
            'backgroundColor': '#0f3460',
            'color': '#fff',
            'border': '1px solid #1d428a'
        },
        style_header={
            'backgroundColor': '#c8102e',
            'color': 'white',
            'fontWeight': 'bold',
            'textTransform': 'uppercase'
        },
        style_data_conditional=[
            {
                'if': {'filter_query': '{Difference} < 0'},
                'backgroundColor': '#4a1a1a',
            },
            {
                'if': {'filter_query': '{Difference} > 0'},
                'backgroundColor': '#1a4a1a',
            }
        ]
    )
    
    return html.Div([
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
    
    # Convert percentages to the format expected by model (0-100 scale if needed)
    inputs = {
        'FG': fg or 0,
        'AST': ast or 0,
        'TRB': trb or 0,
        '3P%': (p3 or 0) * 100 if p3 and p3 < 1 else (p3 or 0),  # Convert decimal to percentage
        'FT%': (ft or 0) * 100 if ft and ft < 1 else (ft or 0),
        'STL': stl or 0,
        'BLK': blk or 0,
        'TOV': tov or 0,
        'PF': pf or 0
    }
    
    try:
        response = requests.post(API_PREDICT_URL, json=inputs, timeout=5)
        if response.status_code == 200:
            result = response.json()
            prediction = result.get('prediction', 0)
            model_used = result.get('model_used', 'unknown')
            
            if isinstance(prediction, list):
                prediction = prediction[0] if len(prediction) > 0 else 0
            
            return html.Div([
                html.Div([
                    html.Div("PREDICTED POINTS", style={'fontSize': '1.2rem', 'opacity': '0.9', 'textTransform': 'uppercase', 'letterSpacing': '2px'}),
                    html.Div(f"{float(prediction):.1f}", className='prediction-value'),
                    html.Div("points per game", style={'fontSize': '1rem', 'opacity': '0.9', 'textTransform': 'uppercase'}),
                    html.Div(f"Model: {model_used}", style={'fontSize': '0.9rem', 'opacity': '0.7', 'marginTop': '1rem'})
                ], className='prediction-result')
            ])
        else:
            error_msg = response.json().get('error', 'Unknown error')
            return html.Div([
                html.Div([
                    html.I(className="fas fa-exclamation-triangle", style={'fontSize': '2rem', 'marginBottom': '1rem'}),
                    html.P(f"API Error: {error_msg}", style={'fontSize': '1.1rem'})
                ], style={'textAlign': 'center', 'color': '#c8102e', 'padding': '2rem'})
            ])
    except requests.exceptions.RequestException:
        estimated_pts = (inputs['FG'] * 2.2) + (inputs['AST'] * 0.5) + (inputs['TRB'] * 0.3) + (inputs['STL'] * 1.5) + (inputs['BLK'] * 1.2) - (inputs['TOV'] * 0.5)
        estimated_pts = max(0, estimated_pts)
        return html.Div([
            html.Div([
                html.Div("ESTIMATED POINTS", style={'fontSize': '1.2rem', 'opacity': '0.9', 'textTransform': 'uppercase'}),
                html.Div(f"{estimated_pts:.1f}", className='prediction-value'),
                html.Div("points per game (estimated)", style={'fontSize': '1rem', 'opacity': '0.9'}),
                html.P("Note: API not available. Using estimation formula.", style={'fontSize': '0.9rem', 'opacity': '0.7', 'marginTop': '1rem'})
            ], className='prediction-result')
        ])

if __name__ == '__main__':
    app.run(debug=True, port=8050, host='127.0.0.1')


