"""
Shared pytest-bdd fixtures for NACR tests.

GameState.__init__ uses random extensively.  Rather than mocking the class,
tests call make_state() and then directly overwrite the fields they care about
before exercising the function under test.  This keeps scenarios readable and
decoupled from constructor internals.
"""
import sys
import os
import pytest

# Make the repo root importable so tests can import nacr, data, etc.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


@pytest.fixture
def state():
    """
    Minimal, deterministic GameState with 4 British ships.

    random.seed(0) is called before constructing so that positions are
    reproducible.  Individual step definitions overwrite whichever fields
    they need after receiving this fixture.
    """
    import random
    random.seed(0)
    from nacr import GameState
    return GameState(4)
