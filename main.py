from core.player import Player
from core.game import Game
from ui.display import Affichage
from ui.views import OPTIONS_ECRAN_TITRE, vue_ecran_titre, vue_quitter


def main():
  game = Game()
  try:
    with Affichage.console.screen(hide_cursor=False):
      while True:
        choice_index = Affichage.display_vue(
          vue_ecran_titre(),
          max_index=len(OPTIONS_ECRAN_TITRE),
          pause=0.5,
        )
        start_choice = OPTIONS_ECRAN_TITRE[choice_index] if choice_index is not None else None

        if start_choice == "Nouvelle Partie":
          player_name = Affichage.demander_input("Entrez votre nom de joueur :", min_len=3, max_len=20)
          if player_name is None:
            continue
          game.start_new_game(Player(player_name))
        elif start_choice == "Charger Partie":
          game.load_game()
        elif start_choice == "Leaderboard":
          game.show_leaderboard()
        elif start_choice in ("Quitter", None):
          Affichage.display_vue(vue_quitter())
          break
  except KeyboardInterrupt:
    pass
  finally:
    game.client.close()


if __name__ == "__main__":
  main()
