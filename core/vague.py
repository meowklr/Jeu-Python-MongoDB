import random
from core.entities import Enemy
from core.items import Consumable, Equipable
from ui.display import Affichage
from ui.views import OPTIONS_TOUR, VueChoixCible, VueInfoTour, VueTourJoueur


class Vague:
  def __init__(self, current_vague, enemies, db=None):
    self.current_vague = current_vague
    self.enemies = enemies
    self.db = db

  def __str__(self):
    enemies_str = ', '.join(str(enemy) for enemy in self.enemies)
    return f"Vague: {self.current_vague}, Enemies: [{enemies_str}]"

  def _build_loot_items(self, dropable_names, items_by_name, rarity_rates, item_multiplier=1.0):
    loots = []
    for item_name in dropable_names:
      item_doc = items_by_name.get(item_name)
      if item_doc is None:
        continue
      droprate = min(1.0, rarity_rates.get(item_doc["rarity"], 0.1) * item_multiplier)
      item_cls = Consumable if item_doc["consumable"] else Equipable
      loots.append(item_cls(
        name=item_doc["name"],
        description=item_doc["name"],
        droprate=droprate,
        rarity=item_doc["rarity"],
        item_type=item_doc["item_type"],
        stats=item_doc["effect"],
      ))
    return loots

  def pick_enemies(self, current_vague):
    self.current_vague = current_vague
    diff = self.get_difficulty()

    wave_in_cycle = (current_vague - 1) % self._get_max_wave() + 1
    vague_doc = self.db["vagues"].find_one({
      "start_number": {"$lte": wave_in_cycle},
      "end_number": {"$gte": wave_in_cycle},
    })
    if vague_doc and vague_doc.get("monsters"):
      pool = vague_doc["monsters"]
    else:
      pool = list(self.db["monsters"].find())

    items_by_name = {doc["name"]: doc for doc in self.db["items"].find()}
    rarity_rates = {doc["name"]: doc["drop_rate"] for doc in self.db["rarities"].find()}
    nb_enemies = min(1 + (current_vague - 1) // 3, 3)

    self.enemies = []
    for _ in range(nb_enemies):
      tpl = random.choice(pool)
      hp = max(1, int(tpl["hp"] * diff["health_multiplier"]))
      atk = max(1, int(tpl["attack"] * diff["attack_multiplier"]))
      defense = max(0, int(tpl["defense"] * diff["defense_multiplier"]))
      loots = self._build_loot_items(
        tpl.get("dropable", []),
        items_by_name,
        rarity_rates,
        diff["item_multiplier"],
      )
      self.enemies.append(Enemy(tpl["name"], hp, hp, atk, defense, loots))
    return self.enemies

  def play_vague(self, player):
    while player.is_team_alive() and any(enemy.is_alive() for enemy in self.enemies):
      if not self._play_team_turns(player):
        return False
      self._play_enemy_turns(player)
    return True

  def _play_team_turns(self, player):
    for member in player.team:
      if not member.is_alive():
        continue

      living_enemies = [enemy for enemy in self.enemies if enemy.is_alive()]
      if not living_enemies:
        break

      while True:
        action = Affichage.display_vue(
          VueTourJoueur(player.team, member, living_enemies, self.current_vague),
          max_index=len(OPTIONS_TOUR),
        )
        if action in (3, None):
          return False

        if action == 0:
          target_index = Affichage.display_vue(
            VueChoixCible(player.team, member, living_enemies, self.current_vague),
            max_index=len(living_enemies),
          )
          if target_index is None:
            continue

          target = living_enemies[target_index]
          damages = member.attack_target(target)
          event = f"{member.name} attaque {target.name} et inflige {damages} dégâts."

          loots = []
          if not target.is_alive():
            loots = target.drop_loot()
            player.inventory.extend(loots)
            event += f"\n{target.name} est vaincu !"
            if loots:
              event += "\nLoot : " + ", ".join(item.name for item in loots)

          Affichage.display_vue(
            VueInfoTour(player.team, event, self.enemies, self.current_vague),
            pause=0.8 if loots else 0,
          )
          break

        elif action == 1:
          event = player.check_inventory()
          if event is None:
            continue
          Affichage.display_vue(VueInfoTour(player.team, event, self.enemies, self.current_vague))
          break

        elif action == 2:
          event = f"{member.name} passe son tour."
          Affichage.display_vue(VueInfoTour(player.team, event, self.enemies, self.current_vague))
          break
    return True

  def _play_enemy_turns(self, player):
    for enemy in self.enemies:
      living_members = [member for member in player.team if member.is_alive()]
      if not enemy.is_alive() or not living_members:
        continue
      target = random.choice(living_members)
      damages = enemy.attack_target(target)
      event = f"{enemy.name} attaque {target.name} et inflige {damages} dégâts."
      Affichage.display_vue(VueInfoTour(player.team, event, self.enemies, self.current_vague))

  def _get_max_wave(self):
    max_wave_doc = self.db["vagues"].find_one(sort=[("end_number", -1)])
    return max_wave_doc["end_number"] if max_wave_doc else 30

  def get_difficulty(self):
    lap = (self.current_vague - 1) // self._get_max_wave() + 1
    diff = self.db["difficulty"].find_one({"lap": lap})
    if diff is None:
      diff = self.db["difficulty"].find_one(sort=[("lap", -1)])
    return diff
