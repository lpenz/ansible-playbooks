#!/usr/bin/env python3
# pyright: reportAttributeAccessIssue=false
"""Log or save clipboard contents when they change."""

# gi is a runtime dependency that is not available to static checkers.
# pylint: disable=import-error,consider-using-with,wrong-import-position

import getopt
import logging
import re
import sys
import syslog

import gi  # type: ignore[import-not-found]

gi.require_version('Gtk', '3.0')
from gi.repository import (  # type: ignore[import-not-found]  # noqa: E402
    Gdk,
    GObject,
    Gtk,
)

USAGE = '\n'.join([
    f'Usage: {sys.argv[0]} [-h] [-l] [-f <file>] [-o <file>]',
    '  Puts clipboard in file or log when it changes.',
    '  -l, --log           Output to syslog, USER NOTICE.',
    '  -m, --max <columns> Max number of chars to diplay per clipboard',
    '  -f <file>, --file   Logs to file.',
    '  -o <file>, --output Output to file.',
    '  -b, --bare          No decoration on info.',
    '  -c, --clipboard     Only clipboard.',
    '  -p, --primary       Only primary clipboard.',
    '  -s, --secondary     Only secondary clipboard.',
])

LOG = logging.getLogger(__name__)


def usage():
    """Print the usage message."""
    print(USAGE)


class Clipboard:
    """Watch one X clipboard selection and report its changes."""

    # pylint: disable=too-many-instance-attributes
    def clipboard_text_received(self, _clipboard, text):
        """Handle text received from the clipboard."""
        if not text:
            return
        text = ' '.join(text.split('\n')).strip()
        text = re.sub(r'\s+', ' ', text)
        text = text[0:self.maxlen]
        if text != self.last:
            if self.log:
                if self.bare:
                    syslog.syslog(syslog.LOG_NOTICE | syslog.LOG_USER, text)
                else:
                    syslog.syslog(syslog.LOG_NOTICE | syslog.LOG_USER,
                                  self.name + ' [' + text + ']')
            if self.fname:
                if self.bare:
                    LOG.info('%s', text)
                else:
                    LOG.info('%s [%s]', self.name, text)
            if self.fdout:
                if self.bare:
                    self.fdout.write(text + '\n')
                else:
                    self.fdout.write(self.name + ': ' + text + '\n')
                self.fdout.flush()
            self.last = text

    def fetch_clipboard_info(self):
        """Request the clipboard contents, keeping the timeout running."""
        self.clipboard.request_text(self.clipboard_text_received)
        return True

    # pylint: disable=too-many-arguments,too-many-positional-arguments
    def __init__(self, selection, name, log, fname, fdout, bare, maxlen):
        self.last = ''
        self.name = name
        self.clipboard = Gtk.Clipboard.get(selection)
        self.clipboard.request_text(self.clipboard_text_received)
        self.log = log
        self.fname = fname
        self.fdout = fdout
        self.bare = bare
        self.maxlen = maxlen
        GObject.timeout_add(1500, self.fetch_clipboard_info)


def main():
    """Parse the command line and start watching the clipboard."""
    # pylint: disable=too-many-branches
    fname = False
    log = False
    fdout = False
    chose = False
    chosec = False
    chosep = False
    choses = False
    maxlen = 500
    bare = False
    try:
        opts, _ = getopt.getopt(sys.argv[1:],
                                'hlf:o:bcpsm:',
                                ['help', 'log', 'file', 'output', 'bare',
                                 'clipboard', 'primary', 'secondary',
                                 'max'])
    except getopt.GetoptError:
        usage()
        sys.exit(2)
    for o, a in opts:
        if o in ('-h', '--help'):
            usage()
            sys.exit(0)
        if o in ('-l', '--log'):
            log = True
        if o in ('-f', '--file'):
            fname = True
            logging.basicConfig(level=logging.INFO,
                                format='%(asctime)s \
                                        %(name)s clipboard: %(message)s',
                                datefmt='%b %d %H:%M:%S',
                                filename=a,
                                filemode='a')
        if o in ('-o', '--output'):
            fdout = open(a, 'a', encoding='utf-8')  # noqa: SIM115
        if o in ('-b', '--bare'):
            bare = True
        if o in ('-c', '--clipboard'):
            chose = True
            chosec = True
        if o in ('-p', '--primary'):
            chose = True
            chosep = True
        if o in ('-s', '--secondary'):
            chose = True
            choses = True
        if o in ('-m', '--max'):
            maxlen = int(a)
    cbe = []
    if chosec or not chose:
        cbe.append(Clipboard(Gdk.SELECTION_CLIPBOARD,
                             'clipboard', log, fname, fdout, bare, maxlen))
    if chosep or not chose:
        cbe.append(Clipboard(Gdk.SELECTION_PRIMARY,
                             'primary', log, fname, fdout, bare, maxlen))
    if choses or not chose:
        cbe.append(Clipboard(Gdk.SELECTION_SECONDARY,
                             'secondary', log, fname, fdout, bare, maxlen))
    syslog.openlog('clipboard')
    Gtk.main()
    return 0


if __name__ == '__main__':
    main()
