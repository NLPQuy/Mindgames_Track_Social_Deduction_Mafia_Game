
"""
Game state definitions and type definitions for SecretMafia game
"""

from typing import Dict, List, Optional, TypedDict, Any

class GameState(TypedDict):
    """Enhanced game state for SecretMafia with multi-agent architecture"""
    observation: str
    role: Optional[str]
    team: Optional[str]
    phase: Optional[str]
    player_id: Optional[int]
    alive_players: List[int]
    day_number: int
    suspected_mafia: List[int]
    trusted_players: List[int]
    investigation_results: Dict[int, str]
    game_history: List[str]
    vote_history: List[Dict]
    mafia_teammates: List[int]
    action: str
    context: str
    
    # New fields for multi-agent architecture
    strategic_analysis: Dict[str, Any]
    tactical_plan: Dict[str, Any]
    utterance_count: int
    detective_mentions: int
    mafia_strategy: str  # "swindle" or "stealth"
    speaking_priority: str  # "high", "medium", "low"
    response_style: str  # "aggressive", "cautious", "analytical"
