

class Item :
  def __init__(self, name, description, droprate, rarity, item_type, stats):
    self.name = name
    self.description = description
    self.droprate = droprate
    self.rarity = rarity
    self.item_type = item_type
    self.stats = stats

  def __str__(self):
    return f"{self.name} - {self.description} - Drop Rate: {self.droprate} - Rarity: {self.rarity} - Type: {self.item_type} - Stats: {self.stats}"

class Consumable(Item):
  def use(self, target):
    #appliquer self.stat sur target
    for stat, value in self.stats.items():
      if stat == "hp":
        target.heal(value)
      elif stat == "attack":
        target._attack += value
      elif stat == "defense":
        target._defense += value

class Equipable(Item):
  pass


def create_items(names, items_dict, drop_rates, item_multiplier=1.0):
  items = []
  for name in names:
    item_doc = items_dict.get(name)
    if item_doc is None:
      continue
    droprate = min(1.0, drop_rates.get(item_doc["rarity"], 0.1) * item_multiplier)
    if item_doc["consumable"]:
      item = Consumable(
        name=item_doc["name"],
        description=item_doc["name"],
        droprate=droprate,
        rarity=item_doc["rarity"],
        item_type=item_doc["item_type"],
        stats=item_doc["effect"],
      )
    else:
      item = Equipable(
        name=item_doc["name"],
        description=item_doc["name"],
        droprate=droprate,
        rarity=item_doc["rarity"],
        item_type=item_doc["item_type"],
        stats=item_doc["effect"],
      )
    items.append(item)
  return items
