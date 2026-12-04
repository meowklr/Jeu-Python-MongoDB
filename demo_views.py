"""Démo manuelle des vues : python demo_views.py

Les données sont écrites en dur, MongoDB n'est pas nécessaire.
"""
from ui.display import Affichage
from core.entities import Character, Enemy
from core.items import Consumable, Equipable
from db.models import CharacterSaveDB, MonsterSaveDB, SaveDB, ScoreDB
from ui.views import (
  vue_charger_sauvegarde,
  vue_choix_cible,
  vue_ecran_titre,
  vue_game_over,
  vue_info_tour,
  vue_inventaire,
  vue_leaderboard,
  vue_quitter,
  vue_selection_cible_objet,
  vue_selection_equipe,
  vue_tour_joueur,
)

# ===== Objets =====
potion = Consumable(
  name="Potion de soin", description="Restaure 50 PV",
  droprate=0.7, rarity="commune", item_type="consommable", stats={"hp": 50})
elixir = Consumable(
  name="Élixir de force", description="Augmente l'attaque de 10",
  droprate=0.25, rarity="rare", item_type="consommable", stats={"attack": 10})
epee = Equipable(
  name="Épée en fer rouillée", description="Une vieille épée",
  droprate=0.7, rarity="commune", item_type="arme", stats={"attack": 5})
bouclier = Equipable(
  name="Bouclier en bois", description="Mieux que rien",
  droprate=0.7, rarity="commune", item_type="armure", stats={"defense": 3})
anneau = Equipable(
  name="Anneau magique", description="Il brille dans le noir",
  droprate=0.25, rarity="rare", item_type="accessoire", stats={"attack": 10, "defense": 5})
excalibur = Equipable(
  name="Excalibur", description="L'épée des rois",
  droprate=0.01, rarity="légendaire", item_type="arme", stats={"attack": 150, "defense": -50})

inventaire = [potion, elixir, anneau, excalibur]

# ===== Équipe : un perso équipé, un blessé, un KO =====
guerrier = Character(name="Guerrier", hp=100, max_hp=100, attack=15, defense=10,
                     equipment=[epee, bouclier])
mage = Character(name="Mage", hp=35, max_hp=80, attack=20, defense=5)
archer = Character(name="Archer", hp=0, max_hp=90, attack=18, defense=7)
team = [guerrier, mage, archer]

personnages_disponibles = [
  Character(name="Voleur", hp=85, max_hp=85, attack=22, defense=8),
  Character(name="Paladin", hp=110, max_hp=110, attack=14, defense=12),
  Character(name="Sorcier", hp=70, max_hp=70, attack=25, defense=3),
  Character(name="Nécromancien", hp=75, max_hp=75, attack=24, defense=4),
]

# ===== Ennemis =====
goblin = Enemy(name="Goblin", hp=50, max_hp=50, attack=10, defense=5,
               loots=[potion, epee])
orc = Enemy(name="Orc", hp=120, max_hp=120, attack=20, defense=8,
            loots=[epee, bouclier])
golem = Enemy(name="Golem", hp=250, max_hp=250, attack=30, defense=25,
              loots=[anneau])
ennemis = [goblin, orc, golem]

# ===== Scores et sauvegardes =====
scores = [
  ScoreDB(player_name="Player2", score=200),
  ScoreDB(player_name="Player3", score=150),
  ScoreDB(player_name="Player1", score=100),
]

sauvegardes = [
  SaveDB(
    player_name="Player1",
    score=100,
    equipe=[
      CharacterSaveDB(name="Guerrier", hp=100, equipement=[epee, bouclier]),
      CharacterSaveDB(name="Mage", hp=80, equipement=[anneau]),
    ],
    monsters=[MonsterSaveDB(name="Goblin", hp=50),
              MonsterSaveDB(name="Orc", hp=120)],
    inventaire=[potion, potion],
  ),
  SaveDB(
    player_name="Player2",
    score=200,
    equipe=[CharacterSaveDB(name="Paladin", hp=110, equipement=[])],
    monsters=[MonsterSaveDB(name="Golem", hp=150)],
    inventaire=[],
  ),
]

evenement = (
  f"{guerrier.name} inflige {guerrier.project_damage(goblin)} dégâts à {goblin.name}\n"
  f"{orc.name} attaque {mage.name}"
)

# (nom affiché, vue, nombre de choix possibles dans la vue)
DEMOS = [
  ("vue_ecran_titre", vue_ecran_titre(), 4),
  ("vue_selection_equipe", vue_selection_equipe(team, personnages_disponibles),
   len(personnages_disponibles)),
  ("vue_tour_joueur", vue_tour_joueur(team, guerrier, ennemis), 4),
  ("vue_choix_cible", vue_choix_cible(team, guerrier, ennemis), len(ennemis)),
  ("vue_info_tour", vue_info_tour(team, evenement, ennemis), 1),
  ("vue_inventaire", vue_inventaire(inventaire, team), len(inventaire)),
  ("vue_inventaire (vide)", vue_inventaire([], team), 1),
  ("vue_selection_cible_objet", vue_selection_cible_objet(potion, team), len(team)),
  ("vue_game_over", vue_game_over(), 2),
  ("vue_leaderboard", vue_leaderboard(scores), 1),
  ("vue_leaderboard (vide)", vue_leaderboard([]), 1),
  ("vue_charger_sauvegarde", vue_charger_sauvegarde(sauvegardes), len(sauvegardes)),
  ("vue_charger_sauvegarde (vide)", vue_charger_sauvegarde([]), 1),
  ("vue_quitter", vue_quitter(), 1),
]


def main():
  noms = [nom for nom, _, _ in DEMOS] + ["Quitter la démo"]

  def menu(index: int):
    return Affichage.create_select_box(
      titre="Démo des vues",
      items=noms,
      index=index,
      box_color="cyan",
      text_color="white",
      hover_color="yellow",
    )

  Affichage.console.print(
    "[dim]↑/↓ naviguer • ⏎ ouvrir une vue, puis ⏎ pour revenir au menu • Ctrl+C quitter[/dim]")
  try:
    Affichage.demander_input("Appuyez sur Entrée pour commencer la démo...")
    while True:
      choix = Affichage.display_vue(menu, len(noms))
      if choix is None or choix == len(DEMOS):
        print("Esc ou Ctrl+C détecté, sortie de la démo.")
        break
      nom, vue, max_index = DEMOS[choix]
      resultat = Affichage.display_vue(vue, max_index)
      Affichage.console.print(f"{nom} → index retourné : {resultat}")
  except KeyboardInterrupt:
    print("Ctrl+C détecté, sortie de la démo.")


if __name__ == "__main__":
  main()
