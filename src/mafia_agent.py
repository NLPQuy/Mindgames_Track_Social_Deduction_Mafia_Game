"""
Enhanced MafiaLangGraph Agent V3 with Separated Thinking and Acting Agents
Multi-agent architecture with specialized planning and execution
Includes advanced strategies based on research insights
"""

import re
import random
import time
import logging
import os
from typing import Dict, List, Optional, TypedDict, Union, Any, Tuple

from langgraph.graph import StateGraph, END
from langgraph.graph.state import CompiledStateGraph

try:
    # Try relative import first (when used as package)
    from .api_client import RobustAPIClient
    from .game_state import GameState
    from .thinking_agent import ThinkingAgent
    from .acting_agent import ActingAgent
    from .voting_tool import VotingTool
except ImportError:
    # Fall back to absolute import (when run directly)
    from api_client import RobustAPIClient
    from game_state import GameState
    from thinking_agent import ThinkingAgent
    from acting_agent import ActingAgent
    from voting_tool import VotingTool

# Configure logging
logger = logging.getLogger(__name__)

class MafiaLangGraphAgentV3:
    """
    Enhanced LangGraph agent V3 with separated thinking and acting agents
    Multi-agent architecture with advanced strategic planning
    """
    
    VOTING_PATTERN = re.compile(r".*\[(?:player\s*)?(\d+)\].*", re.IGNORECASE)
    
    def __init__(self, model_name: str = "gemini-2.5-flash", temperature: float = 0.7):
        """Initialize the enhanced multi-agent system"""
        
        # Define multiple API keys for rotation
        api_keys = [
            "AIzaSyDajpSTKjLQHSGetbMzmJBy9lgQBDPe8Qg",
            "AIzaSyAjKFFib3gbj1d_Md6Va8G3MTGe4TK8FbE",
            "AIzaSyCJPGHkCV9p7D6XkbP7w7cdNkAHmm1LNv8",
            "AIzaSyD01mIHKBqKi1ZvvMgsg1VfospRVPLEJTY",
            "AIzaSyBdN_GOKvWCF1my8dmo_rNQKqIxDK5L51E",
            "AIzaSyAQqW5WuMKCIn9aMQ4OND9jBy-MYIYF6Ew",
            "AIzaSyAg9Uv5UI6t4J1P3vcenNs4vlbuDiuCCOE",
            "AIzaSyCGU-WWGYpHVUv6jw-7xzHDUTTalyQhArc",
            "AIzaSyCxtAYvBaZTy2a3118virekp1pMp_XTHoE",
            "AIzaSyDVrhQ6GC5z9I9_WoMPUfjNKNnuC9vQ3bk",
            "AIzaSyAybdWPog5Yu9LOrHP1NyqjmMh4eaNms9g",
            "AIzaSyAD1iftcWGoxehAz9TODMQJQ2_KgWV3VMI",
            "AIzaSyAngIN-T_ciiATS_ZIN8rnpih-FxbmVWeQ",
            "AIzaSyBohDflDebY6vygPee26a1jxo3c8EFRYS4",
            "AIzaSyDBmO1Zkyi5SGCRJUeuVd8W351TlayiqFI",
            "AIzaSyCg1-8wURp1qzBfcIcs0nNhgC6sBss5SDM",
            "AIzaSyAMfJBiIvBhgR0fEGAYjWkCZRJVetFHsvo",
            "AIzaSyDKrVynhe7fiLzjq5_dOcCRWteXzJfIJHU",
            "AIzaSyCU74tYXR4SstbiTcyZq_u94x0VKcjUTDQ",
            "AIzaSyCrGjA3wjZqnjLc5jjBUGscwjjCC_rqSyg",
            "AIzaSyCk6wqxau1ywa0p2bUP7PZZvKOy46YaovI",
            "AIzaSyDgoogq-uzl_Y5EypXwvW98gAMM6b_4VYg",
            "AIzaSyBcMgL5EcOuenLmqtYae3CcWIbv80dcmEg",
        ]
        
        # Check for API key in environment as fallback
        env_api_key = os.getenv("GOOGLE_API_KEY")
        if env_api_key and env_api_key not in api_keys:
            api_keys.insert(0, env_api_key)
        
        # Initialize robust API client
        self.llm = RobustAPIClient(api_keys, model_name, temperature) #Khởi tạo llm gọi từ  api
        self.acting_llm = RobustAPIClient(api_keys, model_name, temperature) #Khởi tạo llm gọi từ  api
        # Initialize specialized agents
        self.thinking_agent = ThinkingAgent(self.llm) # Khởi tạo thinking agent
        self.acting_agent = ActingAgent(self.llm) # Khởi tạo acting agent
        
        # Enhanced memory system with utterance tracking
        self.game_memory = {
            "suspicion_scores": {}, # Điểm nghi ngờ, điểm càng cao càng có khả năng là sói
            "voting_patterns": {}, # Lịch sử bỏ phiếu, ai đã bỏ phiếu cho ai ở các vòng trước
            "investigation_history": {}, # Lịch sử điều tra nếu vào vai detective
            "alliance_map": {}, # Bản đồ đồng minh, mình là đồng minh của ai, ai là đồng minh của ai
            "speech_history": [], # Lịch sử lời nói của mình
            "action_history": [], # Lịch sử hành động của mình
            "utterance_tracking": {}, # Lịch sử lời nói của các player khác
            "detective_mentions": {}, # Lịch sử điều tra nếu vào vai detective
            "strategy_history": [] # Lịch sử chiến lược của mình
        }
        
        # Persistent player ID tracking
        self._last_known_player_id = None
        
        self.workflow = self._create_workflow()
        
        logger.info(f"Initialized MafiaLangGraphAgentV3 with multi-agent architecture and {len(api_keys)} API keys")
    
    def _create_workflow(self) -> CompiledStateGraph:
        """Create the enhanced multi-agent workflow"""
        workflow = StateGraph(GameState)
        
        # Add nodes for multi-agent architecture
        workflow.add_node("parse", self._parse_observation) # Đầu tiên, phân tích observation
        workflow.add_node("think", self._strategic_thinking) # Sau đó, thinking agent phan tich chien luoc
        workflow.add_node("plan", self._tactical_planning) # Sau do, thinking agent phan tich ke hoach
        workflow.add_node("act", self._generate_action) # Sau do, acting agent sinh ra hanh dong
        workflow.add_node("format", self._format_output) # Sau do, format output
        
        # Add edges for sequential processing
        workflow.add_edge("parse", "think") # Parse -> Think
        workflow.add_edge("think", "plan") # Think -> Plan
        workflow.add_edge("plan", "act") # Plan -> Act
        workflow.add_edge("act", "format") # Act -> Format
        workflow.add_edge("format", END) # Format -> END
        
        # Set entry point
        workflow.set_entry_point("parse") # Parse là điểm bắt đầu
        
        return workflow.compile()
    
    def _parse_observation(self, state: GameState) -> GameState:
        """Đây là hàm dùng để trích xuất các thông tin từ observation
        - Đầu tiên, sử dụng trích xuất player id, role, team (Team là Mafia hay Villager)
        - Player id còn được trích xuất từ state 
        - Sau đó, trích xuất phase info: Day-Voting, Day-Discussion, Night-Mafia, Night-Doctor, Night-Detective

        """
        observation = state["observation"]
        
        # Extract player info
        player_id_match = re.search(r"You are Player (\d+)", observation)
        role_match = re.search(r"Your role: (\w+)", observation)
        team_match = re.search(r"Team: (\w+)", observation)
        
        # Persist player_id across workflow if not found in current observation
        current_player_id = int(player_id_match.group(1)) if player_id_match else state.get("player_id")
        if current_player_id is None and hasattr(self, '_last_known_player_id'):
            current_player_id = self._last_known_player_id
        elif current_player_id is not None:
            self._last_known_player_id = current_player_id
        
        # Comprehensive patterns cho phase info
        phase_patterns = {
            "Day-Voting": r"Voting phase.*submit one vote",
            "Day-Discussion": r"Day breaks.*Discuss for",
            "Night-Mafia": r"Night has fallen.*Mafia.*agree on a victim",
            "Night-Doctor": r"Night phase.*choose one player to protect",
            "Night-Detective": r"Night phase.*choose one player to investigate"
        }
        
        # Extract phase info
        current_phase = None
        for phase, pattern in phase_patterns.items():
            if re.search(pattern, observation, re.DOTALL | re.IGNORECASE):
                current_phase = phase
                break
        
        # Debug phase detection
        print(f"PHASE DETECTED:\n {current_phase}")
        print(f"OBSERVATION CONTAINS:\n {observation}")
        
        # Extract những người chơi còn sống sót
        alive_players = []
        if "Valid:" in observation:
            valid_match = re.search(r"Valid: (.*)", observation)
            if valid_match:
                alive_players = [int(x) for x in re.findall(r"\d+", valid_match.group(1))]
        elif "Players:" in observation:
            # Alternative parsing for "Players: Player 0, Player 1, Player 2..."
            players_match = re.search(r"Players: (.*)", observation)
            if players_match:
                alive_players = [int(x) for x in re.findall(r"Player (\d+)", players_match.group(1))]
        elif "choose one player to investigate:" in observation:
            # Parse from investigation choices: [1], [2], [3], [4], [5]
            investigate_match = re.search(r"investigate: (.*)", observation)
            if investigate_match:
                alive_players = [int(x) for x in re.findall(r"\[(\d+)\]", investigate_match.group(1))]
                # Add current player back to alive list
                if player_id_match and int(player_id_match.group(1)) not in alive_players:
                    alive_players.append(int(player_id_match.group(1)))
        
        # Extract day number
        day_match = re.search(r"Day (\d+)", observation)
        day_number = int(day_match.group(1)) if day_match else 1
        
        # Extract mafia teammates
        mafia_teammates = []
        if "Your teammates are:" in observation:
            teammates_match = re.search(r"Your teammates are: (.*)", observation)
            if teammates_match:
                mafia_teammates = [int(x) for x in re.findall(r"Player (\d+)", teammates_match.group(1))]
        
        # Trích xuất kết quả điều tra nếu là detective
        investigation_result = None
        if "IS a Mafia member" in observation or "IS NOT a Mafia member" in observation:
            inv_match = re.search(r"Player (\d+) IS( NOT)? a Mafia member", observation)
            if inv_match:
                player_num = int(inv_match.group(1))
                is_mafia = inv_match.group(2) is None
                investigation_result = (player_num, "Mafia" if is_mafia else "Village")
        
        # Trích xuất lịch sử bỏ phiếu cho strategic analysis
        voting_history = []
        vote_lines = re.findall(r"\[Player (\d+)\] \[(\d+)\]", observation)
        for voter, target in vote_lines:
            voting_history.append({"voter": int(voter), "target": int(target)})
        
        # Trích xuất danh sách các player đã bị xóa sổ
        eliminated_players = []
        eliminated_matches = re.findall(r"Player (\d+) was eliminated", observation)
        for match in eliminated_matches:
            eliminated_players.append(int(match))
        
        # Trích xuất danh sách các player đã bị giết
        killed_players = []
        killed_matches = re.findall(r"Player (\d+) was killed", observation)
        for match in killed_matches:
            killed_players.append(int(match))
        
        # Tracking việc phát ngôn của mình
        utterance_count = self._count_utterances(observation, player_id_match.group(1) if player_id_match else None)

        # Tracking việc đề cập đến detective
        detective_mentions = self._count_detective_mentions(observation)
        
        # Update state
        updated_state = {
            **state,
            "role": role_match.group(1) if role_match else state.get("role"),
            "team": team_match.group(1) if team_match else state.get("team"),
            "phase": current_phase or state.get("phase"),
            "player_id": current_player_id,  # Use persistent player_id
            "alive_players": alive_players or state.get("alive_players", []),
            "day_number": day_number,
            "mafia_teammates": mafia_teammates or state.get("mafia_teammates", []),
            "utterance_count": utterance_count,
            "detective_mentions": detective_mentions,
            "mafia_strategy": state.get("mafia_strategy", "stealth"),
            "speaking_priority": state.get("speaking_priority", "medium"),
            "response_style": state.get("response_style", "analytical"),
        }
        
        # Enhanced context building
        context_parts = []
        if current_phase:
            context_parts.append(f"Current Phase: {current_phase}")
        if updated_state.get("role"):
            context_parts.append(f"Your Role: {updated_state['role']} ({updated_state.get('team', 'Unknown')})")
        if alive_players:
            context_parts.append(f"Alive Players: {alive_players}")
        if investigation_result:
            context_parts.append(f"Investigation: Player {investigation_result[0]} is {investigation_result[1]}")
        if voting_history:
            context_parts.append(f"Recent Votes: {len(voting_history)} votes recorded")
        if eliminated_players:
            context_parts.append(f"Eliminated: {eliminated_players}")
        if killed_players:
            context_parts.append(f"Killed: {killed_players}")
        
        updated_state["context"] = " | ".join(context_parts)
        
        # Store game history for strategic analysis
        game_history = state.get("game_history", [])
        if voting_history:
            game_history.extend(voting_history)
        updated_state["game_history"] = game_history[-20:]  # Keep last 20 events
        
        # Store eliminated/killed players
        all_eliminated = eliminated_players + killed_players
        if all_eliminated:
            updated_state["eliminated_players"] = all_eliminated
        
        # Store investigation results
        if investigation_result:
            inv_results = state.get("investigation_results", {})
            inv_results[investigation_result[0]] = investigation_result[1]
            updated_state["investigation_results"] = inv_results
        
        return updated_state
    
    def _count_utterances(self, observation: str, player_id: str) -> int:
        """Count utterances by the current player"""
        if not player_id:
            return 0
        
        # Count occurrences of player speaking
        pattern = f"Player {player_id}:"
        return observation.count(pattern)
    
    def _count_detective_mentions(self, observation: str) -> int:
        """Count mentions of detective/investigator roles"""
        detective_terms = ["detective", "investigator", "seer", "investigate", "investigation"]
        count = 0
        observation_lower = observation.lower()
        
        for term in detective_terms:
            count += observation_lower.count(term)
        
        return count
    
    def _strategic_thinking(self, state: GameState) -> GameState:
        """Strategic thinking phase using ThinkingAgent"""
        
        try:
            # Perform comprehensive strategic analysis
            strategic_analysis = self.thinking_agent.analyze_game_state(state)
            state["strategic_analysis"] = strategic_analysis
            
            #logger.info(f"Strategic analysis completed: {len(strategic_analysis)} characters")
            
        except Exception as e:
            logger.error(f"Strategic thinking failed: {e}")
            state["strategic_analysis"] = f"Strategic analysis failed: {str(e)}"
        
        return state
    
    def _tactical_planning(self, state: GameState) -> GameState:
        """Tactical planning phase using ThinkingAgent"""
        
        try:
            # Develop role-specific tactical plan
            strategic_analysis = state.get("strategic_analysis", "")
            tactical_plan = self.thinking_agent.develop_tactical_plan(state, strategic_analysis)
            state["tactical_plan"] = tactical_plan
            
            # Extract strategy info from tactical plan text (simplified approach)
            strategy = "stealth"
            speaking_priority = "medium" 
            response_style = "analytical"
            
            # Simple text parsing to extract key info
            if "Strategy: SWINDLE" in tactical_plan.upper():
                strategy = "swindle"
            elif "Strategy: STEALTH" in tactical_plan.upper():
                strategy = "stealth"
                
            if "Speaking Priority: HIGH" in tactical_plan.upper():
                speaking_priority = "high"
            elif "Speaking Priority: LOW" in tactical_plan.upper():
                speaking_priority = "low"
                
            if "Response Style: aggressive" in tactical_plan.lower():
                response_style = "aggressive"
            elif "Response Style: cautious" in tactical_plan.lower():
                response_style = "cautious"
            
            # Update state with tactical decisions
            state["mafia_strategy"] = strategy
            state["speaking_priority"] = speaking_priority
            state["response_style"] = response_style
            
            #logger.info(f"Tactical plan developed: {strategy} strategy")
            
        except Exception as e:
            logger.error(f"Tactical planning failed: {e}")
            state["tactical_plan"] = f"Tactical planning failed: {str(e)}"
        
        return state
    
    def _generate_action(self, state: GameState) -> GameState:
        """Action generation phase using ActingAgent"""
        
        try:
            # Generate response based on tactical plan and strategic analysis
            tactical_plan_text = state.get("tactical_plan", "")
            strategic_analysis = state.get("strategic_analysis", "")
            
            # Create tactical plan dict for acting_agent compatibility
            tactical_plan_dict = {
                "strategy": state.get("mafia_strategy", "stealth"),
                "speaking_priority": state.get("speaking_priority", "medium"),
                "response_style": state.get("response_style", "analytical"),
                "primary_objectives": ["gather_information", "avoid_suspicion"],
                "secondary_objectives": [],
                "text_plan": tactical_plan_text  # Include full text plan
            }
            
            action = self.acting_agent.generate_response(state, tactical_plan_dict, strategic_analysis)
            state["action"] = action
            
            logger.info(f"Action generated ({len(action)} characters)")
            
        except Exception as e:
            logger.error(f"Action generation failed: {e}")
            state["action"] = self._emergency_fallback(state.get("observation", ""))
        
        return state
    
    def _format_output(self, state: GameState) -> GameState:
        """Format final output"""
        
        action = state.get("action", "wait")
        phase = state.get("phase")
        
        # Ensure proper formatting
        if phase == "Day-Discussion":
            # Keep text as is
            if not action or action.strip() == "":
                action = "I'm listening carefully and analyzing the situation."
        
        elif phase in ["Day-Voting", "Night-Mafia", "Night-Doctor", "Night-Detective"]:
            # Ensure [X] format
            if not re.match(r'^\[\d+\]$', action):
                numbers = re.findall(r'\d+', action)
                if numbers:
                    action = f"[{numbers[0]}]"
                else:
                    action = "[0]"
        
        state["action"] = action
        return state
    
    def __call__(self, observation: str) -> str:
        """Main entry point with enhanced multi-agent processing"""
        
        try:
            # Log the incoming observation for debugging
            logger.info(f"Processing observation: {observation}")
            
            initial_state = GameState(
                observation=observation,
                role=None,
                team=None,
                phase=None,
                player_id=None,
                alive_players=[],
                day_number=1,
                suspected_mafia=[],
                trusted_players=[],
                investigation_results={},
                game_history=[],
                vote_history=[],
                mafia_teammates=[],
                action="",
                context="",
                strategic_analysis={},
                tactical_plan={},
                utterance_count=0,
                detective_mentions=0,
                mafia_strategy="stealth",
                speaking_priority="medium",
                response_style="analytical"
            )
            
            # Run multi-agent workflow
            try:
                result = self.workflow.invoke(initial_state)
                action = result.get("action", "")
                
                # Update game memory
                self._update_game_memory(result)
                
                # Validate action format
                if not action or action.strip() == "":
                    logger.warning("Empty action received, using fallback")
                    return "I'm analyzing the situation strategically."
                
                logger.info(f"Generated action: {action}")
                return action
                
            except Exception as workflow_error:
                logger.error(f"Workflow error: {workflow_error}")
                # Try simple fallback logic based on observation
                return self._emergency_fallback(observation)
            
        except Exception as e:
            logger.error(f"Critical error in MafiaLangGraphAgentV3: {e}")
            return self._emergency_fallback(observation)
    
    def _update_game_memory(self, state: GameState):
        """Update game memory with strategic insights"""
        
        player_id = state.get("player_id")
        strategic_analysis = state.get("strategic_analysis", {})
        tactical_plan = state.get("tactical_plan", {})
        
        if player_id:
            # Update utterance tracking
            self.game_memory["utterance_tracking"][player_id] = state.get("utterance_count", 0)
            
            # Update detective mentions
            self.game_memory["detective_mentions"][player_id] = state.get("detective_mentions", 0)
            
            # Update strategy history
            self.game_memory["strategy_history"].append({
                "turn": len(self.game_memory["strategy_history"]) + 1,
                "strategy": state.get("mafia_strategy"),
                "speaking_priority": state.get("speaking_priority"),
                "response_style": state.get("response_style")
            })
            
            # Keep only recent history
            if len(self.game_memory["strategy_history"]) > 10:
                self.game_memory["strategy_history"] = self.game_memory["strategy_history"][-10:]
    
    def _emergency_fallback(self, observation: str) -> str:
        """Smart emergency fallback when all else fails"""
        
        logger.warning("Using emergency fallback due to API failures")
        
        # Extract role information for context
        role = None
        role_match = re.search(r"Your role: (\w+)", observation)
        if role_match:
            role = role_match.group(1)
        
        # Simple pattern matching for emergency responses
        if "Voting phase" in observation or "submit one vote" in observation:
            # Extract valid players and vote strategically
            valid_match = re.search(r"Valid.*?(\[.*?\])", observation)
            if valid_match:
                valid_players = re.findall(r"\d+", valid_match.group(1))
                if valid_players:
                    # Smart voting based on role
                    if role == "Mafia":
                        # Mafia tries to avoid voting for teammates
                        teammates_match = re.search(r"teammates are: (.*)", observation)
                        if teammates_match:
                            teammate_ids = re.findall(r"Player (\d+)", teammates_match.group(1))
                            non_teammates = [p for p in valid_players if p not in teammate_ids]
                            if non_teammates:
                                target = random.choice(non_teammates)
                                logger.info(f"Emergency Mafia vote (avoiding teammates): Player {target}")
                                return f"[{target}]"
                    
                    # Default: vote for anyone
                    target = random.choice(valid_players)
                    logger.info(f"Emergency vote: Player {target}")
                    return f"[{target}]"
            return "[0]"
        
        elif "Night has fallen" in observation or "agree on a victim" in observation:
            # Night phase - try to extract valid targets
            valid_match = re.search(r"Valid targets.*?(\[.*?\])", observation)
            if valid_match:
                valid_players = re.findall(r"\d+", valid_match.group(1))
                if valid_players:
                    target = random.choice(valid_players)
                    logger.info(f"Emergency night action: Player {target}")
                    return f"[{target}]"
            return "[0]"
        
        else:
            # Discussion phase - role-based responses
            if role == "Mafia":
                fallback_phrases = [
                    "I'm analyzing the voting patterns to identify suspicious behavior.",
                    "Based on the evidence, I think we should focus on the most logical suspects.",
                    "Let me consider the strategic implications of each player's actions.",
                    "I believe we need to examine the behavioral inconsistencies more carefully."
                ]
            elif role == "Detective":
                fallback_phrases = [
                    "I'm gathering evidence to build a comprehensive case against the mafia.",
                    "The investigation results suggest we should focus on specific behavioral patterns.",
                    "I've identified several concerning inconsistencies that warrant further analysis.",
                    "Based on my analysis, I recommend we prioritize the most suspicious players."
                ]
            elif role == "Doctor":
                fallback_phrases = [
                    "I'm evaluating the threat landscape to optimize our defensive strategy.",
                    "The village needs to coordinate effectively to counter the mafia's tactics.",
                    "I'm monitoring the situation to identify who might need protection.",
                    "We should consider the strategic implications of each elimination decision."
                ]
            else:  # Villager
                fallback_phrases = [
                    "I'm analyzing the discussion to identify the most suspicious behaviors.",
                    "The evidence suggests we should focus on logical deduction and fact-based reasoning.",
                    "I believe we need to examine the voting patterns and behavioral inconsistencies.",
                    "Let me contribute to building a strong case against the most likely mafia members."
                ]
            
            response = random.choice(fallback_phrases)
            logger.info(f"Emergency discussion response ({role})")
            return response
