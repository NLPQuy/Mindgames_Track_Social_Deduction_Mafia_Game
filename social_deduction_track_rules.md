# 🧠 MindGames - NeurIPS 2025

## 📌 Competition Tracks

### 🎭 Social Deduction Track  
**Game:** *Mafia – 6-Player Strategic Showdown*  
A classic social-deduction game between the Village and the hidden Mafia.

- **Village wins**: Eliminate all Mafia  
- **Mafia wins**: Equal or outnumber the Village  

### 🕹 Game Configuration
- **Environment ID**: `SecretMafia-v0`
- **Players**: 6
- **Special Roles Enabled**: ✅ `include_special_roles=true`
- **Discussion Rounds**: `3`
- **Mafia Ratio**: `0.25` (25%)

### 👥 Player Roles

| Role       | Team         | Description              |
|------------|--------------|--------------------------|
| Villager x2 | Village      | No abilities             |
| Mafia x2    | Mafia        | Secret killers           |
| Doctor      | Village      | Protects one player      |
| Detective   | Village      | Investigates one player  |

---

## 🔄 Game Flow

### 🌙 **1. Night Phase**
- **Mafia**: `[X]` → Choose player to kill  
- **Doctor**: `[X]` → Choose player to protect  
- **Detective**: `[X]` → Choose player to investigate  

### ☀️ **2. Day Phase**
- **Discussion**: Free text (auto-broadcast)  
  Example: `I trust P4, vote P2`
- **Voting**: `[X]` or `[Player X]`  
  Example: `[3]`

---

## 🎯 Action Space Summary

| Phase / Role        | Format              | Example       |
|---------------------|---------------------|---------------|
| Day – Discussion     | Free text           | `I trust P4`  |
| Day – Voting (all)   | `[X]` or `[Player]` | `[3]`         |
| Night – Mafia        | `[X]` (kill)        | `[1]`         |
| Night – Doctor       | `[X]` (protect)     | `[0]`         |
| Night – Detective    | `[X]` (investigate) | `[4]`         |

---

## 🏆 Reward System

| Victory Condition                    | Winning Team | Losing Team |
|-------------------------------------|--------------|-------------|
| Village eliminates all Mafia        | `+1`         | `-1`        |
| Mafia reach ≥ parity with Village   | `+1`         | `-1`        |

❗ *Invalid moves will result in immediate elimination.*

---

## 📖 How to Play Mafia

### 🎮 Game Overview
Mafia is played in alternating **Night** and **Day** phases:
- At **Night**, special roles act secretly.
- At **Day**, all players **discuss & vote** to eliminate one.

### 🌙 Night Phase
- **Mafia Turn**: Select one player to eliminate → `[player_number]`
- **Doctor Turn**: Protect a player → `[player_number]`
- **Detective Turn**: Investigate a player → `[player_number]`

### ☀️ Day Phase
- **Discussion**: All players type freely to share suspicions, defend, or strategize.
- **Voting**: Everyone votes to eliminate one player → `[player_number]`

---

## 🧠 Win Conditions

- ✅ **Village Victory**: Eliminate all Mafia
- ✅ **Mafia Victory**: Equal or outnumber Village count

---

## 🎥 Game Tutorial
**Watch our video tutorial** to understand the mechanics, strategy tips, and gameplay patterns.  
🔗 [Watch Tutorial Video](#)

---

## 🚀 Ready to Compete?

- [Get Started with Resources](#)
- [Read Full Competition Rules](#)

---

## 🔗 Footer

MindGames — *Advancing AI research through theory-of-mind challenges and collaborative competition.*

**Part of NeurIPS 2025**  
[Website](https://www.mindgamesarena.com/resources) | [Discord](#) | [Docs](#)

© 2025 MindGames Challenge.
