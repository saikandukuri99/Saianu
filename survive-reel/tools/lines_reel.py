# Narration lines for the vertical reel (times inside the 'reel' ElevenLabs take).
OUT_JS = 'timeline.js'
START = 0.1
GAP = 0.3
END_HOLD = 2.6
TARGET = None
SPEED = 1.1
GAP_SCALE = 1.0

LINES = [
  dict(id='r1', clip='reel', a=0.16, b=6.4, scene='summit',
       subs=[[0.16, 'డబ్బు సంపాదించడం ఒక విజయం.'], [2.56, 'కానీ దాన్ని నిలబెట్టుకోవడం అంతకంటే పెద్ద పరీక్ష.']], kw={'win': 1.64, 'keep': 3.48, 'test': 5.547}, gap=0.05),
  dict(id='r2', clip='reel', a=6.48, b=8.8, scene='bold', text='సంపాదించడానికి ధైర్యం కావాలి;', kw={'courage': 7.68}, gap=0.05),
  dict(id='r3', clip='reel', a=8.88, b=12.08, scene='careful', text='కాపాడుకోవడానికి వినయం, జాగ్రత్త కావాలి.', kw={'humble': 10.12, 'caution': 10.88}, gap=0.05),
  dict(id='r4', clip='reel', a=12.137, b=17.32, scene='ego',
       subs=[[12.137, "'నాకు అన్నీ తెలుసు'"], [13.44, 'అనే అహంకారం వచ్చిన రోజే సంపద జారిపోవడం మొదలవుతుంది.']], kw={'ego': 13.76, 'slip': 15.8}, gap=0.05),
  dict(id='r5', clip='reel', a=17.36, b=19.44, scene='survival', text='అందుకే సర్వైవల్ ఫస్ట్!', kw={'survival': 18.053}, gap=0.05),
  dict(id='r6', clip='reel', a=19.52, b=22.44, scene='bridge', text='ప్రతి అడుగులో కొంత సేఫ్టీ మార్జిన్ ఉంచుకోండి.', kw={'margin': 20.827}, gap=0.05),
  dict(id='r7', clip='reel', a=22.48, b=25.933, scene='stayin', text='ఆటలో మిగిలి ఉంటేనే, మళ్లీ పైకి లేచే అవకాశం ఉంటుంది.', kw={'stay': 22.96, 'rise': 24.267}, gap=0.05),
  dict(id='r8', clip='reel', a=26.0, b=28.5, scene='comment', text='మీ సేఫ్టీ మార్జిన్ ఏంటి? కామెంట్ చేయండి,', gap=0.05),
  dict(id='r9', clip='reel', a=28.6, b=29.84, scene='sub', text='సబ్‌స్క్రైబ్ చేసుకోండి!', kw={'sub': 28.6}, gap=0.0),
]
