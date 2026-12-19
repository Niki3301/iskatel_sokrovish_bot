import json
import unittest

import depths
import forgepath
import hearth
import server


class ForgePath(unittest.TestCase):
    def setUp(self):
        self.s = server.migrate(server.fresh())
        self.v = self.s['village']

    def village(self, op, **args):
        return hearth.run(self.s, dict(op=op, rev=self.v['rev'], zone=self.s['region'], **args))

    def test_sources_recipe_and_replays(self):
        self.s['x'], self.s['y'] = hearth.site('cradle')
        self.village('discover', choice=0)
        self.assertEqual(self.v['trophies'], {'field': 'held'})
        with self.assertRaises(ValueError):
            self.village('discover', choice=1)
        self.v['maps'] = dict(cradle=dict(level=0, pos=[15, 15], revision=5, used=[],
                                         guardian=dict(hp=1, turn=0)))
        action = dict(op='strike', revision=5, zone='cradle')
        depths.fight_guardian(self.s, action)
        self.assertIn(forgepath.TROPHIES['depth'][0], self.v['maps']['cradle']['report'])
        with self.assertRaises(ValueError):
            depths.fight_guardian(self.s, action)
        self.assertEqual(self.v['trophies'], {'field': 'held', 'depth': 'held'})
        self.s.update(x=0, y=0)
        with self.assertRaises(ValueError):
            self.village('craft_trophy', recipe='field')
        self.village('build', building='forge')
        self.s['loot'] = [{} for _ in range(100)]
        with self.assertRaisesRegex(ValueError, 'нет места'):
            self.village('craft_trophy', recipe='field')
        self.assertEqual(self.v['trophies']['field'], 'held')
        self.s['loot'].clear()
        self.village('craft_trophy', recipe='field')
        self.village('craft_trophy', recipe='depth')
        self.s = server.migrate(json.loads(json.dumps(self.s)))
        self.v = self.s['village']
        self.assertEqual(self.v['trophies'], {'field': 'used', 'depth': 'used'})
        self.assertEqual(forgepath.claim(self.s, 'field'), '')
        with self.assertRaises(ValueError):
            self.village('craft_trophy', recipe='field')
        with self.assertRaises(ValueError):
            server.act(self.s, dict(kind='salvage', id=self.s['loot'][0]['id']))
        self.assertEqual(len(self.s['loot']), 2)
        for item in self.s['loot']:
            self.assertIn(item['name'], server.storage.catalog[item['slot']])
            self.assertEqual(item['set'], 'Дозор переправы')

    def test_migration_of_older_completed_route(self):
        self.v['choices']['cradle'] = 1
        self.v['maps'] = {'cradle': {'level': 3}}
        server.migrate(self.s)
        self.assertEqual(self.v['trophies'], {'field': 'held', 'depth': 'held'})
        self.assertEqual(self.v['maps']['cradle']['level'], 3)
        self.assertEqual(self.v['choices']['cradle'], 1)
        self.assertEqual(self.s['loot'], [])
        self.assertTrue(forgepath.claim(self.s, 'raid'))
        self.assertFalse(forgepath.claim(self.s, 'raid'))
        self.assertEqual(self.v['trophies']['raid'], 'held')
