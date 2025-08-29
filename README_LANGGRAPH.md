# 🧠 MafiaLangGraph Agent - Track 1 Baseline

Hệ thống Multi-Agent LangGraph tiên tiến cho Mind Games Challenge Track 1 (Social Detection - SecretMafia) với kiến trúc tách biệt Thinking và Acting agents.

## 🚀 Tính năng chính

- **Multi-Agent Architecture**: Tách biệt Thinking Agent và Acting Agent để tối ưu hóa quyết định
- **LangGraph Workflow**: Quy trình ra quyết định có cấu trúc với nhiều bước
- **Gemini API Integration**: Sử dụng Google Gemini 2.5 Flash cho tất cả việc reasoning
- **Robust API Fallback**: Hệ thống fallback tự động với nhiều API keys
- **Role-Specific Strategy**: Chiến lược chuyên biệt cho từng vai trò (Villager, Mafia, Doctor, Detective)
- **Real-time Web Monitoring**: Giao diện web theo dõi game real-time
- **Advanced Memory System**: Hệ thống trí nhớ nâng cao với tracking chi tiết
- **Function Calling**: Xử lý voting phases với function calling

## 📋 Yêu cầu

```bash
# Cài đặt thư viện cần thiết
pip install -r requirements.txt
```

### Dependencies chính:
- `textarena>=1.0.0` - Game environment
- `langgraph>=0.5.0` - LangGraph workflow
- `langchain-google-genai>=2.0.0` - Gemini API integration
- `flask>=2.3.0` - Web monitoring
- `python-dotenv>=1.0.0` - Environment management

## 🔧 Thiết lập

### 1. Cấu hình API Key

Tạo file `.env` trong thư mục gốc:

```env
GOOGLE_API_KEY=your_gemini_api_key_here
```

**Lưu ý**: Agent đã có sẵn 25 API keys dự phòng, nhưng khuyến nghị sử dụng API key riêng của bạn.

### 2. Cấu hình Team Hash

Chỉnh sửa `team_hash` trong file `src/online_play_track1.py`:

```python
team_hash = "MG25-XXXXXXXXXX"  # Thay bằng team hash thật của bạn
```

## 🎮 Cách sử dụng

### Testing Offline

```bash
# Test với enhanced agent V3
python src/offline_test_agent_v3.py
```

**Các chế độ test:**
1. **🤖 vs 👥** - Test với human players
2. **🤖 vs 🔗** - Test với simple AI
3. **🔧** - Quick test với sample observations
4. **📊** - Performance evaluation

### Thi đấu Online với Web Monitor

```bash
# Submit lên Mind Games Arena với real-time monitoring
python src/online_play_track1.py
```

**Tính năng Web Monitor:**
- Real-time game state tracking
- Action history visualization
- Strategy analysis
- Performance metrics

## 🏗️ Kiến trúc hệ thống

### Multi-Agent Architecture

```mermaid
graph TD
    A[Game Observation] --> B[Thinking Agent]
    B --> C[Strategic Analysis]
    C --> D[Action Planning]
    D --> E[Acting Agent]
    E --> F[Action Execution]
    F --> G[Memory Update]
    G --> H[Return Action]
```

### Core Components

#### 🧠 Thinking Agent (`thinking_agent.py`)
- **Strategic Analysis**: Phân tích tình huống game
- **Role-specific Reasoning**: Chiến lược theo vai trò
- **Memory Integration**: Tích hợp với hệ thống trí nhớ
- **Pattern Recognition**: Nhận diện mẫu hành vi

#### 🎭 Acting Agent (`acting_agent.py`)
- **Action Execution**: Thực thi hành động
- **Format Validation**: Kiểm tra định dạng output
- **Communication**: Xử lý giao tiếp
- **Voting Logic**: Logic bỏ phiếu

#### 🔄 Game State Manager (`game_state.py`)
- **State Tracking**: Theo dõi trạng thái game
- **Phase Management**: Quản lý các giai đoạn
- **Player Information**: Thông tin người chơi

#### 🌐 API Client (`api_client.py`)
- **Robust API Calls**: Gọi API ổn định
- **Fallback System**: Hệ thống dự phòng
- **Rate Limiting**: Giới hạn tốc độ gọi
- **Error Handling**: Xử lý lỗi

## 🎯 Game Phases và Actions

### Day Phases
- **Discussion**: Free text communication với 3 rounds
- **Voting**: `[X]` format để eliminate players

### Night Phases
- **Mafia**: `[X]` để kill target
- **Doctor**: `[X]` để protect player  
- **Detective**: `[X]` để investigate player

## 🧪 Testing và Debugging

### Quick Test
```python
from mafia_langgraph_agent_v3 import MafiaLangGraphAgentV3

agent = MafiaLangGraphAgentV3()
observation = "Your test observation here..."
action = agent(observation)
print(f"Action: {action}")
```

### Offline Testing Suite
```bash
# Test với human players
python src/offline_test_agent_v3.py

# Test với AI opponents
python src/offline_play.py
```

### Web Monitor Debugging
- Real-time action tracking
- Memory state visualization
- Strategy decision logging
- Performance metrics

## 📊 Performance Tips

### Optimization
- **Temperature**: 0.7 cho balance creativity/consistency
- **Model**: gemini-2.5-flash cho speed và accuracy
- **Memory**: Track max 5 recent observations
- **API Rotation**: Tự động rotate giữa multiple API keys

### Strategy Improvements
- Analyze voting patterns trong history
- Track player behaviors qua nhiều rounds
- Coordinate với teammates nếu là Mafia
- Use investigation results strategically
- Build trust networks với Village players

## 🔗 File Structure

```
src/
├── mafia_agent.py                 # Core MafiaLangGraph Agent V3
├── mafia_langgraph_agent_v3.py   # Compatibility wrapper
├── thinking_agent.py              # Strategic thinking agent
├── acting_agent.py                # Action execution agent
├── game_state.py                  # Game state management
├── api_client.py                  # Robust API client
├── voting_tool.py                 # Voting logic tools
├── monitored_agent.py             # Agent with monitoring
├── game_monitor.py                # Web monitoring system
├── online_play_track1.py         # Online competition script
├── offline_test_agent_v3.py      # Offline testing suite
└── templates/
    └── monitor.html               # Web monitor interface
```

## 🏆 Competition Submission

### Trước khi submit:
1. ✅ Test agent với `offline_test_agent_v3.py`
2. ✅ Verify Gemini API key hoạt động
3. ✅ Update team_hash và model names
4. ✅ Kiểm tra action formats đúng
5. ✅ Test web monitor functionality

### Submit process:
```bash
cd src
python online_play_track1.py
```

**Model Configuration:**
```python
MODEL_NAME = "Gemini_2.5_Flash_with_some_modifies_3"
MODEL_DESCRIPTION = "Enhanced MafiaLangGraph Agent V3 with robust API fallback, strategic thinking, function calling and real-time web monitoring for Track 1 - Social Detection (SecretMafia-v0)."
```

## 💡 Tips cho cuộc thi

### Strategic Thinking
- **Early Game**: Focus on information gathering và trust building
- **Mid Game**: Form alliances, identify threats, coordinate actions
- **Late Game**: Make decisive moves, eliminate confirmed threats

### Communication
- Keep messages concise but meaningful
- Build trust với Village players
- Cast reasonable suspicion on opponents
- Use investigation results strategically

### Voting
- Vote based on behavior analysis
- Consider voting patterns của opponents
- Coordinate với teammates nếu có thể
- Use function calling cho voting phases

## 🐛 Troubleshooting

### Common Issues
- **API Key Error**: Check `.env` file và key validity
- **Import Error**: Install missing packages từ requirements.txt
- **Format Error**: Check action format ([X] for votes)
- **Connection Error**: Verify internet và API access
- **Web Monitor Error**: Check Flask dependencies

### Debug Mode
Thêm prints trong agent để track decision process:
```python
print(f"Current phase: {state.get('phase')}")
print(f"Suspected mafia: {state.get('suspected_mafia')}")
print(f"Memory state: {self.game_memory}")
```

### Web Monitor Access
- Monitor available at: http://localhost:5000
- Real-time game state tracking
- Action history review
- Strategy analysis

## 📈 Future Improvements

- Implement sophisticated voting analysis algorithms
- Add ensemble của multiple strategies
- Enhance memory system với persistent storage
- Optimize prompt engineering cho better performance
- Add reinforcement learning from game outcomes
- Implement advanced deception detection
- Add team coordination protocols

## 🔍 Advanced Features

### Function Calling
- Automatic voting phase detection
- Structured action formatting
- Error handling và validation

### Memory System
- Suspicion scoring
- Voting pattern analysis
- Investigation history tracking
- Alliance mapping
- Speech history analysis

### Web Monitoring
- Real-time game visualization
- Strategy decision tracking
- Performance analytics
- Historical game review

---

🎯 **Good luck với Mind Games Challenge Track 1!** 🎭

**Remember**: Agent này đã được tối ưu hóa cho Track 1 với kiến trúc multi-agent, robust API handling, và real-time monitoring. Sử dụng web monitor để theo dõi performance và debug strategy! 