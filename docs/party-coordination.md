# NPC Party System - Complete Guide 🎭

Create coordinated teams of AI agents that work together as NPC adventuring parties in your MUD!

## 🌟 What's New: Party Coordination

Instead of individual bots acting independently, parties feature:

- **Tactical Coordination**: Members share awareness and coordinate actions
- **Role-Based Behavior**: Tanks protect, healers heal, DPS deals damage
- **Leader Decision Making**: Party leader makes tactical calls
- **Shared Memory**: Party remembers encounters and coordinates responses
- **Formation Tactics**: Members maintain positions and protect each other
- **Party Communication**: Members "talk" to coordinate in-game

## 🎯 Key Features

### Role System

**Leader** 👑
- Makes tactical decisions for the party
- Issues directives (attack, defend, retreat)
- Coordinates movements and priorities
- First among equals

**Tank** 🛡️
- Engages enemies first
- Protects vulnerable members
- Positions between enemies and party
- High durability focus

**Healer** ✨
- Monitors party health constantly
- Prioritizes healing wounded members
- Stays behind front line
- Resource management

**DPS** ⚔️
- Focuses damage on priority targets
- Coordinates with other damage dealers
- Follows tank's lead
- High damage output

**Support** 🔮
- Applies buffs and debuffs
- Crowd control when overwhelmed
- Flexible assistance
- Force multiplier

**Scout** 🔍
- Detects threats ahead
- Reports enemy positions
- Finds traps and treasure
- Advanced reconnaissance

### Party States

The party automatically transitions between tactical states:

- **EXPLORING**: Normal movement, low alertness
- **COMBAT**: Active engagement with enemies
- **RESTING**: Recovering health/resources
- **LOOTING**: Gathering treasure after combat
- **RETREATING**: Tactical withdrawal from danger

### Coordination Mechanics

**Shared Tactical Awareness**
```
PARTY STATUS:
  💚 Thorin (tank): 95% HP - attacking goblin
  💛 Elara (healer): 45% HP - casting heal
  💚 Zex (dps): 80% HP - attacking goblin
  💚 Lyra (scout): 90% HP - searching for traps

Party State: COMBAT
Party Health: 77%
Enemies: goblin_warrior, goblin_archer
WOUNDED: Elara
Directive: PROTECT Elara
```

**Party Communications**
```
PARTY CHAT:
  [Thorin]: attack goblin_warrior
  [Elara]: healing Elara
  [Zex]: attack goblin_warrior
  [Lyra]: found trap ahead
```

**Leader Directives**

The leader automatically issues tactical commands based on situation:
- "RETREAT - Party health critical!"
- "DEFENSIVE - Overwhelming force!"
- "PROTECT Elara, Zex"
- "ATTACK - Press the advantage!"
- "Maintain formation, stay alert"

## 🚀 Quick Start

### Using Templates (Easiest)

Talk to LoLLMs:

```
Start a classic adventuring party named 'Dragon Slayers'
```

Or:

```
Create a party of treasure hunters called 'Gold Rush Company'
```

Or direct function call:

```python
manage_party(
    action="start",
    party_name="Dragon Slayers",
    template="classic"
)
```

### Available Templates

**Classic Adventurers** (`template="classic"`)
- Sir_Galahad (Paladin Tank/Leader)
- Brightmoon (Elf Cleric Healer)
- Ragnar (Warrior DPS)
- Whisper (Rogue Scout)

**Arcane Scholars** (`template="mages"`)
- Archmage_Zell (Wizard Leader)
- Spark (Pyromancer DPS)
- Mystral (Enchanter Support)
- Lumina (Light Mage Healer)

**Fortune Seekers** (`template="treasure"`)
- Captain_Drake (Leader)
- Brutus (Veteran Tank)
- Sly_Cooper (Thief Scout)
- Doc (Field Medic Healer)

**Sacred Order** (`template="undead"`)
- Inquisitor_Kane (Leader)
- Radiant_Shield (Templar Tank)
- Sister_Mercy (Nun Healer)
- Exorcist (Undead Hunter DPS)

### Creating Custom Parties

```
Create a custom party named 'Kobold Killers' with Gronk the tank dwarf, Shimmer the healer fairy, and Bash the berserker orc
```

Or with full control:

```python
manage_party(
    action="start",
    party_name="Kobold Killers",
    members=[
        {
            "name": "Gronk",
            "role": "tank",
            "personality": "A gruff dwarf who never backs down from a fight",
            "is_leader": True
        },
        {
            "name": "Shimmer",
            "role": "healer",
            "personality": "A tiny fairy with powerful healing magic"
        },
        {
            "name": "Bash",
            "role": "dps",
            "personality": "An enraged orc berserker who lives for combat"
        }
    ]
)
```

## 📊 Managing Parties

### Check Status

```
What's the status of Dragon Slayers?
```

Or all parties:

```
Show me all active parties
```

### View Templates

```
Show me the party templates
```

### Stop a Party

```
Disband the Dragon Slayers party
```

### Emergency Cleanup

```
Stop all parties immediately
```

## 🎮 How It Works

### Party Formation

1. **Members Join**: Each member connects to GoMUD
2. **Shared Context Created**: Party establishes shared tactical awareness
3. **Roles Assigned**: Members understand their roles and responsibilities
4. **Leader Elected**: One member (usually tank or designated leader) makes tactical decisions

### Game Loop

```
┌─────────────────────────────────────────┐
│  1. All members receive game state      │
│     (room, enemies, events)             │
└────────────────┬────────────────────────┘
                 │
┌────────────────▼────────────────────────┐
│  2. Update shared party context         │
│     - Member status                     │
│     - Enemy positions                   │
│     - Threat assessment                 │
└────────────────┬────────────────────────┘
                 │
┌────────────────▼────────────────────────┐
│  3. Leader makes tactical decision      │
│     - Assess situation                  │
│     - Issue directive                   │
└────────────────┬────────────────────────┘
                 │
┌────────────────▼────────────────────────┐
│  4. Each member decides action          │
│     - Considers role                    │
│     - Follows directive                 │
│     - Coordinates with party            │
└────────────────┬────────────────────────┘
                 │
┌────────────────▼────────────────────────┐
│  5. Execute actions in MUD              │
│     - Send commands                     │
│     - Update party context              │
└────────────────┬────────────────────────┘
                 │
                 └──────────────► Repeat
```

### Example Combat Sequence

```
Turn 1:
  [GAME] Two goblins appear!
  [CONTEXT] Enemy detected: goblin_warrior, goblin_archer
  [LEADER] Thorin: "ATTACK - We can take them!"
  [THORIN] attack goblin_warrior
  [ELARA] stay behind Thorin
  [ZEX] attack goblin_warrior
  [LYRA] attack goblin_archer

Turn 2:
  [GAME] Goblin warrior hits Thorin for 15 damage!
  [CONTEXT] Thorin health: 85%
  [THORIN] attack goblin_warrior
  [ELARA] heal Thorin
  [ZEX] attack goblin_warrior
  [LYRA] attack goblin_archer

Turn 3:
  [GAME] You killed the goblin warrior!
  [CONTEXT] Enemy down, remaining: goblin_archer
  [LEADER] Thorin: "Focus fire on the archer!"
  [THORIN] attack goblin_archer
  [ELARA] assess party
  [ZEX] attack goblin_archer
  [LYRA] attack goblin_archer
```

## 🎨 Customization

### Create Themed Parties

**Stealth Team**
```python
members=[
    {"name": "Shadow", "role": "scout", "is_leader": True,
     "personality": "Master assassin who plans every move"},
    {"name": "Ghost", "role": "support",
     "personality": "Illusion mage who creates distractions"},
    {"name": "Whisper", "role": "dps",
     "personality": "Silent killer who strikes from shadows"}
]
```

**Monster Hunters**
```python
members=[
    {"name": "Van_Helsing", "role": "leader", "is_leader": True,
     "personality": "Experienced monster hunter with extensive knowledge"},
    {"name": "Silver_Sword", "role": "tank",
     "personality": "Specialist in fighting large creatures"},
    {"name": "Alchemist", "role": "support",
     "personality": "Creates potions and poisons for specific monsters"}
]
```

**Comic Relief**
```python
members=[
    {"name": "Bumblefist", "role": "tank", "is_leader": True,
     "personality": "Overconfident dwarf who charges headfirst into trouble"},
    {"name": "Oopsie", "role": "healer",
     "personality": "Nervous apprentice who often casts the wrong spell"},
    {"name": "Leeroy", "role": "dps",
     "personality": "Reckless warrior who never waits for a plan"}
]
```

### Adjust Personalities for Situations

**Dungeon Crawlers**
- Tank: "Paranoid about traps and ambushes"
- Scout: "Experienced dungeon delver who checks everything"
- Healer: "Conserves resources for the boss fight"

**PvP Hunting Party**
- Leader: "Tactical genius who predicts player behavior"
- DPS: "Aggressive fighters who love the challenge"
- Healer: "Prioritizes keeping the leader alive"

**Peaceful Traders**
- Leader: "Charismatic merchant seeking trade opportunities"
- Tank: "Bodyguard who avoids unnecessary fights"
- Scout: "Looks for valuable items and safe routes"

## ⚙️ Advanced Configuration

### Multiple Parties

Run multiple parties simultaneously:

```python
# Start first party
manage_party(action="start", party_name="Team_Alpha", template="classic")

# Start second party
manage_party(action="start", party_name="Team_Bravo", template="treasure")

# They operate independently but could meet in-game!
```

### Party Size Limits

- **Minimum**: 2 members (duo)
- **Maximum**: 6 members (full party)
- **Optimal**: 4 members (balanced gameplay)

### Performance Tuning

Each party member:
- Makes 1 LLM call every ~3 seconds
- Shares context with all members
- 4-member party = ~4 LLM calls every 3 seconds

Consider:
- Reduce party size for better performance
- Increase action delay if LLM is slow
- Use faster models for responsiveness

## 🐛 Troubleshooting

### Party Members Don't Coordinate

**Check**: Party context is being updated
```bash
tail -f ~/.lollms/functions/party_data/party_logs/[party_name].log
```

**Look for**: "Party health", "Leader directive" messages

### Members Acting Independently

**Cause**: Prompts not including party context
**Fix**: Verify `_build_party_prompt()` includes all party information

### Too Many Errors

**Cause**: LLM timeouts or invalid commands
**Fix**: 
- Increase `command_timeout`
- Improve role-specific command validation
- Check LoLLMs performance

### Party Won't Start

**Check**:
1. At least 2 members defined
2. One member has `is_leader: true`
3. All roles are valid
4. `party_agent.py` exists

## 💡 Tips & Tricks

### Effective Party Composition

**Balanced Party**: Tank + Healer + 2 DPS
**Survival Party**: Tank + Healer + Support + Scout
**Speed Run**: 3 DPS + Healer
**Boss Fight**: 2 Tanks + Healer + DPS

### Personality Writing

**Good**: "A cautious wizard who analyzes before acting"
**Better**: "An ancient wizard haunted by past mistakes, now overly cautious and always casting detect magic before entering rooms"

**Good**: "A brave knight"
**Better**: "A former coward turned fearless paladin, overcompensating by charging into danger to prove his courage"

### Role Synergy

- Tank + Healer = Core duo
- Scout + Support = Information advantage
- Multiple DPS = Focus fire capability
- Leader + Tank = Solid decision making

## 🎯 Example Scenarios

### The Classic Quest

```python
manage_party(
    action="start",
    party_name="Quest Party",
    template="classic"
)
```

Watch them:
1. Explore cautiously
2. Engage enemies tactically
3. Heal after combat
4. Loot treasure
5. Return to town

### The Tomb Raiders

```python
manage_party(
    action="start",
    party_name="Tomb Raiders",
    template="treasure"
)
```

Watch them:
1. Prioritize finding treasure
2. Avoid unnecessary fights
3. Split loot strategically
4. Take calculated risks

### The Holy Crusade

```python
manage_party(
    action="start",
    party_name="Crusaders",
    template="undead"
)
```

Watch them:
1. Seek out undead
2. Use holy abilities
3. Show no mercy to undead
4. Protect each other zealously

---

## 🎉 Have Fun!

Create epic NPC parties and watch them:
- Develop tactics together
- Communicate and coordinate
- Succeed and fail as a team
- Create memorable moments

Your MUD just got a lot more interesting! 🎮✨
