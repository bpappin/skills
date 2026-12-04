#!/usr/bin/env python3
"""Regression test: links between articles work in the repo and in YouTrack.

The bug this covers: yt-sync.sh pushed relative file paths, and YouTrack
resolves a relative link against the site root, so every link between two
articles opened nothing. The sync now stores articles/<ID> in YouTrack and a
relative path on disk.

Translating means moving files and settling new names before content is
pushed, and creating articles one at a time. The second half of this test
fails each such request in turn: a retry must not create a second article,
misplace a document or lose a link.

A section moved in YouTrack takes with it whatever the sync does not track in
its directory: a document not yet synced must not be left behind to have a
second section created for it.

Runs the real script against a stand-in API on localhost - no credentials, no
network, nothing touched outside a temp directory.

Usage: sync-links.py [path/to/yt-sync.sh]
Exit: 0 all cases pass, 1 a case failed.
"""
import copy
import importlib.util
import os
import re
import subprocess
import sys
import tempfile
import threading
from http.server import HTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
SYNC = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 \
    else HERE.parent.parent.parent / 'skills/docs/project-docs/scripts/yt-sync.sh'
if not SYNC.is_file():
    sys.exit(f'not found: {SYNC}')

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('fake_youtrack', HERE / 'fake-youtrack.py')
fake = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fake)


class Handler(fake.H):
    """The shared stand-in, plus an attachment and updates that can be failed."""
    fail_at = None      # 1-based: this article update, and any after it, fails
    updates = 0
    fail_create_at = None   # the same, for article creations
    creates = 0

    def do_GET(self):
        if self.path.split('?')[0].endswith('/attachments'):
            return self._send([{'name': 'flow.png', 'url': '/flow.png'}, {'name': 'plot.png'}])
        if self.path == '/flow.png':
            return self._send({'image': True})
        return super().do_GET()

    def do_POST(self):
        if self.path.startswith('/api/articles/'):
            Handler.updates += 1
            if Handler.fail_at and Handler.updates >= Handler.fail_at:
                self._read()
                return self._send({}, 500)
        elif self.path.startswith('/api/articles'):
            Handler.creates += 1
            if Handler.fail_create_at and Handler.creates >= Handler.fail_create_at:
                self._read()
                return self._send({}, 500)
        return super().do_POST()


server = HTTPServer(('127.0.0.1', 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
URL = f'http://127.0.0.1:{server.server_port}'
TMP = tempfile.TemporaryDirectory()
failed = 0

FIRST = 'research/PROJ-A-2_first.md'
SECOND = 'research/PROJ-A-3_second.md'


def check(name, condition, detail=''):
    global failed
    if condition:
        print(f'  ok: {name}')
    else:
        failed += 1
        print(f'  FAIL: {name}')
        for line in str(detail).splitlines():
            print(f'    {line}')


class Checkout:
    def __init__(self):
        self.root = Path(tempfile.mkdtemp(dir=TMP.name))
        self.kb = self.root / 'docs/knowledge'
        self.kb.mkdir(parents=True)
        (self.root / 'docs/design').mkdir()
        self.code = 0

    def sync(self, *args):
        # A clean environment: no connection file can be found or read.
        env = {'PATH': os.environ['PATH'], 'HOME': str(self.root), 'LANG': 'en_US.UTF-8',
               'YOUTRACK_URL': URL, 'YOUTRACK_TOKEN': 'fake'}
        done = subprocess.run(['bash', str(SYNC), '--project', 'PROJ', *args],
                              cwd=self.root, env=env, capture_output=True, text=True)
        self.code = done.returncode
        return done.stdout + done.stderr

    def write(self, path, text):
        target = self.kb / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding='utf-8')

    def read(self, path):
        target = self.kb / path
        return target.read_text(encoding='utf-8') if target.exists() else ''

    def edit(self, path, old, new):
        self.write(path, self.read(path).replace(old, new))

    def files(self):
        return {str(f.relative_to(self.kb)): f.read_bytes() for f in self.kb.rglob('*') if f.is_file()}

    def settles(self):
        out = self.sync()
        check('the next sync has nothing to do', 'nothing to do' in out, out)


def article(number):
    return next(a for a in fake.ARTS.values() if a['idReadable'] == f'PROJ-A-{number}')


def body(number):
    return article(number)['content']


def unsynced():
    """A checkout with an existing sync state and three new, linked documents."""
    fake.ARTS.clear()
    fake.SEQ[0] = 0
    Handler.fail_at = Handler.fail_create_at = None
    work = Checkout()
    work.sync()
    work.write('research/README.md', '# Research\n\n- [First](1-first.md)\n')
    work.write('research/1-first.md',
               '# First\n\nSee [Second](2-second.md#why), [records](../../design/) and `[x](2-second.md)`.\n\n'
               '```md\n[y](2-second.md)\n```\n')
    work.write('research/2-second.md',
               '# Second\n\nBack to [`first`](1-first.md "title") and [the section](README.md).\n\n'
               '![Flow](flow.png)\n\nLast line.\n')
    work.write('research/flow.png', 'image')
    return work


def synced():
    work = unsynced()
    work.sync()
    work.sync()
    return work


def reparent():
    fake.ARTS['1-9'] = {'id': '1-9', 'idReadable': 'PROJ-A-9', 'summary': 'Product Development',
                        'content': 'Root.', 'parentArticle': None, 'project': {'shortName': 'PROJ'}}
    article(1)['parentArticle'] = {'id': '1-9'}


print('case: new documents that link to each other')
w = unsynced()
out = w.sync()
check('the sync succeeds', w.code == 0, out)
check('a section links by ID', '](articles/PROJ-A-2)' in body(1), body(1))
check('a fragment is kept', '](articles/PROJ-A-3#why)' in body(2), body(2))
check('a title and code link text are kept', '[`first`](articles/PROJ-A-2 "title")' in body(3), body(3))
check('a link to a section is translated', '](articles/PROJ-A-1)' in body(3), body(3))
check('code is left as written', '`[x](' in body(2) and '\n[y](2-second.md)\n' in body(2), body(2))
check('a repo-only link is left as written', '](../../design/)' in body(2), body(2))
check('files link by the renamed paths',
      '](PROJ-A-3_second.md#why)' in w.read(FIRST) and 'articles/' not in w.read(FIRST), w.read(FIRST))
w.settles()

print('case: a local edit')
w = synced()
w.edit(SECOND, 'Last line.', 'See [first](PROJ-A-2_first.md).')
out = w.sync()
check('the link is pushed as an ID', '[first](articles/PROJ-A-2)' in body(3), out)
w.settles()

print('case: an edit in YouTrack')
w = synced()
article(3)['content'] += (f'\nA [a](articles/PROJ-A-2/First) B [b]({URL}/projects/PROJ/articles/PROJ-A-1/Research#top)'
                          ' C [c](/articles/PROJ-A-2) D [d](articles/OTHER-A-9)')
out = w.sync()
text = w.read(SECOND)
check('every address form pulls as a path',
      all(x in text for x in ('[a](PROJ-A-2_first.md)', '[b](README.md#top)', '[c](PROJ-A-2_first.md)')), text)
check("another project's link is left alone", '[d](articles/OTHER-A-9)' in text, text)
check('no instance URL reaches the file', URL not in text, text)
w.settles()

print('case: edits on both sides')
w = synced()
w.edit(SECOND, 'Last line.', 'Last line, edited locally.')
article(3)['content'] = 'Opening [f](articles/PROJ-A-2).\n\n' + body(3)
out = w.sync()
check('they merge cleanly', w.code == 0 and 'Merged' in out, out)
check('each side keeps its link form',
      '[f](PROJ-A-2_first.md)' in w.read(SECOND) and '[f](articles/PROJ-A-2)' in body(3), body(3))
w.settles()

print('case: a conflict')
w = synced()
w.edit(SECOND, 'Last line.', 'Local.')
article(3)['content'] = body(3).replace('Last line.', 'Remote.')
stored = body(3)
out = w.sync()
check('it is not pushed', w.code == 2 and body(3) == stored, out)
w.write(SECOND, re.sub(r'<<<<<<<.*?>>>>>>>[^\n]*', 'Resolved.', w.read(SECOND), flags=re.S))
w.sync()
check('the resolution is pushed with IDs', 'Resolved.' in body(3) and '](articles/PROJ-A-2 ' in body(3), body(3))
w.settles()

print('case: a section moved in YouTrack')
w = synced()
reparent()
before = (w.files(), copy.deepcopy(fake.ARTS))
out = w.sync('--dry-run')
check('a dry run changes nothing', before == (w.files(), fake.ARTS), out)
section, second = body(1), body(3)
out = w.sync()
moved = 'product-development/'
check('links between articles are no edit', body(1) == section and body(3) == second, out)
check('a repo-only link follows, with its slash', '](../../../design/)' in w.read(moved + FIRST), out)
check('that link is pushed', '](../../../design/)' in body(2), out)
check('an image stays a filename',
      '](flow.png)' in w.read(moved + SECOND) and (w.kb / moved / 'research/flow.png').exists(), out)
w.settles()

print('case: an article renamed in YouTrack during a local edit')
w = synced()
w.edit(SECOND, 'Last line.', 'Edited.')
article(2)['summary'] = 'Renamed'
out = w.sync()
check('paths follow the new name', 'PROJ-A-2_renamed.md' in w.read(SECOND), out)
check('the edit is kept', 'Edited.' in body(3) and '](articles/PROJ-A-2 ' in body(3), out)
w.settles()

print('case: a linked article deleted in YouTrack')
w = synced()
del fake.ARTS[article(2)['id']]
out = w.sync()
check('no crash and no conflict', w.code == 0, out)
w.sync()
w.settles()

for label, move, where in (('renamed', lambda: article(1).update(summary='Studies'), 'studies/'),
                           ('re-parented', reparent, 'product-development/research/')):
    print(f'case: a new document in a section {label} in YouTrack')
    w = synced()
    w.write('research/3-third.md',
            '# Third\n\nAfter [Second](PROJ-A-3_second.md), see [records](../../design/) and ![Plot](plot.png).\n')
    w.write('research/plot.png', 'image')
    w.write('research/drafts/notes.txt', 'kept beside the documents')
    w.edit('research/README.md', '- [First]', '- [Third](3-third.md)\n- [First]')
    move()
    count = len(fake.ARTS)
    before = (w.files(), copy.deepcopy(fake.ARTS))
    out = w.sync('--dry-run')
    check('a dry run changes nothing', before == (w.files(), fake.ARTS), out)
    check('a dry run reports the follow and the new article',
          f'research/3-third.md -> docs/knowledge/{where}3-third.md' in out
          and f'{where}3-third.md -> article "Third"' in out, out)
    out = w.sync()
    made = [a for a in fake.ARTS.values() if a['summary'] == 'Third']
    check('exactly one article is created', len(fake.ARTS) - count == 1 and len(made) == 1, out)
    check('it belongs to the moved section',
          bool(made) and (made[0].get('parentArticle') or {}).get('id') == article(1)['id'], out)
    files = sorted(p for p in w.files() if not p.startswith('.yt-sync'))
    check('the document and the files beside it followed the section',
          all(where + name in files for name in ('PROJ-A-4_third.md', 'plot.png', 'flow.png', 'drafts/notes.txt')),
          '\n'.join(files))
    check('nothing is left in the old directory', not any(p.startswith('research/') for p in files), '\n'.join(files))
    up = '../' * (where.count('/') + 1)
    check('its links are stored by ID, and a repo-only link follows',
          '](articles/PROJ-A-3)' in body(4) and f']({up}design/)' in body(4), body(4))
    check('its file links by path', '](PROJ-A-3_second.md)' in w.read(where + 'PROJ-A-4_third.md'),
          w.read(where + 'PROJ-A-4_third.md'))
    check('the section links to it by ID', '[Third](articles/PROJ-A-4)' in body(1), body(1))
    check('the section file links to it by path', '[Third](PROJ-A-4_third.md)' in w.read(where + 'README.md'),
          w.read(where + 'README.md'))
    w.settles()

print('case: a file that cannot follow its section')
w = synced()
w.write('research/3-third.md', '# Third\n\nBody.\n')
(w.kb / 'studies').mkdir()
(w.kb / 'studies/3-third.md').write_text('in the way\n', encoding='utf-8')
article(1)['summary'] = 'Studies'
count = len(fake.ARTS)
out = w.sync()
check('it is reported and left where it is',
      'left where it is' in out and w.read('research/3-third.md').startswith('# Third'), out)
check('no article and no second section is created for it',
      not any(a['summary'] in ('Third', 'Research') for a in fake.ARTS.values()), out)

print('case: --pull-only')
w = synced()
w.edit(SECOND, 'Last line.', 'Pending.')
stored = copy.deepcopy(fake.ARTS)
out = w.sync('--pull-only')
check('nothing is written to YouTrack', stored == fake.ARTS and 'pending' in out, out)

print('case: an empty checkout')
synced()
w = Checkout()
out = w.sync()
check('it pulls working paths', '](PROJ-A-3_second.md#why)' in w.read(FIRST), out)
w.settles()

for renamed in (False, True):
    print(f'case: articles pushed before links were translated (renamed since: {renamed})')
    w = synced()
    article(3)['content'] = body(3).replace('articles/PROJ-A-2', 'PROJ-A-2_first.md') \
                                   .replace('articles/PROJ-A-1', 'README.md')
    if renamed:
        article(2)['summary'] = 'Renamed'
    out = w.sync()
    check('the article is converted', '](articles/PROJ-A-2 ' in body(3) and '](articles/PROJ-A-1)' in body(3), out)
    check('the file keeps a path', 'articles/' not in w.read(SECOND), w.read(SECOND))
    w.settles()


def edit_and_move():
    w = synced()
    reparent()
    w.edit(SECOND, 'Last line.', 'Edited.')
    return w


def into_existing():
    w = synced()
    w.write('research/3-third.md', '# Third\n\nAfter [Second](PROJ-A-3_second.md), before [Fourth](4-fourth.md).\n')
    w.write('research/4-fourth.md', '# Fourth\n\nEnd.\n')
    return w


def into_renamed():
    w = into_existing()
    article(1)['summary'] = 'Studies'
    return w


def adoption():
    w = unsynced()
    fresh = Checkout()
    for path, data in w.files().items():
        if not path.startswith('.yt-sync'):
            (fresh.kb / path).parent.mkdir(parents=True, exist_ok=True)
            (fresh.kb / path).write_bytes(data)
    return fresh


for label, start in (('new documents', unsynced), ('adoption', adoption), ('an edit during a move', edit_and_move),
                     ('new documents in a moved section', into_renamed)):
    args = ('--force',) if start is adoption else ()
    w = start()
    Handler.updates = 0
    w.sync(*args)
    total = Handler.updates
    w.sync()
    expected = {a['idReadable']: a['content'] for a in fake.ARTS.values()}
    print(f'case: a failed push, {label}')
    check('there is a push to fail', total > 0)
    for n in range(1, total + 1):
        w = start()
        Handler.updates, Handler.fail_at = 0, n
        w.sync(*args)
        Handler.fail_at = None
        out = w.sync(*args)
        w.sync()
        actual = {a['idReadable']: a['content'] for a in fake.ARTS.values()}
        check(f'push {n} of {total}: a retry ends as if it never failed', actual == expected, out)
        w.settles()

def sections():
    """Sections whose folders are not yet named for their titles."""
    w = Checkout()
    fake.ARTS.clear()
    fake.SEQ[0] = 0
    w.sync()
    w.write('notes/README.md', '# Field Notes\n\n- [Deep](deep/1-one.md)\n')
    w.write('notes/plot.png', 'image')
    w.write('notes/2-two.md', '# Two\n\n![Plot](plot.png) and [section](README.md).\n')
    w.write('notes/deep/1-one.md', '# One\n\nUp to [Two](../2-two.md).\n')
    w.write('other/only.md', '# Only\n\nSee [One](../notes/deep/1-one.md).\n')
    w.write('lone.md', '# Lone\n\nAt the top.\n')
    return w


def alongside_pull():
    w = into_existing()
    fake.ARTS['1-20'] = {'id': '1-20', 'idReadable': 'PROJ-A-20', 'summary': 'From the browser',
                         'content': 'Written there.', 'parentArticle': {'id': article(1)['id']},
                         'project': {'shortName': 'PROJ'}}
    return w


def outcome(work):
    titles = {i: a['summary'] for i, a in fake.ARTS.items()}
    return (sorted((a['idReadable'], a['summary'], a['content'],
                    titles.get((a.get('parentArticle') or {}).get('id')) or '') for a in fake.ARTS.values()),
            {p: d for p, d in work.files().items() if not p.startswith('.yt-sync')})


def settle(work):
    for _ in range(4):
        if 'nothing to do' in work.sync():
            return


for label, start in (('new documents', unsynced), ('adoption', adoption), ('unsettled sections', sections),
                     ('an existing section', into_existing), ('beside an article pulled', alongside_pull),
                     ('a section renamed in YouTrack', into_renamed)):
    args = ('--force',) if start is adoption else ()
    w = start()
    Handler.creates = 0
    w.sync(*args)
    total = Handler.creates
    settle(w)
    expected = outcome(w)
    print(f'case: a failed creation, {label}')
    check('there is a creation to fail', total > 0)
    for n in range(1, total + 1):
        for attempts in (1, 2):
            w = start()
            Handler.creates, Handler.fail_create_at = 0, n
            for _ in range(attempts):
                w.sync(*args)
            Handler.fail_create_at = None
            out = w.sync(*args)
            settle(w)
            check(f'creation {n} of {total}, failed {attempts}x: a retry ends as if it never failed',
                  outcome(w) == expected, out)
            w.settles()
            state = w.read('.yt-sync/state.json')
            check('nothing is left marked as settling', '"settling"' not in state, state)

print('case: a section renamed in YouTrack between a failed creation and its retry')
w = into_existing()
w.sync()
article(1)['summary'] = 'Studies'
settle(w)
expected = outcome(w)
w = into_existing()
Handler.creates, Handler.fail_create_at = 0, 2
w.sync()
Handler.fail_create_at = None
article(1)['summary'] = 'Studies'
out = w.sync()
settle(w)
check('the retry ends as if it never failed', outcome(w) == expected, out)
w.settles()
check('nothing is left marked as settling', '"settling"' not in w.read('.yt-sync/state.json'))

server.shutdown()
TMP.cleanup()
print()
print(f'FAIL ({failed})' if failed else 'PASS')
sys.exit(1 if failed else 0)
