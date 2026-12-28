#!/usr/bin/python
# coding: utf-8
# Generate resources/dicofr-plural.json: the plural of a word is the steno of
# its singular with -S added to the last stroke (-Z when the stroke already
# ends with -S or -D, or when the -S version is taken).
# Words are read from most to least frequent: the first one keeps the steno.
# Stenos already used by another dictionary are never reused.
import json
import re

SOURCE = "resources/LexiqueMixtebyfreqfilms.csv"
DICTIONARIES = [
    'alone.json', 'dicofr.json', 'verbs.json', 'tao_la_salle.json',
    'abbrev.json', 'simplify.json', 'casecat_recovered.json',
    'tao_la_salle_simple.json', 'expressions.json', 'particles.json',
]
# a stroke that contains one of these already reached the right hand
RIGHT_HAND_MARKERS = re.compile(r'[AOEU*-]')
# right-hand keys after which S can still be added (steno order: FRPBLGTSDZ)
BEFORE_S = set('AOEU*-FRPBLGT')
VALID_STROKE = re.compile(r'^#?S?T?K?P?W?H?R?A?O?[*-]?E?U?F?R?P?B?L?G?T?S?D?Z?$')


def is_valid(steno):
    return all(VALID_STROKE.match(stroke) for stroke in steno.split('/'))


def read_plurals():
    plurals = []
    seen = set()
    with open(SOURCE) as f:
        f.readline()
        for line in f:
            entry = line.split("\t")
            word, number = entry[0], entry[6]
            if number != 'p' or word in seen:
                continue
            if not (word.endswith('s') or word.endswith('x')):
                continue
            seen.add(word)
            plurals.append((word, entry[2]))
    return plurals


def add_to_last_stroke(steno, key):
    strokes = steno.split('/')
    last = strokes[-1]
    if not RIGHT_HAND_MARKERS.search(last):
        last = last + '-'
    strokes[-1] = last + key
    return '/'.join(strokes)


def plural_stenos(steno):
    last = steno.split('/')[-1]
    candidates = []
    if not RIGHT_HAND_MARKERS.search(last) or last[-1] in BEFORE_S:
        candidates.append(add_to_last_stroke(steno, 'S'))
    if not last.endswith('Z'):
        candidates.append(add_to_last_stroke(steno, 'Z'))
    # the last stroke is full (ends with -Z): plural on its own stroke
    candidates.append(steno + '/-Z')
    return [c for c in candidates if is_valid(c)]


def find_singular(word, lemme, by_word):
    candidates = [word[:-1]]
    if word.endswith('aux'):
        candidates.append(word[:-3] + 'al')
    candidates.append(lemme)
    for singular in candidates:
        for spelling in (singular, singular.replace('oe', 'œ')):
            if spelling in by_word:
                return spelling
    return None


def generate():
    used = {}
    by_word = {}
    for name in DICTIONARIES:
        with open('resources/' + name) as f:
            for steno, word in json.load(f).items():
                used.setdefault(steno, word)
                by_word.setdefault(word, []).append(steno)

    translated_word = {}
    duplicated = {}
    no_singular = []

    for word, lemme in read_plurals():
        if word in by_word or word.replace('oe', 'œ') in by_word:
            continue
        singular = find_singular(word, lemme, by_word)
        if singular is None:
            no_singular.append(word)
            continue
        found = False
        blocked = []
        for steno in by_word[singular]:
            for candidate in plural_stenos(steno):
                owner = used.get(candidate) or translated_word.get(candidate)
                if owner is None:
                    translated_word[candidate] = word
                    found = True
                    break
                if owner != word:
                    blocked.append({candidate: owner})
        if not found:
            duplicated[word] = blocked

    with open('resources/dicofr-plural.json', "w") as d:
        d.write(json.dumps(translated_word, indent=4, ensure_ascii=False))
    with open('resources/dup-plural.json', "w") as d:
        d.write(json.dumps({'blocked': duplicated, 'no_singular': no_singular},
                           indent=4, ensure_ascii=False))
    print('plurals', len(set(translated_word.values())), 'entries', len(translated_word),
          'blocked', len(duplicated), 'no singular', len(no_singular))


if __name__ == '__main__':
    generate()
