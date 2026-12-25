"""Settle the examples that v19.0 left unresolved. Everything else in the case list carries forward."""

RULES = {
    'G19-03': dict(limit='A question inside a longer sentence keeps its own order. See Foundation rule 8.'),
    'G19-06': dict(title='No denies what comes right after it',
                   decision='Put no directly in front of the word or phrase it denies, and say it once. Subject, then time, then no, then the action. '
                            'No debe lifts a duty. Debe no forbids. No pude is inability. Pude no is the ability to refrain. No suda is not yet.',
                   status='adopted',
                   limit='When safety or consent depends on it, ask the speaker to say it a second way. This rule is about meaning. It gives nobody permission.'),
    'G19-12': dict(title='Count as high as you need',
                   decision='Use nula and the digits un through suna. A smaller number before des, sento, mila, milona, bilona or trilona multiplies it. A smaller number after it adds. '
                            'Begin with the biggest part and join the parts with hyphens. Never put un before des, sento, mila or a larger scale.',
                   limit='Bilona is a thousand million and trilona a thousand of those. Say mila milona when the listener’s own billion may be larger.'),
}

CASES = {
    'C19-026': dict(verdict='model', english='I know when you come.', reason='The question kemo tu beni goes in unchanged.'),
    'C19-055': dict(verdict='model', english='You don’t have to go.',
                    reason='No stands before debe, so the duty is lifted. To forbid it, say tu debe no anda. A speaker who learned Auma before 20.1 may have meant either, so ask if it matters.'),
    'C19-056': dict(verdict='model', english='I haven’t eaten yet.', reason='No stands before suda, so what is denied is that it is already done.'),
    'C19-057': dict(verdict='model', english='I am able to stay away.', reason='No stands before anda. The speaker can refrain. Mi no pude anda would mean they cannot go.'),
    'C19-103': dict(verdict='model', english='One thousand million.', reason='Nine zeros. If a listener’s own billion has twelve, add mila milona or write the digits.'),
}


def case(i, rule, day, auma, english, reason, verdict='model', **more):
    return dict(id=f'C19-{i}', rule=rule, day=day, auma=auma, english=english, verdict=verdict, reason=reason, **more)


NEW_CASES = [
    case(109, 'G19-06', 30, 'tu debe no anda', 'You must not go.', 'No stands before anda, so the going is ruled out.'),
    case(110, 'G19-06', 30, 'tu no neda anda', 'You don’t need to go.', 'The clearest way to say someone is free to stay.'),
    case(111, 'G19-03', 34, 'mi no sabe ka ta beni', 'I don’t know whether they are coming.', 'Ka stays when a yes/no question sits inside a sentence.'),
    case(112, 'G19-10', 17, 'viro ke tu ama', 'The man you love.', 'Ke straight after a thing says which one. Compare viro ke ama tu, the man who loves you.'),
    case(113, 'G19-10', 24, 'tomo en ke mi habita', 'The house I live in.', 'The small word en stays in front of ke.'),
    case(114, 'G19-12', 52, 'mila-du-sento', '1,200', 'Two hundred follows a thousand, so it is added.'),
    case(115, 'G19-12', 52, 'du-sento-mila', '200,000', 'Two hundred stands before a thousand, so it multiplies.'),
    case(116, 'G19-05', 32, 'mi beni en horono-tri', 'I come at three o’clock.', 'The number after horono names the hour. En tri horono is three hours from now.'),
]

COVERAGE = {
    'G17-01': dict(rules=['G19-05', 'G19-06', 'G19-07', 'G19-08', 'G19-09'], remaining='What solo picks out in a long sentence, and stacked sources'),
    'G17-02': dict(rules=['G19-02', 'G19-03', 'G19-04'], remaining='General copular focus'),
    'G17-04': dict(rules=['G19-10', 'G19-12'], remaining='Fractions beyond half and quarter, and collective readings'),
}


def settle(grammar):
    grammar.update(version='AUMA_GRAMMAR_REFERENCE_v20.1', canonVersion='canon-v20.1',
                   scope='The thirteen v19 decisions, with the open cases settled by the Foundation in this edition. If the two ever differ, the Foundation wins.')
    for row in grammar['rules']:
        row.update(RULES.get(row['id'], {}))
    for row in grammar['cases']:
        if row['id'] in CASES:
            row.update(CASES[row['id']])
            row.pop('readings', None)
            row.pop('use', None)
    grammar['cases'] += NEW_CASES
    grammar['openIssueCoverage'].update(COVERAGE)
    return grammar
