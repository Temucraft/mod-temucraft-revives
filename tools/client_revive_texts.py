#!/usr/bin/env python3
"""Puts this module's revives into a client Spell.dbc, so their names, icons and tooltips say what the server does.

usage: client_revive_texts.py <Spell.dbc> [health mana cooldown_min  soul_health soul_mana soul_cost soul_cooldown_sec]
                              [--revive-health=20] [--revive-mana=10] [--soul-instances=1] [--combat-instances=0]

Spell.dbc is the client's (in the Temucraft release: patch-T.MPQ, PTR first); it is changed in place, pack it back
into the MPQ afterwards. Running it again is safe. The numbers default to the config defaults (Combat: 30% health,
20% mana, 10 min; Soulstone: 30%, 20%, 40% of maximum mana, 30 sec; Revive: 20% health, 10% mana; Soulstone only in
dungeons and raids, Combat everywhere); pass yours if you changed them.

- Helping Hand (Resurrection 145728, every class, out of combat): the stock row said "$s1% health and mana" with base
  points 34 and die sides 0, which the client shows as "35 to 34%". It gets one number (die sides 1), a text with the
  real health and mana, its new name and the Spell_Holy_ReviveChampion icon.
- Battle Helping Hand (Revive 51918, tank and healer specs, in combat too): the stock row is the death knight's
  ("Resurrects a fallen death knight.", 100 yards, no cooldown). It gets the name, the text, 40 yards, its cooldown,
  the Rebirth icon (Spell_Nature_Reincarnation) and "Tank and Healer" as its rank text.
- Battle Helping Hand (Revive 24341, warlock soulstone revive): the stock row has no text; it gets the name, the text,
  40 yards, its cooldown, the Rebirth icon and "Soulstone" as its rank text.
- Resuscitate (115178, First Aid): the same "35 to 34%" range; it gets one number and a text with the skill steps.
The server's own values come from the config (TemucraftRevives.cpp), not from these rows."""
import struct, sys

NAME, RANK, DESC, AURA = 136, 153, 170, 187   # Spell.dbc enUS string columns
RECOVERY, RANGE = 29, 46                      # RecoveryTime (ms), RangeIndex
ICON = 133                                    # SpellIconID
DIE, BASE = 74, 80                            # EffectDieSides_1, EffectBasePoints_1
RANGE_40 = 5                                  # SpellRange.dbc row 5: 40 yards
ICON_REVIVE_CHAMPION = 1949                   # Interface\Icons\Spell_Holy_ReviveChampion (stock)
ICON_REBIRTH = 24                             # Interface\Icons\Spell_Nature_Reincarnation (druid Rebirth 20484)

NAME_REVIVE = 'Helping Hand'
NAME_BATTLE = 'Battle Helping Hand'


def texts(args, opts):
    nums = [float(x) for x in args]
    h, m, cd, sh, sm, sc, scd = (nums + [30, 20, 10, 30, 20, 40, 30][len(nums):])[:7]
    rh, rm = float(opts.get('revive-health', 20)), float(opts.get('revive-mana', 10))
    soul_inst = opts.get('soul-instances', '1') != '0'
    combat_inst = opts.get('combat-instances', '0') != '0'
    fmt = lambda v: ('%d' % v) if v == int(v) else ('%g' % v)
    only = 'Dungeons and raids only. '
    revive = ('Brings a dead ally back to life with %s%% health and %s%% mana. Cannot be cast in combat.'
              % (fmt(rh), fmt(rm)))
    combat = ('%sBrings a dead ally back to life with %s%% health and %s%% mana. Usable in combat. In a dungeon or raid '
              'it uses one of the group\'s battle resurrection charges.' % (only if combat_inst else '', fmt(h), fmt(m)))
    soul = ('%sBrings a dead ally back to life with %s%% health and %s%% mana. Costs %s%% of your maximum mana. Usable '
            'in combat; cast in combat in a dungeon or raid, it uses one of the group\'s battle resurrection charges.'
            % (only if soul_inst else '', fmt(sh), fmt(sm), fmt(sc)))
    first_aid = ('Brings a dead ally back to life. Health and mana grow with your First Aid skill: 15% health and 8% '
                 'mana at 150, up to 35% health and 18% mana at 450. Cannot be cast in combat.')
    # id: name, rank, description, cooldown ms, range index, icon, base points (die sides 1)
    return {
        145728: (NAME_REVIVE, '', revive, None, None, ICON_REVIVE_CHAMPION, int(rh) - 1),
        51918: (NAME_BATTLE, 'Tank and Healer', combat, int(cd * 60000), RANGE_40, ICON_REBIRTH, None),
        24341: (NAME_BATTLE, 'Soulstone', soul, int(scd * 1000), RANGE_40, ICON_REBIRTH, None),
        115178: (None, None, first_aid, None, None, None, 34),
    }


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    opts = dict(a[2:].split('=', 1) for a in sys.argv[1:] if a.startswith('--') and '=' in a)
    if not args:
        raise SystemExit(__doc__)
    path = args[0]
    want = texts(args[1:], opts)
    d = bytearray(open(path, 'rb').read())
    assert d[:4] == b'WDBC'
    n, f, rs, ss = struct.unpack_from('<4I', d, 4)
    strings = bytearray(d[20 + n * rs:])
    known = {}

    def add(text):
        if text == '':
            return 0
        raw = text.encode('utf-8') + b'\0'
        at = strings.find(b'\0' + raw)       # reuse an equal string already in the block
        if at >= 0:
            return at + 1
        if text in known:
            return known[text]
        known[text] = len(strings)
        strings.extend(raw)
        return known[text]

    done = []
    for i in range(n):
        o = 20 + i * rs
        sid = struct.unpack_from('<I', d, o)[0]
        if sid not in want:
            continue
        name, rank, desc, cooldown, rng, icon, base = want[sid]
        if name is not None:
            struct.pack_into('<I', d, o + NAME * 4, add(name))
        if rank is not None:
            struct.pack_into('<I', d, o + RANK * 4, add(rank))
        struct.pack_into('<I', d, o + DESC * 4, add(desc))
        if cooldown is not None:
            struct.pack_into('<I', d, o + RECOVERY * 4, cooldown)
        if rng is not None:
            struct.pack_into('<I', d, o + RANGE * 4, rng)
        if icon is not None:
            struct.pack_into('<I', d, o + ICON * 4, icon)
        if base is not None:
            struct.pack_into('<i', d, o + BASE * 4, base)
            struct.pack_into('<i', d, o + DIE * 4, 1)
        done.append(sid)
    out = d[:20 + n * rs] + strings
    struct.pack_into('<I', out, 16, len(strings))
    open(path, 'wb').write(out)
    print('set', done)
    missing = set(want) - set(done)
    if missing:
        print('not in this Spell.dbc:', sorted(missing))


if __name__ == '__main__':
    main()
