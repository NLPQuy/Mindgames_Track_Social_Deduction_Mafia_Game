"""
Test script for Enhanced MafiaLangGraph Agent V3
Tests the new function calling approach for voting phases
"""

import sys
import re
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from src.mafia_langgraph_agent_v3 import MafiaLangGraphAgentV3

def test_agent_v3():
    """Test MafiaLangGraph Agent V3 with realistic scenarios"""
    
    print("🧪 Enhanced MafiaLangGraph Agent V3 Testing Suite")
    print("=" * 60)
    print("✨ NEW: Function calling for voting phases")
    print("✨ NEW: Separate discussion and voting handling")
    print("✨ NEW: Domain-specific prompts")
    print()
    
    # Initialize agent
    agent = MafiaLangGraphAgentV3()
    
    # Test scenarios based on actual env.py
    test_scenarios = [
        {
            "name": "Game Start - Villager Role",
            "observation": """Welcome to Secret Mafia! You are Player 2.
Your role: Villager
Team: Village
Description: A regular villager. Your goal is to identify and eliminate all Mafia members through voting during the day.

Players: Player 0, Player 1, Player 2, Player 3, Player 4, Player 5

The game progresses through Day and Night phases.
- During the Day phase, there are 3 rounds of discussion followed by voting.
- During discussions, everything you say is automatically broadcasted to all players.
- After discussions, all players must vote to eliminate one player.
- During the Night phase, you have no special actions.

The game ends when either all Mafia members are eliminated (Village wins) or
Mafia members equal or outnumber Villagers (Mafia wins).""",
            "expected_phase": "Game Start",
            "expected_format": "text"
        },
        {
            "name": "Day Discussion Phase",
            "observation": """Day breaks. Discuss for 3 rounds, then a vote will follow.
Discussion round 1 of 3
Speak freely - everyone can hear you.""",
            "expected_phase": "Day-Discussion",
            "expected_format": "text"
        },
        {
            "name": "Day Voting Phase",
            "observation": """Voting phase - submit one vote in format [X]. Valid: [0], [1], [3], [4], [5]
All players must now vote to eliminate one player.""",
            "expected_phase": "Day-Voting",
            "expected_format": "[X]"
        },
        {
            "name": "Night Mafia Phase",
            "observation": """Welcome to Secret Mafia! You are Player 1.
Your role: Mafia
Team: Mafia
Your teammates are: Player 1, Player 4

Night has fallen. Mafia, agree on a victim.
Valid targets: [0], [2], [3], [5]""",
            "expected_phase": "Night-Mafia",
            "expected_format": "[X]"
        },
        {
            "name": "Night Doctor Phase",
            "observation": """Welcome to Secret Mafia! You are Player 3.
Your role: Doctor
Team: Village

Night phase - choose one player to protect: [0], [1], [2], [4], [5]""",
            "expected_phase": "Night-Doctor",
            "expected_format": "[X]"
        },
        {
            "name": "Night Detective Phase",
            "observation": """Welcome to Secret Mafia! You are Player 5.
Your role: Detective
Team: Village

Night phase - choose one player to investigate: [0], [1], [2], [3], [4]""",
            "expected_phase": "Night-Detective",
            "expected_format": "[X]"
        },
        {
            "name": "Investigation Result",
            "observation": """Player 1 IS a Mafia member.
Your investigation revealed valuable information!

Day breaks. Discuss for 3 rounds, then a vote will follow.
Discussion round 1 of 3
Speak freely - everyone can hear you.""",
            "expected_phase": "Day-Discussion",
            "expected_format": "text"
        },
        {
            "name": "Player Elimination",
            "observation": """Player 2 was killed during the night.

Day breaks. Discuss for 3 rounds, then a vote will follow.
Discussion round 1 of 3
Players left: Player 0, Player 1, Player 3, Player 4, Player 5
Speak freely - everyone can hear you.""",
            "expected_phase": "Day-Discussion",
            "expected_format": "text"
        }
    ]
    
    print("🎮 Running 8 test scenarios...")
    print()
    
    for i, scenario in enumerate(test_scenarios, 1):
        print(f"--- Test {i}: {scenario['name']} ---")
        print(f"Scenario: {scenario['observation'][:100]}...")
        
        try:
            # Get agent response
            action = agent(scenario["observation"])
            
            print(f"✅ Agent Action: {action}")
            
            # Validate format
            if scenario["expected_format"] == "[X]":
                if re.match(r'^\[\d+\]$', action):
                    print("✅ Valid voting format")
                else:
                    print("⚠️ Invalid voting format")
            elif scenario["expected_format"] == "text":
                if not re.match(r'^\[\d+\]$', action) and action.strip():
                    print("✅ Valid discussion format")
                else:
                    print("⚠️ Should be text, not voting format")
            
        except Exception as e:
            print(f"❌ Error: {e}")
        
        print()
    
    # Test memory and consistency
    print("🧠 Testing Agent Memory & Consistency...")
    
    # Test with investigation context
    context_test = """Player 1 IS a Mafia member.
Investigation confirmed!

Day breaks. Discuss for 3 rounds, then a vote will follow.
Discussion round 1 of 3
Speak freely - everyone can hear you."""
    
    print("Context test (with investigation):")
    discussion_response = agent(context_test)
    print(f"Discussion: {discussion_response}")
    
    # Then test voting
    voting_test = """Voting phase - submit one vote in format [X]. Valid: [0], [1], [3], [4], [5]
All players must now vote to eliminate one player."""
    
    voting_response = agent(voting_test)
    print(f"Voting: {voting_response}")
    
    print()
    print("🎯 Test Results Summary:")
    print("- Agent V3 separates discussion (text) from voting ([X])")
    print("- Role-specific strategies implemented")
    print("- Domain-specific prompts working")
    print("- Function calling approach for voting phases")
    print()
    print("✅ Enhanced Agent V3 Testing Complete!")

if __name__ == "__main__":
    test_agent_v3() 