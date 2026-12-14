"""Initialize pdb with a persistent command history."""

import atexit
import os
import readline


def _pdbrc_init():
    # Save history across sessions
    histfile = os.path.join(os.environ['HOME'], ".pdb-pyhist")
    try:
        readline.read_history_file(histfile)
    except OSError:
        pass
    atexit.register(readline.write_history_file, histfile)
    readline.set_history_length(500)


_pdbrc_init()
del _pdbrc_init
