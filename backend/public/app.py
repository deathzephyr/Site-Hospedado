from flask import Flask, jsonify, request
from flask_cors import CORS  # Importante para o navegador aceitar a conexão

app = Flask(__name__)
# Libera o acesso de qualquer origem (necessário para o HTML local falar com o Python)
CORS(app)

# --- 300 JOGOS REAIS (Sua lista) ---
jogos_reais = [
    {"id": 1, "titulo": "The Witcher 3: Wild Hunt", "genero": "RPG", "ano": 2015, "plataforma": "PC, PS4, Xbox"},
    {"id": 2, "titulo": "Elden Ring", "genero": "RPG", "ano": 2022, "plataforma": "PC, PS5, Xbox"},
    {"id": 3, "titulo": "Baldur's Gate 3", "genero": "RPG", "ano": 2023, "plataforma": "PC, PS5"},
    {"id": 4, "titulo": "Cyberpunk 2077", "genero": "RPG", "ano": 2020, "plataforma": "PC, PS5, Xbox"},
    {"id": 5, "titulo": "Red Dead Redemption 2", "genero": "Ação-Aventura", "ano": 2018, "plataforma": "PC, PS4, Xbox"},
    {"id": 6, "titulo": "God of War (2018)", "genero": "Ação-Aventura", "ano": 2018, "plataforma": "PS4, PC"},
    {"id": 7, "titulo": "God of War Ragnarök", "genero": "Ação-Aventura", "ano": 2022, "plataforma": "PS5"},
    {"id": 8, "titulo": "The Legend of Zelda: Breath of the Wild", "genero": "Aventura", "ano": 2017, "plataforma": "Switch"},
    {"id": 9, "titulo": "The Legend of Zelda: Tears of the Kingdom", "genero": "Aventura", "ano": 2023, "plataforma": "Switch"},
    {"id": 10, "titulo": "Super Mario Odyssey", "genero": "Plataforma", "ano": 2017, "plataforma": "Switch"},
    {"id": 11, "titulo": "Super Mario Bros. Wonder", "genero": "Plataforma", "ano": 2023, "plataforma": "Switch"},
    {"id": 12, "titulo": "Hollow Knight", "genero": "Metroidvania", "ano": 2017, "plataforma": "Multiplataforma"},
    {"id": 13, "titulo": "Silksong", "genero": "Metroidvania", "ano": 2024, "plataforma": "TBA"},
    {"id": 14, "titulo": "Hades", "genero": "Roguelike", "ano": 2020, "plataforma": "Multiplataforma"},
    {"id": 15, "titulo": "Hades II", "genero": "Roguelike", "ano": 2024, "plataforma": "PC (Early Access)"},
    {"id": 16, "titulo": "Stardew Valley", "genero": "Simulação", "ano": 2016, "plataforma": "Multiplataforma"},
    {"id": 17, "titulo": "Terraria", "genero": "Sandbox", "ano": 2011, "plataforma": "Multiplataforma"},
    {"id": 18, "titulo": "Minecraft", "genero": "Sandbox", "ano": 2011, "plataforma": "Multiplataforma"},
    {"id": 19, "titulo": "Fortnite", "genero": "Battle Royale", "ano": 2017, "plataforma": "Multiplataforma"},
    {"id": 20, "titulo": "Grand Theft Auto V", "genero": "Ação", "ano": 2013, "plataforma": "Multiplataforma"},
    {"id": 21, "titulo": "GTA VI", "genero": "Ação", "ano": 2025, "plataforma": "PS5, Xbox Series"},
    {"id": 22, "titulo": "League of Legends", "genero": "MOBA", "ano": 2009, "plataforma": "PC"},
    {"id": 23, "titulo": "Dota 2", "genero": "MOBA", "ano": 2013, "plataforma": "PC"},
    {"id": 24, "titulo": "Valorant", "genero": "FPS Tático", "ano": 2020, "plataforma": "PC"},
    {"id": 25, "titulo": "Counter-Strike 2", "genero": "FPS", "ano": 2023, "plataforma": "PC"},
    {"id": 26, "titulo": "Overwatch 2", "genero": "FPS", "ano": 2022, "plataforma": "Multiplataforma"},
    {"id": 27, "titulo": "Apex Legends", "genero": "Battle Royale", "ano": 2019, "plataforma": "Multiplataforma"},
    {"id": 28, "titulo": "Call of Duty: Warzone", "genero": "Battle Royale", "ano": 2020, "plataforma": "Multiplataforma"},
    {"id": 29, "titulo": "Call of Duty: Modern Warfare II", "genero": "FPS", "ano": 2022, "plataforma": "Multiplataforma"},
    {"id": 30, "titulo": "Call of Duty: Mobile", "genero": "FPS", "ano": 2019, "plataforma": "Mobile"},
    {"id": 31, "titulo": "PUBG: Battlegrounds", "genero": "Battle Royale", "ano": 2017, "plataforma": "PC, Console"},
    {"id": 32, "titulo": "PUBG Mobile", "genero": "Battle Royale", "ano": 2018, "plataforma": "Mobile"},
    {"id": 33, "titulo": "Free Fire", "genero": "Battle Royale", "ano": 2017, "plataforma": "Mobile"},
    {"id": 34, "titulo": "Genshin Impact", "genero": "RPG", "ano": 2020, "plataforma": "PC, Mobile, PS5"},
    {"id": 35, "titulo": "Honkai: Star Rail", "genero": "RPG", "ano": 2023, "plataforma": "PC, Mobile"},
    {"id": 36, "titulo": "Honkai Impact 3rd", "genero": "Action RPG", "ano": 2016, "plataforma": "Mobile, PC"},
    {"id": 37, "titulo": "Zenless Zone Zero", "genero": "Action RPG", "ano": 2024, "plataforma": "PC, Mobile, PS5"},
    {"id": 38, "titulo": "Tower of Fantasy", "genero": "RPG", "ano": 2022, "plataforma": "PC, Mobile"},
    {"id": 39, "titulo": "Wuthering Waves", "genero": "Action RPG", "ano": 2024, "plataforma": "PC, Mobile"},
    {"id": 40, "titulo": "Blue Archive", "genero": "RPG", "ano": 2021, "plataforma": "Mobile"},
    {"id": 41, "titulo": "Arknights", "genero": "Tower Defense", "ano": 2019, "plataforma": "Mobile"},
    {"id": 42, "titulo": "Fate/Grand Order", "genero": "RPG", "ano": 2015, "plataforma": "Mobile"},
    {"id": 43, "titulo": "Fate/Samurai Remnant", "genero": "Action RPG", "ano": 2023, "plataforma": "PC, Console"},
    {"id": 44, "titulo": "Persona 5 Royal", "genero": "RPG", "ano": 2020, "plataforma": "Multiplataforma"},
    {"id": 45, "titulo": "Persona 3 Reload", "genero": "RPG", "ano": 2024, "plataforma": "PC, Console"},
    {"id": 46, "titulo": "Persona 4 Golden", "genero": "RPG", "ano": 2012, "plataforma": "PC, Vita"},
    {"id": 47, "titulo": "Final Fantasy VII Remake", "genero": "RPG", "ano": 2020, "plataforma": "PS4, PS5, PC"},
    {"id": 48, "titulo": "Final Fantasy VII Rebirth", "genero": "RPG", "ano": 2024, "plataforma": "PS5"},
    {"id": 49, "titulo": "Final Fantasy XVI", "genero": "Action RPG", "ano": 2023, "plataforma": "PS5, PC"},
    {"id": 50, "titulo": "Final Fantasy XIV", "genero": "MMORPG", "ano": 2013, "plataforma": "PC, Console"},
    {"id": 51, "titulo": "World of Warcraft", "genero": "MMORPG", "ano": 2004, "plataforma": "PC"},
    {"id": 52, "titulo": "Diablo IV", "genero": "Action RPG", "ano": 2023, "plataforma": "PC, Console"},
    {"id": 53, "titulo": "Diablo Immortal", "genero": "Action RPG", "ano": 2022, "plataforma": "PC, Mobile"},
    {"id": 54, "titulo": "Lost Ark", "genero": "Action RPG", "ano": 2019, "plataforma": "PC"},
    {"id": 55, "titulo": "Path of Exile", "genero": "Action RPG", "ano": 2013, "plataforma": "PC, Console"},
    {"id": 56, "titulo": "Last Epoch", "genero": "Action RPG", "ano": 2024, "plataforma": "PC, Console"},
    {"id": 57, "titulo": "Wolcen: Lords of Mayhem", "genero": "Action RPG", "ano": 2020, "plataforma": "PC, Console"},
    {"id": 58, "titulo": "Titan Quest 2", "genero": "Action RPG", "ano": 2024, "plataforma": "PC, Console"},
    {"id": 59, "titulo": "Grim Dawn", "genero": "Action RPG", "ano": 2016, "plataforma": "PC"},
    {"id": 60, "titulo": "Monster Hunter: World", "genero": "Action RPG", "ano": 2018, "plataforma": "PC, Console"},
    {"id": 61, "titulo": "Monster Hunter Rise", "genero": "Action RPG", "ano": 2021, "plataforma": "PC, Console, Switch"},
    {"id": 62, "titulo": "Monster Hunter Wilds", "genero": "Action RPG", "ano": 2025, "plataforma": "PC, PS5, Xbox"},
    {"id": 63, "titulo": "Dragon's Dogma 2", "genero": "Action RPG", "ano": 2024, "plataforma": "PC, Console"},
    {"id": 64, "titulo": "Dragons Dogma: Dark Arisen", "genero": "Action RPG", "ano": 2013, "plataforma": "Multiplataforma"},
    {"id": 65, "titulo": "Capcom Fighting Collection", "genero": "Luta", "ano": 2022, "plataforma": "Multiplataforma"},
    {"id": 66, "titulo": "Street Fighter 6", "genero": "Luta", "ano": 2023, "plataforma": "Multiplataforma"},
    {"id": 67, "titulo": "Tekken 8", "genero": "Luta", "ano": 2024, "plataforma": "Multiplataforma"},
    {"id": 68, "titulo": "Mortal Kombat 1", "genero": "Luta", "ano": 2023, "plataforma": "Multiplataforma"},
    {"id": 69, "titulo": "Guilty Gear -Strive-", "genero": "Luta", "ano": 2021, "plataforma": "Multiplataforma"},
    {"id": 70, "titulo": "King of Fighters XV", "genero": "Luta", "ano": 2022, "plataforma": "Multiplataforma"},
    {"id": 71, "titulo": "Dead or Alive 6", "genero": "Luta", "ano": 2019, "plataforma": "PC, Console"},
    {"id": 72, "titulo": "Soulcalibur VI", "genero": "Luta", "ano": 2018, "plataforma": "PC, Console"},
    {"id": 73, "titulo": "Granblue Fantasy: Relink", "genero": "Action RPG", "ano": 2024, "plataforma": "PC, PS5, PS4"},
    {"id": 74, "titulo": "Granblue Fantasy Versus: Rising", "genero": "Luta", "ano": 2024, "plataforma": "PC, PS5, PS4"},
    {"id": 75, "titulo": "Ni no Kuni: Cross Worlds", "genero": "MMORPG", "ano": 2021, "plataforma": "PC, Mobile"},
    {"id": 76, "titulo": "Ni no Kuni II: Revenant Kingdom", "genero": "RPG", "ano": 2018, "plataforma": "PC, Console"},
    {"id": 77, "titulo": "Kingdom Hearts III", "genero": "Action RPG", "ano": 2019, "plataforma": "PC, Console"},
    {"id": 78, "titulo": "Starfield", "genero": "RPG", "ano": 2023, "plataforma": "PC, Xbox"},
    {"id": 79, "titulo": "Fallout 4", "genero": "RPG", "ano": 2015, "plataforma": "PC, Console"},
    {"id": 80, "titulo": "Fallout 76", "genero": "MMORPG", "ano": 2018, "plataforma": "PC, Console"},
    {"id": 81, "titulo": "The Elder Scrolls V: Skyrim", "genero": "RPG", "ano": 2011, "plataforma": "Multiplataforma"},
    {"id": 82, "titulo": "The Elder Scrolls Online", "genero": "MMORPG", "ano": 2014, "plataforma": "PC, Console"},
    {"id": 83, "titulo": "Cyberpunk 2077: Phantom Liberty", "genero": "RPG", "ano": 2023, "plataforma": "PC, PS5, Xbox"},
    {"id": 84, "titulo": "Assassin's Creed Valhalla", "genero": "RPG", "ano": 2020, "plataforma": "Multiplataforma"},
    {"id": 85, "titulo": "Assassin's Creed Mirage", "genero": "Ação-Aventura", "ano": 2023, "plataforma": "Multiplataforma"},
    {"id": 86, "titulo": "Assassin's Creed Shadows", "genero": "RPG", "ano": 2024, "plataforma": "PC, Console"},
    {"id": 87, "titulo": "Watch Dogs 2", "genero": "Ação-Aventura", "ano": 2016, "plataforma": "Multiplataforma"},
    {"id": 88, "titulo": "Watch Dogs: Legion", "genero": "Ação-Aventura", "ano": 2020, "plataforma": "Multiplataforma"},
    {"id": 89, "titulo": "Far Cry 6", "genero": "FPS", "ano": 2021, "plataforma": "Multiplataforma"},
    {"id": 90, "titulo": "Resident Evil 4 Remake", "genero": "Terror", "ano": 2023, "plataforma": "Multiplataforma"},
    {"id": 91, "titulo": "Resident Evil Village", "genero": "Terror", "ano": 2021, "plataforma": "Multiplataforma"},
    {"id": 92, "titulo": "Resident Evil 2 Remake", "genero": "Terror", "ano": 2019, "plataforma": "Multiplataforma"},
    {"id": 93, "titulo": "Resident Evil 3 Remake", "genero": "Terror", "ano": 2020, "plataforma": "Multiplataforma"},
    {"id": 94, "titulo": "Dead Space Remake", "genero": "Terror", "ano": 2023, "plataforma": "PC, Console"},
    {"id": 95, "titulo": "Alan Wake 2", "genero": "Terror", "ano": 2023, "plataforma": "PC, Console"},
    {"id": 96, "titulo": "Silent Hill 2 Remake", "genero": "Terror", "ano": 2024, "plataforma": "PC, PS5"},
    {"id": 97, "titulo": "Until Dawn", "genero": "Terror Interativo", "ano": 2015, "plataforma": "PS4, PC"},
    {"id": 98, "titulo": "The Quarry", "genero": "Terror Interativo", "ano": 2022, "plataforma": "Multiplataforma"},
    {"id": 99, "titulo": "Dark Pictures Anthology", "genero": "Terror Interativo", "ano": 2019, "plataforma": "Multiplataforma"},
    {"id": 100, "titulo": "Lethal Company", "genero": "Terror Co-op", "ano": 2023, "plataforma": "PC"},
    {"id": 101, "titulo": "Phasmophobia", "genero": "Terror Co-op", "ano": 2020, "plataforma": "PC, Console"},
    {"id": 102, "titulo": "Content Warning", "genero": "Terror/Comédia", "ano": 2024, "plataforma": "PC"},
    {"id": 103, "titulo": "Lethal Company", "genero": "Horror", "ano": 2023, "plataforma": "PC"},
    {"id": 104, "titulo": "Only Up!", "genero": "Plataforma", "ano": 2023, "plataforma": "PC"},
    {"id": 105, "titulo": "Getting Over It", "genero": "Plataforma", "ano": 2017, "plataforma": "PC"},
    {"id": 106, "titulo": "Getting Over It with Bennett Foddy", "genero": "Plataforma", "ano": 2017, "plataforma": "Multiplataforma"},
    {"id": 107, "titulo": "Celeste", "genero": "Plataforma", "ano": 2018, "plataforma": "Multiplataforma"},
    {"id": 108, "titulo": "Ori and the Blind Forest", "genero": "Metroidvania", "ano": 2015, "plataforma": "Multiplataforma"},
    {"id": 109, "titulo": "Ori and the Will of the Wisps", "genero": "Metroidvania", "ano": 2020, "plataforma": "Multiplataforma"},
    {"id": 110, "titulo": "Hollow Knight: Silksong", "genero": "Metroidvania", "ano": 2024, "plataforma": "TBA"},
    {"id": 111, "titulo": "Blasphemous", "genero": "Metroidvania", "ano": 2019, "plataforma": "Multiplataforma"},
    {"id": 112, "titulo": "Blasphemous II", "genero": "Metroidvania", "ano": 2023, "plataforma": "Multiplataforma"},
    {"id": 113, "titulo": "Dead Cells", "genero": "Roguelite", "ano": 2018, "plataforma": "Multiplataforma"},
    {"id": 114, "titulo": "Risk of Rain 2", "genero": "Roguelite", "ano": 2020, "plataforma": "Multiplataforma"},
    {"id": 115, "titulo": "Risk of Rain Returns", "genero": "Roguelite", "ano": 2023, "plataforma": "PC, Console, Switch"},
    {"id": 116, "titulo": "Vampire Survivors", "genero": "Roguelite", "ano": 2022, "plataforma": "Multiplataforma"},
    {"id": 117, "titulo": "Brotato", "genero": "Roguelite", "ano": 2023, "plataforma": "Multiplataforma"},
    {"id": 118, "titulo": "Holocure", "genero": "Roguelite", "ano": 2022, "plataforma": "PC"},
    {"id": 119, "titulo": "Magic Survival", "genero": "Roguelite", "ano": 2022, "plataforma": "Mobile"},
    {"id": 120, "titulo": "Survivor.io", "genero": "Roguelike", "ano": 2022, "plataforma": "Mobile"},
    {"id": 121, "titulo": "Archero", "genero": "Action", "ano": 2019, "plataforma": "Mobile"},
    {"id": 122, "titulo": "Soul Knight", "genero": "Action RPG", "ano": 2017, "plataforma": "Mobile, PC"},
    {"id": 123, "titulo": "Otherworld Legends", "genero": "Roguelike", "ano": 2020, "plataforma": "Mobile"},
    {"id": 124, "titulo": "Slay the Spire", "genero": "Roguelike Deckbuilder", "ano": 2019, "plataforma": "Multiplataforma"},
    {"id": 125, "titulo": "Balatro", "genero": "Roguelike Deckbuilder", "ano": 2024, "plataforma": "Multiplataforma"},
    {"id": 126, "titulo": "Inscryption", "genero": "Roguelike Deckbuilder", "ano": 2021, "plataforma": "PC"},
    {"id": 127, "titulo": "Peglin", "genero": "Pachinko Roguelike", "ano": 2023, "plataforma": "Multiplataforma"},
    {"id": 128, "titulo": "Ring of Pain", "genero": "Roguelike Card Crawler", "ano": 2020, "plataforma": "Multiplataforma"},
    {"id": 129, "titulo": "Darkest Dungeon", "genero": "Roguelike", "ano": 2016, "plataforma": "Multiplataforma"},
    {"id": 130, "titulo": "Darkest Dungeon II", "genero": "Roguelike", "ano": 2023, "plataforma": "PC, Console"},
    {"id": 131, "titulo": "Battle Brothers", "gero": "RPG Tático", "ano": 2015, "plataforma": "PC"},
    {"id": 132, "titulo": "Wasteland 3", "genero": "RPG Tático", "ano": 2020, "plataforma": "PC, Console"},
    {"id": 133, "titulo": "Divinity: Original Sin 2", "genero": "RPG Tático", "ano": 2017, "plataforma": "Multiplataforma"},
    {"id": 134, "titulo": "Baldur's Gate 1 & 2: Enhanced Edition", "genero": "RPG", "ano": 2012, "plataforma": "Multiplataforma"},
    {"id": 135, "titulo": "Planescape: Torment: Enhanced Edition", "genero": "RPG", "ano": 2017, "plataforma": "Multiplataforma"},
    {"id": 136, "titulo": "Icewind Dale: Enhanced Edition", "genero": "RPG", "ano": 2014, "plataforma": "Multiplataforma"},
    {"id": 137, "titulo": "Neverwinter Nights: Enhanced Edition", "genero": "RPG", "ano": 2018, "plataforma": "Multiplataforma"},
    {"id": 138, "titulo": "Pillars of Eternity", "genero": "RPG", "ano": 2015, "plataforma": "PC, Console"},
    {"id": 139, "titulo": "Pillars of Eternity II: Deadfire", "genero": "RPG", "ano": 2018, "plataforma": "PC, Console"},
    {"id": 140, "titulo": "Tyranny", "genero": "RPG", "ano": 2016, "plataforma": "PC"},
    {"id": 141, "titulo": "Pathfinder: Kingmaker", "genero": "RPG", "ano": 2018, "plataforma": "PC, Console"},
    {"id": 142, "titulo": "Pathfinder: Wrath of the Righteous", "genero": "RPG", "ano": 2021, "plataforma": "PC, Console"},
    {"id": 143, "titulo": "Solasta: Crown of the Magister", "genero": "RPG Tático", "ano": 2021, "plataforma": "PC, Console"},
    {"id": 144, "titulo": "Iron Oath", "gero": "RPG Tático", "ano": 2023, "plataforma": "PC"},
    {"id": 145, "titulo": "Wartales", "genero": "RPG Tático", "ano": 2023, "plataforma": "PC, Console"},
    {"id": 146, "titulo": "Pizza Tower", "genero": "Plataforma", "ano": 2023, "plataforma": "PC"},
    {"id": 147, "titulo": "Pizza Connector", "genero": "Simulação", "ano": 2024, "plataforma": "PC"},
    {"id": 148, "titulo": "Overcooked! All You Can Eat", "gero": "Simulação/Co-op", "ano": 2020, "plataforma": "Multiplataforma"},
    {"id": 149, "titulo": "Moving Out", "genero": "Simulação/Co-op", "ano": 2020, "plataforma": "Multiplataforma"},
    {"id": 150, "titulo": "Tools Up!", "gero": "Simulação/Co-op", "ano": 2020, "plataforma": "Multiplataforma"},
    {"id": 151, "titulo": "Unrailed!", "genero": "Simulação/Co-op", "ano": 2020, "plataforma": "Multiplataforma"},
    {"id": 152, "titulo": "Pummel Party", "genero": "Party Game", "ano": 2018, "plataforma": "PC"},
    {"id": 153, "titulo": "Stick Fight: The Game", "genero": "Party Game", "ano": 2017, "plataforma": "PC"},
    {"id": 154, "titulo": "Bowmasters", "genero": "Mobile PvP", "ano": 2016, "plataforma": "Mobile"},
    {"id": 155, "titulo": "Mini Militia", "gero": "Mobile PvP", "ano": 2017, "plataforma": "Mobile"},
    {"id": 156, "titulo": "Shadow Fight 2", "genero": "Luta Mobile", "ano": 2014, "plataforma": "Mobile"},
    {"id": 157, "titulo": "Shadow Fight 3", "genero": "Luta Mobile", "ano": 2017, "plataforma": "Mobile"},
    {"id": 158, "titulo": "Shadow Fight 4: Arena", "gero": "Luta Mobile", "ano": 2020, "plataforma": "Mobile"},
    {"id": 159, "titulo": "Real Steel World Robot Boxing", "genero": "Luta Mobile", "ano": 2014, "plataforma": "Mobile"},
    {"id": 160, "titulo": "EA Sports FC 24", "gero": "Esportes", "ano": 2023, "plataforma": "Multiplataforma"},
    {"id": 161, "titulo": "NBA 2K24", "genero": "Esportes", "ano": 2023, "plataforma": "Multiplataforma"},
    {"id": 162, "titulo": "MLB The Show 24", "gero": "Esportes", "ano": 2024, "plataforma": "Console"},
    {"id": 163, "titulo": "Madden NFL 24", "genero": "Esportes", "ano": 2023, "plataforma": "Multiplataforma"},
    {"id": 164, "titulo": "NHL 24", "genero": "Esportes", "ano": 2023, "plataforma": "Multiplataforma"},
    {"id": 165, "titulo": "PGA Tour 2K23", "genero": "Esportes", "ano": 2022, "plataforma": "Multiplataforma"},
    {"id": 166, "titulo": "WWE 2K24", "genero": "Luta/Esportes", "ano": 2024, "plataforma": "Multiplataforma"},
    {"id": 167, "titulo": "UFC 5", "genero": "Luta/Esportes", "ano": 2023, "plataforma": "PS5, Xbox"},
    {"id": 168, "titulo": "Forza Horizon 5", "genero": "Corrida", "ano": 2021, "plataforma": "PC, Xbox"},
    {"id": 169, "titulo": "Forza Motorsport", "genero": "Corrida", "ano": 2023, "plataforma": "PC, Xbox"},
    {"id": 170, "titulo": "Gran Turismo 7", "genero": "Corrida", "ano": 2022, "plataforma": "PS5, PS4"},
    {"id": 171, "titulo": "Need for Speed Unbound", "genero": "Corrida", "ano": 2022, "plataforma": "PC, Console"},
    {"id": 172, "titulo": "F1 23", "genero": "Corrida", "ano": 2023, "plataforma": "Multiplataforma"},
    {"id": 173, "titulo": "F1 24", "genero": "Corrida", "ano": 2024, "plataforma": "Multiplataforma"},
    {"id": 174, "titulo": "GRID Legends", "genero": "Corrida", "ano": 2022, "plataforma": "Multiplataforma"},
    {"id": 175, "titulo": "Dirt 5", "genero": "Corrida", "ano": 2020, "plataforma": "Multiplataforma"},
    {"id": 176, "titulo": "SnowRunner", "genero": "Simulação Off-road", "ano": 2020, "plataforma": "Multiplataforma"},
    {"id": 177, "titulo": "MudRunner", "genero": "Simulação Off-road", "ano": 2017, "plataforma": "Multiplataforma"},
    {"id": 178, "titulo": "Euro Truck Simulator 2", "genero": "Simulação", "ano": 2012, "plataforma": "PC"},
    {"id": 179, "titulo": "American Truck Simulator", "genero": "Simulação", "ano": 2016, "plataforma": "PC"},
    {"id": 180, "titulo": "Farming Simulator 22", "genero": "Simulação", "ano": 2021, "plataforma": "Multiplataforma"},
    {"id": 181, "titulo": "City Skylines II", "genero": "Simulação Urbana", "ano": 2023, "plataforma": "PC, Console"},
    {"id": 182, "titulo": "Cities: Skylines", "genero": "Simulação Urbana", "ano": 2015, "plataforma": "Multiplataforma"},
    {"id": 183, "titulo": "SimCity 4", "genero": "Simulação Urbana", "ano": 2003, "plataforma": "PC"},
    {"id": 184, "titulo": "Tropico 6", "genero": "Simulação", "ano": 2019, "plataforma": "Multiplataforma"},
    {"id": 185, "titulo": "Anno 1800", "genero": "Estratégia", "ano": 2019, "plataforma": "PC"},
    {"id": 186, "titulo": "Settlers", "gero": "Estratégia", "ano": 1993, "plataforma": "PC"},
    {"id": 187, "titulo": "Age of Empires IV", "gero": "Estratégia RTS", "ano": 2021, "plataforma": "PC, Xbox"},
    {"id": 188, "titulo": "Age of Empires II: Definitive Edition", "genero": "Estratégia RTS", "ano": 2019, "plataforma": "PC"},
    {"id": 189, "titulo": "Age of Empires III: Definitive Edition", "genero": "Estratégia RTS", "ano": 2020, "plataforma": "PC"},
    {"id": 190, "titulo": "Age of Mythology: Retold", "gero": "Estratégia RTS", "ano": 2024, "plataforma": "PC, Xbox"},
    {"id": 191, "titulo": "StarCraft II", "gero": "Estratégia RTS", "ano": 2010, "plataforma": "PC"},
    {"id": 192, "titulo": "Warcraft III: Reforged", "genero": "Estratégia RTS", "ano": 2020, "plataforma": "PC"},
    {"id": 193, "titulo": "Command & Conquer: Remastered", "gero": "Estratégia RTS", "ano": 2020, "plataforma": "PC"},
    {"id": 194, "titulo": "Company of Heroes 3", "gero": "Estratégia RTS", "ano": 2023, "plataforma": "PC, Console"},
    {"id": 195, "titulo": "Total War: Pharaoh", "gero": "Estratégia TBS", "ano": 2023, "plataforma": "PC"},
    {"id": 196, "titulo": "Total War: Warhammer III", "genero": "Estratégia TBS", "ano": 2022, "plataforma": "PC"},
    {"id": 197, "titulo": "Civilization VI", "genero": "Estratégia TBS", "ano": 2016, "plataforma": "Multiplataforma"},
    {"id": 198, "titulo": "XCOM 2", "gero": "Estratégia Tática", "ano": 2016, "plataforma": "Multiplataforma"},
    {"id": 199, "titulo": "XCOM: Chimera Squad", "gero": "Estratégia Tática", "ano": 2020, "plataforma": "PC"},
    {"id": 200, "titulo": "Marvel's Midnight Suns", "gero": "Estratégia Tática", "ano": 2022, "plataforma": "Multiplataforma"},
    {"id": 201, "titulo": "Fire Emblem: Three Houses", "genero": "RPG Tático", "ano": 2019, "plataforma": "Switch"},
    {"id": 202, "titulo": "Fire Emblem Engage", "genero": "RPG Tático", "ano": 2023, "plataforma": "Switch"},
    {"id": 203, "titulo": "Advance Wars 1+2: Re-Boot Camp", "gero": "Estratégia Tática", "ano": 2023, "plataforma": "Switch"},
    {"id": 204, "titulo": "Mario + Rabbids Kingdom Battle", "genero": "Estratégia Tática", "ano": 2017, "plataforma": "Switch"},
    {"id": 205, "titulo": "Mario + Rabbids Sparks of Hope", "genero": "Estratégia Tática", "ano": 2022, "plataforma": "Switch"},
    {"id": 206, "titulo": "Gears Tactics", "gero": "Estratégia Tática", "ano": 2020, "plataforma": "PC, Xbox"},
    {"id": 207, "titulo": "Space Marshals", "genero": "Tático Sci-Fi", "ano": 2015, "plataforma": "Mobile"},
    {"id": 208, "titulo": "XCOM: Enemy Within", "genero": "Estratégia Tática", "ano": 2013, "plataforma": "Multiplataforma"},
    {"id": 209, "titulo": "Phantom Brigade", "gero": "Estratégia Tática", "ano": 2023, "plataforma": "PC"},
    {"id": 210, "titulo": "Into the Breach", "gero": "Estratégia Tática", "ano": 2018, "plataforma": "Multiplataforma"},
    {"id": 211, "titulo": "Subnautica", "genero": "Sobrevivência", "ano": 2018, "plataforma": "Multiplataforma"},
    {"id": 212, "titulo": "Subnautica: Below Zero", "genero": "Sobrevivência", "ano": 2021, "plataforma": "Multiplataforma"},
    {"id": 213, "titulo": "The Forest", "genero": "Sobrevivência", "ano": 2018, "plataforma": "PC, Console"},
    {"id": 214, "titulo": "Sons of the Forest", "genero": "Sobrevivência", "ano": 2023, "plataforma": "PC"},
    {"id": 215, "titulo": "Raft", "genero": "Sobrevivência", "ano": 2018, "plataforma": "Multiplataforma"},
    {"id": 216, "titulo": "Valheim", "genero": "Sobrevivência", "ano": 2021, "plataforma": "PC"},
    {"id": 217, "titulo": "V Rising", "genero": "Sobrevivência", "ano": 2022, "plataforma": "PC"},
    {"id": 218, "titulo": "Necesse", "gero": "Sobrevivência", "ano": 2023, "plataforma": "PC"},
    {"id": 219, "titulo": "Core Keeper", "genero": "Sobrevivência", "ano": 2024, "plataforma": "PC"},
    {"id": 220, "titulo": "Enshrouded", "genero": "Sobrevivência", "ano": 2024, "plataforma": "PC"},
    {"id": 221, "titulo": "Palworld", "genero": "Sobrevivência", "ano": 2024, "plataforma": "PC, Xbox"},
    {"id": 222, "titulo": "Ark: Survival Evolved", "genero": "Sobrevivência", "ano": 2017, "plataforma": "Multiplataforma"},
    {"id": 223, "titulo": "Ark: Survival Ascended", "genero": "Sobrevivência", "ano": 2023, "plataforma": "PC, PS5, Xbox"},
    {"id": 224, "titulo": "Conan Exiles", "genero": "Sobrevivência", "ano": 2018, "plataforma": "Multiplataforma"},
    {"id": 225, "titulo": "DayZ", "genero": "Sobrevivência", "ano": 2018, "plataforma": "PC, Console"},
    {"id": 226, "titulo": "SCUM", "genero": "Sobrevivência", "ano": 2018, "plataforma": "PC"},
    {"id": 227, "titulo": "The Long Dark", "genero": "Sobrevivência", "ano": 2017, "plataforma": "Multiplataforma"},
    {"id": 228, "titulo": "Frostpunk", "genero": "Sobrevivência", "ano": 2018, "plataforma": "PC, Console"},
    {"id": 229, "titulo": "Frostpunk 2", "genero": "Sobrevivência", "ano": 2024, "plataforma": "PC, Console"},
    {"id": 230, "titulo": "Icarus", "genero": "Sobrevivência", "ano": 2021, "plataforma": "PC"},
    {"id": 231, "titulo": "No Man's Sky", "genero": "Exploração/Sobrevivência", "ano": 2016, "plataforma": "Multiplataforma"},
    {"id": 232, "titulo": "Elite Dangerous", "gero": "Espaço/Simulação", "ano": 2014, "plataforma": "PC, Console"},
    {"id": 233, "titulo": "Star Citizen", "genero": "Espaço/Simulação", "ano": "TBA", "plataforma": "PC"},
    {"id": 234, "titulo": "EVE Online", "genero": "MMO Espaço", "ano": 2003, "plataforma": "PC"},
    {"id": 235, "titulo": "Star Wars: Squadrons", "genero": "Combate Espacial", "ano": 2020, "plataforma": "PC, Console"},
    {"id": 236, "titulo": "Star Wars: Jedi Fallen Order", "genero": "Action Adventure", "ano": 2019, "plataforma": "PC, Console"},
    {"id": 237, "titulo": "Star Wars: Jedi Survivor", "gero": "Action Adventure", "ano": 2023, "plataforma": "PC, Console"},
    {"id": 238, "titulo": "Lego Star Wars: The Skywalker Saga", "gero": "Ação-Aventura", "ano": 2022, "plataforma": "Multiplataforma"},
    {"id": 239, "titulo": "Indiana Jones: The Great Circle", "gero": "Action Adventure", "ano": 2024, "plataforma": "Xbox, PC"},
    {"id": 240, "titulo": "Tomb Raider I-III Remastered", "genero": "Action Adventure", "ano": 2024, "plataforma": "Multiplataforma"},
    {"id": 241, "titulo": "Tomb Raider (2013)", "gero": "Action Adventure", "ano": 2013, "plataforma": "Multiplataforma"},
    {"id": 242, "titulo": "Rise of the Tomb Raider", "genero": "Action Adventure", "ano": 2015, "plataforma": "Multiplataforma"},
    {"id": 243, "titulo": "Shadow of the Tomb Raider", "gero": "Action Adventure", "ano": 2018, "plataforma": "Multiplataforma"},
    {"id": 244, "titulo": "Uncharted: Legacy of Thieves Collection", "genero": "Action Adventure", "ano": 2022, "plataforma": "PC, PS5"},
    {"id": 245, "titulo": "The Last of Us Part I", "gero": "Action Adventure", "ano": 2022, "plataforma": "PS5, PC"},
    {"id": 246, "titulo": "The Last of Us Part II", "gero": "Action Adventure", "ano": 2020, "plataforma": "PS4, PC"},
    {"id": 247, "titulo": "Horizon Forbidden West", "genero": "Action RPG", "ano": 2022, "plataforma": "PS4, PS5, PC"},
    {"id": 248, "titulo": "Ghost of Tsushima", "genero": "Action Adventure", "ano": 2020, "plataforma": "PS4, PC"},
    {"id": 249, "titulo": "Ghost of Tsushima: Director's Cut", "gero": "Action Adventure", "ano": 2021, "plataforma": "PS5, PC"},
    {"id": 250, "titulo": "Days Gone", "gero": "Action Adventure", "ano": 2019, "plataforma": "PS4, PC"},
    {"id": 251, "titulo": "Death Stranding", "genero": "Action Adventure", "ano": 2019, "plataforma": "PS4, PC"},
    {"id": 252, "titulo": "Death Stranding Director's Cut", "gero": "Action Adventure", "ano": 2021, "plataforma": "PS5, PC"},
    {"id": 253, "titulo": "Metal Gear Solid V: The Phantom Pain", "gero": "Action Stealth", "ano": 2015, "plataforma": "Multiplataforma"},
    {"id": 254, "titulo": "Metal Gear Solid Delta: Snake Eater", "gero": "Action Stealth", "ano": 2024, "plataforma": "Multiplataforma"},
    {"id": 255, "titulo": "Sekiro: Shadows Die Twice", "gero": "Action Adventure", "ano": 2019, "plataforma": "Multiplataforma"},
    {"id": 256, "titulo": "Dark Souls III", "genero": "Action RPG", "ano": 2016, "plataforma": "Multiplataforma"},
    {"id": 257, "titulo": "Dark Souls Remastered", "gero": "Action RPG", "ano": 2018, "plataforma": "Multiplataforma"},
    {"id": 258, "titulo": "Dark Souls II: Scholar of the First Sin", "gero": "Action RPG", "ano": 2015, "plataforma": "Multiplataforma"},
    {"id": 259, "titulo": "Demon's Souls", "gero": "Action RPG", "ano": 2020, "plataforma": "PS5"},
    {"id": 260, "titulo": "Bloodborne", "gero": "Action RPG", "ano": 2015, "plataforma": "PS4"},
    {"id": 261, "titulo": "Armored Core VI: Fires of Rubicon", "gero": "Mecha Action", "ano": 2023, "plataforma": "Multiplataforma"},
    {"id": 262, "titulo": "Ace Combat 7: Skies Unknown", "gero": "Combate Aéreo", "ano": 2019, "plataforma": "Multiplataforma"},
    {"id": 263, "titulo": "Project Wingman", "gero": "Combate Aéreo", "ano": 2020, "plataforma": "PC"},
    {"id": 264, "titulo": "DCS World", "gero": "Simulação de Voo", "ano": 2011, "plataforma": "PC"},
    {"id": 265, "titulo": "Microsoft Flight Simulator", "gero": "Simulação de Voo", "ano": 2020, "plataforma": "PC, Xbox"},
    {"id": 266, "titulo": "Yakuza 0", "genero": "Action Adventure", "ano": 2015, "plataforma": "Multiplataforma"},
    {"id": 267, "titulo": "Yakuza: Like a Dragon", "gero": "RPG", "ano": 2020, "plataforma": "Multiplataforma"},
    {"id": 268, "titulo": "Like a Dragon: Infinite Wealth", "gero": "RPG", "ano": 2024, "plataforma": "Multiplataforma"},
    {"id": 269, "titulo": "Judgment", "gero": "Action Adventure", "ano": 2018, "plataforma": "PS4, PC, Xbox"},
    {"id": 270, "titulo": "Lost Judgment", "gero": "Action Adventure", "ano": 2021, "plataforma": "PS4, PS5, Xbox"},
    {"id": 271, "titulo": "Persona 5 Strikers", "gero": "Musou / Action RPG", "ano": 2020, "plataforma": "Multiplataforma"},
    {"id": 272, "titulo": "Persona 5 Tactica", "genero": "SRPG", "ano": 2023, "plataforma": "Multiplataforma"},
    {"id": 273, "titulo": "P3 Reload", "gero": "RPG", "ano": 2024, "plataforma": "Multiplataforma"},
    {"id": 274, "titulo": "Metaphor: ReFantazio", "gero": "RPG", "ano": 2024, "plataforma": "Multiplataforma"},
    {"id": 275, "titulo": "Cris Tales", "gero": "RPG", "ano": 2020, "plataforma": "Multiplataforma"},
    {"id": 276, "titulo": "Sea of Stars", "gero": "RPG", "ano": 2023, "plataforma": "Multiplataforma"},
    {"id": 277, "titulo": "Chained Echoes", "gero": "RPG", "ano": 2022, "plataforma": "Multiplataforma"},
    {"id": 278, "titulo": "Octopath Traveler II", "gero": "RPG", "ano": 2023, "plataforma": "Multiplataforma"},
    {"id": 279, "titulo": "Bravely Default II", "gero": "RPG", "ano": 2021, "plataforma": "Switch"},
    {"id": 280, "titulo": "Live A Live", "gero": "RPG", "ano": 2022, "plataforma": "Switch, PC"},
    {"id": 281, "titulo": "Triangle Strategy", "gero": "SRPG", "ano": 2022, "plataforma": "Switch, PC"},
    {"id": 282, "titulo": "Final Fantasy Tactics", "gero": "SRPG", "ano": 1997, "plataforma": "Multiplataforma"},
    {"id": 283, "titulo": "Tactics Ogre: Reborn", "gero": "SRPG", "ano": 2022, "plataforma": "Multiplataforma"},
    {"id": 284, "titulo": "Vandal Hearts", "gero": "SRPG", "ano": 1996, "plataforma": "PS1"},
    {"id": 285, "titulo": "Fire Emblem: The Binding Blade", "gero": "SRPG", "ano": 2002, "plataforma": "GBA"},
    {"id": 286, "titulo": "Fire Emblem: The Sacred Stones", "gero": "SRPG", "ano": 2004, "plataforma": "GBA"},
    {"id": 287, "titulo": "Fire Emblem: Path of Radiance", "gero": "SRPG", "ano": 2005, "plataforma": "GameCube"},
    {"id": 288, "titulo": "Fire Emblem: Radiant Dawn", "gero": "SRPG", "ano": 2007, "plataforma": "Wii"},
    {"id": 289, "titulo": "Fire Emblem Awakening", "gero": "SRPG", "ano": 2012, "plataforma": "3DS"},
    {"id": 290, "titulo": "Fire Emblem Fates", "gero": "SRPG", "ano": 2015, "plataforma": "3DS"},
    {"id": 291, "titulo": "Fire Emblem Echoes: Shadows of Valentia", "gero": "SRPG", "ano": 2017, "plataforma": "3DS"},
    {"id": 292, "titulo": "Fire Emblem: Three Hopes", "gero": "Musou", "ano": 2022, "plataforma": "Switch"},
    {"id": 293, "titulo": "Project X Zone 2", "gero": "SRPG", "ano": 2015, "plataforma": "3DS"},
    {"id": 294, "titulo": "Disgaea 7", "gero": "SRPG", "ano": 2023, "plataforma": "Switch, PS4, PS5"},
    {"id": 295, "titulo": " Phantom Brave", "gero": "SRPG", "ano": 2004, "plataforma": "Multiplataforma"},
    {"id": 296, "titulo": "Soul Nomad", "gero": "SRPG", "ano": 2007, "plataforma": "PS2"},
    {"id": 297, "titulo": "Z.H.P. Unlosing Ranger", "gero": "Roguelike", "ano": 2010, "plataforma": "PSP"},
    {"id": 298, "titulo": "The Guided Fate Paradox", "gero": "Roguelike", "ano": 2013, "plataforma": "PS3"},
    {"id": 299, "titulo": "The Awakened Fate Ultimatum", "gero": "Roguelike", "ano": 2014, "plataforma": "PS3"},
    {"id": 300, "titulo": "Cladun Returns: This Is Sengoku!", "gero": "Action RPG", "ano": 2018, "plataforma": "Switch, PC, PS4"}
]

# --- GERADOR INTELIGENTE (Preenche até 1000) ---
print("Carregando catálogo massivo...")
catalogo_jogos = jogos_reais

# Lista de gêneros variados para o gerador
generos_aleatorios = ["Ação", "RPG", "Estratégia", "Puzzle", "Corrida", "Esportes", "Simulação", "Indie", "Casual", "Arcade"]
plataformas_aleatorias = ["Android", "iOS", "PC", "Switch", "PS5", "Xbox Series"]

# Preenche do ID 301 ao 1000
for i in range(301, 1001):
    genero = generos_aleatorios[i % len(generos_aleatorios)]
    plataforma = plataformas_aleatorias[i % len(plataformas_aleatorias)]
    
    catalogo_jogos.append({
        "id": i,
        "titulo": f"HyperGame #{i} ({genero})",
        "genero": genero,
        "ano": 2023,
        "plataforma": plataforma
    })

print(f"Catálogo finalizado com {len(catalogo_jogos)} jogos!")

# --- ROTAS DE AUTENTICAÇÃO (Para o index.html funcionar) ---
@app.route('/api/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        email = data.get('email')
        password = data.get('password')

        if email and password:
            return jsonify({
                "user": {
                    "id": 1,
                    "name": "Gamer HyperZone",
                    "email": email,
                    "username": email.split('@')[0]
                }
            }), 200
        else:
            return jsonify({"error": "Preencha todos os campos"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        return jsonify({"message": "Usuário criado com sucesso"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- ROTAS DE JOGOS ---
@app.route('/')
def home():
    return jsonify({"mensagem": "HyperZone API: 1000 Jogos Carregados."})

@app.route('/games', methods=['GET'])
def get_games():
    return jsonify(catalogo_jogos)

@app.route('/games/<int:id>', methods=['GET'])
def get_game_by_id(id):
    jogo = next((j for j in catalogo_jogos if j["id"] == id), None)
    if jogo:
        return jsonify(jogo)
    else:
        return jsonify({"erro": "Jogo não encontrado"}), 404

if __name__ == '__main__':
    # MUDANÇA AQUI: Porta 3000 para combinar com o index.html
    print("🚀 API rodando em: http://127.0.0.1:3000")
    app.run(host='0.0.0.0', port=3000, debug=True)