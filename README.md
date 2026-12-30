# Kerala Life Game

Real Kerala life-simulation story game. Web application first, app later.

People live their life in correct Kerala locations: church, temple, mosque, mall, shopping, buy dress, give cash, tea shop, buy car/bike, petrol pump, marriage, baby birth, death, funeral, jobs, family, story mode.

## Architecture
Microservice layers with serverless compute:
- services/map-world — Kerala map, buildings, places, interiors
- services/life-sim — NPC routines, needs, relationships, world clock
- services/economy — cash, jobs, bills, bank, EMI, inventory, wardrobe, vehicles
- services/story — chapters, quests, dialogue
- services/life-events — marriage, baby, ageing, death, funeral, inheritance
- services/traffic — vehicles, KSRTC, metro, auto, petrol
- services/player-save — player, save, settings
- game — Three.js web game client

## Stack (open source)
Three.js/TypeScript, OpenStreetMap/Overture map data, Blender models, Rapier/Jolt physics, Recast navigation, OSRM/Valhalla routing, serverless gateway + Durable Objects style neighbourhood shards.

## Roadmap
Edappally/Kochi perfect slice first, then Kochi districts, then Kerala district by district. Daily updates.
