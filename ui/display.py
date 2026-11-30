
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


SPECIAL_KEYS = {
    readchar.key.UP: "UP",
    readchar.key.DOWN: "DOWN",
    readchar.key.LEFT: "LEFT",
    readchar.key.RIGHT: "RIGHT",
    readchar.key.ENTER: "ENTER",
    readchar.key.BACKSPACE: "BACKSPACE",
    readchar.key.TAB: "TAB",
    readchar.key.ESC: "ESC",
    readchar.key.SPACE: "SPACE",
    readchar.key.DELETE: "DELETE",
}


def format_key(k: str) -> str:
    if k in SPECIAL_KEYS:
        return SPECIAL_KEYS[k]
    if k.isprintable():
        return k
    # Fallback for unmapped control keys (e.g., Ctrl+C -> '\x03')
    return repr(k)


CANCEL_KEYS = (readchar.key.ESC, "\x1b", "\x1b\x1b")
CTRL_C_KEYS = (readchar.key.CTRL_C, "\x03", "\x1b\x03")


class Affichage:

	console = Console()

	@staticmethod
	def _flush_input():
		if msvcrt is not None:
			while msvcrt.kbhit():
				msvcrt.getwch()

	@classmethod
	def display_vue(cls, vue: Callable, max_index=1, pause: float = 0):
		if max_index <= 0:
			max_index = 1
		index_actuel = 0
		first_frame = True
		cls.console.file.write("\x1b[?25l")  # cache le curseur
		try:
			while True:
				cls.BOX_HEIGHT = max(10, cls.console.size.height - 2)
				cls.console.clear()
				cls.console.print(vue(index_actuel), end="")
				cls.console.file.flush()
				if first_frame and pause > 0:
					sleep(pause)
					cls._flush_input()
				first_frame = False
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
	def demander_input(cls, prompt: str, min_len: int = 0, max_len: int = 20):
		valeur = ""
		erreur = ""
		cls.console.file.write("\x1b[?25l")
		try:
			while True:
				cls.BOX_HEIGHT = max(10, cls.console.size.height - 2)
				cls.console.clear()
				texte = Text(justify="center")
				texte.append(f"\n\n{prompt}\n\n", style="white")
				texte.append(f"❯ {valeur}_ ❮", style="bold yellow")
				if erreur:
					texte.append(f"\n\n{erreur}", style="bold red")
				cls.console.print(Panel(
					texte,
					title="[bold cyan]✦ Morghul's Chronicles ✦[/]",
					title_align="center",
					subtitle="[dim]⏎ valider • Échap retour[/dim]",
					subtitle_align="center",
					border_style="cyan",
					height=cls.BOX_HEIGHT,
					expand=True,
					padding=(1, 2),
				), end="")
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

	BOX_HEIGHT = 20

	@classmethod
	def show_error(cls, error: str):
		texte = Text(error, style="bold red")
		return Panel(
			texte,
			title="[bold]Erreur[/bold]",
			border_style="red",
			height=cls.BOX_HEIGHT,
			expand=True,
			padding=(1, 2),
		)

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

	@classmethod
	def create_select_box(cls, titre: str, items: List, index: int, box_color: str, text_color: str, hover_color: str) -> Panel:
		max_visible = max(3, cls.BOX_HEIGHT - 4)
		start = 0
		visible = items
		if len(items) > max_visible:
			start = max(0, min(index - max_visible // 2, len(items) - max_visible))
			visible = items[start:start + max_visible]

		texte = Text(justify="center")
		dernier = start + len(visible) - 1
		for i, item in enumerate(visible, start=start):
			fin = "\n" if i < dernier else ""
			if i == index:
				texte.append(f" ❯ {item} ❮ ", style=f"bold {hover_color}")
			else:
				texte.append(f"   {item}   ", style=text_color)
			texte.append(fin)

		pos = f" ({index + 1}/{len(items)})" if len(items) > max_visible else ""
		return Panel(
			texte,
			title=f"[bold {box_color}]✦ {titre} ✦[/]",
			title_align="center",
			subtitle=f"[dim]↑/↓ naviguer{pos} • ⏎ valider[/dim]",
			subtitle_align="center",
			border_style=box_color,
			height=cls.BOX_HEIGHT,
			expand=True,
			padding=(1, 2),
		)
