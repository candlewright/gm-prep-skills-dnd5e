"""Parser tests. The fixtures are short excerpts from the SRDs: see ATTRIBUTION.md."""
import unittest

import parse_2014
import parse_2024

GHAST_2014 = """Ghouls
Ghast
Medium undead, chaotic evil
Armor Class 13 Hit Points 36 (8d8) Speed 30 ft.
STR DEX CON INT WIS CHA 16 (+3) 17 (+3) 10 (+0) 11 (+0) 10 (+0) 8 (\u22121)
Damage Resistances necrotic Damage Immunities poison Condition Immunities charmed, exhaustion, poisoned Senses darkvision 60 ft., passive Perception 10 Languages Common Challenge 2 (450 XP)
Stench. Any creature that starts its turn within 5 feet of the ghast must succeed on a DC 10 Constitution saving throw or be poisoned until the start of its next turn. On a successful saving throw, the creature is immune to
System Reference Document 5.1
311
\fthe ghast\u2019s Stench for 24 hours. Turning Defiance. The ghast and any ghouls within 30 feet of it have advantage on saving throws against effects that turn undead.
Actions Bite. Melee Weapon Attack: +3 to hit, reach 5 ft., one creature. Hit: 12 (2d8 + 3) piercing damage.
Monsters (H)
"""
SHRIEKER_2014 = """Shrieker
Medium plant, unaligned Armor Class 5 Hit Points 13 (3d8) Speed 0 ft.
STR DEX CON INT WIS CHA 1 (\u22125) 1 (\u22125) 10 (+0) 1 (\u22125) 3 (\u22124) 1 (\u22125)
Senses blindsight 60 ft. (blind beyond this radius), passive Perception 6 Languages \u2014 Challenge 0 (10 XP)
False Appearance. While the shrieker remains motionless, it is indistinguishable from an ordinary fungus.
"""
CUBE_2024 = """Gelatinous Cube
Large Ooze, Unaligned
AC 6 HP 63 (6d10 + 30) Speed 15 ft.
Initiative \u22124 (6)
MOD SAVE
Str 14 +2 +2 Int 1 \u22125 \u22125
Dex 3 Wis 6
MOD SAVE
\u22124 \u22124 \u22122 \u22122
Con 20 +5 +5 Cha 1 \u22125 \u22125
Immunities Acid; Blinded, Charmed, Deafened, Exhaustion, Frightened, Prone
Senses Blindsight 60 ft.; Passive Perception 8 Languages None CR 2 (XP 450; PB +2)
Actions
Pseudopod. Melee Attack Roll: +4, reach 5 ft. Hit: 12 (3d6 + 2) Acid damage.
"""
DRAGON_2024 = """Dragon
Huge Dragon (Chromatic), Chaotic Evil
AC 19 Initiative +12 (22) HP 195 (17d12 + 85) Speed 40 ft., Fly 80 ft., Swim 40 ft.
Str 23 +6 +6 Dex 14 +2 +7 Con 21 +5 +5
Int 14 +2 +2 Wis 13 +1 +6 Cha 19 +4 +4
Skills Perception +11, Stealth +7 Languages Common, Draconic CR 14 (XP 11,500, or 13,000 in lair; PB +5)
Actions
Acid Breath (Recharge 5\u20136). Dexterity Saving Throw: DC 18, each creature in a 60-foot-long, 5-footwide Line.
"""


def one(parser, text):
    monsters, errors = parser.parse(text)
    assert not errors, errors
    assert len(monsters) == 1, monsters
    return monsters[0]


class ParseTest(unittest.TestCase):
    def test_2014_block_across_a_page(self):
        m = one(parse_2014, GHAST_2014)
        self.assertEqual((m["name"], m["cr"], m["xp"], m["ac"], m["hp"], m["page"]), ("Ghast", "2", 450, "13", 36, 1))
        lines = m["text"].split("\n")
        self.assertIn("Damage Immunities poison", lines)
        self.assertTrue(any("immune to the ghast\u2019s Stench for 24 hours." in l for l in lines))
        self.assertEqual(lines[-2:][0], "Actions")
        self.assertNotIn("Monsters (H)", m["text"])

    def test_2014_armor_class_on_the_type_line(self):
        m = one(parse_2014, SHRIEKER_2014)
        self.assertEqual((m["name"], m["size"], m["type"], m["ac"]), ("Shrieker", "Medium", "plant", "5"))

    def test_2014_hyphens(self):
        text = SHRIEKER_2014.replace("motionless", "well-\u00ad\u2010known")
        self.assertIn("remains well-known,", one(parse_2014, text)["text"])

    def test_2024_fields_out_of_order(self):
        m = one(parse_2024, CUBE_2024)
        self.assertEqual((m["ac"], m["hp"], m["hp_formula"], m["cr"], m["xp"]), ("6", 63, "6d10 + 30", "2", 450))
        self.assertIn("Dex 3 \u22124 \u22124", m["text"])
        self.assertIn("Wis 6 \u22122 \u22122", m["text"])
        self.assertNotIn("lair_xp", m)

    def test_2024_lair_value(self):
        m = one(parse_2024, DRAGON_2024)
        self.assertEqual((m["xp"], m["lair_xp"]), (11500, 13000))
        self.assertIn("5-foot-wide Line", m["text"])

    def test_missing_field_is_an_error(self):
        monsters, errors = parse_2024.parse(CUBE_2024.replace("Con 20 +5 +5", ""))
        self.assertEqual((monsters, len(errors)), ([], 1))


if __name__ == "__main__":
    unittest.main()
