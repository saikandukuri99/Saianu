# Narration lines for the vertical reel (times inside the 'reel' ElevenLabs take).
OUT_JS = 'timeline.js'
START = 0.1
GAP = 0.3
END_HOLD = 2.6
TARGET = None
SPEED = 1.1
GAP_SCALE = 1.0

LINES = [
  dict(id='r1', clip='reel', a=0.08, b=3.08, scene='rich', text='ఎవరైనా పెద్ద మొత్తంలో డబ్బు సంపాదిస్తే..', kw={'money': 1.8}, gap=0.3),
  dict(id='r2', clip='reel', a=3.36, b=5.56, scene='copy', text='వెంటనే వాళ్ళ స్ట్రాటజీని కాపీ కొట్టేస్తాం.', kw={'copy': 4.64}, gap=0.4),
  dict(id='r3', clip='reel', a=5.84, b=8.32, scene='danger', text='కానీ అది ఎంత ప్రమాదకరమో తెలుసా?', kw={'danger': 7.04}, gap=0.4),
  dict(id='r4', clip='reel', a=8.64, b=14.08, scene='mix',
       subs=[[8.64, 'ఒకరి విజయంలో తెలివితేటలు ఎంత, అదృష్టం ఎంత'], [11.547, 'అనేది బయటి వాళ్ళకు ఎప్పుడూ తెలియదు.']],
       kw={'skill': 9.56, 'luck': 10.773, 'unknown': 13.36}, gap=0.3),
  dict(id='r5', clip='reel', a=14.16, b=15.76, scene='jackpot', text='సరైన టైమింగ్ కలిసొచ్చి ఉండొచ్చు.', kw={'timing': 14.587, 'profit': 15.2}, gap=0.5),
  dict(id='r6', clip='reel', a=16.693, b=20.08, scene='mistake', text='అసలు తప్పు ఏంటంటే — రిస్క్‌ను లెక్కించకపోవడం!', kw={'risk': 18.32}, gap=0.4),
  dict(id='r7', clip='reel', a=20.16, b=24.24, scene='cushion', text='వాళ్ళకు ఆ రిస్క్ తట్టుకునే శక్తి ఉండొచ్చు.. మనకు ఉండకపోవచ్చు.', kw={'strong': 21.2, 'weak': 22.88}, gap=0.3),
  dict(id='r8', clip='reel', a=24.32, b=27.04, scene='formula', text='విజయం అందరికీ ఒకే ఫార్ములాతో రాదు.', kw={'formula': 25.84}, gap=0.4),
  dict(id='r9', clip='reel', a=27.12, b=31.36, scene='inspire', text='అందుకే స్ఫూర్తి పొందండి.. కానీ గుడ్డిగా కాపీ కొట్టకండి.', kw={'inspire': 27.84, 'nocopy': 30.28}, gap=0.3),
  dict(id='r10', clip='reel', a=31.387, b=33.2, scene='ownpath', text='మీ సొంత దారిని ఎంచుకోండి.', kw={'own': 31.68}, gap=0.4),
  dict(id='r11', clip='reel', a=33.28, b=35.68, scene='comment', text='మీకు ఇలాంటి అనుభవం ఉందా? కామెంట్ చేయండి,', gap=0.15),
  dict(id='r12', clip='reel', a=35.707, b=36.56, scene='follow', text='ఫాలో అవ్వండి!', kw={'sub': 35.8}, gap=0.0),
]
