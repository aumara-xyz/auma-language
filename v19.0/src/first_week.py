"""Editorial choices for the first week. Indices refer to the frozen v18 file."""

def edit(change):
    def explain(d,i,title,content,au=None,en=None):
        fields = dict(title=title, content=content)
        if au is not None:
            fields.update(aumaText=au, englishText=en)
        change(d,i,title,**fields)

    explain(1,0,'One sentence, two speakers',
            'Start with a person and say something about them. Switch the person and keep the verb. Later you will try questions, requests and short answers that have shapes of their own.')
    explain(1,1,'Give every vowel a sound',
            'Say the five vowels slowly. In the name Auma, let a and u sound in sequence. Try ah-oo-mah. The sound guide is approximate. We are listening for both vowels, without scoring stress.',
            'a · e · i · o · u','ah · eh · ee · oh · oo')
    explain(1,7,'Switch the speaker',
            'Point to yourself, to your partner, then to a third person. Keep the same verb each time. Here “they” refers to one person.',
            'mi esi · tu esi · ta esi','I am · you are · that person is')
    explain(1,9,'Finish the thought',
            'Say something about each person. Keep esi bona together. Change just the first word when you point to someone else.',
            'mi esi bona · tu esi bona · ta esi bona','I am good · you are good · that person is good')
    explain(1,11,'Invite a yes or no',
            'Listen for ka at the beginning. It turns this statement into a yes/no question. Keep the rest in place.',
            'tu esi bona → ka tu esi bona?', 'You are good. → Are you good?')
    explain(1,13,'Say what is not true',
            'Place no before esi. When someone asks a negative question, give a full answer so the listener can hear which claim you mean.',
            'ka tu no esi bona? · mi esi bona. · mi no esi bona.',
            'Are you not good? · I am good. · I am not good.')
    explain(1,16,'Take both turns',
            'Nine words are enough for this exchange. Ask someone the question, then let them choose their own answer. Swap roles and try answering differently.',
            'salama! ka tu esi bona? · ya! mi esi bona. · mi no esi bona.',
            'Hello! Are you good? · Yes! I am good. · Another possible reply is “I am not good.”')
    change(1,17,'Disambiguate singular they',question='How do you say “that person is good”?',
           explanation='Use ta for the one person you are pointing to. Follow it with esi bona.')
    change(1,20,'Keep person reference explicit',question='Ask “Is that person not good?”')
    explain(2,0,'Numbers you can say back',
            'First learn the digits. Then build tens and add the last digit. Have someone say a number and write it down before you look at the answer.')
    change(2,7,'Do not test an unseen distractor',options=['fo','han','tri'])
    explain(2,13,'Ten, eleven, twenty',
            'Use des alone for ten. After des, un adds one. Before des, du tells you how many tens. Use du through suna as multipliers.',
            'des · des-un · du-des · han-des','10 · 11 · 20 · 50')
    explain(2,14,'Hear the last digit',
            'For 23, say two tens, then three. For 32, swap the two digits. Try both before looking.',
            'du-des-tri · tri-des-du · fo-des-seti · suna-des-suna','23 · 32 · 47 · 99')
    explain(2,16,'Stop at a hundred',
            'Say sento for 100. Now distinguish 36 from 63. These examples cover 0 through 100. Larger numbers need more rules.',
            'tri-des-sisa · sisa-des-tri · sento','36 · 63 · 100')
    explain(3,0,'Who is included?',
            'Imagine three people. You and one friend are speaking to a visitor. Can the visitor tell whether your “we” includes them?')
    explain(3,5,'Is the listener part of “we”?',
            'Choose we when the listener is in your group. Choose mili when you mean yourself and others, excluding the listener. Notice the shared ending in mili, tuli and tali. Learn the whole words. Adding li to another word can produce a different meaning.',
            'mili esi bona · we esi bona · tuli esi bona · tali esi bona',
            'We are good (you excluded) · we are good (you included) · you all are good · they are good')
    change(3,1,'Exclusion concerns membership, not a judgment of the listener',sentenceTranslation='We are good (you are outside this group).')
    change(3,2,'Inclusive need not mean everyone present',sentenceTranslation='We are good (you are in this group).')
    explain(3,7,'Whose peace?',
            'Put the thing first. Follow it with di and the person or group. Try saying “our peace” twice, with and without your listener.',
            'salama di mi · salama di tu · salama di we · salama di mili',
            'my peace · your peace · our peace (including you) · our peace (excluding you)')
    change(3,16,'Specify inclusive reading',question='How do you say “our peace”, including the listener?')
    change(4,6,'Distinguish yes/no from other questions',explanation='A yes/no question begins with ka. Keep tu esi sereni together.')
    change(4,7,'Avoid asserting that the listener is not tired',sentenceTranslation='We are tired (you are outside this group).')
    change(4,17,'Use explicitly plural prompt',question='How do you say “they are not tired” about several people?')
    change(5,6,'No ambiguous clusivity test',question='How do you say “we want water”, including the person you are talking to?')
    explain(5,11,'A request leaves room for an answer',
            'A bare verb gives a direct instruction. In a request you can begin with plisa and name the person you are asking. A listener can decline either way.',
            'dona pano! · plisa, tu dona pano · mi no voli pano',
            'Give bread! · Please give bread. · I do not want bread.')
    explain(5,12,'Ask, then wait',
            'Try the exchange twice. Answer for yourself each time. Listen for no before deciding what the other person wants.',
            'ka tu voli akwa? · mi voli akwa, plisa. · mi no voli akwa.',
            'Do you want water? · Water, please. · Another possible reply is “I do not want water.”')
    change(5,15,'Do not mark an alternate politeness placement wrong',question='Which request begins with “please” and asks the listener to give water?',
           options=['plisa, tu dona akwa','plisa, tu dona pano','plisa, mi dona akwa'],
           explanation='Plisa opens the request. Tu names the person asked. Akwa is water.')
    change(5,18,'Plural prompt',question='How do you say “they do not drink water” about a group?')
    explain(6,9,'Same day, two positions',
            'Hodi can frame this statement at the beginning or the end. Switch its position and listen for what stays the same.',
            'hodi mi esi hapi · mi esi hapi hodi','Today I am happy. · I am happy today.')
    change(6,11,'Name the listener',question='Say “we are serene on Sunday” with esi, including your listener.')
    change(6,13,'Allow both temporal positions outside this specific task',
           question='Which sentence begins with “tomorrow” and means “Tomorrow I want bread, please”?',
           options=['doma mi voli akwa, plisa','doma mi voli pano, plisa','hodi mi voli pano, plisa'],
           explanation='Doma sets tomorrow. Pano means bread. The time word can also come later when no position is requested.')
    change(7,7,'Distinguish speaking from quoting particular words',sentence='mi parla',sentenceTranslation='I speak.')
    explain(7,10,'From a name to a conversation',
            'Introduce yourself. Ask how your partner feels. Before they answer, decide which words you would need if you felt differently.',
            'salama! noma di mi esi Nami. ka tu esi hapi? · mi senti kalma. gratao!',
            'Hello! My name is Nami. Are you happy? · I feel calm. Thank you!')
    explain(7,14,'Where did that come from?',
            'Your friend says someone is tired. Did they see the person or hear it from someone else? Practice asking in your own language. On Day 54 you will learn four ways to name a source. Naming a source leaves room for mistakes.')
