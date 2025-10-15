#!/usr/bin/env python3
"""
party_agent.py - Coordinated team of AI agents working together
Enables NPC adventuring parties with tactical coordination
"""

import asyncio
import websockets
import requests
import json
import logging
from datetime import datetime
from typing import Dict, List, Optional, Set
from collections import deque
from dataclasses import dataclass, asdict
from enum import Enum

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Role(Enum):
    """Party member roles"""
    LEADER = "leader"
    TANK = "tank"
    HEALER = "healer"
    DPS = "dps"
    SUPPORT = "support"
    SCOUT = "scout"


class PartyState(Enum):
    """Current party operational state"""
    EXPLORING = "exploring"
    COMBAT = "combat"
    RESTING = "resting"
    LOOTING = "looting"
    RETREATING = "retreating"


@dataclass
class MemberStatus:
    """Status of a party member"""
    name: str
    role: Role
    health: int
    max_health: int
    mana: int
    max_mana: int
    position: str
    status_effects: List[str]
    last_action: str
    is_alive: bool = True
    
    @property
    def health_percent(self) -> int:
        return int((self.health / self.max_health) * 100) if self.max_health > 0 else 0
    
    @property
    def needs_healing(self) -> bool:
        return self.health_percent < 50
    
    @property
    def critical_health(self) -> bool:
        return self.health_percent < 25


@dataclass
class TacticalSituation:
    """Current tactical assessment"""
    party_state: PartyState
    enemies: List[str]
    enemy_count: int
    threat_level: str  # "low", "medium", "high", "deadly"
    party_health_avg: int
    members_in_danger: List[str]
    available_resources: Dict[str, int]
    current_objective: str
    leader_directive: Optional[str] = None


class PartyContext:
    """Shared context and communication for the party"""
    
    def __init__(self, party_name: str):
        self.party_name = party_name
        self.members: Dict[str, MemberStatus] = {}
        self.tactical_situation = TacticalSituation(
            party_state=PartyState.EXPLORING,
            enemies=[],
            enemy_count=0,
            threat_level="low",
            party_health_avg=100,
            members_in_danger=[],
            available_resources={},
            current_objective="Explore the dungeon"
        )
        self.shared_memory = deque(maxlen=30)
        self.party_communications = deque(maxlen=20)
        self.formation = "standard"  # standard, defensive, aggressive, column
        self.last_update = datetime.now()
        self._lock = asyncio.Lock()
    
    async def update_member_status(self, status: MemberStatus):
        """Update status for a party member"""
        async with self._lock:
            self.members[status.name] = status
            self.last_update = datetime.now()
            self._reassess_situation()
    
    async def add_shared_memory(self, event: str, priority: str = "normal"):
        """Add event to shared party memory"""
        async with self._lock:
            entry = {
                'timestamp': datetime.now().isoformat(),
                'event': event,
                'priority': priority
            }
            self.shared_memory.append(entry)
    
    async def party_communicate(self, from_member: str, message: str):
        """Add party communication"""
        async with self._lock:
            entry = {
                'timestamp': datetime.now().isoformat(),
                'from': from_member,
                'message': message
            }
            self.party_communications.append(entry)
    
    async def set_leader_directive(self, directive: str):
        """Leader sets tactical directive"""
        async with self._lock:
            self.tactical_situation.leader_directive = directive
            await self.add_shared_memory(f"Leader directive: {directive}", priority="high")
    
    def _reassess_situation(self):
        """Reassess tactical situation based on current state"""
        if not self.members:
            return
        
        # Calculate party health
        total_health = sum(m.health_percent for m in self.members.values())
        self.tactical_situation.party_health_avg = total_health // len(self.members)
        
        # Identify members in danger
        self.tactical_situation.members_in_danger = [
            m.name for m in self.members.values() if m.critical_health
        ]
        
        # Auto-transition states based on situation
        if self.tactical_situation.enemy_count > 0:
            if self.tactical_situation.party_state != PartyState.COMBAT:
                self.tactical_situation.party_state = PartyState.COMBAT
        elif self.tactical_situation.party_health_avg < 40:
            self.tactical_situation.party_state = PartyState.RESTING
    
    def get_situation_summary(self) -> str:
        """Get formatted tactical situation"""
        lines = [
            f"Party State: {self.tactical_situation.party_state.value.upper()}",
            f"Party Health: {self.tactical_situation.party_health_avg}%",
        ]
        
        if self.tactical_situation.enemies:
            lines.append(f"Enemies: {', '.join(self.tactical_situation.enemies)}")
        
        if self.tactical_situation.members_in_danger:
            lines.append(f"WOUNDED: {', '.join(self.tactical_situation.members_in_danger)}")
        
        if self.tactical_situation.leader_directive:
            lines.append(f"Directive: {self.tactical_situation.leader_directive}")
        
        return "\n".join(lines)
    
    def get_party_status(self) -> str:
        """Get formatted party member status"""
        lines = ["PARTY STATUS:"]
        for member in self.members.values():
            status_icon = "💚" if member.health_percent > 70 else "💛" if member.health_percent > 30 else "❤️"
            lines.append(
                f"  {status_icon} {member.name} ({member.role.value}): "
                f"{member.health_percent}% HP - {member.last_action}"
            )
        return "\n".join(lines)
    
    def get_recent_events(self, count: int = 5) -> str:
        """Get recent shared events"""
        if not self.shared_memory:
            return ""
        
        lines = ["RECENT EVENTS:"]
        for entry in list(self.shared_memory)[-count:]:
            priority_marker = "⚠️" if entry['priority'] == "high" else "•"
            lines.append(f"  {priority_marker} {entry['event']}")
        return "\n".join(lines)
    
    def get_party_communications(self) -> str:
        """Get recent party chat"""
        if not self.party_communications:
            return ""
        
        lines = ["PARTY CHAT:"]
        for entry in list(self.party_communications)[-5:]:
            lines.append(f"  [{entry['from']}]: {entry['message']}")
        return "\n".join(lines)


class PartyAgent:
    """AI agent that's part of a coordinated party"""
    
    def __init__(
        self,
        name: str,
        role: Role,
        personality: str,
        party_context: PartyContext,
        gomud_host: str,
        lollms_host: str,
        is_leader: bool = False
    ):
        self.name = name
        self.role = role
        self.personality = personality
        self.party_context = party_context
        self.gomud_host = gomud_host
        self.lollms_host = lollms_host
        self.is_leader = is_leader
        self.is_running = False
        
        # Individual state
        self.my_status = MemberStatus(
            name=name,
            role=role,
            health=100,
            max_health=100,
            mana=100,
            max_mana=100,
            position="formation",
            status_effects=[],
            last_action="joined party"
        )
        
        self.action_delay = 3.0 if is_leader else 3.5  # Leader acts slightly faster
        self.command_timeout = 30
    
    async def join_party(self):
        """Main game loop for party member"""
        self.is_running = True
        
        # Register with party
        await self.party_context.update_member_status(self.my_status)
        await self.party_context.add_shared_memory(
            f"{self.name} ({self.role.value}) has joined the party",
            priority="high"
        )
        
        retry_count = 0
        max_retries = 3
        
        while retry_count < max_retries and self.is_running:
            try:
                async with websockets.connect(
                    self.gomud_host,
                    ping_interval=20,
                    ping_timeout=10
                ) as websocket:
                    logger.info(f"Party member '{self.name}' connected")
                    retry_count = 0
                    
                    # Authenticate
                    await self._authenticate(websocket)
                    
                    # Main game loop
                    while self.is_running:
                        try:
                            await self._party_turn(websocket)
                            await asyncio.sleep(self.action_delay)
                        except Exception as e:
                            logger.error(f"{self.name} turn error: {e}")
                            
            except websockets.exceptions.WebSocketException as e:
                logger.error(f"{self.name} websocket error: {e}")
                retry_count += 1
                if retry_count < max_retries:
                    await asyncio.sleep(2 ** retry_count)
            except Exception as e:
                logger.error(f"{self.name} unexpected error: {e}", exc_info=True)
                break
        
        await self.party_context.add_shared_memory(
            f"{self.name} has left the party",
            priority="high"
        )
    
    async def _authenticate(self, websocket):
        """Authenticate with GoMUD"""
        auth_msg = {
            'type': 'bot_auth',
            'name': self.name,
            'version': '1.0',
            'party': self.party_context.party_name
        }
        await websocket.send(json.dumps(auth_msg))
    
    async def _party_turn(self, websocket):
        """Execute one turn as part of a party"""
        # Receive game state
        try:
            game_message = await asyncio.wait_for(websocket.recv(), timeout=10.0)
            game_data = json.loads(game_message) if game_message.startswith('{') else {'events': [game_message]}
        except asyncio.TimeoutError:
            await websocket.send("look")
            return
        
        # Update own status from game data
        self._update_status_from_game(game_data)
        await self.party_context.update_member_status(self.my_status)
        
        # Extract situation info
        game_text = self._format_game_state(game_data)
        
        # Update shared party context
        await self._update_party_context(game_text, game_data)
        
        # Leader makes tactical decisions
        if self.is_leader:
            await self._make_leader_decision()
        
        # Get coordinated action
        command = await self._get_coordinated_action(game_text)
        
        if command:
            # Communicate important actions to party
            if any(word in command for word in ['attack', 'heal', 'protect', 'retreat']):
                await self.party_context.party_communicate(self.name, command)
            
            logger.info(f"[{self.name}] {command}")
            await websocket.send(command)
            
            # Update status
            self.my_status.last_action = command
            await self.party_context.update_member_status(self.my_status)
    
    def _update_status_from_game(self, game_data: Dict):
        """Extract status from game data"""
        if 'health' in game_data:
            self.my_status.health = game_data['health']
        if 'mana' in game_data:
            self.my_status.mana = game_data['mana']
        if 'max_health' in game_data:
            self.my_status.max_health = game_data['max_health']
        if 'status_effects' in game_data:
            self.my_status.status_effects = game_data['status_effects']
    
    async def _update_party_context(self, game_text: str, game_data: Dict):
        """Update shared party context with observations"""
        # Detect enemies
        if 'entities' in game_data:
            enemies = [e for e in game_data['entities'] if self._is_enemy(e)]
            if enemies:
                self.party_context.tactical_situation.enemies = enemies
                self.party_context.tactical_situation.enemy_count = len(enemies)
                
                # Assess threat
                if len(enemies) >= len(self.party_context.members):
                    threat = "deadly"
                elif len(enemies) > len(self.party_context.members) // 2:
                    threat = "high"
                elif len(enemies) > 0:
                    threat = "medium"
                else:
                    threat = "low"
                self.party_context.tactical_situation.threat_level = threat
        
        # Important events get shared
        if 'events' in game_data:
            for event in game_data['events']:
                if any(keyword in event.lower() for keyword in 
                      ['died', 'killed', 'treasure', 'trap', 'ambush', 'boss']):
                    await self.party_context.add_shared_memory(event, priority="high")
    
    async def _make_leader_decision(self):
        """Leader makes tactical decisions for the party"""
        situation = self.party_context.tactical_situation
        
        # Determine tactical directive
        if situation.party_health_avg < 30:
            await self.party_context.set_leader_directive("RETREAT - Party health critical!")
        elif situation.threat_level == "deadly" and situation.party_health_avg < 70:
            await self.party_context.set_leader_directive("DEFENSIVE - Overwhelming force!")
        elif len(situation.members_in_danger) >= 2:
            await self.party_context.set_leader_directive(f"PROTECT {', '.join(situation.members_in_danger)}")
        elif situation.enemy_count > 0 and situation.party_health_avg > 70:
            await self.party_context.set_leader_directive("ATTACK - Press the advantage!")
        elif situation.party_state == PartyState.EXPLORING:
            await self.party_context.set_leader_directive("Maintain formation, stay alert")
    
    async def _get_coordinated_action(self, game_text: str) -> str:
        """Get action that coordinates with party"""
        prompt = self._build_party_prompt(game_text)
        
        try:
            loop = asyncio.get_event_loop()
            response = await asyncio.wait_for(
                loop.run_in_executor(None, self._call_lollms_api, prompt),
                timeout=self.command_timeout
            )
            
            if response:
                command = response.strip().split('\n')[0]
                command = command.strip('`"\'')
                return self._validate_role_appropriate_command(command)
            
        except Exception as e:
            logger.error(f"{self.name} LLM error: {e}")
        
        return self._get_default_action()
    
    def _build_party_prompt(self, game_text: str) -> str:
        """Build prompt with party context"""
        role_guidance = self._get_role_guidance()
        
        prompt = f"""You are {self.name}, {self.personality}
Your role: {self.role.value.upper()}

PARTY COORDINATION:
{self.party_context.get_party_status()}

{self.party_context.get_situation_summary()}

{self.party_context.get_recent_events()}

{self.party_context.get_party_communications()}

ROLE GUIDANCE:
{role_guidance}

CURRENT SITUATION:
{game_text}

YOUR ACTION (single command only):"""
        
        return prompt
    
    def _get_role_guidance(self) -> str:
        """Get role-specific guidance"""
        guidance = {
            Role.LEADER: """
- Make tactical decisions for the party
- Coordinate attacks and movements
- Protect vulnerable members
- Call retreats when necessary""",
            
            Role.TANK: """
- Engage enemies first to protect others
- Use defensive abilities
- Position yourself between enemies and party
- Intercept attacks aimed at healers/DPS""",
            
            Role.HEALER: """
- Monitor party health constantly
- Prioritize healing wounded members
- Stay behind tanks
- Conserve mana for emergencies""",
            
            Role.DPS: """
- Focus fire on priority targets
- Coordinate with other DPS
- Don't pull aggro from tank
- Switch targets when leader directs""",
            
            Role.SUPPORT: """
- Apply buffs to party members
- Debuff enemies
- Control crowds when overwhelmed
- Assist wherever most needed""",
            
            Role.SCOUT: """
- Move ahead to detect threats
- Report enemy positions
- Find and disarm traps
- Locate treasure and paths"""
        }
        return guidance.get(self.role, "Support your party members")
    
    def _validate_role_appropriate_command(self, command: str) -> str:
        """Ensure command fits role"""
        cmd_lower = command.lower()
        
        # Healers should prioritize healing
        if self.role == Role.HEALER:
            wounded = [m for m in self.party_context.members.values() if m.needs_healing]
            if wounded and 'heal' not in cmd_lower:
                target = wounded[0].name
                return f"heal {target}"
        
        # Tanks should engage enemies
        if self.role == Role.TANK:
            if self.party_context.tactical_situation.enemies and 'attack' not in cmd_lower:
                enemy = self.party_context.tactical_situation.enemies[0]
                return f"attack {enemy}"
        
        return command
    
    def _get_default_action(self) -> str:
        """Get safe default action based on role"""
        defaults = {
            Role.LEADER: "look",
            Role.TANK: "guard party",
            Role.HEALER: "assess party",
            Role.DPS: "ready weapon",
            Role.SUPPORT: "stay alert",
            Role.SCOUT: "look"
        }
        return defaults.get(self.role, "look")
    
    @staticmethod
    def _is_enemy(entity_name: str) -> bool:
        """Determine if entity is hostile"""
        hostile_keywords = ['goblin', 'orc', 'troll', 'dragon', 'skeleton', 
                           'zombie', 'rat', 'spider', 'wolf', 'bandit']
        return any(keyword in entity_name.lower() for keyword in hostile_keywords)
    
    def _format_game_state(self, game_data: Dict) -> str:
        """Format game data"""
        parts = []
        for key in ['room', 'description', 'exits', 'entities', 'events']:
            if key in game_data:
                parts.append(f"{key.title()}: {game_data[key]}")
        return "\n".join(parts)
    
    def _call_lollms_api(self, prompt: str) -> Optional[str]:
        """Call LoLLMs API"""
        try:
            response = requests.post(
                f"{self.lollms_host}/lollms_generate",
                json={
                    "prompt": prompt,
                    "n_predict": 50,
                    "temperature": 0.7
                },
                timeout=self.command_timeout
            )
            if response.status_code == 200:
                data = response.json()
                return data.get('response', data.get('text', ''))
        except Exception as e:
            logger.error(f"API error: {e}")
        return None


async def run_party(
    party_name: str,
    members: List[Dict],
    gomud_host: str,
    lollms_host: str
):
    """Run a coordinated party"""
    party_context = PartyContext(party_name)
    agents = []
    
    # Create party members
    for member_config in members:
        agent = PartyAgent(
            name=member_config['name'],
            role=Role(member_config['role']),
            personality=member_config['personality'],
            party_context=party_context,
            gomud_host=gomud_host,
            lollms_host=lollms_host,
            is_leader=member_config.get('is_leader', False)
        )
        agents.append(agent)
    
    # Start all party members concurrently
    tasks = [agent.join_party() for agent in agents]
    await asyncio.gather(*tasks)


if __name__ == '__main__':
    # Example party configuration
    party_config = {
        'party_name': 'The Brave Company',
        'members': [
            {
                'name': 'Thorin',
                'role': 'tank',
                'personality': 'A stalwart dwarven warrior who never backs down',
                'is_leader': True
            },
            {
                'name': 'Elara',
                'role': 'healer',
                'personality': 'A compassionate elven cleric devoted to protecting others'
            },
            {
                'name': 'Zex',
                'role': 'dps',
                'personality': 'A fierce half-orc barbarian who loves a good fight'
            },
            {
                'name': 'Lyra',
                'role': 'scout',
                'personality': 'A cunning halfling rogue always looking for treasure'
            }
        ]
    }
    
    asyncio.run(run_party(
        party_name=party_config['party_name'],
        members=party_config['members'],
        gomud_host='ws://localhost:8081/bot',
        lollms_host='http://localhost:9600'
    ))
