from core.items import Equipable, Consumable
from ui.display import Affichage
from ui.views import vue_inventaire, vue_selection_cible_objet, vue_selection_equipe

INVENTORY_ORDER = {"consommable": 0, "arme": 1, "armure": 2, "accessoire": 3}
MAX_SAME_CONSUMABLE = 10

#player
class Player:
  def __init__(self,name, score = 0, team = None, inventory = None):
    self.name = name
    self.score = score
    self.team = team if team is not None else []
    self.inventory = inventory if inventory is not None else []

  def __str__(self):
    team_str = ', '.join(str(member) for member in self.team)
    inventory_str = ', '.join(str(item) for item in self.inventory)
    return f"Player: {self.name}, Score: {self.score}, Team: [{team_str}], Inventory: [{inventory_str}]"

  def is_team_full(self, max_size=3):
    return len(self.team) >= max_size

  def create_team(self, available_characters):
    while not self.is_team_full():
      availables = [char for char in available_characters if char not in self.team]
      chosen = self.pick_character(availables)
      if chosen is None:
        return None
      self.team.append(chosen)
    return self.team

  def pick_character(self, available_characters):
    index = Affichage.display_vue(
      vue_selection_equipe(self.team, available_characters),
      max_index=len(available_characters),
    )
    if index is None:
      return None
    return available_characters[index]

  def is_team_alive(self):
    return any(member.is_alive() for member in self.team) 

  def check_inventory(self):
    self.inventory.sort(key=lambda i: (INVENTORY_ORDER.get(i.item_type, 99), i.name))
    if not self.inventory:
      Affichage.display_vue(vue_inventaire(self.inventory, self.team))
      return None

    item_index = Affichage.display_vue(vue_inventaire(self.inventory, self.team), max_index=len(self.inventory))
    if item_index is None:
      return None

    item = self.inventory[item_index]
    targets = [m for m in self.team if m.is_alive()] if isinstance(item, Consumable) else self.team
    if not targets:
      return None

    target_index = Affichage.display_vue(vue_selection_cible_objet(item, targets), max_index=len(targets))
    if target_index is None:
      return None

    target = targets[target_index]
    self.use_item(item, target)
    return f"{item.name} utilisé(e) sur {target.name}."

  def add_item(self, item):
    inv_count = sum(1 for i in self.inventory if i.name == item.name)
    if isinstance(item, Equipable):
      equipped_count = sum(1 for m in self.team for i in m.equipment if i.name == item.name)
      if inv_count + equipped_count >= len(self.team):
        return False
    elif inv_count >= MAX_SAME_CONSUMABLE:
      return False
    self.inventory.append(item)
    return True

  def use_item(self, item, target):
    if isinstance(item, Consumable):
      item.use(target)
      self.inventory.remove(item)
    elif isinstance(item, Equipable):
      if not target.is_slot_available(item.item_type):
        old_item = target.get_equipment(item.item_type)
        target.unequip_item(old_item)
        self.add_item(old_item)
      target.equip_item(item)
      self.inventory.remove(item)