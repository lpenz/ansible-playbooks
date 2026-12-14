#!/usr/bin/env python3
"""Warn the user about something with a one-line message."""

# pylint: disable=consider-using-with

import getopt
import os
import sys

OPTIONS = {
    'daemon': False,
    'fifo': os.environ['HOME'] + '/warnd_fifo',
    'log': [],
    'time': 2,
    'size': 54,
    'wrap': 0,
}

STATE = {
    'currentlog': 0,
}

USAGE = '\n'.join([
    f'Usage: {sys.argv[0]}',
    '  Warns the user about something, one-liner.',
    ('  -f, --fifo FIFO            Create designed fifo. '
     f'Default is {OPTIONS["fifo"]}.'),
    ('  -l, --log LOG1,LOG2,...    Where to log the messages. '
     'Userfull with root-tail. Default: no log.'),
])


def usage():
    """Print the usage message."""
    print(USAGE)


def loga(lines):
    """Append a message to the current log file, if any."""
    if len(OPTIONS['log']) == 0:
        return
    log = OPTIONS['log'][STATE['currentlog']]
    hoje = os.popen("date +%b\\ %e\\ %H:%M:%S", 'r')
    line = hoje.read()[:-1] + ' ' + os.environ['USER'] + ' ' + "".join(lines)
    hoje.close()
    log.write(line + "\n")
    print(line)
    log.flush()
    STATE['currentlog'] = (STATE['currentlog'] + 1) % len(OPTIONS['log'])


def doline(lines):
    """Log the message and show it to the user."""
    loga(lines)
    os.system("xkbbell")


def main():
    """Parse the command line and wait for messages on the fifo."""
    try:
        opts, _ = getopt.getopt(
            sys.argv[1:], 'hf:l:t:s:w:', ['help', 'fifo', 'log', 'wrap'])
    except getopt.GetoptError:
        usage()
        sys.exit(2)
    for o, a in opts:
        if o in ('-h', '--help'):
            usage()
            sys.exit()
        if o in ('-f', '--fifo'):
            OPTIONS['fifo'] = a
        if o in ('-l', '--log'):
            for log in a.split(','):
                OPTIONS['log'].append(
                    open(log, 'a', encoding='utf-8'))  # noqa: SIM115

    with open(f'{os.environ["HOME"]}/.warnd.cfg', 'w',
              encoding='utf-8') as cfg:
        cfg.write(OPTIONS['fifo'] + '\n')

    os.system(f'mkfifo {OPTIONS["fifo"]} 2>/dev/null; '
              f'chmod 0660 {OPTIONS["fifo"]}')

    while True:
        lines = []
        with open(OPTIONS['fifo'], 'r', encoding='utf-8') as fifo:
            for line in fifo:
                lines.append(line.strip())
        doline(lines)


if __name__ == '__main__':
    main()
