from core.player import Player
from core.game import Game
from ui.display import Affichage
from ui.views import OPTIONS_ECRAN_TITRE, VueEcranTitre, VueQuitter


def main():
  game = Game()
  try:
    with Affichage.console.screen(hide_cursor=False):
      while True:
        start_choice = Affichage.display_vue(
          VueEcranTitre(),
          max_index=len(OPTIONS_ECRAN_TITRE),
          pause=0.5,
        )
        if start_choice == 0:
          player_name = Affichage.demander_input("Entrez votre nom de joueur :", min_len=3, max_len=20)
          if player_name is None:
            continue
          game.start_new_game(Player(player_name))
        elif start_choice == 1:
          game.load_game()
        elif start_choice == 2:
          game.show_leaderboard()
        elif start_choice in (3, None):
          Affichage.display_vue(VueQuitter())
          break
  except KeyboardInterrupt:
    pass
  finally:
    game.client.close()


if __name__ == "__main__":
  main()
