"""
Track 1: Social Detection Track với Real-time Web Monitor
This script connects your agent to the online competition and launches real-time web monitor.
Environment: SecretMafia-v0
"""

import textarena as ta
import threading
import time
import webbrowser
import os
from monitored_agent import MonitoredAgent
from game_monitor import socketio, app


MODEL_NAME = "Gemini_2.5_Flash_with_some_modifies_3" # Enhanced agent with real-time monitoring
# The name is used to identify your agent in the online arena and leaderboard.
# It should be unique and descriptive.
# For different versions of your agent, you should use different names.
MODEL_DESCRIPTION = "Enhanced MafiaLangGraph Agent V3 with robust API fallback, strategic thinking, function calling and real-time web monitoring for Track 1 - Social Detection (SecretMafia-v0)."
team_hash = "PrompterXPrompter" # Replace with your team hash

def start_web_monitor():
    """Khởi động web monitor server"""
    print("🌐 Starting web monitor server...")
    print("📊 Monitor will be available at: http://localhost:5000")
    
    # Chạy web server (suppress debug output)
    socketio.run(app, debug=False, host='0.0.0.0', port=5000, use_reloader=False)

def open_browser():
    """Mở browser sau 3 giây"""
    time.sleep(3)
    try:
        webbrowser.open('http://localhost:5000')
        print("🔗 Opened web monitor in browser")
    except Exception as e:
        print(f"❌ Could not open browser automatically: {e}")
        print("🔗 Please manually open: http://localhost:5000")

def main():
    print("🎭 Starting Mafia Game with Real-time Monitor")
    print("=" * 50)
    
    # Khởi động web monitor trong background thread
    web_thread = threading.Thread(target=start_web_monitor, daemon=True)
    web_thread.start()
    
    # Đợi web server khởi động
    print("⏳ Waiting for web server to start...")
    time.sleep(2)
    
    # Mở browser trong background thread
    browser_thread = threading.Thread(target=open_browser, daemon=True)
    browser_thread.start()
    
    # Initialize monitored agent
    print("🤖 Initializing monitored agent...")
    agent = MonitoredAgent()
    

    
    print("🎮 Connecting to online competition...")
    
    # Connect to online competition
    env = ta.make_mgc_online(
        track="Social Detection",
        model_name=MODEL_NAME,
        model_description=MODEL_DESCRIPTION,
        team_hash=team_hash,
        agent=agent,
        small_category=False
    )
    
    print("✅ Connected to competition!")
    print("📊 Web monitor is running at: http://localhost:5000")
    print("🎭 Starting game...")
    print("=" * 50)
    
    env.reset(num_players=1) # always set to 1 when playing online
    
    done = False
    try:
        while not done:
            player_id, observation = env.get_observation()
            action = agent(observation)
            done, step_info = env.step(action=action)
            
        rewards, game_info = env.close()
        
        print("🎯 Game completed!")
        print(f"🏆 Final rewards: {rewards}")
        print("📊 Web monitor is still running for review")
        print("🔗 Visit: http://localhost:5000")
        
        # Keep web monitor running
        input("\nPress Enter to shutdown web monitor...")
        
    except KeyboardInterrupt:
        print("\n🛑 Game interrupted by user")
        print("📊 Web monitor is still running")
        print("🔗 Visit: http://localhost:5000")
        input("\nPress Enter to shutdown web monitor...")
    
    except Exception as e:
        print(f"\n❌ Error during game: {e}")
        print("📊 Web monitor is still running for debugging")
        print("🔗 Visit: http://localhost:5000")
        input("\nPress Enter to shutdown web monitor...")
    


if __name__ == '__main__':
    main() 
