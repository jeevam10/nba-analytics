"""
Advanced Feature Engineering for NBA Analytics
Creates advanced metrics like eFG%, TAR, PER, etc.
"""
import pandas as pd
import numpy as np


def calculate_efg(df):
    """
    Calculate Effective Field Goal Percentage (eFG%)
    eFG% = (FG + 0.5 * 3P) / FGA
    If FGA not available, estimate from FG and 3P%
    """
    if 'FGA' in df.columns:
        df['eFG%'] = (df['FG'] + 0.5 * df.get('3P', 0)) / df['FGA']
    elif 'FG' in df.columns and '3P%' in df.columns:
        # Estimate FGA from FG and 3P%
        estimated_fga = df['FG'] / (df['3P%'] / 100 + 0.01)  # Add small value to avoid division by zero
        df['eFG%'] = (df['FG'] + 0.5 * df.get('3P', 0)) / estimated_fga
    else:
        # Simple approximation
        df['eFG%'] = df.get('FG%', df.get('3P%', 0) / 100) * 1.1
    
    return df


def calculate_tar(df):
    """
    Calculate Turnover-to-Assist Ratio (TAR)
    Lower is better - indicates better ball handling
    """
    if 'AST' in df.columns and 'TOV' in df.columns:
        df['TAR'] = df['TOV'] / (df['AST'] + 1)  # Add 1 to avoid division by zero
    else:
        df['TAR'] = 0
    
    return df


def calculate_per(df):
    """
    Calculate Player Efficiency Rating (PER) - simplified version
    PER = (PTS + TRB + AST + STL + BLK - TOV - PF) / MP
    If MP (minutes played) not available, use a normalized version
    """
    if 'MP' in df.columns:
        df['PER'] = (
            df.get('PTS', 0) + 
            df.get('TRB', 0) + 
            df.get('AST', 0) + 
            df.get('STL', 0) + 
            df.get('BLK', 0) - 
            df.get('TOV', 0) - 
            df.get('PF', 0)
        ) / (df['MP'] + 1)
    else:
        # Normalized PER without minutes
        df['PER'] = (
            df.get('PTS', 0) * 1.0 + 
            df.get('TRB', 0) * 0.5 + 
            df.get('AST', 0) * 0.7 + 
            df.get('STL', 0) * 1.5 + 
            df.get('BLK', 0) * 1.2 - 
            df.get('TOV', 0) * 0.5 - 
            df.get('PF', 0) * 0.3
        )
    
    return df


def calculate_ts_percentage(df):
    """
    Calculate True Shooting Percentage
    TS% = PTS / (2 * (FGA + 0.44 * FTA))
    """
    if 'FGA' in df.columns and 'FTA' in df.columns:
        df['TS%'] = df.get('PTS', 0) / (2 * (df['FGA'] + 0.44 * df['FTA']) + 1)
    elif 'FG' in df.columns:
        # Estimate from FG
        estimated_fga = df['FG'] * 1.5  # Rough estimate
        estimated_fta = df.get('FT', 0) * 1.2
        df['TS%'] = df.get('PTS', 0) / (2 * (estimated_fga + 0.44 * estimated_fta) + 1)
    else:
        df['TS%'] = df.get('FT%', 0) / 100
    
    return df


def calculate_usage_rate(df):
    """
    Calculate Usage Rate (simplified)
    Usage Rate = (FGA + 0.44 * FTA + TOV) / (Team Possessions)
    Simplified version using individual stats
    """
    if 'FGA' in df.columns and 'FTA' in df.columns:
        df['USG%'] = (df['FGA'] + 0.44 * df['FTA'] + df.get('TOV', 0)) / 100
    else:
        # Estimate from available stats
        estimated_usage = (
            df.get('FG', 0) * 1.5 + 
            0.44 * df.get('FT', 0) * 1.2 + 
            df.get('TOV', 0)
        ) / 100
        df['USG%'] = estimated_usage
    
    return df


def add_rolling_averages(df, window=5):
    """
    Add rolling averages for key statistics
    """
    if 'Player' not in df.columns:
        return df
    
    rolling_cols = ['PTS', 'AST', 'TRB', 'STL', 'BLK', 'FG']
    rolling_cols = [col for col in rolling_cols if col in df.columns]
    
    df = df.sort_values(by=['Player', 'Date']) if 'Date' in df.columns else df
    
    for col in rolling_cols:
        df[f'{col}_rolling_{window}'] = df.groupby('Player')[col].transform(
            lambda x: x.rolling(window=window, min_periods=1).mean()
        )
    
    return df


def create_interaction_features(df):
    """
    Create interaction features between key statistics
    """
    if 'AST' in df.columns and 'TRB' in df.columns:
        df['AST_TRB'] = df['AST'] * df['TRB']
    
    if 'FG' in df.columns and 'AST' in df.columns:
        df['FG_AST'] = df['FG'] * df['AST']
    
    if 'STL' in df.columns and 'BLK' in df.columns:
        df['STL_BLK'] = df['STL'] * df['BLK']
    
    if 'PTS' in df.columns and 'TOV' in df.columns:
        df['PTS_TOV_ratio'] = df['PTS'] / (df['TOV'] + 1)
    
    return df


def engineer_all_features(df):
    """
    Apply all feature engineering functions
    """
    df = df.copy()
    
    # Calculate advanced metrics
    df = calculate_efg(df)
    df = calculate_tar(df)
    df = calculate_per(df)
    df = calculate_ts_percentage(df)
    df = calculate_usage_rate(df)
    
    # Add rolling averages if date column exists
    if 'Date' in df.columns:
        df = add_rolling_averages(df)
    
    # Create interaction features
    df = create_interaction_features(df)
    
    # Fill any NaN values with 0
    df = df.fillna(0)
    
    return df


def get_feature_list():
    """
    Get list of all engineered features
    """
    base_features = ['FG', 'AST', 'TRB', '3P%', 'FT%', 'STL', 'BLK', 'TOV', 'PF']
    advanced_features = ['eFG%', 'TAR', 'PER', 'TS%', 'USG%']
    interaction_features = ['AST_TRB', 'FG_AST', 'STL_BLK', 'PTS_TOV_ratio']
    
    return base_features + advanced_features + interaction_features

