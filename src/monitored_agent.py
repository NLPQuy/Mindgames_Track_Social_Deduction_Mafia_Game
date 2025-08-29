"""
Monitored Agent Wrapper
Wrapper để tích hợp game monitoring vào agent
"""

import re
import json
import time
from mafia_langgraph_agent_v3 import Agent
from game_monitor import GameMonitor

class MonitoredAgent:
    """
    Wrapper class để monitor agent actions và game events
    """
    
    def __init__(self):
        self.agent = Agent()
        self.monitor = GameMonitor()
        self.player_id = None
        self.game_id = None
        self.last_phase = None
        
        # Start full monitoring including console capture
        self.monitor.start_monitoring()
        

        
    def __call__(self, observation: str) -> str:
        """
        Main entry point với monitoring
        """
        # THÊM: Print raw observation để debug format
        print("\n" + "="*80)
        print("🔍 RAW OBSERVATION DEBUG:")
        print(f"📄 Type: {type(observation)}")
        print("📝 Full Content (không truncate):")
        print("📝 START OF OBSERVATION:")
        print(observation)
        print("📝 END OF OBSERVATION")
        print("="*80 + "\n")
        
        # 🔧 FIX: Chỉ sử dụng 1 phương thức parsing chính để tránh duplicate
        # self._parse_improved_player_messages(observation)  #  REMOVED: Causes duplicate
        
        # Parse observation để extract info (bao gồm cả messages)
        self._parse_and_monitor_observation(observation)
        
        # ENHANCED: Log tất cả player responses từ observation
        self.monitor.log_all_player_responses(observation)
        
        # Log observation
        if self.player_id is not None:
            self.monitor.log_observation(self.player_id, observation)
        
        # Get agent response
        action = self.agent(observation)
        
        # Monitor action
        self._monitor_action(action, observation)
        
        # THÊM: Capture thinking agent analysis nếu có
        self._capture_thinking_analysis()
        
        return action
    
    def _parse_improved_player_messages(self, observation: str):
        """Parse player messages từ observation với format thực tế"""
        try:
            import re
            
            print("[DEBUG] 🔧 Starting improved player message parsing...")
            
            # Pattern 1: [Player X] [long message in brackets] - multi-line support
            pattern1 = r'\[Player (\d+)\]\s*\[([^\]]*(?:\][^\]]*)*?)\]'
            matches1 = re.findall(pattern1, observation, re.DOTALL)
            
            for player_id, message in matches1:
                player_id = int(player_id)
                message = message.strip()
                if message:
                    # Check if this is the user's player
                    is_me = (player_id == self.player_id)
                    self.monitor.log_player_action(player_id, message, 'chat_message', {'is_me': is_me})
                    me_indicator = " (me)" if is_me else ""
                    print(f"[DEBUG] ✅ Pattern1 - Player {player_id}{me_indicator}:")
                    print(f"📝 FULL MESSAGE: {message}")
                    print("─" * 40)
            
            # Pattern 2: [Player X] message content (không trong brackets)
            pattern2 = r'\[Player (\d+)\]\s*(?!\[)([^[]*?)(?=\n\[(?:Player|GAME)|$)'
            matches2 = re.findall(pattern2, observation, re.DOTALL)
            
            for player_id, message in matches2:
                player_id = int(player_id)
                message = message.strip()
                if message and len(message) > 5:  # Skip very short messages
                    # Check if not already captured in pattern1
                    duplicate = any(m[1].strip().startswith(message.strip()[:20]) for m in matches1)
                    if not duplicate:
                        # Check if this is the user's player
                        is_me = (player_id == self.player_id)
                        self.monitor.log_player_action(player_id, message, 'chat_message', {'is_me': is_me})
                        me_indicator = " (me)" if is_me else ""
                        print(f"[DEBUG] ✅ Pattern2 - Player {player_id}{me_indicator}:")
                        print(f"📝 FULL MESSAGE: {message}")
                        print("─" * 40)
            
            # Pattern 3: [GAME] system messages - improved
            pattern3 = r'\[GAME\]\s*([^[]*?)(?=\n\[(?:Player|GAME)|$)'
            matches3 = re.findall(pattern3, observation, re.DOTALL)
            
            for message in matches3:
                message = message.strip()
                if message and len(message) > 3:  # Skip very short system messages
                    self.monitor.log_system_message(message)
                    print(f"[DEBUG] ✅ Pattern3 - System:")
                    print(f"📝 FULL MESSAGE: {message}")
                    print("─" * 40)
            
            total_messages = len(matches1) + len(matches2) + len(matches3)
            print(f"[DEBUG] 🎯 Total parsed messages: {total_messages}")
            
        except Exception as e:
            print(f"[DEBUG] ❌ Error in improved parsing: {e}")
    
    def _capture_thinking_analysis(self):
        """Capture thinking agent analysis và hiển thị lên web monitor"""
        try:
            print(f"[DEBUG] 🔍 Agent structure debug:")
            print(f"  - self.agent type: {type(self.agent)}")
            print(f"  - hasattr(self.agent, 'agent'): {hasattr(self.agent, 'agent')}")
            print(f"  - hasattr(self.agent, 'thinking_agent'): {hasattr(self.agent, 'thinking_agent')}")
            
            thinking_agent = None
            
            # Try different access paths
            if hasattr(self.agent, 'thinking_agent'):
                thinking_agent = self.agent.thinking_agent
                print(f"[DEBUG] ✅ Found thinking_agent directly on self.agent")
            elif hasattr(self.agent, 'agent') and hasattr(self.agent.agent, 'thinking_agent'):
                thinking_agent = self.agent.agent.thinking_agent
                print(f"[DEBUG] ✅ Found thinking_agent on self.agent.agent")
            else:
                print(f"[DEBUG] ❌ Could not find thinking_agent")
                return
            
            if thinking_agent:
                
                # Check strategic analysis cache
                if hasattr(thinking_agent, 'analysis_cache') and thinking_agent.analysis_cache:
                    strategic_analysis = thinking_agent.analysis_cache
                    
                    # Log strategic analysis
                    if self.player_id is not None:
                        print(f"[DEBUG] 📊 Raw strategic analysis ({len(strategic_analysis)} characters)")
                        analysis_text = self._format_thinking_analysis(strategic_analysis, "Strategic")
                        self.monitor.log_player_action(
                            self.player_id, 
                            analysis_text, 
                            'thinking_analysis',
                            {'is_me': True, 'is_thinking': True}
                        )
                        print(f"[DEBUG] 🧠 Captured strategic analysis for Player {self.player_id}")
                        print(f"📝 STRATEGIC FULL ({len(analysis_text)} chars): {analysis_text}")
                        print("─" * 40)
                        
                        # Clear cache to avoid duplicate display
                        thinking_agent.analysis_cache = None
                
                # Check tactical planning cache
                if hasattr(thinking_agent, 'tactical_cache') and thinking_agent.tactical_cache:
                    tactical_plan = thinking_agent.tactical_cache
                    
                    # Log tactical planning
                    if self.player_id is not None:
                        print(f"[DEBUG] 📊 Raw tactical plan ({len(tactical_plan)} characters)")
                        tactical_text = self._format_thinking_analysis(tactical_plan, "Tactical")
                        self.monitor.log_player_action(
                            self.player_id, 
                            tactical_text, 
                            'thinking_analysis',
                            {'is_me': True, 'is_thinking': True}
                        )
                        print(f"[DEBUG] 🧠 Captured tactical plan for Player {self.player_id}")
                        #print(f"📝 TACTICAL FULL ({len(tactical_text)} chars): {tactical_text}")
                        print("─" * 40)
                        
                        # Clear cache to avoid duplicate display
                        thinking_agent.tactical_cache = None
                        
        except Exception as e:
            print(f"[DEBUG] ❌ Error capturing thinking analysis: {e}")
    
    def _format_thinking_analysis(self, analysis, analysis_type: str = "Analysis") -> str:
        """Format thinking analysis cho display"""
        try:
            # Handle both text format (new) and dict format (legacy compatibility)
            if isinstance(analysis, str):
                # New text format - just add header and return the formatted text
                formatted = f"🧠 {analysis_type.upper()} ANALYSIS:\n\n"
                formatted += analysis
                return formatted
            
            # Legacy dict format handling (for backward compatibility)
            formatted = f"🧠 {analysis_type.upper()} ANALYSIS:\n\n"
            
            if 'player_profiles' in analysis:
                formatted += "👥 Player Profiles:\n"
                profiles = analysis['player_profiles']
                if isinstance(profiles, dict):
                    for player_id, profile in profiles.items():
                        if isinstance(profile, dict):
                            profile_text = profile.get('summary', profile.get('analysis', str(profile)))
                        else:
                            profile_text = str(profile)
                        formatted += f"  Player {player_id}: {profile_text}\n"
                else:
                    formatted += f"  {profiles}\n"
                formatted += "\n"
            
            if 'threat_assessment' in analysis:
                formatted += "⚠️ Threat Assessment:\n"
                threats = analysis['threat_assessment']
                if isinstance(threats, dict):
                    for key, value in threats.items():
                        formatted += f"  {key}: {value}\n"
                else:
                    formatted += f"  {threats}\n"
                formatted += "\n"
            
            if 'recommended_strategy' in analysis:
                formatted += "💭 Strategy:\n"
                formatted += f"  {analysis['recommended_strategy']}\n\n"
            
            # Tactical plan specific content
            if 'strategy' in analysis:
                formatted += "🎯 Tactical Strategy:\n"
                formatted += f"  {analysis['strategy']}\n\n"
            
            if 'speaking_priority' in analysis:
                formatted += "🗣️ Speaking Priority:\n"
                formatted += f"  {analysis['speaking_priority']}\n\n"
            
            if 'target_priority' in analysis:
                formatted += "🎯 Target Priority:\n"
                if isinstance(analysis['target_priority'], list):
                    for target in analysis['target_priority']:
                        formatted += f"  - {target}\n"
                else:
                    formatted += f"  {analysis['target_priority']}\n"
                formatted += "\n"
            
            # Add any other keys that might be present (only for dict format)
            if isinstance(analysis, dict):
                skip_keys = {'player_profiles', 'threat_assessment', 'recommended_strategy', 'strategy', 'speaking_priority', 'target_priority'}
                for key, value in analysis.items():
                    if key not in skip_keys:
                        formatted += f"📋 {key.replace('_', ' ').title()}:\n"
                        if isinstance(value, (dict, list)):
                            # Don't truncate for thinking analysis - show full content
                            formatted += f"  {str(value)}\n"
                        else:
                            formatted += f"  {value}\n"
                        formatted += "\n"
            
            return formatted.strip()
            
        except Exception as e:
            print(f"[DEBUG] ❌ Format error: {e}")
            print(f"[DEBUG] ❌ Analysis type: {type(analysis)}")
            print(f"[DEBUG] ❌ Analysis content: {analysis}")
            return f"🧠 {analysis_type.upper()}: {str(analysis)}"
    
    def _parse_and_monitor_observation(self, observation: str):
        """Parse observation và extract thông tin cho monitoring"""
        
        # Extract player ID
        player_id_match = re.search(r"You are Player (\d+)", observation)
        if player_id_match:
            self.player_id = int(player_id_match.group(1))
        
        # Extract role và team
        role_match = re.search(r"Your role: (\w+)", observation)
        team_match = re.search(r"Team: (\w+)", observation)
        
        if role_match and team_match and self.player_id is not None:
            self.monitor.set_player_role(self.player_id, role_match.group(1), team_match.group(1))
        
        # Extract phase
        phase = self._detect_phase(observation)
        if phase and phase != self.last_phase:
            # Extract day number
            day_match = re.search(r"Day (\d+)", observation)
            day_number = int(day_match.group(1)) if day_match else None
            
            self.monitor.set_game_phase(phase, day_number)
            self.last_phase = phase
        
        # Parse player messages và votes
        self._parse_player_communications(observation)
        
        # Detect game events
        self._detect_game_events(observation)
    
    def _detect_phase(self, observation: str) -> str:
        """Detect current game phase"""
        phase_patterns = {
            "Day-Voting": r"Voting phase.*submit one vote",
            "Day-Discussion": r"Day breaks.*Discuss for",
            "Night-Mafia": r"Night has fallen.*Mafia.*agree on a victim",
            "Night-Doctor": r"Night phase.*choose one player to protect",
            "Night-Detective": r"Night phase.*choose one player to investigate"
        }
        
        for phase, pattern in phase_patterns.items():
            if re.search(pattern, observation, re.DOTALL | re.IGNORECASE):
                return phase
        
        return None
    
    def _parse_player_communications(self, observation: str):
        """Parse player communications từ observation - enhanced để capture đúng JSON structure"""
        
        try:
            print(f"[DEBUG] Full observation length: {len(observation)}")
            
            # Method 1: Parse JSON structure với "observation" key
            if '"observation":' in observation:
                self._parse_json_observation(observation)
            
            # Method 2: Parse observation array trực tiếp nếu có array structure
            elif observation.strip().startswith('['):
                self._parse_observation_array(observation)
            
            # Method 3: Parse direct player messages từ terminal output  
            self._parse_direct_messages(observation)
            
        except Exception as e:
            print(f"Error parsing player communications: {e}")
    
    def _parse_json_observation(self, observation: str):
        """Parse JSON structure chứa observation array - improved"""
        try:
            import json
            import re
            
            # Method 1: Tìm pattern {"command": "observation", "observation": [...], "player_id": X}
            # Improved để capture cả nested arrays
            observation_pattern = r'"observation":\s*(\[\s*\[.*?\]\s*(?:\s*,\s*\[.*?\]\s*)*\])\s*(?:,\s*"player_id":|$)'
            
            match = re.search(observation_pattern, observation, re.DOTALL)
            if match:
                array_str = match.group(1)
                print(f"[DEBUG] Found observation pattern, parsing: {array_str[:100]}...")
                try:
                    observation_array = json.loads(array_str)
                    print(f"[DEBUG] Successfully parsed {len(observation_array)} observation items")
                    self._process_observation_array(observation_array)
                    return
                except json.JSONDecodeError as e:
                    print(f"[DEBUG] JSON decode error: {e}")
            
            # Method 2: Tìm bất kỳ array nào có format [[player_id, "message", round], ...]
            # Improved regex để handle complex messages với escaped quotes
            array_pattern = r'\[\s*\[\s*-?\d+\s*,\s*"(?:[^"\\]|\\.)*"\s*,\s*\d+\s*\](?:\s*,\s*\[\s*-?\d+\s*,\s*"(?:[^"\\]|\\.)*"\s*,\s*\d+\s*\])*\s*\]'
            
            array_match = re.search(array_pattern, observation, re.DOTALL)
            if array_match:
                array_str = array_match.group(0)
                print(f"[DEBUG] Found array pattern, parsing: {array_str[:100]}...")
                try:
                    observation_array = json.loads(array_str)
                    print(f"[DEBUG] Successfully parsed {len(observation_array)} observation items from pattern")
                    self._process_observation_array(observation_array)
                    return
                except json.JSONDecodeError as e:
                    print(f"[DEBUG] Array pattern JSON decode error: {e}")
            
            # Method 3: Thử parse complete JSON từ observation string
            json_pattern = r'\{[^{}]*"observation":\s*\[[^\]]*\][^{}]*\}'
            json_match = re.search(json_pattern, observation, re.DOTALL)
            if json_match:
                json_str = json_match.group(0)
                print(f"[DEBUG] Found complete JSON, parsing: {json_str[:100]}...")
                try:
                    data = json.loads(json_str)
                    if 'observation' in data and isinstance(data['observation'], list):
                        print(f"[DEBUG] Successfully parsed complete JSON with {len(data['observation'])} items")
                        self._process_observation_array(data['observation'])
                        return
                except json.JSONDecodeError as e:
                    print(f"[DEBUG] Complete JSON parse error: {e}")
            
            # Method 4: Fallback - parse cách cũ
            print("[DEBUG] No patterns matched, using fallback method")
            obs_key_pos = observation.find('"observation":')
            if obs_key_pos != -1:
                array_start = observation.find('[', obs_key_pos)
                if array_start != -1:
                    self._parse_observation_array(observation[array_start:])
            
        except Exception as e:
            print(f"Error parsing JSON observation: {e}")
    
    def _process_observation_array(self, observation_array):
        """Process parsed observation array"""
        try:
            print(f"[DEBUG] Processing {len(observation_array)} observation items")
            
            for item in observation_array:
                if isinstance(item, list) and len(item) >= 2:
                    player_id = item[0]
                    message = item[1]
                    
                    if player_id == -1:
                        # System message
                        self.monitor.log_system_message(message)
                        print(f"[DEBUG] ✅ System: {message[:80]}...")
                    else:
                        # Player message
                        self._process_player_message(player_id, message)
                        print(f"[DEBUG] ✅ Player {player_id}: {message[:80]}...")
            
        except Exception as e:
            print(f"Error processing observation array: {e}")
    
    def _parse_observation_array(self, array_str: str):
        """Parse observation array theo format thực tế: [player_id, "message", round]"""
        try:
            print(f"[DEBUG] Raw observation array: {array_str[:300]}...")
            
            # Import json để parse properly
            import json
            
            try:
                # Thử parse trực tiếp observation array
                # Tìm observation array trong JSON
                json_start = array_str.find('[')
                if json_start != -1:
                    # Extract và parse array
                    array_content = array_str[json_start:]
                    
                    # Tìm end của array (matching brackets)
                    bracket_count = 0
                    array_end = 0
                    for i, char in enumerate(array_content):
                        if char == '[':
                            bracket_count += 1
                        elif char == ']':
                            bracket_count -= 1
                            if bracket_count == 0:
                                array_end = i + 1
                                break
                    
                    if array_end > 0:
                        array_json = array_content[:array_end]
                        print(f"[DEBUG] Extracted array: {array_json[:200]}...")
                        
                        # Parse JSON array
                        observation_array = json.loads(array_json)
                        
                        # Process từng item trong array
                        for item in observation_array:
                            if isinstance(item, list) and len(item) >= 2:
                                player_id = item[0]
                                message = item[1]
                                
                                if player_id == -1:
                                    # System message
                                    self.monitor.log_system_message(message)
                                    print(f"[DEBUG] System message: {message[:100]}...")
                                else:
                                    # Player message
                                    self._process_player_message(player_id, message)
                                    print(f"[DEBUG] Player {player_id} message: {message[:100]}...")
            
            except json.JSONDecodeError:
                # Fallback to regex parsing
                print("[DEBUG] JSON parsing failed, using regex fallback")
                self._parse_with_regex_fallback(array_str)
                    
        except Exception as e:
            print(f"Error parsing observation array: {e}")
            # Last resort fallback
            self._parse_with_regex_fallback(array_str)
    
    def _parse_with_regex_fallback(self, array_str: str):
        """Fallback regex parsing method"""
        try:
            print("[DEBUG] Using regex fallback parsing")
            
            # Pattern để match format: [player_id, "message", round]
            # Bao gồm cả -1 cho system messages
            pattern = r'\[(-?\d+), "([^"]*(?:\\"[^"]*)*)", \d+\]'
            matches = re.findall(pattern, array_str, re.DOTALL)
            
            print(f"[DEBUG] Regex found {len(matches)} matches")
            
            for player_id_str, message in matches:
                player_id = int(player_id_str)
                print(f"[DEBUG] Processing: Player {player_id}: {message[:50]}...")
                
                if player_id == -1:
                    # System message
                    self.monitor.log_system_message(message)
                else:
                    # Player message
                    self._process_player_message(player_id, message)
            
            # Thử pattern khác nếu không tìm thấy gì
            if len(matches) == 0:
                # Pattern đơn giản hơn
                simple_pattern = r'\[(-?\d+), "([^"]+)"'
                simple_matches = re.findall(simple_pattern, array_str)
                print(f"[DEBUG] Simple pattern found {len(simple_matches)} matches")
                
                for player_id_str, message in simple_matches:
                    player_id = int(player_id_str)
                    if player_id == -1:
                        self.monitor.log_system_message(message)
                    else:
                        self._process_player_message(player_id, message)
            
        except Exception as e:
            print(f"Error in regex fallback: {e}")
    

    
    def _parse_complex_messages(self, array_str: str):
        """Parse complex message structures - deprecated, kept for compatibility"""
        pass
    
    def _parse_direct_messages(self, observation: str):
        """Parse direct player messages từ format khác"""
        try:
            # Parse lines có format "Player X: message"
            lines = observation.split('\n')
            for line in lines:
                # Pattern: Player X said: "message" hoặc Player X: message
                player_msg_pattern = r'Player (\d+)(?:\s+said)?:\s*(.+)'
                match = re.match(player_msg_pattern, line.strip())
                if match:
                    player_id, message = match.groups()
                    self._process_player_message(int(player_id), message.strip())
        
        except Exception as e:
            print(f"Error parsing direct messages: {e}")
    
    def _process_player_message(self, player_id: int, message: str):
        """Process một player message"""
        try:
            # Clean message
            message = message.strip().strip('"').strip("'")
            
            if not message or message.startswith('[GAME]'):
                return
                
            # Check if it's a vote
            vote_pattern = r'(?:vote|voting).*?\[(\d+)\]|^\[(\d+)\]$'
            vote_match = re.search(vote_pattern, message, re.IGNORECASE)
            
            if vote_match:
                target = int(vote_match.group(1) or vote_match.group(2))
                self.monitor.log_vote(player_id, target, f"Vote extracted from: {message[:50]}...")
            else:
                # It's a discussion message
                self.monitor.log_player_action(player_id, message, 'discussion')
                
        except Exception as e:
            print(f"Error processing player message: {e}")
    
    def _detect_game_events(self, observation: str):
        """Detect và log system game events"""
        
        # Game start
        if "Welcome to Secret Mafia" in observation and not self.game_id:
            # Extract game ID nếu có
            game_id_match = re.search(r"game[_\s]*id[:\s]*(\d+)", observation, re.IGNORECASE)
            self.game_id = game_id_match.group(1) if game_id_match else f"game_{int(time.time())}"
            self.monitor.start_game(self.game_id)
        
        # Player eliminations
        eliminated_matches = re.findall(r"Player (\d+) was eliminated", observation)
        for player_id in eliminated_matches:
            self.monitor.log_system_message(f"Player {player_id} was eliminated")
        
        # Player kills
        killed_matches = re.findall(r"Player (\d+) was killed", observation)
        for player_id in killed_matches:
            self.monitor.log_system_message(f"Player {player_id} was killed")
        
        # Investigation results
        if "IS a Mafia member" in observation or "IS NOT a Mafia member" in observation:
            inv_match = re.search(r"Player (\d+) IS( NOT)? a Mafia member", observation)
            if inv_match:
                player_num = inv_match.group(1)
                is_mafia = inv_match.group(2) is None
                result = "Mafia" if is_mafia else "Village"
                self.monitor.log_system_message(f"Investigation: Player {player_num} is {result}")
        
        # Game over
        if "game_over" in observation or "Game over" in observation:
            result_match = re.search(r"outcome.*?['\"](\w+)['\"]", observation)
            reason_match = re.search(r"reason.*?['\"]([^'\"]*)['\"]", observation)
            
            result = result_match.group(1) if result_match else "unknown"
            reason = reason_match.group(1) if reason_match else None
            
            self.monitor.end_game(result, reason)
    
    def _monitor_action(self, action: str, observation: str):
        """Monitor agent action"""
        
        if self.player_id is None:
            return
        
        # Determine action type
        action_type = "unknown"
        
        if re.match(r'^\[\d+\]$', action.strip()):
            action_type = "vote"
            # Extract target
            target_match = re.search(r'\[(\d+)\]', action)
            if target_match:
                target = int(target_match.group(1))
                self.monitor.log_vote(self.player_id, target, "Agent decision")
        elif "Voting phase" in observation:
            action_type = "vote_response"
        elif "Night" in observation:
            action_type = "night_action"
        elif "Day" in observation:
            action_type = "discussion"
        
        # Log action
        self.monitor.log_player_action(self.player_id, action, action_type)
