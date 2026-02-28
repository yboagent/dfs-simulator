"""
Configuration classes for DFS Fantasy Football Simulator MVP
"""
from dataclasses import dataclass
from typing import List


@dataclass
class PlayerConfig:
    """Individual player configuration"""
    name: str
    position: str  # QB, RB, WR, TE
    
    # Usage distribution parameters (mean, std)
    target_share_mean: float = 0.0
    target_share_std: float = 0.0
    rush_share_mean: float = 0.0
    rush_share_std: float = 0.0
    
    # Efficiency parameters
    yards_per_target_mean: float = 7.0
    yards_per_target_std: float = 2.0
    catch_rate_mean: float = 0.65
    catch_rate_std: float = 0.05
    yards_per_carry_mean: float = 4.5
    yards_per_carry_std: float = 1.5


@dataclass
class TeamConfig:
    """Team-level configuration"""
    name: str
    
    # Vegas implied total
    implied_total_mean: float
    implied_total_std: float = 6.0
    
    # Play volume
    total_plays_mean: float = 65.0
    total_plays_std: float = 5.0
    
    # Pass rate
    pass_rate_mean: float = 0.60
    pass_rate_std: float = 0.05
    
    # Touchdown parameters
    pass_td_rate: float = 0.60  # % of TDs that are passing
    
    # Turnover probability
    turnover_probability: float = 0.15
    
    # Players
    players: List[PlayerConfig] = None
    
    def __post_init__(self):
        if self.players is None:
            self.players = []


@dataclass
class GameConfig:
    """Game-level configuration"""
    home_team: TeamConfig
    away_team: TeamConfig
    
    # Correlation parameters
    qb_wr_correlation_boost: float = 0.3  # Boost QB when WR has ceiling game
    game_script_sensitivity: float = 0.1  # How much leading affects pass rate
