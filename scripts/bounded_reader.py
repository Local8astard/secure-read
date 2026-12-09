"""Linux-only static observer. CLI output is structural, never source text."""
from contextlib import contextmanager, ExitStack
import json
import os
import stat
import sys
import unicodedata

LIMIT = 32768


class Refused(Exception):
    pass


def require(condition):
    if not condition:
        raise Refused


def parts(path):
    require(path.startswith('/') and len(os.fsencode(path)) <= 4096)
    names = path[1:].split('/')
    require(len(names) <= 64 and all(n not in ('', '.', '..') for n in names))
    return names


@contextmanager
def pinned(path, directory=False):
    names = parts(path)
    flags = os.O_PATH | os.O_NOFOLLOW
    with ExitStack() as stack:
        fd = os.open('/', flags | os.O_DIRECTORY)
        stack.callback(os.close, fd)
        for i, name in enumerate(names):
            intermediate = directory or i + 1 < len(names)
            fd = os.open(name, flags | (os.O_DIRECTORY if intermediate else 0), dir_fd=fd)
            stack.callback(os.close, fd)
        yield fd


def stamp(s):
    return (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_ctime_ns, s.st_mtime_ns)


def snapshot(path):
    with pinned(path) as pin:
        before = os.fstat(pin)
        require(stat.S_ISREG(before.st_mode) and before.st_size <= LIMIT)
        # Trusted Linux procfs reopens the pinned inode, not an input pathname.
        fd = os.open('/proc/self/fd/' + str(pin), os.O_RDONLY | os.O_NONBLOCK | os.O_NOCTTY)
        try:
            require(stamp(os.fstat(fd)) == stamp(before))
            raw = bytearray()
            while len(raw) <= before.st_size:
                chunk = os.read(fd, min(8192, before.st_size + 1 - len(raw)))
                if not chunk:
                    break
                raw.extend(chunk)
            require(len(raw) == before.st_size)
            with pinned(path) as again:
                require(stamp(os.fstat(again)) == stamp(before) == stamp(os.fstat(fd)))
        finally:
            os.close(fd)
    text = raw.decode('utf-8', 'strict')
    require(all(c in '\t\r\n' or unicodedata.category(c) != 'Cc' for c in text))
    return text


def inspect(path):
    from html.parser import HTMLParser

    html = path.lower().endswith(('.htm', '.html'))
    require(html or path.lower().endswith('.txt'))
    text = snapshot(path)
    observations = {}

    def note(kind, line):
        entry = observations.setdefault(kind, {'first_line': line, 'count': 0})
        entry['count'] += 1

    class Regions(HTMLParser):
        def handle_comment(self, data):
            note('comment', self.getpos()[0])

        def handle_starttag(self, tag, attrs):
            line = self.getpos()[0]
            if tag in ('template', 'script', 'style'):
                note(tag, line)
            for key, value in attrs:
                if key in ('hidden', 'title', 'alt', 'aria-label'):
                    note(key, line)
                elif key == 'aria-hidden' and (value or '').lower() == 'true':
                    note('aria-hidden', line)

    for line, segment in enumerate(text.split('\n'), 1):
        for c in segment:
            if unicodedata.category(c) == 'Cf':
                note('format_control', line)
    if html:
        parser = Regions(convert_charrefs=False)
        try:
            parser.feed(text)
            parser.close()
        except (ValueError, AssertionError) as err:
            raise Refused from err
    return {'status': 'inspected', 'view': 'html' if html else 'text', 'observations': observations}


def inventory(path):
    slots = {}
    with pinned(path, directory=True) as root:
        initial = stamp(os.fstat(root))
        for name, label in (('hooks', 'hook_directory'), ('SKILL.md', 'skill_descriptor'),
                            ('package.json', 'package_descriptor')):
            try:
                mode = os.stat(name, dir_fd=root, follow_symlinks=False).st_mode
            except FileNotFoundError:
                slots[label] = 'absent'
            else:
                slots[label] = {stat.S_IFDIR: 'directory', stat.S_IFREG: 'regular',
                                stat.S_IFLNK: 'symlink'}.get(stat.S_IFMT(mode), 'other')
        with pinned(path, directory=True) as again:
            require(stamp(os.fstat(again)) == initial == stamp(os.fstat(root)))
    return {'status': 'inventoried', 'slots': slots}


def main(args):
    try:
        require(sys.platform == 'linux' and len(args) == 2 and args[0] in ('read', 'inventory'))
        result = (inspect if args[0] == 'read' else inventory)(args[1])
    except (Refused, OSError, ValueError):
        print('{"status":"unassessed"}')
        return 2
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
