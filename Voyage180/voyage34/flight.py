"""B34 owns the selected B orbit. Earlier shots and the fleet keep B33's tracks."""

from voyage33.flight import *
from angle33.flight import orbit, options


def cam(t):
    return orbit(t, options["B"])
