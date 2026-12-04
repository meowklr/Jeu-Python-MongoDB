from time import sleep
from typing import Callable, List
from rich.panel import Panel
from rich.text import Text
from rich.console import Console
import readchar

try:
  import msvcrt
except ImportError:
  msvcrt = None


CANCEL_KEYS = (readchar.key.ESC, "\x1b", "\x1b\x1b")
CTRL_C_KEYS = (readchar.key.CTRL_C, "\x03", "\x1b\x03")


class Affichage:

  console = Console()
  BOX_HEIGHT = 20

  @staticmethod
  def _clear_input():
    if msvcrt is not None:
      while msvcrt.kbhit():
        msvcrt.getwch()

  @classmethod
  def display_vue(cls, vue: Callable, max_index=1, pause: float = 0):
    if max_index <= 0:
      max_index = 1
    index_actuel = 0
    first_display = True
    cls.console.file.write("\x1b[?25l")  # cache le curseur
    try:
      while True:
        cls.BOX_HEIGHT = max(10, cls.console.size.height - 2)
        cls.console.clear()
        cls.console.print(vue(index_actuel), end="")
        cls.console.file.flush()
        if first_display and pause > 0:
          sleep(pause)
          cls._clear_input()
        first_display = False
        touche = readchar.readkey()
        if touche == readchar.key.UP:
          index_actuel = (index_actuel - 1) % max_index
        elif touche == readchar.key.DOWN:
          index_actuel = (index_actuel + 1) % max_index
        elif touche in (readchar.key.ENTER, "\r", "\n"):
          return index_actuel
        elif touche in CTRL_C_KEYS:
          raise KeyboardInterrupt
        elif touche in CANCEL_KEYS:
          return None
    finally:
      cls.console.file.write("\x1b[?25h")  # réaffiche le curseur
      cls.console.file.flush()

  @classmethod
  def _render_input_panel(cls, prompt: str, valeur: str, erreur: str) -> Panel:
    texte = Text(justify="center")
    texte.append(f"\n\n{prompt}\n\n", style="white")
    texte.append(f"❯ {valeur}_ ❮", style="bold yellow")
    if erreur:
      texte.append(f"\n\n{erreur}", style="bold red")
    return Panel(
      texte,
      title="[bold cyan]✦ Morghul's Chronicles ✦[/]",
      title_align="center",
      subtitle="[dim]⏎ valider • Échap retour[/dim]",
      subtitle_align="center",
      border_style="cyan",
      height=cls.BOX_HEIGHT,
      expand=True,
      padding=(1, 2),
    )

  @classmethod
  def demander_input(cls, prompt: str, min_len: int = 0, max_len: int = 20):
    valeur = ""
    erreur = ""
    cls.console.file.write("\x1b[?25l")
    try:
      while True:
        cls.BOX_HEIGHT = max(10, cls.console.size.height - 2)
        cls.console.clear()
        cls.console.print(cls._render_input_panel(prompt, valeur, erreur), end="")
        cls.console.file.flush()

        touche = readchar.readkey()
        if touche in (readchar.key.ENTER, "\r", "\n"):
          clean = valeur.strip()
          if min_len <= len(clean) <= max_len:
            return clean
          erreur = f"Le pseudo doit contenir entre {min_len} et {max_len} caractères."
        elif touche in CTRL_C_KEYS:
          raise KeyboardInterrupt
        elif touche in CANCEL_KEYS:
          return None
        elif touche in (readchar.key.BACKSPACE, "\x08", "\x7f"):
          valeur = valeur[:-1]
          erreur = ""
        elif len(touche) == 1 and touche.isprintable() and len(valeur) < max_len:
          valeur += touche
          erreur = ""
    finally:
      cls.console.file.write("\x1b[?25h")
      cls.console.file.flush()

  @classmethod
  def create_info_box(cls, titre: str, info: str, box_color: str, text_color: str) -> Panel:
    texte = Text(info, justify="center", style=text_color)
    return Panel(
      texte,
      title=f"[bold {box_color}]✦ {titre} ✦[/]",
      title_align="center",
      border_style=box_color,
      height=cls.BOX_HEIGHT,
      expand=True,
      padding=(1, 2),
    )

  @staticmethod
  def get_visible_items(items: List, index, max_visible: int):
    if index is None or len(items) <= max_visible:
      return 0, items
    start = max(0, min(index - max_visible // 2, len(items) - max_visible))
    return start, items[start:start + max_visible]

  @classmethod
  def create_select_box(cls, titre: str, items: List, index: int, box_color: str, text_color: str, hover_color: str) -> Panel:
    max_visible = max(3, cls.BOX_HEIGHT - 4)
    start, visible = cls.get_visible_items(items, index, max_visible)

    texte = Text(justify="center")
    dernier = start + len(visible) - 1
    for i, item in enumerate(visible, start=start):
      fin = "\n" if i < dernier else ""
      if i == index:
        texte.append(f"❯ {item} ❮", style=f"bold {hover_color}")
      else:
        texte.append(f"  {item}  ", style=text_color)
      texte.append(fin)

    pos = f" ({index + 1}/{len(items)})" if len(items) > max_visible else ""
    return Panel(
      texte,
      title=f"[bold {box_color}]✦ {titre} ✦[/]",
      title_align="center",
      subtitle=f"[dim]↑/↓{pos} • ⏎[/dim]",
      subtitle_align="center",
      border_style=box_color,
      height=cls.BOX_HEIGHT,
      expand=True,
      padding=(1, 1),
    )
