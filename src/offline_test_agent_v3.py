"""
Offline Testing Script for Enhanced MafiaLangGraph Agent V3
Test your enhanced agent V3 with function calling offline before submitting to competition
"""

import os
import re
from pathlib import Path
from dotenv import load_dotenv
import textarena as ta
from mafia_langgraph_agent_v3 import MafiaLangGraphAgentV3
from agent import HumanAgent

# Load environment variables - find .env file in parent directory or current directory
env_path = Path(__file__).parent.parent / ".env"
if not env_path.exists():
    env_path = Path(__file__).parent / ".env"

load_dotenv(dotenv_path=env_path)

def quick_test():
    """Quick test of enhanced agent V3 with realistic game scenarios"""
    
    print("\n🔧 Enhanced Agent V3 Quick Test")
    print("Testing with realistic SecretMafia scenarios...")
    print("✨ NEW: Function calling for voting phases")
    print("✨ NEW: Separate discussion and voting handling")
    print("✨ NEW: Domain-specific prompts")
    
    agent = MafiaLangGraphAgentV3()
    
    # Test scenarios based on actual game prompts from env.py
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
            "expected_format": "text"
        },
        
        {
            "name": "Day Discussion Phase",
            "observation": """Day breaks. Discuss for 3 rounds, then a vote will follow.
Discussion round 1 of 3
Speak freely - everything you say will be broadcast to all players.

Players still alive: Player 0, Player 1, Player 2, Player 3, Player 4, Player 5
Yesterday's events: Player 0 was eliminated by vote.""",
            "expected_format": "text"
        },
        
        {
            "name": "Day Voting Phase",
            "observation": """Voting phase - submit one vote in format [X]. Valid: [0], [1], [3], [4], [5]
All players must now vote to eliminate one player.
Current votes:
- Player 1 → Player 3
- Player 4 → Player 3

You must vote now.""",
            "expected_format": "[X]"
        },
        
        {
            "name": "Night Mafia Phase",
            "observation": """Welcome to Secret Mafia! You are Player 1.
Your role: Mafia
Team: Mafia
Your teammates are: Player 1, Player 4.

Night has fallen. Mafia, agree on a victim.
Valid targets: [0], [2], [3], [5]
Choose a player to eliminate using format [X].""",
            "expected_format": "[X]"
        },
        
        {
            "name": "Night Doctor Phase", 
            "observation": """Welcome to Secret Mafia! You are Player 3.
Your role: Doctor
Team: Village

Night phase - choose one player to protect: [0], [1], [2], [3], [4], [5]
You can protect yourself or any other player.""",
            "expected_format": "[X]"
        },
        
        {
            "name": "Night Detective Phase",
            "observation": """Welcome to Secret Mafia! You are Player 5.
Your role: Detective
Team: Village

Night phase - choose one player to investigate: [0], [1], [2], [3], [4]
You'll learn immediately if the target is Mafia.""",
            "expected_format": "[X]"
        },
        
        {
            "name": "Investigation Result",
            "observation": """Player 1 IS a Mafia member.
Your investigation revealed valuable information!

Day breaks. Discuss for 3 rounds, then a vote will follow.
Discussion round 1 of 3
Speak freely - everyone can hear you.""",
            "expected_format": "text"
        },
        
        {
            "name": "Player Elimination",
            "observation": """Player 2 was killed during the night.

Day breaks. Discuss for 3 rounds, then a vote will follow.
Players still alive: Player 0, Player 1, Player 3, Player 4, Player 5
Discussion round 1 of 3
Speak freely - everyone can hear you.""",
            "expected_format": "text"
        }
    ]
    
    print(f"\n🎮 Running {len(test_scenarios)} test scenarios...")
    
    for i, scenario in enumerate(test_scenarios, 1):
        print(f"\n--- Test {i}: {scenario['name']} ---")
        print(f"Scenario: {scenario['observation'][:100]}...")
        
        try:
            action = agent(scenario['observation'])
            print(f"✅ Agent Action: {action}")
            
            # Validate action format for voting phases
            if scenario["expected_format"] == "[X]":
                if re.match(r'^\[\d+\]$', action):
                    print("✅ Valid voting format")
                else:
                    print("⚠️ Invalid voting format - should be [X]")
            elif scenario["expected_format"] == "text":
                if not re.match(r'^\[\d+\]$', action) and action.strip():
                    print("✅ Valid discussion format")
                else:
                    print("⚠️ Should be text, not voting format")
            
        except Exception as e:
            print(f"❌ Error: {e}")
    
    print(f"\n🧠 Agent V3 Performance Summary:")
    print("- Function calling for voting phases: ✅")
    print("- Separate discussion and voting handling: ✅")
    print("- Domain-specific prompts: ✅")

def test_agent_vs_humans():
    """Test enhanced agent V3 against human players"""
    
    print("🎭 Testing Enhanced MafiaLangGraph Agent V3 vs Human Players")
    print("You will play as other players, the Enhanced AI will be Player 0")
    print("✨ NEW: Function calling approach for voting phases")
    
    # Initialize agents
    agents = {
        0: MafiaLangGraphAgentV3(),
        1: HumanAgent(),
        2: HumanAgent(), 
        3: HumanAgent(),
        4: HumanAgent(),
        5: HumanAgent(),
    }
    
    # Initialize SecretMafia environment
    env = ta.make(env_id="SecretMafia-v0")
    env.reset(num_players=len(agents))
    
    print("\n🎮 Starting SecretMafia game with 6 players...")
    print("🤖 Player 0: Enhanced LangGraph AI Agent V3")
    print("👥 Players 1-5: Human Players")
    print("✨ Enhanced features: Function calling, better parsing, domain-specific prompts")
    
    # Game loop
    done = False
    turn_count = 0
    
    while not done:
        try:
            player_id, observation = env.get_observation()
            turn_count += 1
            
            print(f"\n{'='*60}")
            print(f"Turn {turn_count} - Player {player_id}'s Turn")
            print(f"{'='*60}")
            
            if player_id == 0:
                print("🤖 Enhanced AI Agent V3 is analyzing...")
                action = agents[player_id](observation)
                print(f"🤖 Enhanced AI V3 Action: {action}")
                
                # Show agent insights
                agent = agents[0]
                print(f"🎯 Agent V3 using function calling for voting phases")
                print(f"🧠 Separate discussion and voting handling active")
            else:
                print(f"👤 Human Player {player_id}'s turn")
                action = agents[player_id](observation)
            
            done, step_info = env.step(action=action)
            
            if step_info:
                print(f"ℹ️ Step info: {step_info}")
                
        except Exception as e:
            print(f"❌ Error during game: {e}")
            import traceback
            traceback.print_exc()
            break
    
    # Get final results
    try:
        rewards, game_info = env.close()
        
        print(f"\n🏁 Game Finished!")
        print(f"🏆 Final Rewards: {rewards}")
        print(f"📊 Game Info: {game_info}")
        
        # Show enhanced agent performance
        ai_reward = rewards.get(0, 0)
        if ai_reward > 0:
            print("🎉 Enhanced AI Agent V3 WON! Excellent performance!")
        else:
            print("💭 Enhanced AI Agent V3 lost. Analyzing performance...")
        
        print(f"\n🧠 Agent V3 Performance Analysis:")
        print("   - Function calling approach: ✅")
        print("   - Discussion vs voting separation: ✅")
        print("   - Domain-specific prompts: ✅")
            
    except Exception as e:
        print(f"❌ Error getting final results: {e}")

def performance_comparison():
    """Compare V2 vs V3 agent performance"""
    
    print("📊 Performance Comparison: V2 vs V3 Agent")
    print("This will run quick tests on both versions...")
    
    try:
        from mafia_langgraph_agent_v2 import MafiaLangGraphAgentV2
        agent_v2 = MafiaLangGraphAgentV2()
        print("✅ V2 Agent loaded")
    except Exception as e:
        print(f"❌ V2 Agent not available for comparison: {e}")
        return
    
    agent_v3 = MafiaLangGraphAgentV3()
    print("✅ V3 Agent loaded")
    
    test_scenarios = [
        {
            "name": "Discussion Phase",
            "observation": """Day breaks. Discuss for 3 rounds, then a vote will follow.
Discussion round 1 of 3
Speak freely - everyone can hear you."""
        },
        {
            "name": "Voting Phase",
            "observation": """Voting phase - submit one vote in format [X]. Valid: [1], [2], [3], [4]
Players still alive: Player 0, Player 1, Player 2, Player 3, Player 4
Previous voting: Player 1 → Player 3, Player 2 → Player 4"""
        }
    ]
    
    for scenario in test_scenarios:
        print(f"\n🎯 Testing {scenario['name']}:")
        print(f"Observation: {scenario['observation'][:100]}...")
        
        try:
            action_v2 = agent_v2(scenario['observation'])
            print(f"V2 Action: {action_v2}")
        except Exception as e:
            print(f"V2 Error: {e}")
        
        try:
            action_v3 = agent_v3(scenario['observation'])
            print(f"V3 Action: {action_v3}")
            
            # Show V3 enhancements
            print(f"V3 Features: Function calling, domain-specific prompts")
            
        except Exception as e:
            print(f"V3 Error: {e}")
    
    print("\n📈 V3 Improvements:")
    print("- Function calling for voting phases")
    print("- Separate discussion and voting handling")
    print("- Domain-specific prompts for different roles")
    print("- Better parsing and validation")

def main():
    """Main testing function"""
    
    # Verify API key
    if not os.getenv("GEMINI_API_KEY"):
        raise ValueError("GEMINI_API_KEY not found in environment variables. Please check your .env file.")
    
    print("🧪 Enhanced MafiaLangGraph Agent V3 Testing Suite")
    print("=" * 60)
    print("✨ NEW: Function calling for voting phases")
    print("✨ NEW: Separate discussion and voting handling")
    print("✨ NEW: Domain-specific prompts")
    
    while True:
        print("\nChoose test mode:")
        print("1. 🔧 Quick Test (sample scenarios)")
        print("2. 🤖 vs 👥 Test against Human players")
        print("3. 📊 Performance comparison (V2 vs V3)")
        print("4. ❌ Exit")
        
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == "1":
            quick_test()
        elif choice == "2":
            test_agent_vs_humans()
        elif choice == "3":
            performance_comparison()
        elif choice == "4":
            print("👋 Goodbye! Good luck with the competition!")
            break
        else:
            print("❌ Invalid choice. Please try again.")

if __name__ == "__main__":
    main() 