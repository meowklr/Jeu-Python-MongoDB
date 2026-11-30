import os
import sys
import pymongo
from core.entities import Character
from core.items import Consumable, Equipable
from core.player import Player
from core.vague import Vague
from db.models import CharacterSaveDB, MonsterSaveDB, SaveDB, ScoreDB
from ui.display import Affichage
from ui.views import OPTIONS_GAME_OVER, VueChargerSauvegarde, VueGameOver, VueLeaderboard


class Game:
  def __init__(self, player):
    self.player = player
    self.client = pymongo.MongoClient(
      os.getenv("MONGO_URL", "mongodb://localhost:27017/")
    )
    self.db = self.client["game_rayan_db"]
    self.vague = Vague(current_vague=1, enemies=[], db=self.db)

  def _build_item(self, item_name, items_by_name=None, rarity_rates=None):
    if items_by_name is None:
      item_doc = self.db["items"].find_one({"name": item_name})
    else:
      item_doc = items_by_name.get(item_name)
    if item_doc is None:
      return None

    if rarity_rates is None:
      rarity_doc = self.db["rarities"].find_one({"name": item_doc["rarity"]})
      droprate = rarity_doc["drop_rate"] if rarity_doc else 0.1
    else:
      droprate = rarity_rates.get(item_doc["rarity"], 0.1)

    item_cls = Consumable if item_doc["consumable"] else Equipable
    return item_cls(
      name=item_doc["name"],
      description=item_doc["name"],
      droprate=droprate,
      rarity=item_doc["rarity"],
      item_type=item_doc["item_type"],
      stats=item_doc["effect"],
    )

  def load_characters(self):
    docs = list(self.db["characters"].find())
    return [
      Character(
        name=c["name"],
        hp=c["hp"],
        max_hp=c["hp"],
        attack=c["attack"],
        defense=c["defense"],
      )
      for c in docs
    ]

  def save_game(self):
    game_state = {
      "player_name": self.player.name,
      "score": self.player.score,
      "current_vague": self.vague.current_vague,
      "equipe": [
        {
          "name": member.name,
          "hp": member.hp,
          "max_hp": member._max_hp,
          "attack": member._attack,
          "defense": member._defense,
          "equipement": [item.name for item in member.equipment],
        }
        for member in self.player.team
      ],
      "monsters": [
        {"name": enemy.name, "hp": enemy.hp}
        for enemy in self.vague.enemies
        if enemy.is_alive()
      ],
      "inventaire": [item.name for item in self.player.inventory],
    }
    self.db["saves"].replace_one(
      {"player_name": self.player.name},
      game_state,
      upsert=True,
    )

  def load_game(self):
    docs = list(self.db["saves"].find())
    if not docs:
      Affichage.display_vue(VueChargerSauvegarde([]))
      return False

    items_by_name = {doc["name"]: doc for doc in self.db["items"].find()}
    rarity_rates = {doc["name"]: doc["drop_rate"] for doc in self.db["rarities"].find()}

    sauvegardes = [
      SaveDB(
        player_name=doc["player_name"],
        score=doc.get("current_vague", doc["score"] + 1),
        equipe=[
          CharacterSaveDB(
            name=character["name"],
            hp=character["hp"],
            equipement=[
              item for name in character.get("equipement", [])
              if (item := self._build_item(name, items_by_name, rarity_rates)) is not None
            ],
          )
          for character in doc.get("equipe", doc.get("team", []))
        ],
        monsters=[
          MonsterSaveDB(name=monster["name"], hp=monster["hp"])
          for monster in doc.get("monsters", [])
        ],
        inventaire=[
          item for name in doc.get("inventaire", [])
          if (item := self._build_item(name, items_by_name, rarity_rates)) is not None
        ],
      )
      for doc in docs
    ]

    index = Affichage.display_vue(
      VueChargerSauvegarde(sauvegardes),
      max_index=len(sauvegardes),
    )
    if index is None:
      return False

    doc = docs[index]
    chars_by_name = {c["name"]: c for c in self.db["characters"].find()}
    team_docs = doc.get("equipe", doc.get("team", []))
    team = []
    for member in team_docs:
      base = chars_by_name.get(member["name"], {})
      equipment = [
        item for name in member.get("equipement", [])
        if (item := self._build_item(name, items_by_name, rarity_rates)) is not None
      ]
      team.append(
        Character(
          name=member["name"],
          hp=member["hp"],
          max_hp=member.get("max_hp", base.get("hp", member["hp"])),
          attack=member.get("attack", base.get("attack", 15)),
          defense=member.get("defense", base.get("defense", 5)),
          equipment=equipment,
        )
      )

    inventory = [
      item for name in doc.get("inventaire", [])
      if (item := self._build_item(name, items_by_name, rarity_rates)) is not None
    ]
    self.player = Player(
      name=doc["player_name"],
      score=doc["score"],
      team=team,
      inventory=inventory,
    )
    self.vague = Vague(
      current_vague=doc.get("current_vague", doc["score"] + 1),
      enemies=[],
      db=self.db,
    )
    self.launch_game()
    return True

  def launch_game(self):
    while self.player.is_team_alive():
      self.vague.pick_enemies(self.vague.current_vague)
      finished = self.vague.play_vague(self.player)
      if not finished:
        self.save_game()
        break
      if self.player.is_team_alive():
        self.vague.current_vague += 1
        self.player.score += 1
        self.save_game()
      else:
        self.db["scores"].insert_one({
          "player_name": self.player.name,
          "score": self.player.score,
        })
        choice = Affichage.display_vue(VueGameOver(), max_index=len(OPTIONS_GAME_OVER), pause=1.0)
        if choice in (1, None):
          self.exit()
        break

  def show_leaderboard(self):
    docs = list(self.db["scores"].find().sort("score", pymongo.DESCENDING).limit(10))
    scores = [ScoreDB(player_name=doc["player_name"], score=doc["score"]) for doc in docs]
    Affichage.display_vue(VueLeaderboard(scores))

  def exit(self):
    self.client.close()
    sys.exit(0)
