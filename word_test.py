from src.word import Word


def make_word(word, info_verb='', cgram='VER', cgramortho='VER'):
    return Word(
        word=word,
        phonetics='',
        lemme='',
        cgram=cgram,
        cgramortho=cgramortho,
        genre='',
        number='',
        info_verb=info_verb,
        syll='',
        orthosyll='',
    )


# B.1 -- is_participe_present must consult info_verb, not just word ending.

def test_participe_present_true_for_par_pre():
    w = make_word('chantant', info_verb='par:pre;', cgram='VER')
    assert w.is_participe_present() is True


def test_participe_present_true_for_aux_par_pre():
    # ayant (par:pre of avoir, classified AUX in Lexique)
    w = make_word('ayant', info_verb='par:pre;', cgram='AUX')
    assert w.is_participe_present() is True


def test_participe_present_false_for_verb_in_ant_without_par_pre():
    # Defensive: a verb form ending in 'ant' but info_verb has no par:pre
    # should not be treated as participe present.
    w = make_word('mangeant', info_verb='ind:pre:1s;', cgram='VER')
    assert w.is_participe_present() is False


def test_participe_present_false_for_noun_homograph():
    # 'pendant' as NOM has cgram=NOM, info_verb empty
    w = make_word('pendant', info_verb='', cgram='NOM')
    assert w.is_participe_present() is False


def test_participe_present_false_for_adj_homograph():
    # 'important' as ADJ
    w = make_word('important', info_verb='', cgram='ADJ')
    assert w.is_participe_present() is False


# B.2 -- is_passe_compose must detect par:pas regardless of word ending,
# and must not crash on the buggy `false` branch.

def test_passe_compose_e_ending():
    w = make_word('chanté', info_verb='par:pas;')
    assert w.is_passe_compose() is True


def test_passe_compose_i_ending_finir():
    w = make_word('fini', info_verb='par:pas;')
    assert w.is_passe_compose() is True


def test_passe_compose_u_ending_voir():
    w = make_word('vu', info_verb='par:pas;')
    assert w.is_passe_compose() is True


def test_passe_compose_is_ending_prendre():
    # pris has both passé simple 1s/2s AND par:pas in Lexique
    w = make_word('pris', info_verb='ind:pas:1s;ind:pas:2s;par:pas;')
    assert w.is_passe_compose() is True


def test_passe_compose_t_ending_mourir():
    w = make_word('mort', info_verb='par:pas;')
    assert w.is_passe_compose() is True


def test_passe_compose_ert_ending_couvrir():
    w = make_word('couvert', info_verb='par:pas;')
    assert w.is_passe_compose() is True


def test_passe_compose_false_for_passe_simple_only():
    # prit: ind:pas:3s only, no par:pas -> not a past participle
    w = make_word('prit', info_verb='ind:pas:3s;')
    assert w.is_passe_compose() is False


def test_passe_compose_false_for_present():
    w = make_word('chante', info_verb='imp:pre:2s;ind:pre:1s;ind:pre:3s;')
    assert w.is_passe_compose() is False


def test_passe_compose_does_not_crash_on_adj_in_info_verb():
    # The old code had `return false` (lowercase) inside a branch guarded by
    # 'ADJ' in info_verb -- a NameError waiting to happen. Make sure no crash.
    w = make_word('chanté', info_verb='ADJ;par:pas;')
    # Just calling it must not raise. Result: it IS a past participle.
    assert w.is_passe_compose() is True


# B.4 -- is_imparfait must match only ind:imp:*, not imp:pre:* (impératif).

def test_imparfait_true_for_ind_imp():
    w = make_word('chantait', info_verb='ind:imp:3s;')
    assert w.is_imparfait() is True


def test_imparfait_false_for_imperatif_present():
    # imp:pre:2s = impératif présent, totally different from imparfait
    w = make_word('chante', info_verb='imp:pre:2s;')
    assert w.is_imparfait() is False


def test_imparfait_false_for_imperatif_2p():
    # 'chantez' with imperative-only info -- still not imparfait.
    w = make_word('chantez', info_verb='imp:pre:2p;')
    assert w.is_imparfait() is False


def test_imparfait_false_for_present_indicatif():
    w = make_word('chante', info_verb='ind:pre:1s;ind:pre:3s;')
    assert w.is_imparfait() is False


def test_imparfait_true_when_mixed_with_other_moods():
    # A form that is both ind:imp and something else should still count.
    w = make_word('chantions', info_verb='ind:imp:1p;sub:pre:1p;')
    assert w.is_imparfait() is True


# B.5 -- is_vous_ind_present must match only true ind:pre:2p,
# not impératif and not other tenses.

def test_vous_ind_present_true_for_ind_pre_2p():
    w = make_word('chantez', info_verb='imp:pre:2p;ind:pre:2p;')
    assert w.is_vous_ind_present() is True


def test_vous_ind_present_false_for_imperatif_only():
    # 'soyez' for être is imp:pre:2p AND sub:pre:2p but NOT ind:pre:2p
    # (être's ind:pre:2p is 'êtes', not 'soyez'). So this must be False.
    w = make_word('soyez', info_verb='imp:pre:2p;sub:pre:2p;')
    assert w.is_vous_ind_present() is False


def test_vous_ind_present_false_for_imparfait_2p():
    # 'chantiez' is ind:imp:2p, not present indicative
    w = make_word('chantiez', info_verb='ind:imp:2p;')
    assert w.is_vous_ind_present() is False


def test_vous_ind_present_false_for_conditionnel_2p():
    # 'chanteriez' = cnd:pre:2p, ends with 'ez' but is conditional
    w = make_word('chanteriez', info_verb='cnd:pre:2p;')
    assert w.is_vous_ind_present() is False


def test_vous_ind_present_false_for_futur_2p():
    # 'chanterez' = ind:fut:2p, ends with 'ez' but is futur not present
    w = make_word('chanterez', info_verb='ind:fut:2p;')
    assert w.is_vous_ind_present() is False
