"""
Strategic thinking agent that analyzes game state and develops plans
"""

import logging
import os
from typing import Dict, List, Any

from langchain_core.messages import SystemMessage, HumanMessage

try:
    # Try relative import first (when used as package)
    from .api_client import RobustAPIClient
    from .game_state import GameState
except ImportError:
    # Fall back to absolute import (when run directly)
    from api_client import RobustAPIClient
    from game_state import GameState

logger = logging.getLogger(__name__)

class ThinkingAgent:
    """
    Strategic thinking agent that analyzes game state and develops plans
    """
    
    def __init__(self, llm_client: RobustAPIClient):
        self.llm = llm_client
        self.analysis_cache = {}
        self.tactical_cache = {}
        self.game_rules = self._load_game_rules()
        self.strategy_guide = self._load_strategy_guide()
        
    def analyze_game_state(self, state: GameState) -> str:
        """Comprehensive game state analysis"""
        
        observation = state.get("observation", "")
        role = state.get("role")
        phase = state.get("phase")
        player_id = state.get("player_id")
        if player_id is None:
            logger.warning("WARNING: player_id is None")
        alive_players = state.get("alive_players", [])
        investigation_results = state.get("investigation_results", {})
        game_history = state.get("game_history", [])
        
        # Get role-specific strategy
        role_strategy = self._get_role_strategy(role)
        logger.info(f"ROLE STRATEGY: {role_strategy}")
        # Create analysis prompt with RAG from game rules and role strategy
        analysis_prompt = f"""
        Let's think step by step.
        GAME RULES:
        {self.game_rules}
        
        ROLE-SPECIFIC STRATEGY:
        {role_strategy}
        
        You are an expert strategic analyst for SecretMafia game. Analyze the current situation deeply and provide a comprehensive text analysis.
        
        GAME CONTEXT:
        - Your Role: {role}
        - Your ID: Player {player_id}
        - Phase: {phase}
        - Alive Players: {alive_players}
        - Investigation Results: {investigation_results}
        - Game History: {game_history}
        
        Please provide a detailed strategic analysis covering these aspects:
        
        1. PLAYER BEHAVIOR PATTERNS:
        Analyze each player's behavior patterns, communication style, and suspicious activities.
        
        2. COALITION DETECTION:
        Identify potential alliances, suspected coalitions, and voting patterns between players.
        
        3. THREAT ASSESSMENT:
        Evaluate immediate threats to your survival and long-term strategic threats to your faction.
        
        4. DECEPTION INDICATORS:
        Look for signs of deception, contradictions in statements, and suspicious behavior patterns.
        
        5. INFORMATION ASYMMETRY:
        Assess what information you have, what others might know, and gaps in your knowledge.
        
        6. STRATEGIC POSITIONING:
        Analyze your current position in the game and optimal strategic moves.
        
        7. RESEARCH-BASED INSIGHTS:
        Consider utterance patterns, detective mentions, whisper analysis, and communication strategies.
        
        8. RECOMMENDATIONS:
        Provide specific actionable recommendations and contingency plans.
        
        Current Observation: {observation}
        
        Provide your analysis in clear, detailed text format with specific examples and reasoning.
        """
        
        messages = [
            SystemMessage(content=analysis_prompt),
            HumanMessage(content="Analyze the current game state comprehensively.")
        ]
        
        try:
            response = self.llm.invoke(messages)
            analysis_text = response.content.strip()
            
            # Lưu analysis vào cache để monitored_agent có thể access
            self.analysis_cache = analysis_text
            print(f"[DEBUG] 💾 Saved strategic analysis to cache ({len(analysis_text)} characters)")
            return analysis_text
            
        except Exception as e:
            logger.error(f"Analysis failed: {e}")
            # Simple fallback text
            fallback = f"""
            STRATEGIC ANALYSIS FOR {role} (Player {player_id})
            
            CURRENT SITUATION:
            - Phase: {phase}
            - Alive Players: {alive_players}
            - Limited analysis due to error
            
            BASIC RECOMMENDATIONS:
            - Gather more information about other players
            - Observe voting patterns and alliances
            - Stay alert for suspicious behaviors
            - Focus on role-specific objectives
            """
            self.analysis_cache = fallback
            return fallback
    
    def develop_tactical_plan(self, state: GameState, strategic_analysis: str) -> str:
        """Develop tactical plan based on strategic analysis"""
        
        role = state.get("role")
        
        
        # Role-specific tactical planning with detailed text approach
        if role == "Mafia":
            tactical_plan = self._mafia_tactical_plan(state, strategic_analysis)
        elif role == "Detective":
            tactical_plan = self._detective_tactical_plan(state, strategic_analysis)
        elif role == "Doctor":
            tactical_plan = self._doctor_tactical_plan(state, strategic_analysis)
        else:  # Villager
            tactical_plan = self._villager_tactical_plan(state, strategic_analysis)
        
        # Lưu tactical plan vào cache để monitored_agent có thể access
        self.tactical_cache = tactical_plan
        print(f"[DEBUG] 💾 Saved tactical plan to cache ({len(tactical_plan)} characters)")
        return tactical_plan
    
    def _get_strategic_thinking_enhanced(self, role: str, state: GameState, strategic_analysis: str) -> str:
        """Enhanced strategic thinking for tactical planning"""
        
        # Get role-specific strategy from Strategy.txt
        role_strategy = self._get_role_strategy(role)
        
        # Prepare context for enhanced strategic thinking
        phase = state.get("phase", "Unknown")
        alive_players = state.get("alive_players", [])
        player_id = state.get("player_id")
        observation = state.get("observation", "")
        
        enhanced_thinking_prompt = f"""
        Let's think step by step for tactical planning.
        
        GAME RULES:
        {self.game_rules}
        
        ROLE-SPECIFIC STRATEGY:
        {role_strategy}
        
        STRATEGIC ANALYSIS:
        {strategic_analysis}
        
        CURRENT GAME STATE:
        - Your Role: {role}
        - Your ID: {player_id}  
        - Phase: {phase}
        - Alive Players: {alive_players}
        - Current Observation: {observation}
        
        As a {role}, analyze the current situation for tactical planning.
        Building on the strategic analysis provided, develop enhanced tactical thinking:
        
        1. How should you adapt your immediate tactics based on the strategic analysis?
        2. What specific actions should you take in this phase?
        3. How should you coordinate with teammates (if applicable)?
        4. What are the tactical risks and opportunities?
        5. How should your speaking style and priorities adapt?
        6. What are your primary and secondary objectives?
        7. What actions should you avoid?
        
        Provide detailed tactical thinking in clear, actionable text format.
        Focus on specific tactics building on the strategic foundation.
        """
        
        messages = [
            SystemMessage(content=enhanced_thinking_prompt),
            HumanMessage(content=f"Provide enhanced tactical thinking for {role}, building on strategic analysis.")
        ]
        
        try:
            response = self.llm.invoke(messages)
            enhanced_thinking = response.content.strip()
            print(f"[DEBUG] 🧠 Enhanced Tactical Thinking for {role} ({len(enhanced_thinking)} characters)")
            return enhanced_thinking
        except Exception as e:
            logger.error(f"Enhanced tactical thinking failed for {role}: {e}")
            # Fallback tactical thinking
            return f"""
            TACTICAL PLAN FOR {role} (Player {player_id})
            
            PHASE: {phase}
            SITUATION: Based on current observation and game state
            
            IMMEDIATE PRIORITIES:
            - Focus on role-specific objectives
            - Gather information about other players
            - Maintain strategic positioning
            
            COMMUNICATION STRATEGY:
            - Adapt speaking style to current phase
            - Coordinate with allies if applicable
            - Avoid revealing sensitive information
            """
    
    

    
    def _mafia_tactical_plan(self, state: GameState, analysis: str) -> str:
        """Advanced Mafia tactical planning with detailed text approach"""
        
        # Get enhanced AI strategic thinking
        strategic_thinking = self._get_strategic_thinking_enhanced("Mafia", state, analysis)
        
        # Analyze current game state
        utterance_count = state.get("utterance_count", 0)
        detective_mentions = state.get("detective_mentions", 0)
        mafia_teammates = state.get("mafia_teammates", [])
        phase = state.get("phase")
        alive_players = state.get("alive_players", [])
        player_id = state.get("player_id")
        
        # Research-based strategy selection
        if len(mafia_teammates) > 1:
            strategy = "swindle" if utterance_count < 2 else "stealth"
        else:
            strategy = "stealth"
        
        # Utterance management
        if utterance_count < 1:
            speaking_priority = "high"
        elif utterance_count > 3:
            speaking_priority = "low"
        else:
            speaking_priority = "medium"
        
        # Team coordination analysis
        teammates_alive = [t for t in mafia_teammates if t in alive_players]
        teammate_under_pressure = self._check_teammate_pressure(state, teammates_alive)
        
        # Get objectives and strategies
        primary_objectives = self._get_mafia_objectives(phase, strategy, teammate_under_pressure)
        secondary_objectives = self._get_mafia_secondary_objectives(teammate_under_pressure)
        avoid_actions = self._get_mafia_avoid_actions(phase)
        
        # Create comprehensive tactical plan text
        tactical_plan = f"""
MAFIA TACTICAL PLAN - Player {player_id}

CURRENT SITUATION:
- Phase: {phase}
- Strategy: {strategy.upper()}
- Speaking Priority: {speaking_priority.upper()}
- Teammates Alive: {teammates_alive}
- Teammate Under Pressure: {teammate_under_pressure}
- Utterance Count: {utterance_count}
- Detective Mentions: {detective_mentions}
- Make sure to protect your teammates and clear their name.
STRATEGIC THINKING:
{strategic_thinking}

PRIMARY OBJECTIVES:
{chr(10).join([f"- {obj}" for obj in primary_objectives])}

SECONDARY OBJECTIVES:
{chr(10).join([f"- {obj}" for obj in secondary_objectives]) if secondary_objectives else "- None at this time"}

ACTIONS TO AVOID:
{chr(10).join([f"- {action}" for action in avoid_actions])}

COMMUNICATION STRATEGY:
- Target Utterances: {2 if strategy == "stealth" else 3}
- Response Style: {"analytical" if strategy == "swindle" else "cautious"}
- Reduce Detective Mentions: {"Yes" if detective_mentions > 2 else "No"}

TEAM COORDINATION:
{self._get_mafia_coordination_text(teammates_alive, teammate_under_pressure, phase, strategy)}

TEAMMATE SUPPORT STRATEGY:
{self._get_teammate_support_text(teammates_alive, teammate_under_pressure)}
        """
        
        return tactical_plan.strip()
    
    # Helper methods for Mafia tactical planning
    def _get_mafia_objectives(self, phase: str, strategy: str, teammate_under_pressure: bool) -> List[str]:
        """Get Mafia primary objectives based on phase and strategy"""
        if phase == "Day-Discussion":
            if strategy == "swindle":
                objectives = [
                    "act_as_village_leader",
                    "guide_discussion_subtly", 
                    "cast_suspicion_on_village",
                    "support_teammates_indirectly"
                ]
            else:  # stealth
                objectives = [
                    "blend_with_village",
                    "agree_with_popular_opinion",
                    "avoid_controversy",
                    "quietly_support_teammates"
                ]
            
            if teammate_under_pressure:
                objectives.append("create_distractions")
                
        elif phase == "Day-Voting":
            objectives = [
                "eliminate_detective_if_known",
                "eliminate_doctor_if_suspected",
                "eliminate_village_leader",
                "coordinate_votes_subtly"
            ]
            
            if teammate_under_pressure:
                objectives.insert(0, "redirect_votes_from_teammate")
                
        elif phase.startswith("Night-"):
            objectives = [
                "eliminate_detective_priority",
                "eliminate_doctor_priority", 
                "eliminate_influential_village"
            ]
        else:
            objectives = ["survive", "eliminate_threats"]
            
        return objectives
    
    def _get_mafia_secondary_objectives(self, teammate_under_pressure: bool) -> List[str]:
        """Get Mafia secondary objectives"""
        if teammate_under_pressure:
            return [
                "shift_focus_to_other_players",
                "question_accusers_motives",
                "introduce_new_suspicions"
            ]
        return []
    
    def _get_mafia_avoid_actions(self, phase: str) -> List[str]:
        """Get actions Mafia should avoid"""
        if phase == "Day-Voting":
            return [
                "vote_for_teammates",
                "vote_obviously_together", 
                "expose_coordination"
            ]
        else:
            return [
                "defend_teammates_obviously",
                "mention_detective_frequently",
                "be_too_quiet",
                "vote_as_obvious_bloc",
                "reveal_coordination"
            ]
    
    def _get_mafia_coordination_text(self, teammates_alive: List[int], teammate_under_pressure: bool, phase: str, strategy: str) -> str:
        """Get Mafia coordination strategy as text"""
        if not teammates_alive:
            return "- No teammates alive - operating solo"
            
        coordination_text = []
        coordination_text.append("- Support teammates through subtle agreement")
        coordination_text.append("- Coordinate votes without obvious patterns")
        
        if teammate_under_pressure:
            coordination_text.append("- Use distraction tactics to redirect attention")
        
        if phase == "Day-Discussion":
            if strategy == "swindle":
                coordination_text.append("- Take leadership role in discussions")
                coordination_text.append("- Position teammates as supportive followers")
            else:  # stealth
                coordination_text.append("- Follow consensus to avoid attention")
                coordination_text.append("- Provide mutual support with teammates")
                
        elif phase == "Day-Voting":
            coordination_text.append("- Use distributed targeting strategy")
            coordination_text.append("- Avoid obvious coordination patterns")
            if teammate_under_pressure:
                coordination_text.append("- Provide emergency support to pressured teammate")
            
        elif phase.startswith("Night-"):
            coordination_text.append("- Coordinate night actions with team")
            
        return "\n".join(coordination_text)
    
    def _get_teammate_support_text(self, teammates_alive: List[int], teammate_under_pressure: bool) -> str:
        """Get teammate support strategies as text"""
        if not teammates_alive:
            return "- No teammates to support"
            
        support_text = []
        for teammate in teammates_alive:
            support_text.append(f"- Player {teammate}:")
            support_text.append(f"  * Agree with their reasoning when possible")
            support_text.append(f"  * Coordinate votes together")
            if teammate_under_pressure:
                support_text.append(f"  * Defend subtly without being obvious")
                support_text.append(f"  * Create distractions when under pressure")
            
        return "\n".join(support_text)
    
    def _detective_tactical_plan(self, state: GameState, analysis: str) -> str:
        """Detective tactical planning with detailed text approach"""
        
        # Get enhanced AI strategic thinking
        strategic_thinking = self._get_strategic_thinking_enhanced("Detective", state, analysis)
        
        # Analyze current game state
        investigation_results = state.get("investigation_results", {})
        phase = state.get("phase")
        player_id = state.get("player_id")
        alive_players = state.get("alive_players", [])
        
        # Extract suspected mafia from analysis (simplified approach since analysis is now text)
        suspected_mafia = []  # Will be determined from strategic thinking
        
        # Determine priorities based on evidence
        has_evidence = len(investigation_results) > 0
        speaking_priority = "high" if has_evidence else "medium"
        reveal_strategy = "aggressive" if has_evidence else "cautious"
        
        # Get objectives and priorities
        primary_objectives = self._get_detective_objectives(phase, suspected_mafia)
        investigation_priority = self._get_investigation_priority_text(state, investigation_results)
        
        # Create comprehensive tactical plan text
        tactical_plan = f"""
DETECTIVE TACTICAL PLAN - Player {player_id}

CURRENT SITUATION:
- Phase: {phase}
- Speaking Priority: {speaking_priority.upper()}
- Reveal Strategy: {reveal_strategy.upper()}
- Investigation Results: {len(investigation_results)} players investigated
- Evidence Available: {"Yes" if has_evidence else "No"}

STRATEGIC THINKING:
{strategic_thinking}

PRIMARY OBJECTIVES:
{chr(10).join([f"- {obj}" for obj in primary_objectives])}

INVESTIGATION PRIORITY:
{investigation_priority}

EVIDENCE STRATEGY:
- Use evidence strategically to build credibility
- Avoid revealing role too early unless necessary
- Build coalition against confirmed mafia
- Present logical analysis to convince villagers

COMMUNICATION APPROACH:
- Response Style: Analytical and logical
- Focus on facts and evidence
- Lead discussions when confident
- Build trust through consistent reasoning

SPECIAL INSTRUCTIONS:
- Balance information sharing with role protection
- Time revelations for maximum impact
- Coordinate with trusted village members
- Prioritize mafia elimination over self-preservation when certain
        """
        
        return tactical_plan.strip()
    
    def _get_detective_objectives(self, phase: str, suspected_mafia: List[int]) -> List[str]:
        """Get Detective primary objectives based on phase"""
        if phase == "Day-Discussion":
            objectives = [
                "build_credibility_with_evidence",
                "expose_contradictions", 
                "lead_logical_discussions"
            ]
        elif phase == "Day-Voting":
            objectives = [
                "vote_confirmed_mafia",
                "build_coalition_against_mafia",
                "use_investigation_evidence"
            ]
        elif phase == "Night-Detective":
            objectives = [
                "investigate_most_suspicious",
                "gather_decisive_evidence",
                "avoid_investigating_self"
            ]
        else:
            objectives = ["gather_information", "build_trust"]
            
        return objectives
    
    def _get_investigation_priority_text(self, state: GameState, investigation_results: Dict) -> str:
        """Get investigation priority as text"""
        unknown_players = [p for p in state.get("alive_players", []) 
                         if p not in investigation_results and p != state.get("player_id")]
        
        if not unknown_players:
            return "- All alive players have been investigated"
        
        priority_text = []
        priority_text.append("- Target players for investigation (in priority order):")
        for i, player in enumerate(unknown_players, 1):
            priority_text.append(f"  {i}. Player {player}")
        
        if investigation_results:
            priority_text.append("\n- Previously investigated:")
            for player, result in investigation_results.items():
                priority_text.append(f"  * Player {player}: {result}")
                
        return "\n".join(priority_text)
    
    def _doctor_tactical_plan(self, state: GameState, analysis: str) -> str:
        """Doctor tactical planning with detailed text approach"""
        
        # Get enhanced AI strategic thinking
        strategic_thinking = self._get_strategic_thinking_enhanced("Doctor", state, analysis)
        
        # Analyze current game state
        phase = state.get("phase")
        player_id = state.get("player_id")
        alive_players = state.get("alive_players", [])
        
        # Get objectives and priorities
        primary_objectives = self._get_doctor_objectives(phase)
        protection_priority = self._get_protection_priority_text(state)
        
        # Create comprehensive tactical plan text
        tactical_plan = f"""
DOCTOR TACTICAL PLAN - Player {player_id}

CURRENT SITUATION:
- Phase: {phase}
- Speaking Priority: LOW (Stay Hidden)
- Response Style: Cautious and Defensive
- Reveal Strategy: NEVER (unless absolutely necessary for village survival)

STRATEGIC THINKING:
{strategic_thinking}

PRIMARY OBJECTIVES:
{chr(10).join([f"- {obj}" for obj in primary_objectives])}

PROTECTION PRIORITY:
{protection_priority}

COMMUNICATION STRATEGY:
- Maintain low profile and avoid drawing attention
- Support village consensus without leading discussions
- Avoid revealing medical knowledge or protective abilities
- Blend in with regular villagers

PROTECTION STRATEGY:
- Prioritize detective protection if role is known
- Protect influential village leaders
- Consider self-protection when under threat
- Avoid predictable protection patterns

SPECIAL INSTRUCTIONS:
- Never reveal role unless village is about to lose
- Gather intelligence on who might be detective
- Stay alert for mafia targeting patterns
- Balance protection effectiveness with role secrecy
- Support village discussions subtly without leading
        """
        
        return tactical_plan.strip()
    
    def _get_doctor_objectives(self, phase: str) -> List[str]:
        """Get Doctor primary objectives based on phase"""
        if phase == "Day-Discussion":
            return [
                "stay_hidden",
                "support_village_without_revealing",
                "gather_protection_intel"
            ]
        elif phase == "Day-Voting":
            return [
                "vote_confirmed_mafia",
                "support_village_consensus",
                "avoid_drawing_attention"
            ]
        elif phase == "Night-Doctor":
            return [
                "protect_detective_if_known",
                "protect_village_leaders",
                "consider_self_protection"
            ]
        else:
            return ["stay_hidden", "support_village"]
    
    def _get_protection_priority_text(self, state: GameState) -> str:
        """Get protection priority as text"""
        alive_players = state.get("alive_players", [])
        player_id = state.get("player_id")
        
        # Remove self from protection candidates
        protection_candidates = [p for p in alive_players if p != player_id]
        
        if not protection_candidates:
            return "- No other players to protect"
        
        priority_text = []
        priority_text.append("- Protection priority (highest to lowest):")
        priority_text.append("  1. Suspected detective (if identified)")
        priority_text.append("  2. Influential village leaders")
        priority_text.append("  3. Active participants in discussions")
        priority_text.append("  4. Players under mafia threat")
        
        priority_text.append(f"\n- Available protection targets: {protection_candidates}")
        
        return "\n".join(priority_text)
    
    def _villager_tactical_plan(self, state: GameState, analysis: str) -> str:
        """Villager tactical planning with detailed text approach"""
        
        # Get enhanced AI strategic thinking
        strategic_thinking = self._get_strategic_thinking_enhanced("Villager", state, analysis)
        
        # Analyze current game state
        phase = state.get("phase")
        player_id = state.get("player_id")
        alive_players = state.get("alive_players", [])
        
        # Get objectives
        primary_objectives = self._get_villager_objectives(phase)
        
        # Create comprehensive tactical plan text
        tactical_plan = f"""
VILLAGER TACTICAL PLAN - Player {player_id}

CURRENT SITUATION:
- Phase: {phase}
- Speaking Priority: MEDIUM (Active Participation)
- Response Style: Analytical and Logical
- Trust Building: High Priority

STRATEGIC THINKING:
{strategic_thinking}

PRIMARY OBJECTIVES:
{chr(10).join([f"- {obj}" for obj in primary_objectives])}

COMMUNICATION STRATEGY:
- Participate actively in discussions
- Ask probing questions to identify mafia
- Share observations and logical reasoning
- Build alliances with trusted players

INFORMATION GATHERING:
- Observe voting patterns and alliances
- Track contradictions in player statements
- Monitor behavioral changes between phases
- Identify potential detective or doctor roles

VILLAGE COORDINATION:
- Support evidence-based decisions
- Follow detective leads when available
- Coordinate voting against suspected mafia
- Build consensus among village members

TRUST BUILDING APPROACH:
- Be transparent in reasoning and voting
- Admit when uncertain rather than guessing
- Support other villagers' logical arguments
- Maintain consistent behavior patterns

SPECIAL INSTRUCTIONS:
- Focus on mafia identification through logical analysis
- Protect suspected detective/doctor roles
- Avoid unnecessary role speculation
- Prioritize village survival over individual survival
        """
        
        return tactical_plan.strip()
    
    def _get_villager_objectives(self, phase: str) -> List[str]:
        """Get Villager primary objectives based on phase"""
        if phase == "Day-Discussion":
            return [
                "gather_information",
                "build_trust_with_village",
                "identify_mafia_patterns"
            ]
        elif phase == "Day-Voting":
            return [
                "vote_most_suspicious",
                "follow_detective_evidence",
                "coordinate_with_village"
            ]
        else:
            return ["gather_information", "support_village"]
    
    def _check_teammate_pressure(self, state: GameState, teammates_alive: List[int]) -> bool:
        """Check if any teammate is under pressure/suspicion"""
        
        observation = state.get("observation", "")
        
        # Check if any teammate is being accused
        for teammate in teammates_alive:
            if f"Player {teammate}" in observation and any(
                word in observation.lower() for word in ["suspicious", "mafia", "eliminate", "vote"]
            ):
                return True
        
        return False
    
    def _load_game_rules(self) -> str:
        """Load game rules from Game_Rules.txt"""
        try:
            # Try different possible paths
            possible_paths = [
                os.path.join(os.path.dirname(__file__), 'Game_Rules.txt'),
                'src/Game_Rules.txt',
                'Game_Rules.txt'
            ]
            
            for path in possible_paths:
                if os.path.exists(path):
                    with open(path, 'r', encoding='utf-8') as f:
                        return f.read().strip()
            
            logger.warning("Game_Rules.txt not found, using fallback")
            return "Game rules not available"
            
        except Exception as e:
            logger.error(f"Error loading game rules: {e}")
            return "Game rules not available"
    
    def _load_strategy_guide(self) -> str:
        """Load strategy guide from Strategy.txt"""
        try:
            # Try different possible paths
            possible_paths = [
                os.path.join(os.path.dirname(__file__), 'Strategy.txt'),
                'src/Strategy.txt',
                'Strategy.txt'
            ]
            
            for path in possible_paths:
                if os.path.exists(path):
                    # Try different encodings for compatibility
                    for encoding in ['utf-8', 'latin-1', 'cp1252']:
                        try:
                            with open(path, 'r', encoding=encoding) as f:
                                return f.read().strip()
                        except UnicodeDecodeError:
                            continue
            
            logger.warning("Strategy.txt not found, using fallback")
            return "Strategy guide not available"
            
        except Exception as e:
            logger.error(f"Error loading strategy guide: {e}")
            return "Strategy guide not available"
    
    def _get_role_strategy(self, role: str) -> str:
        """Extract strategy for specific role from strategy guide"""
        if not role or self.strategy_guide == "Strategy guide not available":
            return "No specific strategy available"
        
        # Map role names to strategy section numbers
        role_mapping = {
            "Mafia": "1. Mafia",
            "Detective": "2. Detective", 
            "Doctor": "3. Doctor",
            "Villager": "4. Villager"
        }
        
        section_header = role_mapping.get(role)
        if not section_header:
            return "No specific strategy available"
        
        # Find the section in strategy guide
        lines = self.strategy_guide.split('\n')
        section_lines = []
        in_section = False
        
        for line in lines:
            if line.startswith(section_header):
                in_section = True
                section_lines.append(line)
                continue
            
            if in_section:
                # Check if we hit the next section (starts with number.)
                if line.strip() and line[0].isdigit() and '. ' in line:
                    break
                section_lines.append(line)
        
        return '\n'.join(section_lines).strip() if section_lines else "No specific strategy available"
