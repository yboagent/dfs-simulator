"""
DFS Fantasy Football Simulator - MVP Entry Point

Configure a sample game and run 10,000 simulations.
"""
import json
from config import GameConfig, TeamConfig, PlayerConfig
from simulator import DFSSimulator


def create_sample_game() -> GameConfig:
    """
    Create a sample NFL game configuration.
    Example: Chiefs vs Bills
    """
    
    # Kansas City Chiefs
    chiefs_qb = PlayerConfig(
        name='Patrick Mahomes',
        position='QB',
        rush_share_mean=0.05,
        rush_share_std=0.02,
        yards_per_carry_mean=4.0,
        yards_per_carry_std=2.0
    )
    
    chiefs_rb = PlayerConfig(
        name='Isiah Pacheco',
        position='RB',
        rush_share_mean=0.65,
        rush_share_std=0.10,
        yards_per_carry_mean=4.3,
        yards_per_carry_std=1.5,
        target_share_mean=0.08,
        target_share_std=0.03,
        catch_rate_mean=0.75,
        catch_rate_std=0.08,
        yards_per_target_mean=6.0,
        yards_per_target_std=2.0
    )
    
    chiefs_wr1 = PlayerConfig(
        name='Tyreek Hill',
        position='WR',
        target_share_mean=0.28,
        target_share_std=0.05,
        catch_rate_mean=0.68,
        catch_rate_std=0.06,
        yards_per_target_mean=9.5,
        yards_per_target_std=3.0
    )
    
    chiefs_wr2 = PlayerConfig(
        name='Travis Kelce',
        position='TE',
        target_share_mean=0.25,
        target_share_std=0.05,
        catch_rate_mean=0.72,
        catch_rate_std=0.05,
        yards_per_target_mean=8.5,
        yards_per_target_std=2.5
    )
    
    chiefs_wr3 = PlayerConfig(
        name='Marquez Valdes-Scantling',
        position='WR',
        target_share_mean=0.15,
        target_share_std=0.05,
        catch_rate_mean=0.60,
        catch_rate_std=0.08,
        yards_per_target_mean=12.0,
        yards_per_target_std=4.0
    )
    
    chiefs = TeamConfig(
        name='Kansas City Chiefs',
        implied_total_mean=28.5,
        implied_total_std=6.0,
        total_plays_mean=68.0,
        total_plays_std=5.0,
        pass_rate_mean=0.62,
        pass_rate_std=0.06,
        pass_td_rate=0.65,
        players=[chiefs_qb, chiefs_rb, chiefs_wr1, chiefs_wr2, chiefs_wr3]
    )
    
    # Buffalo Bills
    bills_qb = PlayerConfig(
        name='Josh Allen',
        position='QB',
        rush_share_mean=0.12,
        rush_share_std=0.04,
        yards_per_carry_mean=5.5,
        yards_per_carry_std=2.0
    )
    
    bills_rb = PlayerConfig(
        name='James Cook',
        position='RB',
        rush_share_mean=0.55,
        rush_share_std=0.10,
        yards_per_carry_mean=4.8,
        yards_per_carry_std=1.5,
        target_share_mean=0.12,
        target_share_std=0.04,
        catch_rate_mean=0.78,
        catch_rate_std=0.07,
        yards_per_target_mean=7.0,
        yards_per_target_std=2.5
    )
    
    bills_wr1 = PlayerConfig(
        name='Stefon Diggs',
        position='WR',
        target_share_mean=0.26,
        target_share_std=0.05,
        catch_rate_mean=0.70,
        catch_rate_std=0.06,
        yards_per_target_mean=9.0,
        yards_per_target_std=2.5
    )
    
    bills_wr2 = PlayerConfig(
        name='Gabe Davis',
        position='WR',
        target_share_mean=0.18,
        target_share_std=0.05,
        catch_rate_mean=0.62,
        catch_rate_std=0.08,
        yards_per_target_mean=11.0,
        yards_per_target_std=3.5
    )
    
    bills_te = PlayerConfig(
        name='Dawson Knox',
        position='TE',
        target_share_mean=0.14,
        target_share_std=0.04,
        catch_rate_mean=0.68,
        catch_rate_std=0.07,
        yards_per_target_mean=7.5,
        yards_per_target_std=2.0
    )
    
    bills = TeamConfig(
        name='Buffalo Bills',
        implied_total_mean=26.5,
        implied_total_std=6.0,
        total_plays_mean=66.0,
        total_plays_std=5.0,
        pass_rate_mean=0.64,
        pass_rate_std=0.06,
        pass_td_rate=0.62,
        players=[bills_qb, bills_rb, bills_wr1, bills_wr2, bills_te]
    )
    
    return GameConfig(
        home_team=chiefs,
        away_team=bills,
        qb_wr_correlation_boost=0.3,
        game_script_sensitivity=0.1
    )


def main():
    """Run the simulation and output results."""
    print("🏈 DFS Fantasy Football Simulator - MVP")
    print("=" * 60)
    
    # Create game configuration
    game = create_sample_game()
    
    print(f"\n🎮 Simulating: {game.home_team.name} vs {game.away_team.name}")
    print(f"Running 10,000 Monte Carlo simulations...\n")
    
    # Initialize simulator
    simulator = DFSSimulator(game)
    
    # Run simulations
    results = simulator.run_simulations(n_sims=10000)
    
    # Print summary
    print("📊 RESULTS")
    print("=" * 60)
    
    print("\n🏟️  TEAM SCORES")
    for team_name, stats in results['team_scores'].items():
        print(f"\n{team_name.upper()}:")
        print(f"  Mean: {stats['mean']:.1f}")
        print(f"  Median: {stats['median']:.1f}")
        print(f"  P75: {stats['p75']:.1f} | P90: {stats['p90']:.1f} | P95: {stats['p95']:.1f}")
    
    print("\n\n👤 PLAYER FANTASY POINTS")
    for player_name, stats in sorted(results['players'].items(), 
                                      key=lambda x: x[1]['mean'], 
                                      reverse=True):
        print(f"\n{player_name}:")
        print(f"  Mean: {stats['mean']:.2f}")
        print(f"  Median: {stats['median']:.2f}")
        print(f"  Std: {stats['std']:.2f}")
        print(f"  P75: {stats['p75']:.2f} | P90: {stats['p90']:.2f} | P95: {stats['p95']:.2f}")
    
    print("\n\n🔗 QB-PLAYER CORRELATIONS (Top 10)")
    correlations = sorted(results['correlations'].items(), 
                         key=lambda x: abs(x[1]), 
                         reverse=True)[:10]
    for pair, corr in correlations:
        print(f"  {pair.replace('__', ' ↔ ')}: {corr:.3f}")
    
    # Save to JSON
    output_file = 'simulation_results.json'
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n\n💾 Full results saved to: {output_file}")
    print("=" * 60)


if __name__ == '__main__':
    main()
