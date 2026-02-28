"""
Monte Carlo DFS Fantasy Football Simulator
"""
import numpy as np
from typing import Dict, List, Tuple
from config import GameConfig, TeamConfig, PlayerConfig


class DFSSimulator:
    """
    Runs Monte Carlo simulations for fantasy football scoring.
    Includes basic correlation for QB-WR stacking and game script effects.
    """
    
    # Scoring settings (Half PPR)
    SCORING = {
        'pass_yd': 0.04,
        'pass_td': 4.0,
        'int': -1.0,
        'rush_yd': 0.1,
        'rush_td': 6.0,
        'rec': 0.5,
        'rec_yd': 0.1,
        'rec_td': 6.0,
    }
    
    def __init__(self, game_config: GameConfig):
        self.config = game_config
        
    def simulate_team_game(self, team_config: TeamConfig, n_sims: int) -> Dict:
        """
        Simulate team-level outcomes for n simulations.
        Returns arrays of team stats.
        """
        # Sample team points
        team_points = np.random.normal(
            team_config.implied_total_mean,
            team_config.implied_total_std,
            n_sims
        )
        team_points = np.maximum(team_points, 0)  # No negative scores
        
        # Sample total plays
        total_plays = np.random.normal(
            team_config.total_plays_mean,
            team_config.total_plays_std,
            n_sims
        )
        total_plays = np.maximum(total_plays, 40).astype(int)
        
        # Sample pass rate
        pass_rate = np.random.normal(
            team_config.pass_rate_mean,
            team_config.pass_rate_std,
            n_sims
        )
        pass_rate = np.clip(pass_rate, 0.35, 0.85)
        
        # Calculate pass/rush attempts
        pass_attempts = (total_plays * pass_rate).astype(int)
        rush_attempts = total_plays - pass_attempts
        
        # Sample TDs from team points (rough Poisson approximation)
        # Assume ~7 points per TD
        td_lambda = team_points / 7.0
        total_tds = np.random.poisson(td_lambda)
        
        # Split into pass/rush TDs
        pass_tds = np.random.binomial(total_tds, team_config.pass_td_rate)
        rush_tds = total_tds - pass_tds
        
        # Sample turnovers
        turnovers = np.random.binomial(1, team_config.turnover_probability, n_sims)
        
        return {
            'team_points': team_points,
            'total_plays': total_plays,
            'pass_attempts': pass_attempts,
            'rush_attempts': rush_attempts,
            'pass_tds': pass_tds,
            'rush_tds': rush_tds,
            'turnovers': turnovers,
            'pass_rate': pass_rate
        }
    
    def allocate_usage(self, 
                       players: List[PlayerConfig],
                       share_attr: str,
                       std_attr: str,
                       n_sims: int) -> np.ndarray:
        """
        Sample and normalize usage shares across players.
        Returns (n_sims, n_players) array of shares.
        """
        shares = []
        for player in players:
            mean = getattr(player, share_attr)
            std = getattr(player, std_attr)
            
            if mean == 0:  # Player not used in this role
                shares.append(np.zeros(n_sims))
            else:
                share = np.random.normal(mean, std, n_sims)
                share = np.maximum(share, 0)
                shares.append(share)
        
        shares = np.array(shares).T  # Shape: (n_sims, n_players)
        
        # Normalize so each simulation sums to 1
        row_sums = shares.sum(axis=1, keepdims=True)
        row_sums = np.where(row_sums == 0, 1, row_sums)  # Avoid division by zero
        shares = shares / row_sums
        
        return shares
    
    def simulate_player_stats(self,
                              team_config: TeamConfig,
                              team_stats: Dict,
                              n_sims: int) -> Dict[str, np.ndarray]:
        """
        Simulate individual player stats given team-level outcomes.
        Returns dict mapping player name to fantasy points array.
        """
        players = team_config.players
        player_results = {}
        
        # Get QB
        qb = next((p for p in players if p.position == 'QB'), None)
        
        # Allocate target shares (for pass catchers)
        pass_catchers = [p for p in players if p.position in ['WR', 'TE']]
        if pass_catchers:
            target_shares = self.allocate_usage(
                pass_catchers,
                'target_share_mean',
                'target_share_std',
                n_sims
            )
        
        # Allocate rush shares
        rushers = [p for p in players if p.position in ['RB', 'QB']]
        if rushers:
            rush_shares = self.allocate_usage(
                rushers,
                'rush_share_mean',
                'rush_share_std',
                n_sims
            )
        
        # Simulate pass catchers
        total_rec_tds = 0
        for i, player in enumerate(pass_catchers):
            # Targets
            targets = (team_stats['pass_attempts'] * target_shares[:, i]).astype(int)
            
            # Receptions (catch rate)
            catch_rate = np.random.normal(
                player.catch_rate_mean,
                player.catch_rate_std,
                n_sims
            )
            catch_rate = np.clip(catch_rate, 0.3, 1.0)
            receptions = np.random.binomial(targets, catch_rate)
            
            # Yards
            yds_per_target = np.random.normal(
                player.yards_per_target_mean,
                player.yards_per_target_std,
                n_sims
            )
            yds_per_target = np.maximum(yds_per_target, 2)
            rec_yards = (receptions * yds_per_target).astype(int)
            
            # TDs allocated by target share
            td_prob = target_shares[:, i]
            rec_tds = self._allocate_tds(team_stats['pass_tds'], td_prob, n_sims)
            total_rec_tds += rec_tds
            
            # Calculate fantasy points
            fpts = (
                receptions * self.SCORING['rec'] +
                rec_yards * self.SCORING['rec_yd'] +
                rec_tds * self.SCORING['rec_td']
            )
            
            player_results[player.name] = {
                'fpts': fpts,
                'receptions': receptions,
                'rec_yards': rec_yards,
                'rec_tds': rec_tds
            }
        
        # Simulate rushers
        for i, player in enumerate(rushers):
            # Rush attempts
            rush_att = (team_stats['rush_attempts'] * rush_shares[:, i]).astype(int)
            
            # Rush yards
            ypc = np.random.normal(
                player.yards_per_carry_mean,
                player.yards_per_carry_std,
                n_sims
            )
            ypc = np.maximum(ypc, 2)
            rush_yards = (rush_att * ypc).astype(int)
            
            # Rush TDs
            td_prob = rush_shares[:, i]
            rush_tds = self._allocate_tds(team_stats['rush_tds'], td_prob, n_sims)
            
            # Calculate fantasy points (add to existing if player also catches)
            rush_fpts = (
                rush_yards * self.SCORING['rush_yd'] +
                rush_tds * self.SCORING['rush_td']
            )
            
            if player.name in player_results:
                player_results[player.name]['fpts'] += rush_fpts
            else:
                player_results[player.name] = {'fpts': rush_fpts}
        
        # Simulate QB
        if qb:
            # QB passing yards (approximate from pass catchers)
            total_pass_yards = sum(
                player_results[p.name]['rec_yards']
                for p in pass_catchers
                if p.name in player_results
            )
            
            # QB gets credit for all receiving TDs
            qb_pass_tds = total_rec_tds
            
            # Interceptions
            ints = np.random.binomial(1, 0.02 * team_stats['pass_attempts'], n_sims)
            
            # QB fantasy points
            qb_fpts = (
                total_pass_yards * self.SCORING['pass_yd'] +
                qb_pass_tds * self.SCORING['pass_td'] +
                ints * self.SCORING['int']
            )
            
            # Add rushing if QB is also a rusher
            if qb.name in player_results:
                qb_fpts += player_results[qb.name]['fpts']
            
            player_results[qb.name] = {'fpts': qb_fpts}
        
        return player_results
    
    def _allocate_tds(self, total_tds: np.ndarray, prob: np.ndarray, n_sims: int) -> np.ndarray:
        """
        Allocate TDs to a player based on their probability weight.
        Uses binomial approximation for speed.
        """
        td_allocation = np.zeros(n_sims, dtype=int)
        
        for i in range(n_sims):
            if total_tds[i] > 0 and prob[i] > 0:
                # Sample TDs for this player
                td_allocation[i] = np.random.binomial(total_tds[i], prob[i])
        
        return td_allocation
    
    def apply_correlation(self,
                          team_results: Dict[str, np.ndarray],
                          team_config: TeamConfig) -> Dict[str, np.ndarray]:
        """
        Apply basic correlation effects:
        1. QB-WR stacking: boost QB when WR has ceiling game
        2. Game script: reduce pass rate if team is winning
        """
        qb = next((p for p in team_config.players if p.position == 'QB'), None)
        if not qb or qb.name not in team_results:
            return team_results
        
        qb_fpts = team_results[qb.name]['fpts'].copy()
        
        # Find WRs having ceiling games (top 10%)
        for player in team_config.players:
            if player.position == 'WR' and player.name in team_results:
                wr_fpts = team_results[player.name]['fpts']
                ceiling_threshold = np.percentile(wr_fpts, 90)
                ceiling_games = wr_fpts >= ceiling_threshold
                
                # Boost QB in these games
                boost = self.config.qb_wr_correlation_boost * wr_fpts[ceiling_games].mean()
                qb_fpts[ceiling_games] += boost
        
        team_results[qb.name]['fpts'] = qb_fpts
        return team_results
    
    def run_simulations(self, n_sims: int = 10000) -> Dict:
        """
        Run n Monte Carlo simulations and return aggregated results.
        """
        # Simulate both teams
        home_stats = self.simulate_team_game(self.config.home_team, n_sims)
        away_stats = self.simulate_team_game(self.config.away_team, n_sims)
        
        # Simulate player stats
        home_results = self.simulate_player_stats(
            self.config.home_team,
            home_stats,
            n_sims
        )
        away_results = self.simulate_player_stats(
            self.config.away_team,
            away_stats,
            n_sims
        )
        
        # Apply correlation
        home_results = self.apply_correlation(home_results, self.config.home_team)
        away_results = self.apply_correlation(away_results, self.config.away_team)
        
        # Combine results
        all_results = {**home_results, **away_results}
        
        # Calculate statistics
        output = {
            'n_simulations': n_sims,
            'players': {},
            'team_scores': {
                'home': self._calculate_stats(home_stats['team_points']),
                'away': self._calculate_stats(away_stats['team_points'])
            }
        }
        
        for player_name, stats in all_results.items():
            fpts = stats['fpts']
            output['players'][player_name] = self._calculate_stats(fpts)
        
        # Calculate QB-WR correlations
        output['correlations'] = self._calculate_correlations(all_results)
        
        return output
    
    def _calculate_stats(self, values: np.ndarray) -> Dict:
        """Calculate statistical summary of simulation results."""
        return {
            'mean': float(np.mean(values)),
            'median': float(np.median(values)),
            'std': float(np.std(values)),
            'p75': float(np.percentile(values, 75)),
            'p90': float(np.percentile(values, 90)),
            'p95': float(np.percentile(values, 95)),
            'min': float(np.min(values)),
            'max': float(np.max(values))
        }
    
    def _calculate_correlations(self, results: Dict) -> Dict:
        """Calculate correlation coefficients between QB and pass catchers."""
        correlations = {}
        
        # Find QBs
        qbs = [name for name in results.keys() if 'QB' in name or any(
            p.position == 'QB' and p.name == name 
            for team in [self.config.home_team, self.config.away_team]
            for p in team.players
        )]
        
        for qb_name in qbs:
            qb_fpts = results[qb_name]['fpts']
            
            for player_name, stats in results.items():
                if player_name != qb_name and 'fpts' in stats:
                    player_fpts = stats['fpts']
                    corr = float(np.corrcoef(qb_fpts, player_fpts)[0, 1])
                    correlations[f'{qb_name}__{player_name}'] = corr
        
        return correlations
