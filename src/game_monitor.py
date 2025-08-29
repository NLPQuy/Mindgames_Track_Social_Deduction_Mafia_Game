"""
Real-time Mafia Game Monitor
Web interface để theo dõi real-time và lưu trữ game logs
"""

import json
import os
import time
import sys
import io
import re
from datetime import datetime
from flask import Flask, render_template, request
from flask_socketio import SocketIO, emit
import threading
import logging

app = Flask(__name__)
app.config['SECRET_KEY'] = 'mafia_game_monitor_2024'
socketio = SocketIO(app, cors_allowed_origins="*")

# Console capture for debug messages
class ConsoleCapture:
    """Capture console output and send to web monitor"""
    
    def __init__(self):
        self.original_stdout = sys.stdout
        self.captured_output = []
        
    def write(self, text):
        # Write to original stdout
        self.original_stdout.write(text)
        self.original_stdout.flush()
        
        # Process and send to monitor if it's debug info
        if text.strip():
            self._process_console_output(text.strip())
    
    def flush(self):
        self.original_stdout.flush()
    
    def _process_console_output(self, text):
        """Process console output and extract relevant info for monitor"""
        try:
            # Detect debug messages from thinking/acting agents
            if any(marker in text for marker in ['[DEBUG]', '🧠', '📝', '📊', '🎯']):
                # Extract player ID if possible
                player_id = None
                player_match = re.search(r'Player (\d+)', text)
                if player_match:
                    player_id = int(player_match.group(1))
                
                # Determine if this is thinking analysis
                is_thinking = any(keyword in text for keyword in ['STRATEGIC', 'TACTICAL', 'ANALYSIS', 'Strategic', 'Tactical'])
                
                # Log as debug message
                log_game_event('debug_message', text, player_id, {
                    'is_debug': True,
                    'is_thinking': is_thinking,
                    'source': 'console'
                })
        except Exception as e:
            pass  # Don't break if processing fails

# Global console capture instance
console_capture = None



# Game state storage
current_game = {
    'game_id': None,
    'players': {},
    'messages': [],
    'system_events': [],
    'votes': [],
    'phase': 'Unknown',
    'day_number': 1,
    'start_time': None,
    'status': 'waiting'
}

# File storage
LOGS_DIR = 'game_logs'
if not os.path.exists(LOGS_DIR):
    os.makedirs(LOGS_DIR)

def save_game_log():
    """Lưu game log vào file JSON"""
    if current_game['game_id']:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{LOGS_DIR}/game_{current_game['game_id']}_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(current_game, f, ensure_ascii=False, indent=2)
        
        print(f"Game log saved to: {filename}")

@app.route('/')
def index():
    """Main monitoring page"""
    return render_template('monitor.html')

@app.route('/api/game_state')
def get_game_state():
    """API endpoint để lấy current game state"""
    return json.dumps(current_game, ensure_ascii=False)

@socketio.on('connect')
def handle_connect():
    """Khi client kết nối, gửi current game state"""
    print(f"Client connected: {request.sid}")
    emit('game_state_update', current_game)

@socketio.on('disconnect')
def handle_disconnect():
    """Khi client disconnect"""
    print(f"Client disconnected: {request.sid}")

def broadcast_update(event_type, data):
    """Broadcast update tới tất cả clients"""
    socketio.emit('game_update', {
        'type': event_type,
        'data': data,
        'timestamp': datetime.now().isoformat()
    })

def log_game_event(event_type, content, player_id=None, metadata=None):
    """Log một event và broadcast real-time"""
    timestamp = datetime.now().isoformat()
    
    event = {
        'timestamp': timestamp,
        'type': event_type,
        'content': content,
        'player_id': player_id,
        'metadata': metadata or {}
    }
    
    # Add to appropriate list
    if event_type == 'player_message':
        current_game['messages'].append(event)
    elif event_type == 'system_event':
        current_game['system_events'].append(event)
    elif event_type == 'vote':
        current_game['votes'].append(event)
    elif event_type == 'debug_message':
        current_game['messages'].append(event)  # Add debug messages to messages list
    
    # Broadcast to all clients
    broadcast_update(event_type, event)
    
    # Auto-save periodically
    if len(current_game['messages']) % 10 == 0:
        save_game_log()

def start_new_game(game_id):
    """Bắt đầu game mới"""
    global current_game
    
    # Save old game if exists
    if current_game['game_id']:
        save_game_log()
    
    # Reset game state
    current_game = {
        'game_id': game_id,
        'players': {},
        'messages': [],
        'system_events': [],
        'votes': [],
        'phase': 'Starting',
        'day_number': 1,
        'start_time': datetime.now().isoformat(),
        'status': 'active'
    }
    
    log_game_event('system_event', f'New game started: {game_id}')
    print(f"Started monitoring new game: {game_id}")

def update_player_info(player_id, role=None, team=None, status='alive'):
    """Cập nhật thông tin player"""
    if str(player_id) not in current_game['players']:
        current_game['players'][str(player_id)] = {}
    
    player = current_game['players'][str(player_id)]
    if role:
        player['role'] = role
    if team:
        player['team'] = team
    player['status'] = status
    player['last_seen'] = datetime.now().isoformat()
    
    broadcast_update('player_update', {
        'player_id': player_id,
        'player_info': player
    })

def update_game_phase(phase, day_number=None):
    """Cập nhật phase hiện tại"""
    current_game['phase'] = phase
    if day_number:
        current_game['day_number'] = day_number
    
    log_game_event('system_event', f'Phase changed to: {phase}' + (f' (Day {day_number})' if day_number else ''))

def end_game(result, reason=None):
    """Kết thúc game"""
    current_game['status'] = 'finished'
    current_game['end_time'] = datetime.now().isoformat()
    current_game['result'] = result
    if reason:
        current_game['end_reason'] = reason
    
    log_game_event('system_event', f'Game ended: {result}' + (f' - {reason}' if reason else ''))
    save_game_log()

def start_console_capture():
    """Start capturing console output"""
    global console_capture
    if console_capture is None:
        console_capture = ConsoleCapture()
        sys.stdout = console_capture
        print("📺 Console capture started - debug messages will appear on web monitor")

def stop_console_capture():
    """Stop capturing console output"""
    global console_capture
    if console_capture is not None:
        sys.stdout = console_capture.original_stdout
        console_capture = None
        print("📺 Console capture stopped")

# API functions for agent integration
class GameMonitor:
    @staticmethod
    def log_observation(player_id, observation):
        """Log observation từ agent"""
        log_game_event('system_event', f'Player {player_id} received observation', player_id, {
            'observation_length': len(observation),
            'preview': observation[:200] + '...' if len(observation) > 200 else observation
        })
    
    @staticmethod
    def log_player_action(player_id, action, action_type='unknown', extra_metadata=None):
        """Log action của player"""
        metadata = {'action_type': action_type, 'content_length': len(action)}
        if extra_metadata:
            metadata.update(extra_metadata)
        
        log_game_event('player_message', action, player_id, metadata)
    
    @staticmethod
    def log_all_player_responses(observation_text):
        """Parse và log responses của tất cả players từ observation"""
        try:
            # Enhanced parsing để capture tất cả player responses
            GameMonitor._parse_all_player_messages(observation_text)
        except Exception as e:
            log_game_event('system_event', f'Error parsing player responses: {e}')
    
    @staticmethod
    def _parse_all_player_messages(observation: str):
        """Parse tất cả player messages từ observation"""
        try:
            import json
            
            # Method 1: Parse JSON observation array
            if '"observation":' in observation:
                # Find observation array in JSON
                obs_match = re.search(r'"observation":\s*(\[.*?\])', observation, re.DOTALL)
                if obs_match:
                    array_str = obs_match.group(1)
                    try:
                        observation_array = json.loads(array_str)
                        for item in observation_array:
                            if isinstance(item, list) and len(item) >= 2:
                                player_id = item[0]
                                message = item[1]
                                
                                if player_id == -1:
                                    # System message
                                    log_game_event('system_event', message, None, {'source': 'game_server'})
                                else:
                                    # Player message - không phải user
                                    log_game_event('player_message', message, player_id, {
                                        'action_type': 'response',
                                        'is_me': False,
                                        'source': 'game_server'
                                    })
                    except json.JSONDecodeError:
                        pass
            
            # Method 2: Parse text format messages
            # Pattern để tìm player responses trong text format
            patterns = [
                r'\[Player (\d+)\]\s*\[([^\]]+)\]',  # [Player X] [message]
                r'\[Player (\d+)\]\s*([^[]*?)(?=\n|$)',  # [Player X] message
                r'Player (\d+):\s*(.+?)(?=\n|$)',  # Player X: message
            ]
            
            for pattern in patterns:
                matches = re.findall(pattern, observation, re.MULTILINE)
                for player_id_str, message in matches:
                    player_id = int(player_id_str)
                    message = message.strip().strip('"').strip("'")
                    
                    if message and len(message) > 3:
                        log_game_event('player_message', message, player_id, {
                            'action_type': 'response',
                            'is_me': False,
                            'source': 'text_format'
                        })
        
        except Exception as e:
            print(f"Error parsing all player messages: {e}")
    
    @staticmethod
    def start_monitoring():
        """Start full monitoring including console capture"""
        start_console_capture()
        log_game_event('system_event', '📺 Full monitoring started - capturing all debug messages')
    
    @staticmethod
    def stop_monitoring():
        """Stop full monitoring"""
        stop_console_capture()
        log_game_event('system_event', '📺 Monitoring stopped')
    
    @staticmethod
    def log_vote(player_id, target, reasoning=None):
        """Log vote"""
        content = f'Player {player_id} voted for Player {target}'
        if reasoning:
            content += f' - Reason: {reasoning}'
        
        log_game_event('vote', content, player_id, {
            'target': target,
            'reasoning': reasoning
        })
    
    @staticmethod
    def log_system_message(message):
        """Log system message"""
        log_game_event('system_event', message)
    
    @staticmethod
    def set_player_role(player_id, role, team):
        """Set player role"""
        update_player_info(player_id, role, team)
    
    @staticmethod
    def set_game_phase(phase, day_number=None):
        """Set current phase"""
        update_game_phase(phase, day_number)
    
    @staticmethod
    def start_game(game_id):
        """Start new game"""
        start_new_game(game_id)
    
    @staticmethod
    def end_game(result, reason=None):
        """End game"""
        end_game(result, reason)

if __name__ == '__main__':
    print("Starting Mafia Game Monitor...")
    print("Access the monitor at: http://localhost:5000")
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
