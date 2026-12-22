import copy
import json
import sys
import os
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FRAMEWORK=Path(os.environ.get('SCENEZOI_REPO',str(ROOT.parent/'SceneZOI')))
sys.path.insert(0,str(FRAMEWORK/'tools'))
from build_catalog import compile_packs, lua
from pack_sources import load_pack


OARE_BED_TRACK_INTERVALS = {
    'FemaleAllFours_S0': 280,
    'FemaleLyingOnSide_S0': 280,
    'Sitting_S0': 280,
    'MountedFemale_S0': 300,
    'ReverseMountedFemale_S0': 300,
    'SpreadLegsFemale_S0': 280,
    'SpooningSex_S2': 600,
    'LyingRubbingClitoris_S2': 600,
    'KissingRubbingClitoris_S2': 600,
    'Sx_Doggystyle_S2': 600,
    'Sx_DoggystyleLoweredTorso_S2': 600,
    'RearSexHoldingArms1_S2': 600,
}

SOLO_TRACK_INTERVALS = {
    '45_StandingMasturbation_S1_F.fbx': 600,
    '45_StandingMasturbation2_S1_F.fbx': 600,
    '45_StandingMasturbation_Climax_F.fbx': 300,
}


OARE_BED_MENU = {
    'sitting': ['idle', 'spread_legs_female', 'female_lying_on_side', 'female_all_fours', 'mounted_female'],
    'female_all_fours': [
        'sitting', 'spread_legs_female', 'female_lying_on_side',
        'rear_sex', 'rear_sex_lowered_torso', 'aal_rear_sex_squatting',
        'aal_prone_sex', 'rear_sex_pulling_arms',
    ],
    'rear_sex': ['female_all_fours'],
    'rear_sex_lowered_torso': ['female_all_fours'],
    'rear_sex_pulling_arms': ['female_all_fours'],
    'aal_prone_sex': ['female_all_fours'],
    'aal_rear_sex_squatting': ['female_all_fours'],
    'female_lying_on_side': ['sitting', 'female_all_fours', 'spread_legs_female'],
    'mounted_female': ['sitting', 'reverse_mounted_female', 'female_mounted_sex_kissing'],
    'reverse_mounted_female': ['mounted_female'],
    'spread_legs_female': ['sitting', 'female_lying_on_side', 'female_all_fours', 'aal_frontal'],
    'lying_rubbing_clitoris': ['idle'],
    'kissing_rubbing_clitoris': ['idle'],
    'spooning_sex': ['idle'],
    'female_mounted_sex_kissing': ['mounted_female'],
    'aal_frontal': ['spread_legs_female'],
}


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.packs = [json.loads(p.read_text(encoding='utf-8')) for p in sorted((ROOT / 'tests/fixtures/legacy-packs').glob('*.json'))]

    def test_neutral_framework_without_hzoi(self):
        neutral = next(p for p in self.packs if p['id'] == 'scenezoi')
        result = compile_packs([neutral])
        self.assertEqual(list(result['nodes']), ['scenezoi.standing_idle'])
        text = lua(result)
        self.assertNotIn('HZoi', text)
        self.assertNotIn('attachment', text)

    def test_all_sets_and_external_hub_extension(self):
        nodes = compile_packs(self.packs)['nodes']
        self.assertEqual(len(nodes), 5)
        self.assertEqual(nodes['scenezoi.standing_idle']['navigation'][0]['target'], 'hzoi.standing_idle')
        self.assertEqual(len(nodes['hzoi.standing_idle']['navigation']), 4)

    def test_demo_navigation_and_persistent_outfit_contract(self):
        nodes = compile_packs(self.packs)['nodes']
        hub, idle = nodes['scenezoi.standing_idle'], nodes['hzoi.standing_idle']
        self.assertEqual(hub['label'], 'Standing Idle Hub')
        self.assertEqual(idle['label'], 'HZoi Standing Idle')
        self.assertEqual([e['target'] for e in hub['navigation']], [idle['id']])
        self.assertNotIn('outfits', hub)
        self.assertNotIn('outfits', idle)
        self.assertNotEqual(hub['tracks'], idle['tracks'])
        self.assertEqual(idle['navigation'][0]['label'], 'Return...')
        scenes = ['hzoi.standing_hand_job', 'hzoi.standing_kneeling', 'hzoi.standing_rear']
        self.assertEqual({e['target'] for e in idle['navigation']}, {hub['id'], *scenes})
        for scene in scenes:
            self.assertEqual([e['target'] for e in nodes[scene]['navigation']], [idle['id']])
            self.assertEqual(nodes[scene]['navigation'][0]['label'], 'Return...')
            roles = {'male', 'female'} if scene.endswith('rear') else {'male'}
            self.assertEqual(set(nodes[scene]['outfits']), roles)

    def test_direct_attachment_retention_conditions_and_targets_rejected(self):
        # Scene-local attachments remain valid; retired hub attachment providers do not.
        spec = {'participant':'male', 'socket':'pelvis', 'reference_bone':'pelvis',
                'mesh':'/Test/Attachment.Attachment', 'animation':'/Test/Idle.Idle',
                'when_undressed':True, 'retain_for_session':True,
                'retained_tracks':{'hzoi.standing_idle':'/Test/Idle.Idle'}}
        node = next(p for p in self.packs if p['id']=='hzoi')['nodes'][0]
        node['attachments']={'test_attachment':spec}
        compile_packs(self.packs)
        spec['when_undressed']='true'
        with self.assertRaises(ValueError):compile_packs(self.packs)
        spec['when_undressed']=True
        spec['retained_tracks']['missing.node']=spec['animation']
        with self.assertRaises(ValueError):compile_packs(self.packs)

    def test_navigation_caption_falls_back_to_destination_name(self):
        for value in ['omitted', None, '', '   ']:
            self.setUp()
            hzoi = next(p for p in self.packs if p['id'] == 'hzoi')
            edge = hzoi['nodes'][0]['navigation'][0]
            extension = hzoi['extensions'][0]
            if value == 'omitted':
                edge.pop('label', None); extension.pop('label', None)
            else:
                edge['label'] = value; extension['label'] = value
            before = copy.deepcopy(self.packs)
            nodes = compile_packs(self.packs)['nodes']
            self.assertEqual(nodes['hzoi.standing_idle']['navigation'][0]['label'], 'Standing Idle Hub')
            self.assertEqual(nodes['scenezoi.standing_idle']['navigation'][0]['label'], 'HZoi Standing Idle')
            self.assertEqual(self.packs, before, 'Resolving labels must not mutate authored data')

    def test_custom_navigation_caption_validation(self):
        for value in [7, False, 'line\nbreak', 'x' * 101]:
            self.setUp()
            self.packs[0]['nodes'][0]['navigation'][0]['label'] = value
            with self.assertRaises(ValueError): compile_packs(self.packs)
        self.setUp()
        self.packs[0]['nodes'][0]['navigation'][0]['label'] = 'Back <to idle> & rest'
        nodes = compile_packs(self.packs)['nodes']
        self.assertEqual(nodes['hzoi.standing_idle']['navigation'][0]['label'], 'Back <to idle> & rest')
        self.setUp()
        self.packs[0]['nodes'][0]['label'] = '   '
        with self.assertRaises(ValueError): compile_packs(self.packs)

    def test_unknown_executable_fields_rejected(self):
        self.packs[0]['nodes'][0]['on_enter'] = 'print("injected")'
        with self.assertRaises(ValueError): compile_packs(self.packs)

    def test_broken_navigation_rejected(self):
        self.packs[0]['nodes'][0]['navigation'][0]['target'] = 'missing.node'
        with self.assertRaises(ValueError): compile_packs(self.packs)

    def test_duplicate_namespaces_rejected(self):
        with self.assertRaises(ValueError): compile_packs(self.packs + [copy.deepcopy(self.packs[0])])

    def test_invalid_outfit_slots_rejected(self):
        self.packs[0]['nodes'][1]['outfits']['male']['remove_slots'].append('Anything')
        with self.assertRaises(ValueError): compile_packs(self.packs)

    def test_source_inventory_matches_import_plan(self):
        inventory = {x['filename']: x for x in json.loads((ROOT / 'animation-inventory.json').read_text(encoding='utf-8'))}
        imports = json.loads((ROOT / 'imports.json').read_text(encoding='utf-8'))
        oare_intervals = {f'{stem}_{role}.fbx': frames for stem, frames in OARE_BED_TRACK_INTERVALS.items()
                          for role in ('F', 'M', 'MA')}
        converted_intervals = {**oare_intervals, **SOLO_TRACK_INTERVALS}
        shower_frames = {'HZoi_shower_idle_MA.fbx': (0, 180)}
        for name, start in [('handjob', 1), ('fellatio', 1), ('rear_sex_grabbing_breasts', 0)]:
            for role in ('F', 'M', 'MA'):
                shower_frames[f'HZoi_shower_{name}_{role}.fbx'] = (start, start + 600)
        self.assertEqual(len(inventory), 34 + len(converted_intervals) + len(shower_frames))
        self.assertEqual(len(imports), len(inventory))
        self.assertTrue(shower_frames.keys() <= inventory.keys())
        self.assertEqual({x['source'] for x in imports}, set(inventory))
        self.assertTrue(set(converted_intervals) <= set(inventory))
        for entry in imports:
            clip = inventory[entry['source']]
            self.assertEqual(clip['fps'], 60)
            if entry['skeleton'] == 'attachment':
                self.assertEqual(clip['limb_node_count'], 7)
            else:
                self.assertEqual(clip['limb_node_count'], 150)
            take = clip['takes'][0]
            filename = entry['source']
            if filename in shower_frames:
                self.assertEqual((take['start_frame'], take['end_frame']), shower_frames[filename], filename)
                self.assertEqual(entry['skeleton'], 'attachment' if filename.endswith('_MA.fbx') else 'body')
                continue
            if filename in converted_intervals:
                self.assertEqual(take['start_frame'], 1, filename)
                self.assertEqual(take['end_frame'], 1 + converted_intervals[filename], filename)
                continue
            self.assertEqual(take['start_frame'], 0, filename)
            expected_frames = 240 if filename == 'HZoi_bed_idle_MA.fbx' or filename.startswith('HZoi_sofa_idle_') else (
                180 if 'idle' in filename else 600)
            self.assertEqual(take['end_frame'], expected_frames)

    def test_oare_bed_scenes_use_hzoi_tracks(self):
        scene_stems = {
            'female_all_fours': 'FemaleAllFours_S0',
            'female_lying_on_side': 'FemaleLyingOnSide_S0',
            'sitting': 'Sitting_S0',
            'mounted_female': 'MountedFemale_S0',
            'reverse_mounted_female': 'ReverseMountedFemale_S0',
            'spread_legs_female': 'SpreadLegsFemale_S0',
            'spooning_sex': 'SpooningSex_S2',
            'lying_rubbing_clitoris': 'LyingRubbingClitoris_S2',
            'kissing_rubbing_clitoris': 'KissingRubbingClitoris_S2',
            'rear_sex': 'Sx_Doggystyle_S2',
            'rear_sex_lowered_torso': 'Sx_DoggystyleLoweredTorso_S2',
            'rear_sex_pulling_arms': 'RearSexHoldingArms1_S2',
        }
        pack = load_pack(ROOT / 'packs/hzoi.json')
        nodes = {node['id']: node for node in pack['nodes']}
        region = json.loads((ROOT / 'packs/hzoi/profiles/region_attachment.json').read_text(encoding='utf-8'))
        for size in ('single', 'queen'):
            prefix = f'hzoi.bed_{size}_'
            for scene, stem in scene_stems.items():
                node = nodes[prefix + scene]
                self.assertEqual(node['furniture']['kind'], f'bed.{size}')
                self.assertFalse(node.get('hide_if_tracks_missing', False))
                self.assertAlmostEqual(node['duration'] * 60, OARE_BED_TRACK_INTERVALS[stem])
                track = lambda role: f'/HZoi_660649D8/Animations/{stem}_{role}.{stem}_{role}'
                self.assertEqual(node['tracks'], {'male': track('M'), 'female': track('F')})
                self.assertEqual(region['node_animations'][node['id']], track('MA'))
                self.assertTrue(all(entry['target'].startswith(prefix) for entry in node['navigation']))

    def test_bed_menus_group_ratings_then_prioritize_original_hzoi_and_aal_routes(self):
        pack = load_pack(ROOT / 'packs/hzoi.json')
        nodes = {node['id']: node for node in pack['nodes']}
        self.assertEqual(len(nodes), 55)

        def routes(scene_id):
            return [edge['target'] for edge in nodes[scene_id]['navigation']]

        for size in ('single', 'queen'):
            prefix = f'hzoi.bed_{size}_'
            with self.subTest(size=size, scene='idle'):
                self.assertNotIn(prefix + 'spooning_idle', nodes)
                self.assertEqual(routes(prefix + 'idle'), [
                    f'scenezoi.bed_{size}_idle', *[prefix + name for name in (
                        'sitting', 'handjob', 'fellatio', 'kissing_rubbing_clitoris',
                        'lying_rubbing_clitoris', 'spooning_sex',
                    )],
                ])
                entry, = (edge for edge in pack['extensions'] if edge['hub'] == f'scenezoi.bed_{size}_idle')
                self.assertEqual((entry['target'], entry['priority']), (prefix + 'idle', -100))
            for scene, expected in OARE_BED_MENU.items():
                with self.subTest(size=size, scene=scene):
                    self.assertEqual(routes(prefix + scene), [prefix + name for name in expected])
            for parent, child in [('spread_legs_female', 'aal_frontal'), ('mounted_female', 'female_mounted_sex_kissing')]:
                self.assertEqual([node_id for node_id in nodes if prefix + child in routes(node_id)], [prefix + parent])

    def test_optional_aal_bed_scenes(self):
        pack = load_pack(ROOT / 'packs/hzoi.json')
        nodes = {node['id']: node for node in pack['nodes']}
        tracks = json.loads((ROOT / 'packs/hzoi/profiles/region_attachment.json').read_text(encoding='utf-8'))['node_animations']
        expected = set()
        for size in ('single', 'queen'):
            prefix = f'hzoi.bed_{size}_'
            for name, stem, parent in (
                ('aal_frontal', 'AAL_bed_frontal_sex', 'spread_legs_female'),
                ('aal_prone_sex', 'AAL_bed_prone_sex', 'female_all_fours'),
                ('aal_rear_sex_squatting', 'AAL_bed_rear_sex_squatting', 'female_all_fours'),
            ):
                sid = prefix + name
                expected.add(sid)
                node = nodes[sid]
                def clip(role):
                    return f'/Game/AAL/Animations/{stem}_{role}.{stem}_{role}'
                with self.subTest(scene=sid):
                    self.assertEqual(node['tracks'], {'male': clip('M'), 'female': clip('F')})
                    self.assertEqual(tracks[sid], clip('MA'))
                    self.assertEqual(node['furniture'], {'kind': 'bed.' + size, 'surface_height_cm': 0})
                    self.assertEqual((node['duration'], node['fps']), (10, 60))
                    self.assertEqual([n['id'] for n in nodes.values() for edge in n['navigation']
                                      if edge['target'] == sid], [prefix + parent])
                    self.assertEqual([edge['target'] for edge in node['navigation']], [prefix + parent])
        self.assertEqual({key for key, node in nodes.items() if node.get('hide_if_tracks_missing')}, expected)

    def test_return_first_in_all_production_menus(self):
        pack = load_pack(ROOT / 'packs/hzoi.json')
        for node in pack['nodes']:
            with self.subTest(scene=node['id']):
                if node['kind'] == 'transition' or node.get('starting_hub'):
                    continue
                back, *other = node['navigation']
                self.assertEqual(back['label'], 'Return...')
                self.assertEqual(back['priority'], -1000)
                self.assertTrue(all(edge.get('label') != 'Return...' for edge in other))
                priorities = [edge.get('priority', 0) for edge in other]
                self.assertTrue(all(back['priority'] < priority for priority in priorities))
                if node['id'].startswith('hzoi.bed_'):
                    self.assertEqual(priorities, sorted(set(priorities)))

    def test_solo_standing_variations_share_climax_asset_and_return_to_source(self):
        pack = load_pack(ROOT / 'packs/hzoi.json')
        nodes = {node['id']: node for node in pack['nodes']}
        base = 'hzoi.solo_standing_masturbation'
        loops = (base, base + '_variation')
        self.assertFalse(any(n.get('starting_hub') for n in nodes.values()))
        framework = load_pack(FRAMEWORK / 'packs/scenezoi.json')
        graph = compile_packs([framework, pack])['nodes']
        stock = graph['scenezoi.solo_idle_female']
        idle = graph['hzoi.solo_standing_idle']
        self.assertTrue(stock['starting_hub'])
        self.assertEqual(stock['tracks'], idle['tracks'])
        self.assertEqual([edge['target'] for edge in stock['navigation']], [idle['id']])
        self.assertEqual([edge['target'] for edge in idle['navigation']], [stock['id'], *loops])
        for name in loops:
            loop = nodes[name]
            other, = loop['navigation']
            self.assertEqual(other['target'], idle['id'])
            route = loop['task_completion_routes']['female']['excitement']
            climax = nodes[route]
            self.assertEqual((climax['kind'], climax['duration'], climax['destination']), ('transition', 5, name))
            self.assertEqual(climax['navigation'], [])
            self.assertEqual(loop['tasks']['female']['excitement'], {'rate': 1, 'cap_percent': 100})
            self.assertEqual(loop['voices']['female']['context'], 'sex')
            self.assertEqual(loop['task_completion_voices']['female']['excitement'][0]['response'], 'orgasm')
            self.assertTrue(loop['completion_responses']['female']['excitement']['shake']['during_transition'])
            for node in (loop, climax):
                self.assertNotIn('furniture', node)
                self.assertEqual(set(node['participants']), {'female'})
                self.assertEqual(set(node['tracks']), {'female'})
                self.assertEqual(node['actions'], [dict(type='vulval_masturbation', actor='female', target='female', performer='female')])
                self.assertEqual(node['outfits']['female']['remove_slots'], ['Bottom', 'Full'])
                self.assertNotIn('gaze', node)
                self.assertEqual(node['sfx']['contact']['sound_set'], 'hzoi.kutyu')
        self.assertEqual(nodes[base + '_climax']['tracks'], nodes[base + '_variation_climax']['tracks'])

    def test_scene_and_custom_navigation_names_cover_framework_languages(self):
        pack = load_pack(ROOT / 'packs/hzoi.json')
        framework = json.loads((FRAMEWORK / 'packs/scenezoi/localization/text.json').read_text(encoding='utf-8'))
        content = json.loads((ROOT / 'packs/hzoi/localization/text.json').read_text(encoding='utf-8'))
        self.assertEqual(set(content['translations']), set(framework['translations']))
        for culture, data in content['translations'].items():
            for node in pack['nodes']:
                with self.subTest(culture=culture, scene=node['id']):
                    label = data['labels'].get('scene.' + node['id'])
                    self.assertTrue(label)
                    if culture == 'en-US':
                        self.assertEqual(label, node['label'])
                        if node['id'].endswith('_aal_frontal'):
                            self.assertEqual(label, 'Missionary')
                    for edge in node['navigation']:
                        if edge.get('label'):
                            self.assertTrue(data['labels'].get(f'navigation.{node["id"]}.{edge["id"]}'), edge['id'])

    def test_named_roles_are_independent_of_body_labels(self):
        pack = next(p for p in self.packs if p['id'] == 'scenezoi')
        node = pack['nodes'][0]
        node.pop('sfx', None)
        node['participants'] = {'actor_a': {'body': 'male'}, 'actor_b': {'body': 'female'}}
        node['tracks'] = {'actor_a': node['tracks']['male'], 'actor_b': node['tracks']['female']}
        node['expressions'] = {'actor_a': node['expressions']['male'], 'actor_b': node['expressions']['female']}
        node['anchor_participant'] = 'actor_b'
        node['gaze'] = {'actor_a': dict(node['gaze']['male'], participant='actor_b'),
                        'actor_b': dict(node['gaze']['female'], participant='actor_a')}
        compiled = compile_packs([pack])
        self.assertEqual(compiled['nodes'][node['id']]['anchor_participant'], 'actor_b')

    def test_missing_binding_and_transition_rejected(self):
        node = self.packs[0]['nodes'][0]
        node['anchor_participant'] = 'missing'
        with self.assertRaises(ValueError): compile_packs(self.packs)

    def test_gaze_targets_for_all_authored_scenes(self):
        nodes = compile_packs(self.packs)['nodes']
        for name, node in nodes.items():
            if '_test_' in name: continue
            self.assertEqual(set(node['gaze']), {'male', 'female'})
            if name == 'hzoi.standing_rear':
                self.assertEqual(node['gaze']['male'], {'participant': 'female', 'component': 'body', 'bones': ['pelvis']})
                self.assertEqual(node['gaze']['female'], {'participant': 'female', 'component': 'body', 'bones': ['upperarm_l']})
            else:
                for role, other in [('male', 'female'), ('female', 'male')]:
                    self.assertEqual(node['gaze'][role], {'participant': other, 'component': 'head',
                                                       'bones': ['FACIAL_L_Eye', 'FACIAL_R_Eye']})

    def test_gaze_is_optional_and_can_omit_individual_observers(self):
        node = self.packs[0]['nodes'][0]
        node.pop('gaze')
        self.assertNotIn('gaze', compile_packs(self.packs)['nodes'][node['id']])
        node['gaze'] = {}
        self.assertEqual(compile_packs(self.packs)['nodes'][node['id']]['gaze'], {})
        node['gaze'] = {'female': {'participant': 'female', 'component': 'body', 'bones': ['upperarm_l']}}
        self.assertEqual(set(compile_packs(self.packs)['nodes'][node['id']]['gaze']), {'female'})

    def test_invalid_gaze_data_rejected(self):
        cases = [
            {'participant': 'missing', 'component': 'head', 'bones': ['Head']},
            {'participant': [], 'component': 'head', 'bones': ['Head']},
            {'participant': 'female', 'component': 'other', 'bones': ['Head']},
            {'participant': 'female', 'component': 'head', 'bones': []},
            {'participant': 'female', 'component': 'head', 'bones': ['Head', 'Head']},
            {'participant': 'female', 'component': 'head', 'bones': ['bone";code']},
            {'participant': 'female', 'component': 'head', 'bones': [4]},
            {'participant': 'female', 'component': 'head', 'bones': ['Head'], 'callback': 'run'},
        ]
        for case in cases:
            packs = copy.deepcopy(self.packs)
            packs[0]['nodes'][0]['gaze'] = {'male': case}
            with self.assertRaises(ValueError): compile_packs(packs)
        self.packs[0]['nodes'][0]['gaze'] = {'unknown': cases[0]}
        with self.assertRaises(ValueError): compile_packs(self.packs)
        self.setUp()
        self.packs[0]['nodes'][0]['kind'] = 'transition'
        with self.assertRaises(ValueError): compile_packs(self.packs)

    def test_repeated_bodies_and_fixed_roster(self):
        for pack in self.packs:
            for node in pack['nodes']:
                node['participants']['extra'] = {'body': 'male'}
                node['tracks']['extra'] = node['tracks']['male']
        nodes = compile_packs(self.packs)['nodes']
        node = nodes['hzoi.standing_rear']
        self.assertEqual(len(node['participants']), 3)
        self.assertEqual(node['tracks']['extra'], node['tracks']['male'])
        self.packs[0]['nodes'][0]['participants']['extra']['body'] = 'female'
        with self.assertRaises(ValueError): compile_packs(self.packs)

    def test_expression_contexts_and_facial_poses_are_role_owned(self):
        nodes=compile_packs(self.packs)['nodes']
        self.assertEqual(nodes['scenezoi.standing_idle']['expressions']['female']['context'],'idle')
        self.assertFalse(nodes['scenezoi.standing_idle']['expressions']['female'].get('facial_pose'))
        self.assertEqual(nodes['hzoi.standing_kneeling']['expressions']['female']['facial_pose'],'scenezoi.open_o')
        node=self.packs[0]['nodes'][0]
        for bad in [{'context':''}, {'context':'Idle','open_mouth':'yes'}, {'context':'Idle','callback':'run'}]:
            node['expressions']={'female':bad}
            with self.assertRaises(ValueError): compile_packs(self.packs)

    def test_neutral_expression_library(self):
        from expression_data import compile_expression_sets
        library=compile_expression_sets(sorted((ROOT/'packs/hzoi/expressions').glob('*.json')))
        self.assertEqual(len(library['sets']),5)
        self.assertEqual(library['defaults'],{'female':'hzoi.pleasure_face','male':'hzoi.confident'})
        self.assertEqual(library['contexts'],['idle','kiss','pleasure'])
        self.assertEqual(compile_expression_sets([])['sets'],{})
        for spec in library['sets'].values():
            self.assertEqual(len(spec['contexts']['kiss']['options']),1)

    def test_expression_definitions_reject_executable_or_invalid_data(self):
        import tempfile
        from expression_data import compile_expression_sets
        originals=sorted((ROOT/'packs/hzoi/expressions').glob('*.json'))
        for change in ['callback','negative_weight','invalid_hold','missing_context','duplicate_default']:
            with tempfile.TemporaryDirectory() as directory:
                paths=[]
                for original in originals:
                    data=json.loads(original.read_text(encoding='utf-8'))
                    if data['id']=='hzoi.downer':
                        if change=='callback': data['callback']='run'
                        elif change=='negative_weight': data['contexts']['Idle']['options'][0]['weight']=-1
                        elif change=='invalid_hold': data['contexts']['Idle']['hold']=[3,1]
                        elif change=='missing_context': data['contexts']['']=data['contexts'].pop('Kiss')
                        else: data['default']=True
                    target=Path(directory)/original.name;target.write_text(json.dumps(data));paths.append(target)
                with self.assertRaises(ValueError): compile_expression_sets(paths)

    def test_failed_expression_build_preserves_all_generated_outputs(self):
        import tempfile
        from build_catalog import build
        with tempfile.TemporaryDirectory() as directory:
            project=Path(directory)
            targets=[project/f'workspace/lua/{env}/SceneZOI/{file}.lua'
                     for env in ['B1','B2'] for file in ['GeneratedCatalog']]
            targets += [project/'ui/scenezoi/catalog.js']
            for target in targets:
                target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b'previous valid build')
            invalid=project/'invalid.json';invalid.write_text('{"schema_version":999}')
            with self.assertRaises(ValueError):build([FRAMEWORK/'packs/scenezoi.json'],project,[invalid])
            self.assertTrue(all(p.read_bytes()==b'previous valid build' for p in targets),
                            'An invalid library partially overwrote a previously valid catalog')


    def test_expression_open_names_and_merging(self):
        import tempfile
        from expression_data import compile_expression_sets
        node=self.packs[0]['nodes'][0]
        node['expressions']={'female':{'context':' ToNgUe OuT '}}
        before=copy.deepcopy(self.packs)
        self.assertEqual(compile_packs(self.packs)['nodes'][node['id']]['expressions']['female']['context'],'tongue out')
        self.assertEqual(before,self.packs)
        with tempfile.TemporaryDirectory() as directory:
            first={'schema_version':2,'id':'Designer Set','body':'female','label':'Custom',
                   'aliases':['OLD.SET'],'contexts':{'Idle':{'hold':[2,7],'options':[{'animation':'/Test/A.A'}]}}}
            second={'schema_version':2,'id':'DESIGNER SET','body':'female',
                    'contexts':{'IDLE':{'options':[{'animation':'/Test/B.B'}]},'Tongue Out':{'options':[{'animation':'/Test/C.C'}]}}}
            paths=[Path(directory)/n for n in ['a.json','b.json']]
            for p,d in zip(paths,[first,second]):p.write_text(json.dumps(d))
            data=compile_expression_sets(paths)
            self.assertEqual(data['defaults'],{'female':'designer set'})
            self.assertEqual(data['aliases'],{'old.set':'designer set'})
            self.assertEqual(len(data['sets']['designer set']['contexts']['idle']['options']),2)
            self.assertEqual(data['sets']['designer set']['contexts']['idle']['hold'],[2,7])
            self.assertIn('tongue out',data['sets']['designer set']['contexts'])
            second['contexts']['IDLE']['hold']=[1,3];paths[1].write_text(json.dumps(second))
            with self.assertRaises(ValueError):compile_expression_sets(paths)

    def test_expression_file_list_is_not_executable_or_outside_pack(self):
        import tempfile
        from build_catalog import build
        for value in ['not-an-array',[123],None]:
            self.packs[0]['expression_files']=value
            with self.assertRaises(ValueError):compile_packs(self.packs)
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory)/'pack.json'
            pack={'schema_version':3,'id':'test','nodes':[],'extensions':[],'expression_files':['../outside.json']}
            p.write_text(json.dumps(pack))
            with self.assertRaises(ValueError):build([p],Path(directory))

    def test_independent_content_build_without_framework_sources(self):
        import tempfile
        from build_catalog import build
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory);content=root/'HZoi'
            (content/'Meta').mkdir(parents=True)
            (content/'Meta/HZoi.mod').write_text(json.dumps({'LastModified':'20261026.16562.W.MODKIT.EGS'}))
            missing_framework=root/'framework-not-present'
            build([ROOT/'packs/hzoi.json'],missing_framework,expression_project=content)
            self.assertFalse(missing_framework.exists())
            records=json.loads((content/'workspace/data_files.json').read_text(encoding='utf-8'))['records']
            self.assertEqual(len(records),32)
            self.assertEqual({row['owner']for row in records},{'hzoi'})
            self.assertEqual({row['kind']for row in records},{'expression_set','scene_pack','material_profile','coverage_attachment','voice_archetype','voice_context','voice_set','localization'})

    def test_authored_tags_use_the_shared_framework_dictionary(self):
        pack=load_pack(ROOT/'packs/hzoi.json')
        self.assertFalse(any(row['kind']=='tag_dictionary' for row in pack.get('data_files',[])))
        shared=json.loads((FRAMEWORK/'packs/scenezoi/metadata/tags.json').read_text(encoding='utf-8'))
        canonical={row['id'] for row in shared['tags']}
        for scene in pack['nodes']:
            tags=scene.get('tags',[])+[tag for values in scene.get('participant_tags',{}).values() for tag in values]
            self.assertTrue(set(tags)<=canonical,scene['id'])
            self.assertTrue(all('.' not in tag for tag in tags),scene['id'])

    def test_shared_declarations_are_separate_and_owned(self):
        import tempfile,hashlib
        from build_catalog import build
        with tempfile.TemporaryDirectory() as directory:
            project=Path(directory)
            (project/'workspace').mkdir();(project/'workspace/native_version.json').write_text(json.dumps({'version':'20261026.16562.W.MODKIT.EGS'}))
            for env in ['B1','B2']:(project/f'workspace/lua/{env}/SceneZOI').mkdir(parents=True)
            (project/'ui/scenezoi').mkdir(parents=True)
            packs=[FRAMEWORK/'packs/scenezoi.json',ROOT/'packs/hzoi.json']
            content=project/'separate_hzoi_project'
            (content/'Meta').mkdir(parents=True)
            (content/'Meta/HZoi.mod').write_text(json.dumps({'LastModified':'20261026.16562.W.MODKIT.EGS'}))
            build(packs,project,expression_project=content)
            inventory=json.loads((content/'workspace/data_files.json').read_text(encoding='utf-8'))
            self.assertEqual(len(inventory['files']),1)
            self.assertEqual(len(inventory['records']),32)
            framework_records=json.loads((project/'workspace/data_files.json').read_text(encoding='utf-8'))['records']
            self.assertEqual(len(framework_records),17)
            self.assertEqual([row['id'] for row in framework_records if row['kind']=='body_profile'],
                             ['SceneZOI_Declaration_scenezoi__body_profile__male_crotch'])
            self.assertFalse(any(row['kind']=='body_profile' for row in inventory['records']))
            self.assertEqual([row['id'] for row in framework_records if row['kind']=='scene_task'],
                             ['SceneZOI_Declaration_scenezoi__scene_task__excitement'])
            for entry in inventory['files']:
                raw=(content/entry['path']).read_bytes();patch=json.loads(raw)
                self.assertEqual(entry['sha256'],hashlib.sha256(raw).hexdigest())
                self.assertEqual(patch['Struct'],'Text')
                for item in patch['PatchList']:
                    self.assertEqual(item['Method'],'Append')
                    self.assertEqual(item['Query'],'Text_UI')
                    envelope=json.loads(item['Value']['Text'])
                    self.assertEqual(envelope['owner'],'hzoi')
                    self.assertIn(envelope['kind'],['expression_set','scene_pack','material_profile','coverage_attachment','voice_archetype','voice_context','voice_set','localization','tag_dictionary'])
            other=project/'scenezoi_data/another_author.cfg';other.parent.mkdir(exist_ok=True);other.write_text('preserve another author')
            content_before=(content/'Content/JsonPatch/Text_UI_patch.json').read_bytes()
            build([FRAMEWORK/'packs/scenezoi.json'],project,expression_project=content)
            self.assertEqual((content/'Content/JsonPatch/Text_UI_patch.json').read_bytes(),content_before)
            empty_pack=project/'hzoi.json'
            pack=load_pack(ROOT/'packs/hzoi.json');pack['expression_files']=[];pack['data_files']=[];pack['nodes']=[];pack['extensions']=[];pack['sound_sets']={}
            empty_pack.write_text(json.dumps(pack))
            build([FRAMEWORK/'packs/scenezoi.json',empty_pack],project,expression_project=content)
            self.assertEqual(len(json.loads((content/'workspace/data_files.json').read_text(encoding='utf-8'))['records']),1)
            self.assertEqual(other.read_text(encoding='utf-8'),'preserve another author')
            with self.assertRaises(ValueError):build(packs,project,expression_project=project)

    def test_sound_declarations_are_multiple_role_bound_and_immutable(self):
        before=copy.deepcopy(self.packs)
        result=compile_packs(self.packs)
        hub=result['nodes']['scenezoi.standing_idle']
        self.assertFalse(hub.get('sfx'))
        self.assertTrue(all(x['context']=='idle'for x in hub['expressions'].values()))
        self.assertNotIn('sfx_extensions',next(p for p in self.packs if p['id']=='hzoi'))
        hzoi=next(p for p in self.packs if p['id']=='hzoi')
        node=hzoi['nodes'][1]
        node['participants']['helper']={'body':'female'}
        node['tracks']['helper']=node['tracks']['female']
        # Test this node independently, with two female owners and arbitrary roles.
        node['navigation']=[]
        node['sfx']['second']=copy.deepcopy(node['sfx']['contact'])
        node['sfx']['second']['owner']='helper'
        node['sfx']['second']['source'][0]['participant']='helper'
        node['sfx']['second']['distance']['from']['participant']='helper'
        # Keep continuous/multiple-emitter coverage without a shipped hub test.
        node['sfx']['ambience']={'mode':'continuous','owner':'helper','sound_set':'hzoi.kiss',
                                 'source':[{'participant':'helper','component':'head','bones':['FACIAL_C_LipUpper']}]}
        testpack=dict(hzoi,nodes=[node],extensions=[])
        compiled=compile_packs([testpack])
        self.assertEqual(len(compiled['nodes'][node['id']]['sfx']),3)
        self.assertEqual(compiled['nodes'][node['id']]['sfx']['second']['owner'],'helper')
        self.assertEqual(before[1],self.packs[1])
        self.assertEqual([v['scene_speed']for v in result['sound_sets']['hzoi.kutyu']['variants']],[.5,1,1.5,2])

    def test_invalid_sound_declarations_and_libraries_rejected(self):
        from sound_data import emitter,sound_sets
        original=compile_packs(self.packs)['nodes']['hzoi.standing_hand_job']['sfx']['contact']
        roles={'male':{'body':'male'},'female':{'body':'female'}}
        bad=[{'mode':'event'},{'owner':'missing'},{'owner':[]},{'sound_set':'script()'},{'source':[]},
             {'volume':-1},{'gap':float('nan')},{'max_voices':True},{'avoid_repeat':'yes'},
             {'callback':'run'},{'distance':{'from':original['source'][0],'to':original['source'][1],'min_delta_cm':0}},
             {'source':[dict(original['source'][0],participant=[])]}]
        for change in bad:
            with self.subTest(change=change),self.assertRaises(ValueError):emitter(dict(original,**change),roles)
        for spec in [{}, {'default':{'clips':[]}}, {'default':{'clips':['run()']}},
                     {'variants':[{'scene_speed':1.33,'clips':['/Test/S.S']}]},
                     {'default':{'clips':['/Test/S.S'],'pitch_reference':0}},
                     {'variants':[{'scene_speed':1,'clips':['/Test/S.S']}]*2}]:
            with self.subTest(spec=spec),self.assertRaises(ValueError):sound_sets({'test.sound':spec},'test')
        packs=copy.deepcopy(self.packs)
        next(p for p in packs if p['id']=='hzoi')['sound_sets'].pop('hzoi.kutyu')
        with self.assertRaises(ValueError):compile_packs(packs)
        packs=copy.deepcopy(self.packs)
        next(p for p in packs if p['id']=='hzoi')['sfx_extensions']=[]
        with self.assertRaises(ValueError):compile_packs(packs)
        collision=[{'schema_version':3,'id':pack,'nodes':[],'extensions':[],
                    'sound_sets':{'test.child.sound':{'default':{'clips':['/Test/S.S']}}}}
                   for pack in ['test','test.child']]
        with self.assertRaises(ValueError):compile_packs(collision)

    def test_sound_library_changes_digest_without_mutating_authored_data(self):
        before=copy.deepcopy(self.packs);first=compile_packs(self.packs)
        self.assertEqual(before,self.packs)
        hzoi=next(p for p in self.packs if p['id']=='hzoi')
        hzoi['sound_sets']['hzoi.kiss']['default']['clips'].pop()
        self.assertNotEqual(first['digest'],compile_packs(self.packs)['digest'])


from scene_metadata import validate_scene

class AuthoredMetadataTests(unittest.TestCase):
 def setUp(self):
  from scene_metadata import dictionaries,builtin_documents
  self.registry=dictionaries(builtin_documents())
 def test_current_scene_contact_and_activity_annotations(self):
  h=ROOT/'packs/hzoi/scenes'
  def read(name):return validate_scene(json.loads((h/name).read_text(encoding='utf-8')),self.registry)
  def tuples(node):return {(a['type'],a['actor'],a['target'],a['performer'])for a in node['actions']}
  idle=read('01_standing_idle.json');core=json.loads((FRAMEWORK/'packs/scenezoi/scenes/standing_idle.json').read_text(encoding='utf-8'))
  for key in ['tags','participant_tags','actions']:self.assertEqual(core[key],json.loads((h/'01_standing_idle.json').read_text(encoding='utf-8'))[key])
  self.assertIn('hand_on_partner_chest',idle['participant_tags']['female'])
  for name in ['zz_bed_single_idle.json','zz_bed_queen_idle.json']:
   bed=validate_scene(json.loads((FRAMEWORK/'packs/scenezoi/scenes'/name).read_text(encoding='utf-8')),self.registry)
   self.assertEqual(bed['content_rating'],'GENERAL');self.assertNotIn('eye_contact',bed['tags'])
   self.assertIn('looking_up',bed['participant_tags']['male']);self.assertIn('looking_at_own_hand',bed['participant_tags']['female'])
   self.assertIn(('holding_waist','male','female','male'),tuples(bed))
  hand=read('02_standing_hand_job.json');self.assertIn('intimate',hand['tags']);self.assertIn('eager',hand['participant_tags']['female'])
  rear=read('04_standing_rear.json');self.assertIn('bent_over',rear['participant_tags']['female']);self.assertIn('behind_partner',rear['participant_tags']['male'])
  self.assertIn(('holding_wrist','male','female','male'),tuples(rear))
 def test_hand_contacts_resolve_with_the_authored_roles(self):
  pack=load_pack(ROOT/'packs/hzoi.json')
  m,f='male','female'
  expected={
   'standing_idle':[('chest',f,m),('waist',f,m),('waist',m,f)],
   'standing_hand_job':[('waist',f,m),('waist',m,f)],
   'male_standing_female_kneeling_fellatio':[('thigh',m,m)],
   'standing_rear':[('waist',m,f),('wrist',m,f)],
   'shower_idle':[('waist',m,f),('chest',f,m)],
   'shower_handjob':[],
   'shower_fellatio':[],
   'shower_rear':[('chest',m,f)],
   'sofa_idle':[('thigh',f,f)],
   'sofa_handjob':[('waist',m,f)],
   'sofa_fellatio':[('head',m,f),('testicles',f,m)],
   'sofa_rear':[('belly',m,f),('thigh',m,f),('hand',f,m)],
  }
  for size in ('single','queen'):
   for pose,holds in {
    'idle':[('waist',m,f),('chest',f,m)],
    'fellatio':[('thigh',f,m)],
    'lying_rubbing_clitoris':[('shoulder',m,f)],
    'spooning_sex':[('belly',m,f)],
    'rear_sex':[('waist',m,f)],
    'rear_sex_lowered_torso':[('waist',m,f)],
    'rear_sex_pulling_arms':[('wrist',m,f)],
    'aal_frontal':[('belly',m,f)],
    'aal_prone_sex':[('waist',m,f)],
    'aal_rear_sex_squatting':[('shoulder',m,f),('back',m,f)],
   }.items():expected['bed_'+size+'_'+pose]=holds
  scenes={node['id']:node for node in pack['nodes']}
  for name,holds in expected.items():
   with self.subTest(scene=name),self.assertNoLogs('scene_metadata',level='WARNING'):
    node=validate_scene(scenes['hzoi.'+name],self.registry)
    actual=[(a['type'],a['actor'],a['target'],a['performer']) for a in node['actions'] if a['type'].startswith('holding_')]
    self.assertCountEqual(actual,[('holding_'+region,actor,target,actor) for region,actor,target in holds])
    self.assertEqual(node['content_rating'],'GENERAL' if name.endswith('_idle') else 'EXPLICIT')
  self.assertEqual([a['type'] for a in scenes['hzoi.male_standing_female_kneeling_fellatio']['actions']],['fellatio','holding_thigh'])
  for name in ['fellatio','spanking','gesture']:self.assertNotIn(name,self.registry['tag_names'])
  self.assertIn('fellatio',self.registry['actions']);self.assertIn('spanking',self.registry['actions'])

if __name__ == '__main__': unittest.main()
