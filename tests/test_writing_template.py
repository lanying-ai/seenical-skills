import contextlib
import io
import json
import posixpath
import re
import runpy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlparse


TEMPLATE = Path(__file__).resolve().parents[1] / "templates/writing"


# Match Connector's template link rules without requiring its checkout.
def _writing_markdown_links(name, content):
    # Navigation examples inside code blocks and inline code are not package links.
    fence = ''
    for line in content.splitlines():
        if line.startswith(('    ', '\t')):
            continue
        line = line.lstrip(' ')
        if fence:
            # A closing fence uses the same marker, at least as many times.
            if line.startswith(fence) and not line.rstrip().strip(fence[0]):
                fence = ''
            continue
        opening = re.match(r'`{3,}|~{3,}', line)
        if opening and not (line.startswith('`') and '`' in line[opening.end():]):
            fence = opening.group()
            continue
        prose = re.sub(r'(`+)[^`]+\1', '', line)
        for target in re.findall(r'\]\(([^)]+)\)', prose):
            link = urlparse(target)
            if not link.scheme and not link.netloc and link.path:
                yield posixpath.normpath(posixpath.join(posixpath.dirname(name), link.path))


class WritingTemplateTest(unittest.TestCase):
    def test_product_workspace_limits_files_to_selected_agent(self):
        script = runpy.run_path(str(TEMPLATE / 'scripts/prepare-materials.py'))
        config = dict(skill_id='writing-5', seenical_session_id='triage', chatbot_id='bot')
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            def put(path, value):
                target = root / path
                target.parent.mkdir(exist_ok=True, parents=True)
                target.write_text(json.dumps(value), encoding='utf-8')
            put('seenical-workspace.json', dict(schema_version=2, workspace_id='test', modules=dict(
                materials=dict(path='materials', catalog='catalog.json',
                               partitions={'writing-5': 'writing-5/manifest.json'}))))
            put('materials/writing-5/manifest.json', dict(config, schema_version=3, workspace_id='test',
                source='github', directories=[dict(path='conversation', read_only=False)]))
            put('materials/catalog.json', dict(schema_version=1, workspace_id='test',
                sessions=[dict(config, state='synced')],
                agents=[dict(chatbot_id='bot', accessible_session_ids=['triage'], knowledge_base_ids=['11'])],
                knowledge_bases=[dict(embedding_uuid=uid, state='synced') for uid in ('11', '12')]))
            put('materials/writing-5/conversation/a/notes.md', 'notes')
            put('materials/knowledge-bases/11/a/prices.md', 'allowed')
            put('materials/knowledge-bases/12/b/other.md', 'unrelated')
            output = io.StringIO()
            with contextlib.redirect_stdout(output):
                script['prepare_github'](config, root)
            self.assertIn('notes.md', output.getvalue())
            self.assertIn('prices.md', output.getvalue())
            self.assertNotIn('other.md', output.getvalue())
            with self.assertRaises(script['PreparationError']):
                script['prepare_github'](dict(config, chatbot_id='other'), root)

            catalog = json.loads((root / 'materials/catalog.json').read_text())
            catalog['file_sources'] = {'knowledge-bases/11/a/prices.md':dict(source_id='feed',window_start=10,window_end=20)}
            catalog['agents'][0]['accessible_session_ids'].append('shared')
            catalog['sessions'].append(dict(chatbot_id='other',seenical_session_id='shared',skill_id='writing-6',state='synced'))
            put('materials/catalog.json',catalog)
            metadata = json.loads((root/'seenical-workspace.json').read_text())
            metadata['modules']['materials']['partitions']['writing-6']='writing-6/manifest.json'
            put('seenical-workspace.json',metadata)
            put('materials/writing-6/manifest.json',dict(schema_version=3,workspace_id='test',source='github',
                skill_id='writing-6',seenical_session_id='shared',directories=[dict(path='conversation',read_only=False)]))
            put('materials/writing-6/conversation/b/group.md','shared')
            def read(**opts):
                buf = io.StringIO()
                with contextlib.redirect_stdout(buf):
                    script['prepare_github'](config,root,**opts)
                return buf.getvalue()
            self.assertNotIn('group.md',read())
            self.assertIn('Reference (read-only):', read(session='shared'))
            self.assertNotIn('notes.md',read(session='shared'))
            self.assertIn('prices.md', read(source='feed',since=15,until=30))
            self.assertNotIn('notes.md',read(source='feed'))
            self.assertNotIn('12',read(list_sources=True))
            with self.assertRaises(script['PreparationError']):
                read(since=20)
            catalog['file_sources']['knowledge-bases/11/a/prices.md']['window_start'] = 20
            put('materials/catalog.json',catalog)
            self.assertIn('prices.md', read(since=20,until=21))
            with self.assertRaises(script['PreparationError']):
                read(until=20)
            catalog['agents'][0].update(accessible_session_ids=[],library_only_skills={'writing-5':'triage'})
            put('materials/catalog.json',catalog)
            self.assertNotIn('notes.md',read())
            self.assertIn('prices.md',read())
            with self.assertRaises(script['PreparationError']):
                read(session='shared')

    def test_site_lookup_uses_packaged_app_without_accessing_materials(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "references").mkdir()
            (root / "references/material-source.json").write_text(json.dumps({
                "source": "seenical", "app_id": "app", "api_base": "https://example.invalid"
            }))
            script = TEMPLATE / "scripts/prepare-materials.py"
            helpers = runpy.run_path(str(script))
            main = helpers["main"]
            main.__globals__["__file__"] = str(root / "scripts" / script.name)
            site = {"site_id": "1", "name": "海外知识库", "published_release": "v2",
                    "github_url": "https://github.com/test/site"}
            raw = dict(site, github_token="private", site_cdn_token="private",
                       site_url="https://example.invalid/?token=private")
            stdout = io.StringIO()
            with patch.dict("os.environ", {"SEENICAL_ADMIN_TOKEN": "test"}, clear=True), \
                    patch.object(sys, "argv", [script.name, "--list-sites"]), \
                    patch("urllib.request.build_opener") as opener, contextlib.redirect_stdout(stdout):
                request = opener.return_value.open
                request.return_value.__enter__.return_value.read.return_value = json.dumps({
                    "code": 200, "data": {"list": [raw]}
                }).encode()
                self.assertEqual(0, main())
                self.assertEqual([site], json.loads(stdout.getvalue()))
                self.assertEqual(1, request.call_count)
                sent = request.call_args[0][0]
                self.assertEqual("https://example.invalid/app/grow_ai/get_site_list", sent.full_url)
                self.assertEqual("GET", sent.get_method())
                self.assertEqual("app", sent.get_header("App_id"))
                with patch.dict("os.environ", {"SEENICAL_APP_ID": "other"}):
                    with self.assertRaisesRegex(helpers["PreparationError"], "does not match"):
                        main()
                self.assertEqual(1, request.call_count)

    def test_site_authentication_is_distinct_from_permission_and_network_errors(self):
        helpers = runpy.run_path(str(TEMPLATE / "scripts/prepare-materials.py"))
        with patch("urllib.request.build_opener") as opener:
            api = helpers["Api"]("https://example.invalid", "test-secret", "app")
            request = opener.return_value.open
            for code in (1000, 1001):
                request.return_value.__enter__.return_value.read.return_value = json.dumps({
                    "code": code, "message": "test-secret"
                }).encode()
                with self.assertRaises(helpers["PreparationError"]) as error:
                    api.list_sites()
                self.assertEqual(isinstance(error.exception, helpers["AuthenticationError"]), code == 1000)
                self.assertNotIn("test-secret", str(error.exception))
            request.side_effect = TimeoutError()
            with self.assertRaises(TimeoutError):
                api.list_sites()

    def test_entry_links_exist_after_packaging(self):
        entry = (TEMPLATE / "SKILL.md.template").read_text()
        self.assertEqual({"skill_id", "description", "skill_name"}, set(re.findall(r"{{(.*?)}}", entry)))
        self.assertFalse((TEMPLATE / "SKILL.md").exists())
        packaged = {"SKILL.md", "README.md", "references/writing-config.json",
                    "references/output-config.json", "references/material-source.json"}
        packaged.update(p.relative_to(TEMPLATE).as_posix() for p in (TEMPLATE / "references").glob("*.md"))
        packaged.update(p.relative_to(TEMPLATE).as_posix() for p in (TEMPLATE / "scripts").glob("*.py"))
        for target in _writing_markdown_links("SKILL.md", entry):
            self.assertIn(target, packaged)
        for name in packaged:
            if name.startswith("references/") and name.endswith(".md"):
                for target in _writing_markdown_links(name, (TEMPLATE / name).read_text()):
                    self.assertIn(target, packaged, f"{name} -> {target}")

    def test_markdown_examples_do_not_hide_real_links(self):
        text = (
            "[external](https://example.org/) [here](#here) `[article](wiki/product.md)`\n"
            "```md\n[example](example.md)\n````\n[broken](typo.md)\n```md\ntext\n```\n"
            "~~~~md\n~~~\n[example](example.md)\n~~~~~\n\n    [example](example.md)\n\n"
            "[guide](./publishing.md#sources) [entry](../SKILL.md)")
        self.assertEqual(list(_writing_markdown_links("references/writing.md", text)),
                         ["references/typo.md", "references/publishing.md", "SKILL.md"])
