import random
from core.entities import Enemy
from core.items import create_items
from ui.display import Affichage
from ui.views import OPTIONS_TOUR, vue_choix_cible, vue_info_tour, vue_tour_joueur


class Vague:
  def __init__(self, current_vague, enemies, db=None):
    self.current_vague = current_vague
    self.enemies = enemies
    self.db = db

  def __str__(self):
    enemies_str = ', '.join(str(enemy) for enemy in self.enemies)
    return f"Vague: {self.current_vague}, Enemies: [{enemies_str}]"

  def _get_max_wave(self):
    max_wave_doc = self.db["vagues"].find_one(sort=[("end_number", -1)])
    return max_wave_doc["end_number"] if max_wave_doc else 30

  def get_difficulty(self):
    lap = (self.current_vague - 1) // self._get_max_wave() + 1
    diff = self.db["difficulty"].find_one({"lap": lap})
    if diff is None:
      diff = self.db["difficulty"].find_one(sort=[("lap", -1)])
    return diff

  def _get_monsters_for_wave(self, current_vague):
    wave_num = (current_vague - 1) % self._get_max_wave() + 1
    vague_doc = self.db["vagues"].find_one({
      "start_number": {"$lte": wave_num},
      "end_number": {"$gte": wave_num},
    })
    if vague_doc and vague_doc.get("monsters"):
      return vague_doc["monsters"]
    return list(self.db["monsters"].find())

  def _get_enemy_count(self, current_vague):
    return min(1 + (current_vague - 1) // 3, 3)

  def _get_items_data(self):
    items_dict = {doc["name"]: doc for doc in self.db["items"].find()}
    drop_rates = {doc["name"]: doc["drop_rate"] for doc in self.db["rarities"].find()}
    return items_dict, drop_rates

  def _calc_stats(self, monster_data, diff):
    hp = max(1, int(monster_data["hp"] * diff["health_multiplier"]))
    atk = max(1, int(monster_data["attack"] * diff["attack_multiplier"]))
    defense = max(0, int(monster_data["defense"] * diff["defense_multiplier"]))
    return hp, atk, defense

  def _create_enemy(self, monster_data, diff, items_dict, drop_rates):
    hp, atk, defense = self._calc_stats(monster_data, diff)
    loots = create_items(
      monster_data.get("dropable", []),
      items_dict,
      drop_rates,
      diff["item_multiplier"],
    )
    return Enemy(monster_data["name"], hp, hp, atk, defense, loots)

  def pick_enemies(self, current_vague):
    self.current_vague = current_vague
    diff = self.get_difficulty()
    monsters = self._get_monsters_for_wave(current_vague)
    nb_enemies = self._get_enemy_count(current_vague)
    items_dict, drop_rates = self._get_items_data()

    self.enemies = [
      self._create_enemy(random.choice(monsters), diff, items_dict, drop_rates)
      for _ in range(nb_enemies)
    ]
    return self.enemies

  def _get_alive_enemies(self):
    return [enemy for enemy in self.enemies if enemy.is_alive()]

  def _choose_action(self, player, member, alive_enemies):
    action_index = Affichage.display_vue(
      vue_tour_joueur(player.team, member, alive_enemies, self.current_vague),
      max_index=len(OPTIONS_TOUR),
    )
    if action_index is None:
      return None
    return OPTIONS_TOUR[action_index]

  def _choose_target(self, player, member, alive_enemies):
    target_index = Affichage.display_vue(
      vue_choix_cible(player.team, member, alive_enemies, self.current_vague),
      max_index=len(alive_enemies),
    )
    if target_index is None:
      return None
    return alive_enemies[target_index]

  def _do_attack(self, member, target, player):
    damages = member.attack_target(target)
    event = f"{member.name} attaque {target.name} et inflige {damages} dégâts."
    loots = []
    if not target.is_alive():
      loots = [item for item in target.drop_loot() if player.add_item(item)]
      event += f"\n{target.name} est vaincu !"
      if loots:
        event += "\nLoot : " + ", ".join(item.name for item in loots)
      if not self._get_alive_enemies():
        event += f"\n\nVague {self.current_vague} terminée ! Partie sauvegardée."
    return event, loots

  def _execute_action(self, action, player, member, alive_enemies):
    if action == "Attaquer":
      target = self._choose_target(player, member, alive_enemies)
      if target is None:
        return None
      return self._do_attack(member, target, player)
    if action == "Inventaire":
      event = player.check_inventory()
      return (event, []) if event is not None else None
    if action == "Passer":
      return f"{member.name} passe son tour.", []
    raise ValueError(f"Action inconnue : {action}")

  def _play_member_turn(self, player, member):
    alive_enemies = self._get_alive_enemies()
    while True:
      action = self._choose_action(player, member, alive_enemies)
      if action in ("Sauver & Quitter", None):
        return False

      result = self._execute_action(action, player, member, alive_enemies)
      if result is None:
        continue

      event, loots = result
      Affichage.display_vue(
        vue_info_tour(player.team, event, self.enemies, self.current_vague),
        pause=0.8 if (loots or not self._get_alive_enemies()) else 0,
      )
      return True

  def _play_team_turns(self, player):
    for member in player.team:
      if not member.is_alive():
        continue
      if not self._get_alive_enemies():
        break
      if not self._play_member_turn(player, member):
        return False
    return True

  def _play_enemy_turns(self, player):
    for enemy in self.enemies:
      living_members = [member for member in player.team if member.is_alive()]
      if not enemy.is_alive() or not living_members:
        continue
      target = random.choice(living_members)
      damages = enemy.attack_target(target)
      event = f"{enemy.name} attaque {target.name} et inflige {damages} dégâts."
      if not target.is_alive():
        event += f"\n{target.name} est KO !"
      Affichage.display_vue(
        vue_info_tour(player.team, event, self.enemies, self.current_vague),
        pause=0.8 if not target.is_alive() else 0,
      )

  def play_vague(self, player):
    while player.is_team_alive() and self._get_alive_enemies():
      if not self._play_team_turns(player):
        return False
      self._play_enemy_turns(player)
    return True
