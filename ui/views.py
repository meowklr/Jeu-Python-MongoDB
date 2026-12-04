from typing import Callable, List
from rich.console import Group
from rich.panel import Panel
from rich.rule import Rule
from rich.table import Table
from rich.text import Text
from ui.display import Affichage
from core.entities import Character, Enemy
from core.items import Equipable, Item
from db.models import SaveDB, ScoreDB

OPTIONS_TOUR = ["Attaquer", "Inventaire", "Passer", "Sauver & Quitter"]
OPTIONS_ECRAN_TITRE = ["Nouvelle Partie", "Charger Partie", "Leaderboard", "Quitter"]
OPTIONS_GAME_OVER = ["Retour à l'écran titre", "Quitter"]

STYLE_SELECTED = "bold yellow"
STYLE_ACCENT = "bold cyan"
STYLE_LABEL = "bold white"
TITRE_EQUIPE = "Équipe"

RARITY_COLORS = {
  "commune": "white",
  "rare": "cyan",
  "épique": "magenta",
  "légendaire": STYLE_SELECTED,
}

STAT_LABELS = {"hp": "PV", "attack": "ATK", "defense": "DEF"}


def create_columns(cols, ratios=None) -> Table:
  if ratios is None:
    ratios = {1: [1], 2: [1, 1], 3: [2, 3, 2]}[len(cols)]

  grid = Table.grid(expand=True)
  for r in ratios:
    grid.add_column(ratio=r)
  grid.add_row(*cols)
  return grid


def _row_style(is_selected: bool, is_alive: bool, is_active: bool = False) -> str:
  if is_selected:
    return STYLE_SELECTED
  if not is_alive:
    return "dim"
  if is_active:
    return STYLE_ACCENT
  return ""


def _nav_subtitle(selected_index, total: int, max_visible: int, extra: str = ""):
  if selected_index is None:
    return None
  pos = f" ({selected_index + 1}/{total})" if total > max_visible else ""
  return f"[dim]↑/↓ naviguer{pos} • ⏎ valider{extra}[/dim]"


def _box_equipe(team: List[Character], titre=TITRE_EQUIPE, border_style="blue", perso=None, selected_index=None) -> Panel:
  table = Table(expand=True, box=None, show_header=True, header_style=STYLE_ACCENT)
  table.add_column("Héros", style=STYLE_LABEL)
  table.add_column("Stats", style="green")
  table.add_column("Équipement", style="yellow")

  max_visible = max(3, Affichage.BOX_HEIGHT - 6)
  start, visible = Affichage.get_visible_items(team, selected_index, max_visible)

  if not team:
    table.add_row("[dim]Aucun héros[/]", "", "")
  for i, member in enumerate(visible, start=start):
    is_selected = i == selected_index
    is_active = member == perso
    nom = f"❯ {member.name}" if (is_selected or is_active) else f"  {member.name}"
    stats = f"PV {member.hp}/{member.max_hp} | ATK {member.attack} | DEF {member.defense}"
    equip = ", ".join(item.name for item in member.equipment) if member.equipment else "Aucun"
    table.add_row(nom, stats, equip, style=_row_style(is_selected, member.is_alive(), is_active))

  return Panel(
    table,
    title=f"[bold {border_style}]✦ {titre} ✦[/]",
    title_align="center",
    subtitle=_nav_subtitle(selected_index, len(team), max_visible),
    subtitle_align="center",
    border_style=border_style,
    height=Affichage.BOX_HEIGHT,
    expand=True,
    padding=(1, 1),
  )


def _box_ennemis(ennemis: List[Enemy], titre="Ennemis", border_style="red", selected_index=None) -> Panel:
  table = Table(expand=True, box=None, show_header=True, header_style="bold red")
  table.add_column("Ennemi", style=STYLE_LABEL)
  table.add_column("PV", style="red")
  table.add_column("ATK / DEF", style="yellow")

  if not ennemis:
    table.add_row("[dim]Aucun ennemi[/]", "", "")
  for i, enemy in enumerate(ennemis):
    is_selected = i == selected_index
    nom = f"❯ {enemy.name}" if is_selected else f"  {enemy.name}"
    pv = f"{enemy.hp}/{enemy.max_hp}"
    stats = f"ATK {enemy.attack} | DEF {enemy.defense}"
    table.add_row(nom, pv, stats, style=_row_style(is_selected, enemy.is_alive()))

  return Panel(
    table,
    title=f"[bold {border_style}]✦ {titre} ✦[/]",
    title_align="center",
    subtitle=_nav_subtitle(selected_index, len(ennemis), len(ennemis)),
    subtitle_align="center",
    border_style=border_style,
    height=Affichage.BOX_HEIGHT,
    expand=True,
    padding=(1, 1),
  )


def _box_objets(inventaire: List[Item], titre="Inventaire", border_style="blue", selected_index=None) -> Panel:
  table = Table(expand=True, box=None, show_header=True, header_style=STYLE_ACCENT)
  table.add_column("Objet", style=STYLE_LABEL)
  table.add_column("Type", style="green")
  table.add_column("Rareté")

  max_visible = max(3, Affichage.BOX_HEIGHT - 6)
  start, visible = Affichage.get_visible_items(inventaire, selected_index, max_visible)

  if not inventaire:
    table.add_row("[dim]Inventaire vide[/]", "", "")
  else:
    for i, item in enumerate(visible, start=start):
      is_selected = selected_index is not None and i == selected_index
      nom = f"❯ {item.name}" if is_selected else f"  {item.name}"
      rarity_color = RARITY_COLORS.get(item.rarity, "white")
      rarity_txt = f"[{rarity_color}]{item.rarity}[/]"
      style = STYLE_SELECTED if is_selected else ""
      table.add_row(nom, item.item_type, rarity_txt, style=style)

  pos = f" ({selected_index + 1}/{len(inventaire)})" if selected_index is not None and len(inventaire) > max_visible else ""
  subtitle = f"[dim]↑/↓ naviguer{pos} • ⏎ valider • Échap retour[/dim]" if selected_index is not None else None
  return Panel(
    table,
    title=f"[bold {border_style}]✦ {titre} ✦[/]",
    title_align="center",
    subtitle=subtitle,
    subtitle_align="center",
    border_style=border_style,
    height=Affichage.BOX_HEIGHT,
    expand=True,
    padding=(1, 1),
  )


def details_objet(objet: Item) -> str:
  lignes = [objet.name]
  if objet.description and objet.description != objet.name:
    lignes.append(objet.description)
  lignes += ["", f"Type : {objet.item_type}", f"Rareté : {objet.rarity}", ""]
  for stat, valeur in objet.stats.items():
    label = STAT_LABELS.get(stat, stat)
    lignes.append(f"{label} : {valeur:+d}")
  return "\n".join(lignes)


def details_sauvegarde(sauvegarde: SaveDB) -> str:
  lignes = [f"Joueur : {sauvegarde.player_name}", f"Vague : {sauvegarde.score}"]
  lignes += ["", TITRE_EQUIPE]
  lignes += [f"{perso.name} - PV {perso.hp}" for perso in sauvegarde.equipe]
  lignes += ["", "Monstres"]
  lignes += [f"{monstre.name} - PV {monstre.hp}" for monstre in sauvegarde.monsters]
  lignes += ["", "Inventaire"]
  lignes += [objet.name for objet in sauvegarde.inventaire] or ["Vide"]
  return "\n".join(lignes)


def _format_stats(stats: dict) -> str:
  return ", ".join(f"{STAT_LABELS.get(k, k)} {v:+d}" for k, v in stats.items())


def _format_delta(delta: int) -> str:
  if delta > 0:
    return f"[bold green]{delta:+d}[/]"
  if delta < 0:
    return f"[bold red]{delta:+d}[/]"
  return "[dim]0[/]"


def _bloc_equipement_hero(objet: Item, hero: Character) -> Text:
  texte = Text()
  if not hero.equipment:
    texte.append("Aucun équipement", style="dim")
    return texte

  for i, item in enumerate(hero.equipment):
    if i > 0:
      texte.append("\n")
    remplace = isinstance(objet, Equipable) and objet.item_type == item.item_type
    texte.append(item.name, style="red" if remplace else "yellow")
    texte.append(f" ({_format_stats(item.stats)})", style="dim")
  return texte


def _add_equipable_effects(table: Table, objet: Item, hero: Character):
  old = hero.get_equipment(objet.item_type)
  checks = [("ATK", "attack", hero.attack), ("DEF", "defense", hero.defense), ("PV max", "hp", hero.max_hp)]
  for label, key, before in checks:
    old_val = old.stats.get(key, 0) if old else 0
    new_val = objet.stats.get(key, 0)
    after = max(0, before - old_val + new_val) if key == "defense" else before - old_val + new_val
    if after != before:
      table.add_row(label, f"{before} > {after}", _format_delta(after - before))


def _add_consumable_effects(table: Table, objet: Item, hero: Character):
  if "hp" in objet.stats:
    after = min(hero.max_hp, hero.hp + objet.stats["hp"])
    delta = after - hero.hp
    transition = f"{hero.hp}/{hero.max_hp} > {after}/{hero.max_hp}" if delta > 0 else "[dim]PV déjà au max[/]"
    table.add_row("PV", transition, _format_delta(delta))
  if "attack" in objet.stats:
    d = objet.stats["attack"]
    table.add_row("ATK", f"{hero.attack} > {hero.attack + d}", _format_delta(d))
  if "defense" in objet.stats:
    d = objet.stats["defense"]
    table.add_row("DEF", f"{hero.defense} > {hero.defense + d}", _format_delta(d))


def _table_effet_objet(objet: Item, hero: Character) -> Table:
  table = Table(expand=True, box=None, show_header=False, padding=(0, 1))
  table.add_column(style=STYLE_LABEL, width=8)
  table.add_column()
  table.add_column(justify="right")

  if isinstance(objet, Equipable):
    _add_equipable_effects(table, objet, hero)
  else:
    _add_consumable_effects(table, objet, hero)

  if table.row_count == 0:
    table.add_row("", "[dim]Aucun changement[/]", "")
  return table


def _box_apercu_objet(objet: Item, hero: Character) -> Panel:
  rarity_color = RARITY_COLORS.get(objet.rarity, "white")
  rarity = "commun" if objet.rarity == "commune" and objet.item_type in ("consommable", "accessoire") else objet.rarity
  body = Group(
    Text(objet.name, style=rarity_color, justify="center"),
    Text(f"{objet.item_type.capitalize()} {rarity} | {_format_stats(objet.stats)}", style="dim", justify="center"),
    Text(""),
    Rule(hero.name, style="cyan"),
    _bloc_equipement_hero(objet, hero),
    Text(""),
    Rule("Effet", style="magenta"),
    _table_effet_objet(objet, hero),
  )
  return Panel(
    body,
    title="[bold magenta]✦ Aperçu ✦[/]",
    title_align="center",
    border_style="magenta",
    height=Affichage.BOX_HEIGHT,
    expand=True,
    padding=(1, 2),
  )


def vue_inventaire(inventaire: List[Item], team: List[Character]) -> Callable:
  def create_details_info(index: int) -> str:
    if not inventaire:
      return "Inventaire vide"
    return details_objet(inventaire[index])

  def render(index: int):
    selected_box = _box_objets(inventaire, titre="Inventaire", border_style="cyan", selected_index=index)
    details = Affichage.create_info_box(
      titre="Détails",
      info=create_details_info(index),
      box_color="magenta",
      text_color="white",
    )
    team_box = _box_equipe(team, titre=TITRE_EQUIPE, border_style="blue")
    return create_columns([selected_box, details, team_box], ratios=[3, 3, 4])

  return render


def vue_selection_cible_objet(objet: Item, team: List[Character]) -> Callable:
  def render(index: int):
    selected_box = _box_equipe(
      team,
      titre=f"Choisir une cible pour {objet.name}",
      border_style="blue",
      selected_index=index,
    )
    if team:
      details = _box_apercu_objet(objet, team[index])
    else:
      details = Affichage.create_info_box(
        titre="Aperçu",
        info=details_objet(objet),
        box_color="magenta",
        text_color="white",
      )
    return create_columns([selected_box, details], ratios=[3, 2])

  return render


def vue_tour_joueur(team: List[Character], perso: Character, ennemis: List[Enemy], vague_num: int = 1) -> Callable:
  def render(index: int):
    team_box = _box_equipe(team, titre=f"Tour de {perso.name}", border_style="blue", perso=perso)
    actions_box = Affichage.create_select_box(
      titre=f"Vague {vague_num}",
      items=OPTIONS_TOUR,
      index=index,
      box_color="magenta",
      text_color="white",
      hover_color="yellow",
    )
    ennemis_box = _box_ennemis(ennemis, titre="Ennemis", border_style="red")
    return create_columns([team_box, actions_box, ennemis_box], ratios=[4, 3, 3])

  return render


def vue_choix_cible(team: List[Character], perso: Character, ennemis: List[Enemy], vague_num: int = 1) -> Callable:
  def render(index: int):
    team_box = _box_equipe(team, titre=f"Tour de {perso.name}", border_style="blue", perso=perso)
    dmg = perso.project_damage(ennemis[index])
    details = Affichage.create_info_box(
      titre=f"Vague {vague_num}",
      info=f"{perso.name} ➔ {ennemis[index].name}\n\nDégâts estimés : {dmg}",
      box_color="magenta",
      text_color="white",
    )
    selected_box = _box_ennemis(
      ennemis,
      titre=f"Cible pour {perso.name}",
      border_style="red",
      selected_index=index,
    )
    return create_columns([team_box, details, selected_box], ratios=[4, 3, 3])

  return render


def vue_info_tour(team: List[Character], event: str, ennemis: List[Enemy], vague_num: int = 1) -> Callable:
  def render(_index: int):
    team_box = _box_equipe(team, titre=TITRE_EQUIPE, border_style="blue")
    event_box = Affichage.create_info_box(
      titre=f"Vague {vague_num}",
      info=event,
      box_color="magenta",
      text_color="white",
    )
    ennemis_box = _box_ennemis(ennemis, titre="Ennemis", border_style="red")
    return create_columns([team_box, event_box, ennemis_box], ratios=[4, 3, 3])

  return render


def vue_selection_equipe(team: List[Character], list_selection: List[Character]) -> Callable:
  def render(index: int):
    team_box = _box_equipe(team, titre=f"Équipe ({len(team)}/3)", border_style="blue")
    selection_box = _box_equipe(
      list_selection,
      titre="Sélection de l'équipe",
      border_style="magenta",
      selected_index=index,
    )
    return create_columns([team_box, selection_box], ratios=[2, 3])

  return render


def vue_ecran_titre() -> Callable:
  def render(index: int):
    return Affichage.create_select_box(
      titre="Morghul's Chronicles",
      items=OPTIONS_ECRAN_TITRE,
      index=index,
      box_color="cyan",
      text_color="white",
      hover_color="yellow",
    )

  return render


def vue_leaderboard(scores: List[ScoreDB]) -> Callable:
  def render(_index: int):
    table = Table(expand=True, box=None, show_header=True, header_style=STYLE_SELECTED)
    table.add_column("#", justify="right", style="cyan", width=4)
    table.add_column("Joueur", style=STYLE_LABEL)
    table.add_column("Score", justify="right", style="green")

    if not scores:
      table.add_row("", "[dim]Aucun score enregistré[/]", "", style="dim")
    else:
      for rang, score in enumerate(scores, start=1):
        table.add_row(str(rang), score.player_name, str(score.score), style=STYLE_SELECTED if rang == 1 else "")

    return Panel(
      table,
      title="[bold yellow]✦ Leaderboard ✦[/]",
      title_align="center",
      subtitle="[dim]⏎ retour[/dim]",
      subtitle_align="center",
      border_style="yellow",
      height=Affichage.BOX_HEIGHT,
      expand=True,
      padding=(1, 20),
    )

  return render


def _box_recap_game_over(player, vague_num: int) -> Panel:
  stats_table = Table(expand=False, box=None, show_header=False, padding=(0, 3, 0, 0))
  stats_table.add_column(style="dim")
  stats_table.add_column()
  stats_table.add_row("Joueur", f"[{STYLE_LABEL}]{player.name}[/]")
  stats_table.add_row("Vagues vaincues", f"[{STYLE_SELECTED}]{player.score}[/]")
  stats_table.add_row("Vague fatale", f"[bold red]Vague {vague_num}[/]")
  stats_table.add_row("Objets dans l'inventaire", f"[{STYLE_ACCENT}]{len(player.inventory)}[/]")

  team_table = Table(expand=True, box=None, show_header=True, header_style=STYLE_ACCENT)
  team_table.add_column("Héros", style=STYLE_LABEL)
  team_table.add_column("Stats", style="green")
  team_table.add_column("Équipement", style="yellow")
  for m in player.team:
    stats = f"ATK {m.attack} | DEF {m.defense} | PV {m.max_hp}"
    equip = ", ".join(i.name for i in m.equipment) if m.equipment else "[dim]Aucun[/]"
    team_table.add_row(m.name, stats, equip)

  body = Group(
    stats_table,
    Text(""),
    Rule("Équipe finale", style="yellow"),
    team_table,
  )
  return Panel(
    body,
    title=f"[{STYLE_SELECTED}]✦ Fin de partie ✦[/]",
    title_align="center",
    border_style="yellow",
    height=Affichage.BOX_HEIGHT,
    expand=True,
    padding=(1, 2),
  )


def vue_game_over(player=None, vague_num: int = 1) -> Callable:
  def render(index: int):
    actions_box = Affichage.create_select_box(
      titre="Game Over",
      items=OPTIONS_GAME_OVER,
      index=index,
      box_color="red",
      text_color="white",
      hover_color="yellow",
    )
    if player is None:
      return actions_box
    return create_columns([_box_recap_game_over(player, vague_num), actions_box], ratios=[3, 2])

  return render


def vue_charger_sauvegarde(sauvegardes: List[SaveDB]) -> Callable:
  def create_details_info(index: int) -> str:
    if not sauvegardes:
      return "Aucune sauvegarde disponible"
    return details_sauvegarde(sauvegardes[index])

  def render(index: int):
    selected_box = Affichage.create_select_box(
      titre="Charger une sauvegarde",
      items=[f"{save.player_name} - Vague {save.score}" for save in sauvegardes],
      index=index,
      box_color="blue",
      text_color="white",
      hover_color="yellow",
    )
    details = Affichage.create_info_box(
      titre="Détails",
      info=create_details_info(index),
      box_color="magenta",
      text_color="white",
    )
    return create_columns([selected_box, details])

  return render


def vue_quitter() -> Callable:
  def render(_index: int) -> Panel:
    return Affichage.create_info_box(
      titre="Quitter",
      info="Merci d'avoir joué ! À bientôt.",
      box_color="red",
      text_color="white",
    )

  return render
