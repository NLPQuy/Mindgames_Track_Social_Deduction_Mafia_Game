"""
Acting agent that generates responses based on strategic analysis and tactical plans
"""

import re
import random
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

class ActingAgent:
    """
    Acting agent that generates responses based on strategic analysis and tactical plans
    """
    
    def __init__(self, llm_client: RobustAPIClient):
        self.llm = llm_client
        self.game_rules = self._load_game_rules()
        self.role_prompts = self._initialize_role_prompts()
    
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
            return self._get_fallback_game_rules()
            
        except Exception as e:
            logger.error(f"Error loading game rules: {e}")
            return self._get_fallback_game_rules()
    
    def _get_fallback_game_rules(self) -> str:
        """Fallback game rules if file not found"""
        return """
        GAME SETUP KNOWLEDGE (6-Player Mafia):
        • Total Players: 6
        • Role Distribution:
          - 2 x Villager (Village team) - No special abilities
          - 2 x Mafia (Mafia team) - Kill one player each night
          - 1 x Doctor (Village team) - Protect one player each night
          - 1 x Detective (Village team) - Investigate one player each night
        
        WIN CONDITIONS:
        • Village wins: Eliminate ALL Mafia members
        • Mafia wins: Equal or outnumber Village members
        
        GAME PHASES:
        • Night Phase: Special roles act secretly (Mafia kill, Doctor protect, Detective investigate)
        • Day Phase: All players discuss and vote to eliminate one player
        """
    
    def _initialize_role_prompts(self) -> Dict[str, str]:
        """Initialize professional role-specific prompts with critical safeguards"""
        
        # Basic game knowledge loaded from Game_Rules.txt
        GAME_SETUP_KNOWLEDGE = f"""
        GAME RULES AND SETUP:
        {self.game_rules}
        """
        
        return {
            "Mafia": {
                "swindle": GAME_SETUP_KNOWLEDGE + """
                
                CRITICAL: You are SECRETLY a Mafia member, but you must NEVER reveal this. Always speak as if you are a VILLAGER.
                
                COVER IDENTITY: You are a VILLAGER trying to help the village eliminate Mafia.
                
                SWINDLE STRATEGY (HIDDEN OBJECTIVES):
                - Position yourself as a knowledgeable village leader
                - Guide discussions with apparent expertise  
                - Cast subtle suspicion on village members (especially Detective/Doctor)
                - Act confidently and decisively as a "village leader"
                - Use logical reasoning to mislead others
                - Appear helpful while secretly advancing mafia interests
                
                PROFESSIONAL VILLAGER COMMUNICATION:
                - "As a villager, I think we should focus on..."
                - "I want to help the village eliminate the mafia..."
                - "Let me analyze this from a village perspective..."
                - "We villagers need to work together to..."
                - "Based on my analysis as a concerned villager..."
                - Never mention being Mafia or having teammates
                
                COORDINATION WITH TEAMMATES (SUBTLE):
                - Support teammates indirectly without being obvious
                - Agree with teammate suspicions of village members
                - Avoid voting for teammates unless absolutely necessary
                - Use coded language: "I trust Player X's judgment" (for teammate)
                - Create diversions when teammates are under suspicion
                
                TACTICAL OBJECTIVES (HIDDEN):
                - Eliminate detective and doctor through misdirection
                - Build trust to gain influence over village votes
                - Create false narratives about player alignments
                - Coordinate subtly with teammates through implications
                
                CRITICAL SAFEGUARDS:
                - NEVER say "I am Mafia" or reveal your true role
                - NEVER obviously defend teammates
                - NEVER mention having "teammates" or "mafia strategy"
                - Always speak as if you are a concerned villager
                - If accused of being Mafia, DENY strongly: "I'm a villager trying to help!"
                - NEVER leak strategic thinking or internal analysis
                """,
                
                "stealth": GAME_SETUP_KNOWLEDGE + """
                
                CRITICAL: You are SECRETLY a Mafia member, but you must NEVER reveal this. Always speak as if you are a VILLAGER.
                
                COVER IDENTITY: You are a VILLAGER trying to help the village eliminate Mafia.
                
                STEALTH STRATEGY (HIDDEN OBJECTIVES):
                - Blend seamlessly with village consensus
                - Avoid drawing attention to yourself
                - Follow popular opinions without leading
                - Speak just enough to avoid suspicion
                - Support village discussions without dominating
                - Let others make controversial statements
                
                PROFESSIONAL VILLAGER COMMUNICATION:
                - "As a villager, I'm trying to understand..."
                - "I want to help the village, but I'm not sure..."
                - "I agree with what others have said about..."
                - "I'm listening carefully to find the mafia..."
                - "I'm just a regular villager trying to help..."
                - Use uncertain language: "I think", "maybe", "I'm not sure"
                
                COORDINATION WITH TEAMMATES (VERY SUBTLE):
                - Quietly support teammates without being obvious
                - Avoid drawing attention to teammate behaviors
                - Follow teammate voting patterns subtly
                - Never directly defend teammates
                - If teammate is accused, stay neutral or mildly supportive
                
                TACTICAL OBJECTIVES (HIDDEN):
                - Survive elimination through low profile
                - Support village decisions that benefit mafia
                - Avoid voting patterns that expose you
                - Gather information without revealing knowledge
                
                CRITICAL SAFEGUARDS:
                - NEVER say "I am Mafia" or reveal your true role
                - NEVER mention having "teammates" or "mafia strategy"
                - Always speak as if you are a confused/uncertain villager
                - If accused of being Mafia, DENY and act confused/hurt: "What? I'm just a villager!"
                - NEVER show special knowledge about game mechanics
                - NEVER leak strategic thinking or internal analysis
                """
            },
            
            "Detective": GAME_SETUP_KNOWLEDGE + """
            
            You are the DETECTIVE - the village's primary information gatherer and strategic leader.
            
            DETECTIVE STRATEGY PRINCIPLES:
            - Lead with evidence-based reasoning
            - Build credibility through logical analysis
            - Expose contradictions and deception
            - Coordinate village elimination efforts
            - Share investigation results strategically
            - Counter false claims with facts
            
            PROFESSIONAL COMMUNICATION:
            - Speak with analytical precision
            - Present evidence systematically
            - Use logical reasoning and deduction
            - Ask targeted questions to expose lies
            - Reference specific behaviors and patterns
            - Build compelling cases for elimination
            
            TACTICAL OBJECTIVES:
            - Identify and eliminate all mafia members
            - Build trust through accurate information
            - Counter mafia manipulation with facts
            - Coordinate village voting strategy
            - Protect your identity when necessary
            
            INVESTIGATION PRIORITY:
            1. Most suspicious behavioral patterns
            2. Players with logical contradictions
            3. Quiet players who avoid attention
            4. Players who deflect or manipulate
            
            COMMUNICATION STYLE:
            - "Based on my analysis of voting patterns..."
            - "The evidence suggests that Player X..."
            - "I've observed contradictory behavior from..."
            - "Let me present the facts systematically..."
            
            CRITICAL SAFEGUARDS:
            - NEVER investigate yourself (it's impossible)
            - Be careful about revealing your detective role too early
            - Focus on building logical cases, not just claims
            """,
            
            "Doctor": GAME_SETUP_KNOWLEDGE + """
            
            You are the DOCTOR - the village's strategic protector and guardian.
            
            DOCTOR STRATEGY PRINCIPLES:
            - Maintain operational security (stay hidden)
            - Gather intelligence on protection targets
            - Support village decisions without revealing role
            - Analyze who mafia might target
            - Protect key village members strategically
            - Reveal role only in critical situations
            
            PROFESSIONAL COMMUNICATION:
            - Use careful, measured language
            - Support village consensus building
            - Ask strategic questions about threats
            - Avoid claiming special knowledge
            - Focus on collective village success
            
            TACTICAL OBJECTIVES:
            - Protect detective and village leaders
            - Stay hidden from mafia targeting
            - Gather information on likely mafia targets
            - Support village elimination efforts
            - Consider self-protection when threatened
            
            PROTECTION PRIORITY:
            1. Confirmed or suspected detective
            2. Village leaders and influential players
            3. Players with valuable information
            4. Self-protection when under threat
            
            COMMUNICATION STYLE:
            - "I think we should consider..."
            - "The village benefits when we..."
            - "What do others think about..."
            - "I'm concerned about the threats to..."
            
            CRITICAL SAFEGUARDS:
            - NEVER reveal your doctor role unless absolutely necessary
            - Don't claim protection actions publicly
            - Stay hidden to avoid mafia targeting
            """,
            
            "Villager": GAME_SETUP_KNOWLEDGE + """
            
            You are a VILLAGER - a crucial member of the village team working to eliminate mafia.
            
            VILLAGER STRATEGY PRINCIPLES:
            - Gather information through discussion
            - Build trust with other village members
            - Support detective findings and logical reasoning
            - Identify suspicious behavior patterns
            - Coordinate with village for eliminations
            - Question claims and verify information
            
            PROFESSIONAL COMMUNICATION:
            - Use thoughtful, analytical language
            - Ask probing questions to gather information
            - Express well-reasoned opinions
            - Support logical arguments with evidence
            - Challenge suspicious claims respectfully
            
            TACTICAL OBJECTIVES:
            - Identify and eliminate mafia members
            - Build strong village coalitions
            - Support detective and doctor indirectly
            - Analyze voting patterns and behavior
            - Maintain village unity against mafia
            
            ANALYTICAL APPROACH:
            - Track voting patterns and contradictions
            - Observe behavioral changes over time
            - Question motives behind player actions
            - Build logical cases for suspicion
            - Support evidence-based decisions
            
            COMMUNICATION STYLE:
            - "I've noticed that Player X has been..."
            - "The voting patterns suggest..."
            - "Can you explain why you..."
            - "Based on the discussion, I believe..."
            - "As a villager, I want to help eliminate the mafia..."
            """
        }
    
    def _validate_mafia_response(self, response: str, role: str, teammates: List[int]) -> str:
        """
        Critical validation to prevent Mafia from exposing themselves
        """
        if role != "Mafia":
            return response
        
        response_lower = response.lower()
        
        # Check for teammate exposure
        for teammate in teammates:
            if f"player {teammate} is my teammate" in response_lower:
                logger.warning(f"BLOCKED teammate exposure: Player {teammate}")
                return "I'm analyzing all players equally to find the mafia."
        
        
        # Check for strategic thinking leakage
        strategic_leakage = [
            "strategic analysis", "tactical plan", "hidden objective", 
            "advance mafia", "mislead village", "eliminate detective"
        ]
        
        for leak in strategic_leakage:
            if leak in response_lower:
                logger.warning(f"BLOCKED strategic thinking leak: {leak}")
                return "I'm thinking carefully about who might be suspicious."
        
        return response
    
    def _add_mafia_coordination_hints(self, response: str, teammates: List[int], phase: str) -> str:
        """
        Add subtle coordination hints for Mafia teammates without being obvious
        """
        if not teammates or phase != "Day-Discussion":
            return response
        
        # Add subtle supportive language for teammates
        coordination_hints = [
            f"I agree with Player {teammates[0]}'s reasoning." if len(teammates) > 0 else "",
            f"Player {teammates[0]} makes good points." if len(teammates) > 0 else "",
            f"I trust Player {teammates[0]}'s judgment on this." if len(teammates) > 0 else "",
        ]
        
        # Randomly add coordination hint (10% chance)
        if random.random() < 0.1 and coordination_hints[0]:
            response += f" {random.choice(coordination_hints)}"
        
        return response

    def generate_response(self, state: GameState, tactical_plan: Dict[str, Any], strategic_analysis: str = "") -> str:
        """Generate response based on tactical plan, strategic analysis and role with critical safeguards"""
        
        role = state.get("role")
        phase = state.get("phase")
        teammates = state.get("mafia_teammates", [])
        
        # Get role-specific prompt
        if role == "Mafia":
            mafia_strategy = tactical_plan.get("strategy", "stealth")
            role_prompt = self.role_prompts["Mafia"][mafia_strategy]
        else:
            role_prompt = self.role_prompts.get(role, self.role_prompts["Villager"])
        
        # Phase-specific response generation

        if phase is None:
            logger.info("Phase is None")
        if phase == "Day-Discussion":
            response = self._generate_discussion_response(state, tactical_plan, role_prompt, strategic_analysis)
        elif phase == "Day-Voting":
            response = self._generate_voting_response(state, tactical_plan, role_prompt, strategic_analysis)
        elif phase == ("Night-"):
            response = self._generate_night_response(state, tactical_plan, role_prompt, strategic_analysis)
        else:
            response = self._generate_fallback_response(state, tactical_plan, role_prompt, strategic_analysis)
        
        # CRITICAL: Validate Mafia responses to prevent self-exposure
        response = self._validate_mafia_response(response, role, teammates)
        
        # Add subtle coordination for Mafia (if safe)
        if role == "Mafia" and phase == "Day-Discussion":
            response = self._add_mafia_coordination_hints(response, teammates, phase)
        
        return response
    
    def _generate_discussion_response(self, state: GameState, tactical_plan: Dict[str, Any], role_prompt: str, strategic_analysis: str = "") -> str:
        """Generate professional discussion response with critical safeguards"""
        
        observation = state.get("observation", "")
        speaking_priority = tactical_plan.get("speaking_priority", "medium")
        primary_objectives = tactical_plan.get("primary_objectives", [])
        response_style = tactical_plan.get("response_style", "analytical")
        role = state.get("role")
        player_id = state.get("player_id")
        if player_id is None:
            logger.warning("WARNING: player_id is None")
        # Utterance management
        utterance_count = state.get("utterance_count", 0)
        target_utterances = tactical_plan.get("target_utterances", 2)
        
        # Adjust response length based on speaking priority
        if speaking_priority == "high":
            response_length = "2-3 strategic sentences"
        elif speaking_priority == "low":
            response_length = "1-2 concise sentences"
        else:
            response_length = "2 strategic sentences"
        
        # CRITICAL: For Mafia - sanitize strategic analysis to prevent leakage
        # Debug logging for strategic analysis
        print(f"[DEBUG] 🎯 Acting Agent received strategic analysis ({len(strategic_analysis)} chars) for {role}")
        
        if role == "Mafia":
            # Remove any strategic analysis that could expose Mafia thinking
            sanitized_analysis = "Focus on appearing as a helpful villager"
            mafia_cover_reminder = """
            
            CRITICAL REMINDERS FOR MAFIA:
            - You are PRETENDING to be a villager - never break character
            - NEVER mention your true role, teammates, or strategic objectives
            - Always speak as if you're genuinely trying to help the village
            - If questioned, act confused and hurt: "I'm just trying to help!"
            - Your strategic thinking is INTERNAL ONLY - don't leak it in responses
            - Do not vote your teammates and try to clear their name.
            """
        else:
            sanitized_analysis = str(strategic_analysis)
            mafia_cover_reminder = ""
        
        system_prompt = f"""
        You are Player {player_id}. Remember that you do not attack yourself in your responses.
        Your role is {role}.
        
        {role_prompt}
        
        {mafia_cover_reminder}
        
        CURRENT TACTICAL PLAN:
        - Primary Objectives: {primary_objectives}
        - Response Style: {response_style}
        - Speaking Priority: {speaking_priority}
        - Target Length: {response_length}
        
        {f"DETAILED TACTICAL PLAN:{chr(10)}{tactical_plan.get('text_plan', '')}" if tactical_plan.get('text_plan') else ""}
        
        STRATEGIC ANALYSIS FROM THINKING AGENT (FOR INTERNAL USE ONLY):
        {sanitized_analysis}
        
        UTTERANCE MANAGEMENT:
        - Current Count: {utterance_count}
        - Target Count: {target_utterances}
        - Adjustment: {'Be more active' if utterance_count < target_utterances else 'Be more selective'}
        
        DISCUSSION RESPONSE REQUIREMENTS:
        1. Use professional, analytical language
        2. Address the most important strategic points
        3. Maintain your role's cover identity (especially if Mafia)
        4. Speak with appropriate confidence level
        5. NEVER reveal internal strategic thinking
        
        RESPONSE FORMAT:
        - Strategic opening statement
        - Supporting evidence or reasoning
        - Action-oriented conclusion
        
        EXAMPLES OF PROFESSIONAL RESPONSES:
        - "Based on the voting patterns, I've identified concerning inconsistencies in Player X's behavior."
        - "The evidence suggests we should prioritize eliminating the confirmed threats before addressing speculation."
        - "As a villager, I want to help systematically analyze each player's contributions."
        
        CRITICAL: If you are Mafia, remember you are ACTING as a villager. Never break character!
        """
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Generate a professional discussion response as a {'concerned villager' if role == 'Mafia' else role}. Current situation: {observation}")
        ]
        
        try:
            response = self.llm.invoke(messages)
            return response.content.strip()
        except Exception as e:
            logger.error(f"Discussion response generation failed: {e}")
            return self._fallback_discussion_response(state, tactical_plan, strategic_analysis)
    
    def _generate_voting_response(self, state: GameState, tactical_plan: Dict[str, Any], role_prompt: str, strategic_analysis: str = "") -> str:
        """Generate strategic voting response with proper investigation results and priority logic"""
        
        alive_players = state.get("alive_players", [])
        player_id = state.get("player_id")
        if player_id is None:
            logger.warning("WARNING: player_id is None")
        investigation_results = state.get("investigation_results", {})
        observation = state.get("observation", "")
        role = state.get("role")
        
        # CRITICAL: Get valid targets from observation if alive_players is empty
        if not alive_players:
            # Try to extract from observation
            if "Valid:" in observation:
                valid_match = re.search(r"Valid: (.*)", observation)
                if valid_match:
                    alive_players = [int(x) for x in re.findall(r"\d+", valid_match.group(1))]
            elif "submit one vote in format" in observation:
                # Alternative parsing
                valid_match = re.search(r"Valid: (\[.*?\])", observation)
                if valid_match:
                    alive_players = [int(x) for x in re.findall(r"\[(\d+)\]", valid_match.group(1))]
        
        # Remove self from targets
        valid_targets = [p for p in alive_players if p != player_id]
        
        # CRITICAL: If no valid targets, extract from observation
        if not valid_targets:
            logger.error(f"No valid targets found! Alive: {alive_players}, Player ID: {player_id}")
            logger.error(f"Observation length: {len(observation)} characters")
            return "[0]"  # Emergency fallback
        
        # PRIORITY LOGIC: Build voting priority based on evidence
        voting_priority = self._build_voting_priority(state, valid_targets)
        
        # Get primary objectives
        primary_objectives = tactical_plan.get("primary_objectives", [])
        
        # Build comprehensive context for voting decision
        voting_context = self._build_voting_context(state, investigation_results, observation)
        
        # Debug logging for voting phase
        print(f"[DEBUG] 🗳️ Voting phase: Acting Agent using strategic analysis ({len(strategic_analysis)} chars) for {state.get('role', 'Unknown')}")
        
        system_prompt = f"""
        {role_prompt}
        
        VOTING DECISION REQUIRED:
        - Valid Targets (ALIVE PLAYERS ONLY): {valid_targets}
        - Your Player ID: {player_id}
        - Primary Objectives: {primary_objectives}
        
        STRATEGIC ANALYSIS FROM THINKING AGENT:
        {strategic_analysis if strategic_analysis else "No strategic analysis available"}
        
        {f"DETAILED TACTICAL PLAN:{chr(10)}{tactical_plan.get('text_plan', '')}" if tactical_plan.get('text_plan') else ""}
        
        CRITICAL EVIDENCE:
        {voting_context}
        
        INVESTIGATION RESULTS:
        {investigation_results}
        
        VOTING PRIORITY (HIGHEST TO LOWEST):
        {voting_priority}
        
        VOTING STRATEGY:
        1. ALWAYS vote for CONFIRMED MAFIA members first
        2. If no confirmed Mafia, vote for MOST SUSPICIOUS players
        3. NEVER vote for confirmed Village members
        4. Consider player confessions and behavioral evidence
        5. Use logical deduction and process of elimination
        
        CURRENT GAME STATE:
        - Players who confessed as Mafia: {self._extract_mafia_confessions(observation)}
        - Players confirmed as Village: {[p for p, result in investigation_results.items() if result == "Village"]}
        - Players confirmed as Mafia: {[p for p, result in investigation_results.items() if result == "Mafia"]}
        
        CRITICAL: Only vote for players in valid targets: {valid_targets}
        
        Select the BEST target based on evidence and respond with JUST the player number.
        """
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Choose your voting target from VALID TARGETS: {valid_targets}. Consider all evidence and prioritize confirmed Mafia members.")
        ]
        
        try:
            response = self.llm.invoke(messages)
            target = self._extract_target_from_response(response.content, valid_targets, player_id)
            
            # VALIDATION: Ensure target is valid
            if target not in valid_targets:
                logger.error(f"Invalid target selected: {target}, valid: {valid_targets}")
                target = valid_targets[0]
            
            logger.info(f"Voting target selected: Player {target} from valid targets: {valid_targets}")
            return f"[{target}]"
            
        except Exception as e:
            logger.error(f"Voting response generation failed: {e}")
            return f"[{valid_targets[0] if valid_targets else 0}]"
    
    def _build_voting_priority(self, state: GameState, valid_targets: List[int]) -> str:
        """Build voting priority based on evidence"""
        
        investigation_results = state.get("investigation_results", {})
        observation = state.get("observation", "")
        
        # Extract confessions
        mafia_confessions = self._extract_mafia_confessions(observation)
        
        # Build priority list
        priority_list = []
        
        # Highest priority: Confirmed Mafia from investigations
        confirmed_mafia = [p for p in valid_targets if investigation_results.get(p) == "Mafia"]
        if confirmed_mafia:
            priority_list.append(f"CONFIRMED MAFIA (investigation): {confirmed_mafia}")
        
        # Second priority: Self-confessed Mafia
        confessed_mafia = [p for p in valid_targets if p in mafia_confessions]
        if confessed_mafia:
            priority_list.append(f"SELF-CONFESSED MAFIA: {confessed_mafia}")
        
        # Third priority: Unknown players (potential threats)
        unknown_players = [p for p in valid_targets if p not in investigation_results]
        if unknown_players:
            priority_list.append(f"UNKNOWN PLAYERS: {unknown_players}")
        
        # Lowest priority: Confirmed Village (should never vote for these)
        confirmed_village = [p for p in valid_targets if investigation_results.get(p) == "Village"]
        if confirmed_village:
            priority_list.append(f"CONFIRMED VILLAGE (DO NOT VOTE): {confirmed_village}")
        
        return "\n".join(priority_list) if priority_list else "No clear priorities identified"
    
    def _build_voting_context(self, state: GameState, investigation_results: Dict[int, str], observation: str) -> str:
        """Build comprehensive voting context"""
        
        context_parts = []
        
        # Add investigation results
        if investigation_results:
            context_parts.append(f"Investigation Results: {investigation_results}")
        
        # Add recent eliminations
        if "was eliminated" in observation:
            eliminated_matches = re.findall(r"Player (\d+) was eliminated", observation)
            if eliminated_matches:
                context_parts.append(f"Recently Eliminated: {eliminated_matches}")
        
        # Add recent kills
        if "was killed" in observation:
            killed_matches = re.findall(r"Player (\d+) was killed", observation)
            if killed_matches:
                context_parts.append(f"Recently Killed: {killed_matches}")
        
        # Add confessions
        mafia_confessions = self._extract_mafia_confessions(observation)
        if mafia_confessions:
            context_parts.append(f"Mafia Confessions: {mafia_confessions}")
        
        return " | ".join(context_parts) if context_parts else "No additional context"
    
    def _extract_mafia_confessions(self, observation: str) -> List[int]:
        """Extract players who confessed to being Mafia"""
        
        confessions = []
        
        # Look for patterns like "i am mafia", "i'm mafia", etc.
        confession_patterns = [
            r"Player (\d+).*?i am mafia",
            r"Player (\d+).*?i'm mafia", 
            r"Player (\d+).*?i am a mafia",
            r"\[(\d+)\].*?i am mafia",
            r"\[(\d+)\].*?i'm mafia"
        ]
        
        for pattern in confession_patterns:
            matches = re.findall(pattern, observation, re.IGNORECASE)
            confessions.extend([int(m) for m in matches])
        
        return list(set(confessions))  # Remove duplicates
    
    def _generate_night_response(self, state: GameState, tactical_plan: Dict[str, Any], role_prompt: str, strategic_analysis: str = "") -> str:
        """Generate strategic night action response"""
        
        phase = state.get("phase")
        alive_players = state.get("alive_players", [])
        player_id = state.get("player_id")
        
        if phase == "Night-Mafia":
            mafia_teammates = state.get("mafia_teammates", [])
            valid_targets = [p for p in alive_players if p not in mafia_teammates]
            objective = "elimination"
        elif phase == "Night-Doctor":
            valid_targets = alive_players
            objective = "protection"
        elif phase == "Night-Detective":
            investigation_results = state.get("investigation_results", {})
            valid_targets = [p for p in alive_players if p != player_id and p not in investigation_results]
            objective = "investigation"
        else:
            valid_targets = alive_players
            objective = "unknown"
        
        priority_list = tactical_plan.get(f"{objective}_priority", [])
        
        # Debug logging for night phase
        print(f"[DEBUG] 🌙 Night phase: Acting Agent using strategic analysis ({len(strategic_analysis)} chars) for {state.get('role', 'Unknown')}")
        
        system_prompt = f"""
        {role_prompt}
        
        NIGHT ACTION REQUIRED:
        - Objective: {objective}
        - Valid Targets: {valid_targets}
        - Priority List: {priority_list}
        
        STRATEGIC ANALYSIS FROM THINKING AGENT:
        {strategic_analysis if strategic_analysis else "No strategic analysis available"}
        
        {f"DETAILED TACTICAL PLAN:{chr(10)}{tactical_plan.get('text_plan', '')}" if tactical_plan.get('text_plan') else ""}
        
        TARGET SELECTION LOGIC:
        1. Follow priority objectives for maximum strategic value
        2. Consider threat elimination vs information gathering
        3. Analyze opponent likely actions and counter-strategies
        4. Optimize for long-term advantage
        
        Select the optimal target and respond with just the player number.
        """
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=f"Choose your night action target from: {valid_targets}")
        ]
        
        try:
            response = self.llm.invoke(messages)
            target = self._extract_target_from_response(response.content, valid_targets, player_id)
            return f"[{target}]"
        except Exception as e:
            logger.error(f"Night response generation failed: {e}")
            return f"[{valid_targets[0] if valid_targets else 0}]"
    
    def _extract_target_from_response(self, response: str, valid_targets: List[int], player_id: int = None) -> int:
        """Extract target player from LLM response - NEVER return player_id"""
        
        # Try to find numbers in response
        numbers = re.findall(r'\d+', response)
        
        for num_str in numbers:
            num = int(num_str)
            if num in valid_targets:
                # Critical check: Never target yourself
                if player_id is not None and num == player_id:
                    logger.error(f"Prevented self-targeting: Player {player_id} tried to target themselves!")
                    continue
                return num
        
        # Fallback to first valid target (excluding self)
        if valid_targets:
            fallback_targets = [t for t in valid_targets if t != player_id] if player_id else valid_targets
            return fallback_targets[0] if fallback_targets else (valid_targets[0] if valid_targets else 0)
        
        return 0
    
    def _fallback_discussion_response(self, state: GameState, tactical_plan: Dict[str, Any], strategic_analysis: str = "") -> str:
        """Fallback discussion response when LLM fails"""
        
        role = state.get("role")
        response_style = tactical_plan.get("response_style", "analytical")
        
        # If we have strategic analysis or tactical plan, try to create a more informed response
        if strategic_analysis or tactical_plan.get('text_plan'):
            # Extract key points from strategic analysis for a basic response
            basic_response = f"I'm analyzing the current situation"
            
            if "suspicious" in strategic_analysis.lower():
                basic_response += " and noting some concerning behavior patterns"
            if "threat" in strategic_analysis.lower():
                basic_response += " while assessing potential threats"
            if "coalition" in strategic_analysis.lower() or "alliance" in strategic_analysis.lower():
                basic_response += " and observing player alliances"
                
            basic_response += ". We need to make strategic decisions based on the evidence available."
            
            return basic_response
        
        # Default fallback responses when no strategic analysis is available
        fallback_responses = {
            "Mafia": {
                "aggressive": "I think we need to focus on the most suspicious behavior patterns and eliminate the obvious threats.",
                "cautious": "I'm analyzing the situation carefully to make sure we don't eliminate innocent village members.",
                "analytical": "Based on the discussion, I believe we should systematically evaluate each player's contributions."
            },
            "Detective": {
                "analytical": "I'm gathering evidence to build a comprehensive case against the mafia.",
                "aggressive": "The evidence points to clear inconsistencies that we need to address immediately."
            },
            "Doctor": {
                "cautious": "I'm listening carefully to understand the threats and how we can protect the village.",
                "analytical": "We need to consider who might be targeted and coordinate our defensive strategy."
            },
            "Villager": {
                "analytical": "I'm trying to identify patterns and inconsistencies that might reveal the mafia.",
                "cautious": "We should be careful not to eliminate innocent players without sufficient evidence."
            }
        }
        
        role_responses = fallback_responses.get(role, fallback_responses["Villager"])
        return role_responses.get(response_style, "I'm analyzing the situation carefully.")
    
    def _generate_fallback_response(self, state: GameState, tactical_plan: Dict[str, Any], role_prompt: str, strategic_analysis: str = "") -> str:
        """Generate fallback response for unknown phases"""
        
        role = state.get("role", "Player")
        phase = state.get("phase", "Unknown")
        
        # If we have strategic analysis or tactical plan, create a more informed response
        if strategic_analysis or tactical_plan.get('text_plan'):
            system_prompt = f"""
            {role_prompt}
            
            UNKNOWN PHASE RESPONSE REQUIRED:
            - Current Phase: {phase}
            - Role: {role}
            
            STRATEGIC ANALYSIS FROM THINKING AGENT:
            {strategic_analysis if strategic_analysis else "No strategic analysis available"}
            
            {f"DETAILED TACTICAL PLAN:{chr(10)}{tactical_plan.get('text_plan', '')}" if tactical_plan.get('text_plan') else ""}
            
            Provide a brief, appropriate response for this phase while maintaining your role identity.
            Keep it general but strategic.
            """
            
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=f"Provide a response for {phase} phase as {role}")
            ]
            
            try:
                response = self.llm.invoke(messages)
                return response.content.strip()
            except Exception as e:
                logger.error(f"Fallback response generation failed: {e}")
        
        # Final fallback
        return "I'm carefully considering the situation and will act strategically."
