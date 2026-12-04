import os
import sys
import pymongo
from core.entities import Character, Enemy
from core.items import create_items
from core.player import Player
from core.vague import Vague
from db.models import CharacterSaveDB, MonsterSaveDB, SaveDB, ScoreDB
from ui.display import Affichage
from ui.views import OPTIONS_GAME_OVER, vue_charger_sauvegarde, vue_game_over, vue_leaderboard


class Game:
  def __init__(self, player=None):
    self.player = player
    self.client = pymongo.MongoClient(
      os.getenv("MONGO_URL", "mongodb://localhost:27017/")
    )
    self.db = self.client["game_rayan_db"]
    self._check_db()
    self.vague = Vague(current_vague=1, enemies=[], db=self.db)

  def _check_db(self):
    for col in ("characters", "monsters", "difficulty"):
      if self.db[col].count_documents({}) == 0:
        raise RuntimeError(
          f"Collection '{col}' vide : lance d'abord 'python -m db.db_init'."
        )

  def start_new_game(self, player):
    self.player = player
    self.vague = Vague(current_vague=1, enemies=[], db=self.db)
    if self.player.create_team(self.load_characters()) is not None:
      self.launch_game()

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
    save_data = {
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
        {
          "name": enemy.name,
          "hp": enemy.hp,
          "max_hp": enemy._max_hp,
          "attack": enemy._attack,
          "defense": enemy._defense,
          "loots": [item.name for item in enemy.loots],
        }
        for enemy in self.vague.enemies
        if enemy.is_alive()
      ],
      "inventaire": [item.name for item in self.player.inventory],
    }
    self.db["saves"].replace_one(
      {"player_name": self.player.name},
      save_data,
      upsert=True,
    )

  def load_game(self):
    docs = list(self.db["saves"].find())
    if not docs:
      Affichage.display_vue(vue_charger_sauvegarde([]))
      return False

    items_dict = {doc["name"]: doc for doc in self.db["items"].find()}
    drop_rates = {doc["name"]: doc["drop_rate"] for doc in self.db["rarities"].find()}

    sauvegardes = [
      SaveDB(
        player_name=doc["player_name"],
        score=doc["current_vague"],
        equipe=[CharacterSaveDB(name=c["name"], hp=c["hp"], equipement=[]) for c in doc["equipe"]],
        monsters=[MonsterSaveDB(name=m["name"], hp=m["hp"]) for m in doc["monsters"]],
        inventaire=create_items(doc["inventaire"], items_dict, drop_rates),
      )
      for doc in docs
    ]

    index = Affichage.display_vue(vue_charger_sauvegarde(sauvegardes), max_index=len(sauvegardes))
    if index is None:
      return False

    doc = docs[index]
    team = [
      Character(
        name=m["name"],
        hp=m["hp"],
        max_hp=m["max_hp"],
        attack=m["attack"],
        defense=m["defense"],
        equipment=create_items(m["equipement"], items_dict, drop_rates),
      )
      for m in doc["equipe"]
    ]
    enemies = [
      Enemy(
        name=m["name"],
        hp=m["hp"],
        max_hp=m.get("max_hp", m["hp"]),
        attack=m.get("attack", 10),
        defense=m.get("defense", 5),
        loots=create_items(m.get("loots", []), items_dict, drop_rates),
      )
      for m in doc["monsters"]
    ]
    self.player = Player(
      name=doc["player_name"],
      score=doc["score"],
      team=team,
      inventory=sauvegardes[index].inventaire,
    )
    self.vague = Vague(current_vague=doc["current_vague"], enemies=enemies, db=self.db)
    self.launch_game()
    return True

  def launch_game(self):
    while self.player.is_team_alive():
      if not self.vague.enemies:
        self.vague.pick_enemies(self.vague.current_vague)
      finished = self.vague.play_vague(self.player)
      if not finished:
        self.save_game()
        break
      if self.player.is_team_alive():
        self.vague.current_vague += 1
        self.player.score += 1
        self.vague.enemies = []
        self.save_game()
      else:
        self.db["saves"].delete_one({"player_name": self.player.name})
        self.db["scores"].insert_one({
          "player_name": self.player.name,
          "score": self.player.score,
        })
        choice_index = Affichage.display_vue(
          vue_game_over(self.player, self.vague.current_vague),
          max_index=len(OPTIONS_GAME_OVER),
          pause=1.0,
        )
        choice = OPTIONS_GAME_OVER[choice_index] if choice_index is not None else None
        if choice in ("Quitter", None):
          self.exit()
        break

  def show_leaderboard(self):
    docs = list(self.db["scores"].find().sort("score", pymongo.DESCENDING).limit(10))
    scores = [ScoreDB(player_name=doc["player_name"], score=doc["score"]) for doc in docs]
    Affichage.display_vue(vue_leaderboard(scores))

  def exit(self):
    self.client.close()
    sys.exit(0)
