import os
import pymongo

from db.models import (
  CharacterDB,
  Difficulty,
  Item,
  MonsterDB,
  Rarity,
  VagueDB,
)

RARITY_EPIQUE = "épique"
RARITY_LEGENDAIRE = "légendaire"

CharacterList = [char.to_dict() for char in [
  CharacterDB(name="Mercenaire", hp=100, defense=10, attack=16),
  CharacterDB(name="Pyromage", hp=75, defense=5, attack=23),
  CharacterDB(name="Rôdeur", hp=85, defense=7, attack=20),
  CharacterDB(name="Assassin", hp=80, defense=6, attack=22),
  CharacterDB(name="Croisé", hp=115, defense=13, attack=13),
  CharacterDB(name="Occultiste", hp=70, defense=4, attack=25),
  CharacterDB(name="Garde Royal", hp=120, defense=15, attack=12),
  CharacterDB(name="Exorciste", hp=95, defense=9, attack=18),
  CharacterDB(name="Berserker", hp=100, defense=5, attack=22),
  CharacterDB(name="Traqueur", hp=90, defense=8, attack=19),
  CharacterDB(name="Druide", hp=95, defense=10, attack=17),
  CharacterDB(name="Nécromancien", hp=75, defense=4, attack=24),
  CharacterDB(name="Duelliste", hp=90, defense=9, attack=18),
  CharacterDB(name="Rônin", hp=90, defense=8, attack=21),
  CharacterDB(name="Sentinelle", hp=110, defense=15, attack=13),
]]

ItemList = [
  Item(name="Fiole de soin", item_type="consommable",
       rarity="commune", effect={"hp": 50}, consumable=True),
  Item(name="Glaive usé", item_type="arme", rarity="commune",
       effect={"attack": 5}, consumable=False),
  Item(name="Écu en chêne", item_type="armure",
       rarity="commune", effect={"defense": 3}, consumable=False),
  Item(name="Anneau runique", item_type="accessoire", rarity="rare",
       effect={"attack": 10, "defense": 5}, consumable=False),
  Item(name="Pavois en acier", item_type="armure", rarity="rare",
       effect={"defense": 10}, consumable=False),
  Item(name="Arc de chasse", item_type="arme", rarity="rare",
       effect={"attack": 12}, consumable=False),
  Item(name="Lame venimeuse", item_type="arme", rarity=RARITY_EPIQUE,
       effect={"attack": 20}, consumable=False),
  Item(name="Égide d'argent", item_type="armure", rarity=RARITY_EPIQUE,
       effect={"defense": 20}, consumable=False),
  Item(name="Excalibur", item_type="arme", rarity=RARITY_LEGENDAIRE,
       effect={"attack": 50, "defense": -10}, consumable=False),
  Item(name="Cape d'ombre", item_type="armure", rarity=RARITY_EPIQUE,
       effect={"defense": 20}, consumable=False),
  Item(name="Bottes légères", item_type="armure", rarity="rare",
       effect={"defense": 5, "attack": 5}, consumable=False),
  Item(name="Lame Vorpaline", item_type="arme", rarity=RARITY_LEGENDAIRE,
       effect={"attack": 65, "defense": -20}, consumable=False),
  Item(name="Élixir de vie", item_type="consommable",
       rarity="rare", effect={"hp": 150}, consumable=True),
  Item(name="Potion de rage", item_type="consommable",
       rarity="rare", effect={"attack": 10}, consumable=True),
  Item(name="Hache runique", item_type="arme", rarity="rare",
       effect={"attack": 15}, consumable=False),
  Item(name="Heaume en fer", item_type="armure", rarity="commune",
       effect={"defense": 4}, consumable=False),
  Item(name="Pendentif draconique", item_type="accessoire", rarity=RARITY_EPIQUE,
       effect={"attack": 15, "defense": 15}, consumable=False),
  Item(name="Bâton astral", item_type="arme", rarity=RARITY_LEGENDAIRE,
       effect={"attack": 45, "hp": 40}, consumable=False),
]
ItemListDict = [item.to_dict() for item in ItemList]

RarityList = [rarity.to_dict() for rarity in [
  Rarity(name="commune", drop_rate=0.7),
  Rarity(name="rare", drop_rate=0.4),
  Rarity(name=RARITY_EPIQUE, drop_rate=0.15),
  Rarity(name=RARITY_LEGENDAIRE, drop_rate=0.05),
]]

EnemyList = [
  MonsterDB(name="Goblin", hp=50, defense=5, attack=10,
            dropable=[ItemList[0], ItemList[1]]),
  MonsterDB(name="Orc", hp=110, defense=8, attack=18,
            dropable=[ItemList[14], ItemList[4], ItemList[0]]),
  MonsterDB(name="Dragon", hp=300, defense=20,
            attack=35, dropable=[ItemList[12], ItemList[8], ItemList[11]]),
  MonsterDB(name="Zombie", hp=70, defense=6, attack=12,
            dropable=[ItemList[0], ItemList[2]]),
  MonsterDB(name="Troll", hp=165, defense=12,
            attack=21, dropable=[ItemList[0], ItemList[4], ItemList[7], ItemList[12]]),
  MonsterDB(name="Spectre", hp=100, defense=10,
            attack=18, dropable=[ItemList[0], ItemList[3], ItemList[9], ItemList[12]]),
  MonsterDB(name="Golem", hp=240, defense=20,
            attack=28, dropable=[ItemList[0], ItemList[7], ItemList[12], ItemList[16]]),
  MonsterDB(name="Vampire", hp=120, defense=8,
            attack=16, dropable=[ItemList[0], ItemList[5], ItemList[6], ItemList[12]]),
  MonsterDB(name="Loup-Garou", hp=135, defense=9,
            attack=19, dropable=[ItemList[0], ItemList[6], ItemList[10], ItemList[12]]),
  MonsterDB(name="Squelette", hp=90, defense=7,
            attack=15, dropable=[ItemList[0], ItemList[5], ItemList[13]]),
  MonsterDB(name="Araignée géante", hp=80, defense=6,
            attack=14, dropable=[ItemList[0], ItemList[15], ItemList[10]]),
  MonsterDB(name="Minotaure", hp=185, defense=13,
            attack=23, dropable=[ItemList[0], ItemList[14], ItemList[12], ItemList[16]]),
  MonsterDB(name="Liche", hp=160, defense=10,
            attack=24, dropable=[ItemList[0], ItemList[12], ItemList[13], ItemList[16], ItemList[17]]),
  MonsterDB(name="Hydre", hp=260, defense=18,
            attack=30, dropable=[ItemList[0], ItemList[16], ItemList[8], ItemList[12]]),
  MonsterDB(name="Gargouille", hp=130, defense=11,
            attack=15, dropable=[ItemList[4], ItemList[7], ItemList[0]]),
]
EnemyListDict = [monster.to_dict() for monster in EnemyList]

VagueList = [vague.to_dict() for vague in [
  VagueDB(start_number=1, end_number=5, monsters=[EnemyList[0], EnemyList[3], EnemyList[10]]),
  VagueDB(start_number=6, end_number=10, monsters=[EnemyList[9], EnemyList[5], EnemyList[1]]),
  VagueDB(start_number=11, end_number=15, monsters=[EnemyList[7], EnemyList[14], EnemyList[8]]),
  VagueDB(start_number=16, end_number=20, monsters=[EnemyList[4], EnemyList[12], EnemyList[11]]),
  VagueDB(start_number=21, end_number=25, monsters=[EnemyList[6], EnemyList[13]]),
  VagueDB(start_number=26, end_number=30, monsters=[EnemyList[2]]),
]]

DifficultyList = [difficulty.to_dict() for difficulty in [
  Difficulty(lap=1, health_multiplier=1.0, attack_multiplier=1.0,
             defense_multiplier=1.0, item_multiplier=1.0),
  Difficulty(lap=2, health_multiplier=1.2, attack_multiplier=1.1,
             defense_multiplier=1.1, item_multiplier=1.0),
  Difficulty(lap=3, health_multiplier=1.5, attack_multiplier=1.3,
             defense_multiplier=1.2, item_multiplier=1.0),
  Difficulty(lap=4, health_multiplier=1.8, attack_multiplier=1.5,
             defense_multiplier=1.35, item_multiplier=1.1),
  Difficulty(lap=5, health_multiplier=2.2, attack_multiplier=1.8,
             defense_multiplier=1.5, item_multiplier=1.2),
  Difficulty(lap=6, health_multiplier=2.7, attack_multiplier=2.1,
             defense_multiplier=1.7, item_multiplier=1.3),
  Difficulty(lap=7, health_multiplier=3.3, attack_multiplier=2.5,
             defense_multiplier=1.9, item_multiplier=1.4),
  Difficulty(lap=8, health_multiplier=4.0, attack_multiplier=3.0,
             defense_multiplier=2.2, item_multiplier=1.5),
  Difficulty(lap=9, health_multiplier=5.0, attack_multiplier=3.6,
             defense_multiplier=2.5, item_multiplier=1.6),
  Difficulty(lap=10, health_multiplier=6.0, attack_multiplier=4.2,
             defense_multiplier=2.8, item_multiplier=1.8),
]]


if __name__ == "__main__":
  print("Initializing database...")
  client: pymongo.MongoClient = pymongo.MongoClient(
    os.getenv("MONGO_URL", "mongodb://localhost:27017/")
  )
  database = client["game_rayan_db"]

  Characters = database["characters"]
  Monsters = database["monsters"]
  Scores = database["scores"]
  difficulty = database["difficulty"]
  Vagues = database["vagues"]
  Items = database["items"]
  rarities = database["rarities"]
  Saves = database["saves"]

  print("Dropping existing collections...")
  Characters.drop()
  Monsters.drop()
  Scores.drop()
  difficulty.drop()
  Vagues.drop()
  Items.drop()
  rarities.drop()
  Saves.drop()

  print("Inserting documents...")
  Characters.insert_many(CharacterList)
  Monsters.insert_many(EnemyListDict)
  difficulty.insert_many(DifficultyList)
  Vagues.insert_many(VagueList)
  Items.insert_many(ItemListDict)
  rarities.insert_many(RarityList)

  print("Database populated:")
  for name in database.list_collection_names():
    print(f"  {name}: {database[name].count_documents({})} documents")
  client.close()
