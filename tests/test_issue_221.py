# -*- coding: utf-8 -*-

"""
    Aho-Corasick string search algorithm.

    Author    : Wojciech Muła, wojciech_mula@poczta.onet.pl
    WWW       : http://0x80.pl
    License   : public domain
"""
import sys

import ahocorasick
import pytest


# A string with an astral character is stored as UCS-4, so the iterator reads
# its buffer directly and holds a reference to it.  Any other string is copied.
# set() must keep track of which kind of input it holds, otherwise it frees or
# releases the wrong thing when the input is replaced again.

ASTRAL = "\U00022472"


def make_automaton():
    automaton = ahocorasick.Automaton()
    automaton.add_word("ab", "ab")
    automaton.add_word(ASTRAL, "astral")
    automaton.make_automaton()
    return automaton


@pytest.mark.skipif(not ahocorasick.unicode, reason="Run only with unicode build")
@pytest.mark.parametrize("method", ["iter", "iter_long"])
def test_issue221_set_copied_input_after_borrowed_input(method):
    automaton = make_automaton()
    copied = "".join(["x", "ab"])
    keep = [copied]  # an extra reference, so a wrong release is seen, not fatal

    it = getattr(automaton, method)("x" + ASTRAL)
    before = sys.getrefcount(copied)
    it.set(copied, True)
    assert list(it) == [(2, "ab")]
    del it

    assert sys.getrefcount(copied) == before
    assert keep[0] == "xab"


@pytest.mark.skipif(not ahocorasick.unicode, reason="Run only with unicode build")
@pytest.mark.parametrize("method", ["iter", "iter_long"])
def test_issue221_set_borrowed_input_after_copied_input(method):
    automaton = make_automaton()
    borrowed = "".join(["x", ASTRAL])
    before = sys.getrefcount(borrowed)

    it = getattr(automaton, method)("")
    it.set("a", True)
    it.set(borrowed, True)
    assert list(it) == [(1, "astral")]
    it.set("b", True)
    del it

    assert sys.getrefcount(borrowed) == before
