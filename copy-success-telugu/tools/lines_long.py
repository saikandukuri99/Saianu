# Narration lines for the long film. Times (a, b, subs, kw) are seconds inside each ElevenLabs take,
# taken from the word timestamps it returned. gap = pause after the line on the film timeline.
OUT_JS = 'timeline.js'
START = 0.5
GAP = 0.75
END_HOLD = 5.0
TARGET = None
EXTRA = 0.0
SPEED = 1.2
GAP_SCALE = 0.75

LINES = [
  # ---- 1. hook ----
  dict(id='1a', clip='s1', a=0.08, b=4.04, scene='rich', text='మన కళ్ళ ముందు ఎవరైనా పెద్ద మొత్తంలో డబ్బు సంపాదిస్తే..', kw={'money': 2.76}, gap=0.4),
  dict(id='1b', clip='s1', a=4.32, b=8.96, scene='copy', text="'వాళ్ళు ఎలా చేశారో మనం కూడా అలాగే చేద్దాం' అని వెంటనే మొదలుపెట్టేస్తాం.", kw={'follow': 7.48}, gap=0.4),
  dict(id='1c', clip='s1', a=9.2, b=12.84, scene='copy', text='వాళ్ళ స్ట్రాటజీని అచ్చుగుద్దినట్లు కాపీ కొట్టడానికి ప్రయత్నిస్తాం.', kw={'copy': 11.4}, gap=0.9),
  dict(id='1d', clip='s1', a=13.507, b=17.44, scene='danger', text='కానీ, అది ఎంత ప్రమాదకరమో ఎప్పుడైనా ఆలోచించారా?', kw={'danger': 15.067}, gap=0.5),
  dict(id='1e', clip='s1', a=17.76, b=22.6, scene='trip', text='ఒకరి విజయాన్ని చూసి అతిగా అనుకరిస్తే మనం ఎక్కడ బోల్తా పడతామో..', kw={'fall': 21.44}, gap=0.4),
  dict(id='1f', clip='s1', a=22.88, b=25.2, scene='episode', text='ఈ రోజు మనం స్పష్టంగా తెలుసుకుందాం.', kw={'ep': 22.88}, gap=3.6),
  # ---- 2. core concept ----
  dict(id='2a', clip='s2', a=0.0, b=2.96, scene='mix', text='ఒక వ్యక్తి పెద్ద విజయం సాధించినప్పుడు,', gap=0.3),
  dict(id='2b', clip='s2', a=3.04, b=9.44, scene='mix',
       subs=[[3.04, 'ఆ విజయంలో వారి తెలివితేటలు ఎంత ఉన్నాయో,'], [6.4, 'ఆ సమయంలో వారికి కలిసొచ్చిన అదృష్టం ఎంత ఉందో']],
       kw={'skill': 4.44, 'luck': 8.133}, gap=0.3),
  dict(id='2c', clip='s2', a=9.92, b=12.24, scene='mix', text='బయటి వాళ్ళకు ఎప్పుడూ పూర్తిగా తెలియదు.', kw={'unknown': 11.2}, gap=0.9),
  dict(id='2d', clip='s2', a=13.76, b=21.12, scene='jackpot',
       subs=[[13.76, 'ఒక్కోసారి ఒకరికి విపరీతమైన అదృష్టం లేదా'], [17.2, 'సరైన టైమింగ్ కలిసి వచ్చి పెద్ద లాభం వచ్చి ఉండొచ్చు.']],
       kw={'luck2': 15.92, 'timing': 17.707, 'profit': 19.68}, gap=0.5),
  dict(id='2e', clip='s2', a=21.147, b=27.52, scene='output',
       subs=[[21.147, 'మనం కేవలం అవుట్‌పుట్ (విజయం) మాత్రమే చూసి,'], [24.76, 'దాని వెనుక ఉన్న అదృష్టాన్ని లెక్కలోకి తీసుకోకుండా']],
       kw={'out': 22.107, 'behind': 25.653}, gap=0.2),
  dict(id='2f', clip='s2', a=27.76, b=31.68, scene='blind', text='గుడ్డిగా ఫాలో అయితే.. మనకు అదే ఫలితం రాకపోవచ్చు.', kw={'blind': 27.76, 'result': 30.32}, gap=3.6),
  # ---- 3. the hidden risk ----
  dict(id='3a', clip='s3', a=0.08, b=4.16, scene='mistake', text='ఇక్కడ జరిగే పెద్ద తప్పు ఏంటంటే — రిస్క్‌ను లెక్కించకపోవడం!', kw={'risk': 2.56}, gap=0.8),
  dict(id='3b', clip='s3', a=5.12, b=8.4, scene='cushion', text='ఒక వ్యక్తి తీసుకున్న రిస్క్‌ను తట్టుకునే శక్తి తనకు ఉండొచ్చు,', kw={'strong': 6.56}, gap=0.3),
  dict(id='3c', clip='s3', a=8.48, b=11.68, scene='cushion', text='లేదా తన ఆర్థిక పరిస్థితి వేరేలా ఉండొచ్చు.', kw={'cash': 9.36}, gap=0.5),
  dict(id='3d', clip='s3', a=11.7, b=17.76, scene='crash',
       subs=[[11.7, 'కానీ మనం ఆ రిస్క్‌ను అంచనా వేయకుండా,'], [14.44, 'కేవలం వారి విజయాన్ని చూసి పెద్ద నిర్ణయాలు తీసుకుంటే..']],
       kw={'decide': 16.32}, gap=0.3),
  dict(id='3e', clip='s3', a=17.84, b=19.787, scene='crash', text='భారీగా నష్టపోయే అవకాశం ఉంటుంది.', kw={'loss': 17.84}, gap=0.9),
  dict(id='3f', clip='s3', a=20.6, b=24.08, scene='formula', text='విజయం అనేది అందరికీ ఒకేలాంటి ఫార్ములాతో రాదు.', kw={'formula': 22.827}, gap=0.4),
  dict(id='3g', clip='s3', a=24.16, b=28.08, scene='different', text='మన పరిస్థితులు, మన రిస్క్ తీసుకునే సామర్థ్యం వేరుగా ఉంటాయి.', kw={'diff': 26.4}, gap=3.6),
  # ---- 4. conclusion + CTA ----
  dict(id='4a', clip='s4', a=0.16, b=3.84, scene='inspire', text='అందుకే ఫ్రెండ్స్, ఇతరుల విజయం నుంచి స్ఫూర్తి పొందండి..', kw={'inspire': 2.56}, gap=0.3),
  dict(id='4b', clip='s4', a=3.88, b=6.48, scene='inspire', text='కానీ గుడ్డిగా కాపీ కొట్టకండి.', kw={'nocopy': 5.2}, gap=0.5),
  dict(id='4c', clip='s4', a=6.52, b=11.76, scene='think', text='వారి స్ట్రాటజీలో ఉన్న లాజిక్ ఏంటి, అందులో దాగున్న రిస్క్ ఏంటి అనేది ఆలోచించి,', kw={'logic': 7.72, 'risk2': 9.68}, gap=0.3),
  dict(id='4d', clip='s4', a=11.84, b=15.12, scene='ownpath', text='మీ పరిస్థితులకు తగ్గట్టుగా మీ సొంత దారిని ఎంచుకోండి.', kw={'own': 13.84}, gap=1.2),
  dict(id='4e', clip='s4', a=16.24, b=18.4, scene='comment', text='ఈ పాయింట్ మీకు ఎలా అనిపించింది?', gap=0.3),
  dict(id='4f', clip='s4', a=18.48, b=22.36, scene='comment', text='ఎవరిదైనా స్ట్రాటజీని ఫాలో అయ్యి మీకు ఎదురైన అనుభవం ఏదైనా ఉందా?', gap=0.3),
  dict(id='4g', clip='s4', a=22.64, b=24.8, scene='comment', text='కింద కామెంట్స్‌లో నాతో షేర్ చేయండి.', gap=0.3),
  dict(id='4h', clip='s4', a=24.827, b=29.44, scene='subscribe', text='ఇలాంటి మరిన్ని ఇంట్రెస్టింగ్ విషయాల కోసం ఛానెల్‌ని సబ్స్క్రైబ్ చేసుకోవడం మర్చిపోకండి.', kw={'sub': 27.547}, gap=0.3),
  dict(id='4i', clip='s4', a=29.52, b=30.88, scene='thanks', text='థాంక్యూ సో మచ్!', kw={'thanks': 29.52}, gap=0.0),
]
