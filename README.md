# mod-temucraft-revives

Everyone can bring a friend back, and combat revives in instances share the group's battle resurrection charges
(like Mythic+).

| Who | Spell | When | Gives |
|---|---|---|---|
| Every class | Helping Hand | out of combat, 60 sec cast | 20% health, 10% mana |
| First Aid 150+ | Resuscitate | out of combat, 30 sec cast | grows with the skill: 15%/8% at 150 up to 35%/18% at 450 |
| Healer specs | Prayer of Elune (mass revive, 30 yards) | out of combat, 10 sec cast | 20% health, 10% mana |
| Tank and healer specs | Battle Helping Hand (rank text "Tank and Healer") | in combat too, 2 sec, 40 yards, 10 min cooldown | 30% health, 20% mana |
| Warlocks | Battle Helping Hand (rank text "Soulstone") | instant, 40 yards, 30 sec cooldown, costs 40% of maximum mana, dungeons and raids only | 30% health, 20% mana |

What each one is for, in plain words:

- **Helping Hand** is the slow, safe revive everyone has: use it after a fight to bring a friend back.
- **Battle Helping Hand** is the emergency revive for the middle of a fight. Tanks and healers get the 2 second one;
  warlocks get an instant one (their soulstone revive) that costs a lot of mana. In a dungeon or raid, each one cast in
  combat uses one of the group's shared battle resurrection charges. The warlock one only works in dungeons and raids
  (`Soulstone.InstancesOnly`, default 1; `Combat.InstancesOnly` does the same for the tank and healer one, default 0).
- A character can know both: every class has Helping Hand, and Battle Helping Hand comes on top for tanks, healers and
  warlocks. A hunter only has Battle Helping Hand in the Survival tree (a tank rework here), and then the 2 second one,
  never the warlock one (the server takes 24341 away from any non-warlock within 10 seconds).

Healer classes keep their own class revive in every spec. Healer specs: Discipline/Holy priest, Holy paladin,
Restoration shaman and druid. Tank specs: Protection warrior/paladin, Feral druid, every death knight tree, and the tank
reworks (Demonology warlock, Enhancement shaman, Survival hunter, Combat rogue). The spec is the talent tree with the
most points; the spells come and go with talent changes and dual spec. Revives only work on players.

## Battle resurrection charges

In dungeons and raids, every combat revive (and the soulstone revive cast in combat) uses one of the instance's
charges. An instance starts with some and gains more over time: raids 3, then 1 every 10 minutes; dungeons 1, then 1
every 15 minutes; any other instance (expeditions, scenarios) the base rule, 1 then 1 every 10 minutes. Each type has a
start count, a regeneration (N charges every M minutes) and an optional cap, falling back to the base rule. Per-map
rules go in `mod_temucraft_battle_res` (world database). The group sees how many are left when one is used;
`.temucraft battleres` shows them. Outside instances only the spells' cooldowns count.

## Notes

The spells are ones the 3.3.5 client already has (Resurrection 145728, Resuscitate 115178, Prayer of Elune 25841,
Revive 51918 and 24341); the values above are what the server uses. In the Temucraft client (patch-T's Spell.dbc)
145728 is named Helping Hand (icon Spell_Holy_ReviveChampion) and both Revives are Battle Helping Hand (icon
Spell_Nature_Reincarnation, the druid's Rebirth), told apart by their rank text. Prayer of Elune keeps its name.

The client's cast times are matched in the Temucraft release (patch-T's Spell.dbc, 2026-11-24): Resurrection 60 sec,
Resuscitate 30 sec, Prayer of Elune 10 sec. `tools/client_cast_times.py <Spell.dbc> <SpellCastTimes.dbc>` sets them
again (for example after patch-T's Spell.dbc is replaced); pass your seconds if you changed `CastSeconds` in the config.

The combat revive (51918) is the death knight's Revive: its stock tooltip said "Resurrects a fallen death knight." and
it showed for every tank and healer spec (Combat rogues too) in the General tab. `tools/client_revive_texts.py
<Spell.dbc>` gives the revives their Temucraft names, icons and tooltips: what they bring back, battle resurrection
charges, 40 yards and their cooldowns (PTR patch-T first, 2026-11-26; names, icons and one-number tooltips
2026-12-01). The stock Resurrection 145728 and Resuscitate 115178 rows read "35 to 34%" (base points 34, die sides 0);
the tool sets die sides 1 and writes the real numbers. Pass your numbers if you changed the config (see the tool).

## Follow-up: a name per race

Like racials, each race could have its own name for the two revives (the battle one is "Battle" + the name). That
needs 2 new spell rows per race (client Spell.dbc in patch-T and the server's spell_dbc), the spell script and the
learning code per race, and a client patch: about 60 rows for the 30 races. For now every race uses Helping Hand.
Proposed names:

| Race | Name | Race | Name |
|---|---|---|---|
| Human | Light of Home | Highmountain Tauren | Spirit of the Mountain |
| Orc | Rise Again | Void Elf | Void Return |
| Dwarf | Hearth and Hammer | Lightforged Draenei | Light's Return |
| Night Elf | Elune's Grace | Zandalari Troll | Loa's Favor |
| Undead | Not Yet | Kul Tiran | Tide's Return |
| Tauren | Earth Mother's Call | Vulpera | Desert Wake |
| Gnome | Spark of Life | Dark Iron Dwarf | Forge Heart |
| Troll | Spirit Mend | Mag'har | Ancestors' Call |
| Goblin | Jump Start | Mechagnome | Reboot |
| Blood Elf | Sunwell Spark | Dracthyr | Breath of Life |
| Draenei | Naaru's Gift | Earthen | Stone Awakening |
| Worgen | Pack Call | Haranir | Root Wake |
| Pandaren | Second Bowl | Nightborne | Arcane Return |

## Install

Copy the module into `modules/`, re-run CMake and build. The world SQL adds the per-map table, the spell scripts and
the texts.

Part of the Temucraft modules for AzerothCore 3.3.5a.
