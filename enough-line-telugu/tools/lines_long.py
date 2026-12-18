# Narration lines for the long film. Times (a, b, subs, kw) are seconds inside each ElevenLabs take,
# taken from the word timestamps it returned. gap = pause after the line on the film timeline.
OUT_JS = 'timeline.js'
START = 0.5
GAP = 0.75
END_HOLD = 4.0
TARGET = None
EXTRA = 0.0
SPEED = 1.0
GAP_SCALE = 1.3

LINES = [
  # ---- 1. hook: a race with no finish line ----
  dict(id='1a', clip='s1', a=0.08, b=4.32, scene='chase', text='ఒక నంబర్ చేరుకున్నాక కూడా మనసు ఎందుకు కుదుటపడదు?', gap=0.7),
  dict(id='1b', clip='s1', a=5.12, b=11.44, scene='enough',
       subs=[[5.12, "నిన్నటి వరకు 'ఇది చాలు' అనుకున్న లక్ష్యం,"], [8.4, 'ఈ రోజు చిన్నదిగా ఎందుకు అనిపిస్తుంది?']], kw={'enough': 6.1, 'small': 9.12}, gap=0.7),
  dict(id='1c', clip='s1', a=11.52, b=15.76, scene='turn', text='మనం డబ్బు కోసం చేసే పరుగులో ఒక ప్రమాదకరమైన మలుపు ఉంది.', kw={'turn': 13.856}, gap=0.4),
  dict(id='1d', clip='s1', a=15.84, b=19.76, scene='noline', text="దాన్నే 'సరిపోతుంది అనే సరిహద్దు' లేకపోవడం అంటారు.", kw={'line': 16.66, 'missing': 18.4}, gap=0.5),
  dict(id='1e', clip='s1', a=19.84, b=22.72, scene='episode', text='ఈ రోజు ఆ గీతను ఎక్కడ గీయాలో చూద్దాం.', kw={'draw': 20.8}, gap=4.0),
  # ---- 2. the goalpost keeps moving ----
  dict(id='2a', clip='s2', a=0.0, b=5.68, scene='compare', text='ఇతరులతో పోల్చుకోవడం మొదలైన క్షణమే మన ఆశలు మన చేయి దాటిపోతాయి.', kw={'compare': 0.72, 'slip': 4.52}, gap=0.4),
  dict(id='2b', clip='s2', a=5.76, b=8.32, scene='endless', text='ఎందుకంటే పోలికకు అంతు లేదు.', kw={'endless': 7.627}, gap=1.0),
  dict(id='2c', clip='s2', a=9.733, b=18.0, scene='outside',
       subs=[[9.733, 'ఒక జీతం, ఒక ఇల్లు, ఒక పోర్ట్‌ఫోలియో,'], [13.28, 'వీటి విలువ మనకు లోపల నుంచి కాదు, బయటి పోలికల నుంచి తెలుస్తోంది.']],
       kw={'salary': 9.96, 'house': 11.04, 'folio': 12.0, 'inside': 14.4, 'outside': 15.84}, gap=0.4),
  dict(id='2d', clip='s2', a=18.08, b=25.2, scene='goalpost',
       subs=[[18.08, 'ఆ లక్ష్యాన్ని చేరుకున్నాక, పక్కవాడి కొత్త స్థాయి కనిపిస్తుంది.'], [22.24, 'వెంటనే మన సాధన తక్కువగా అనిపిస్తుంది.']],
       kw={'reach': 18.747, 'next': 19.867, 'shrink': 24.0}, gap=0.8),
  dict(id='2e', clip='s2', a=26.32, b=29.04, scene='trap', text='ఇది లోపం కాదు, ఒక ట్రాప్.', kw={'trap': 28.08}, gap=0.4),
  dict(id='2f', clip='s2', a=29.2, b=33.68, scene='never', text='గమ్యం మారుతూ ఉంటే, ప్రయాణానికి సంతృప్తి ఎప్పటికీ దొరకదు.', kw={'never': 32.4}, gap=4.0),
  # ---- 3. risking what we already have ----
  dict(id='3a', clip='s3', a=0.057, b=8.68, scene='coin',
       subs=[[0.057, 'ఇంకాస్త ఎక్కువ కోసం హద్దు లేకుండా పరుగెత్తితే,'], [3.6, 'మనం కేవలం సమయాన్ని మాత్రమే కాదు, ఉన్నదాని భద్రతను కూడా రిస్క్‌లో పెడతాం.']],
       kw={'more': 0.8, 'time': 4.427, 'safety': 6.693}, gap=0.6),
  dict(id='3b', clip='s3', a=9.264, b=12.8, scene='orbs', text='కొన్ని విషయాలు పోతే మళ్లీ కష్టపడి సంపాదించలేం.', kw={'gone': 9.92}, gap=0.3),
  dict(id='3c', clip='s3', a=12.88, b=15.92, scene='orbs', text='నమ్మకం దెబ్బతింటే తిరిగి కట్టడం కష్టం.', kw={'trust': 12.88}, gap=0.3),
  dict(id='3d', clip='s3', a=16.0, b=19.12, scene='orbs', text='స్వేచ్ఛ పోతే డబ్బు ఉన్నా బరువుగానే ఉంటుంది.', kw={'freedom': 16.0}, gap=0.3),
  dict(id='3e', clip='s3', a=19.2, b=23.04, scene='orbs', text='సంబంధాలు సన్నగిల్లితే, ఆ విజయాన్ని పంచుకునే చోటు ఉండదు.', kw={'rel': 19.2}, gap=0.3),
  dict(id='3f', clip='s3', a=23.067, b=29.28, scene='orbs',
       subs=[[23.067, 'అన్నిటికంటే ముఖ్యంగా మనశ్శాంతి,'], [25.68, 'అది పోయాక ఎంత సంపాదించినా లోటు తీరదు.']], kw={'peace': 24.587}, gap=0.8),
  dict(id='3g', clip='s3', a=29.36, b=36.48, scene='stake',
       subs=[[29.36, 'అతిగా ఆశపడటం వల్ల వచ్చే అసలు నష్టం ఇదే:'], [32.8, 'లేని దాని కోసం, ఉన్న విలువైన వాటిని పణంగా పెట్టడం.']],
       kw={'cost': 31.48, 'stake': 33.36}, gap=4.0),
  # ---- 4. define your own floor ----
  dict(id='4a', clip='s4', a=0.16, b=1.68, scene='target', text='మరి పరిష్కారం ఏంటి?', kw={'solve': 0.8}, gap=0.5),
  dict(id='4b', clip='s4', a=2.4, b=7.04, scene='target', text='సమాజంలో ఎవరితోనో పోటీ పడే నంబర్‌ను టార్గెట్ చేయడం ఆపాలి.', kw={'num': 4.68, 'stop': 6.2}, gap=0.6),
  dict(id='4c', clip='s4', a=7.12, b=11.36, scene='floor', text='మీకు నిజంగా సరిపోయే కనీస స్థాయిని ముందే నిర్వచించుకోండి.', kw={'floor': 8.64}, gap=0.3),
  dict(id='4d', clip='s4', a=11.4, b=18.688, scene='floor',
       subs=[[11.4, 'నా జీవితం సాఫీగా నడవడానికి, నా కుటుంబం నిలబడటానికి,'], [15.46, 'నాకు కావాల్సిన ప్రశాంతత ఉండటానికి ఎంత అవసరం?']],
       kw={'life': 11.6, 'family': 13.84, 'calm': 16.336}, gap=0.7),
  dict(id='4e', clip='s4', a=19.28, b=24.8, scene='bonus',
       subs=[[19.28, 'ఆ గీత దాటిన తర్వాత వచ్చే ప్రతి రూపాయి బోనస్ మాత్రమే,'], [23.067, 'అది తప్పనిసరి కాదు.']], kw={'cross': 19.84, 'bonus': 22.0, 'optional': 23.52}, gap=0.4),
  dict(id='4f', clip='s4', a=24.827, b=29.6, scene='anchor', text='సరిపోతుంది అనే స్పష్టత ఉన్నవాడిని మార్కెట్ అంత సులభంగా లాగలేదు.', kw={'clear': 26.027, 'market': 27.387, 'hold': 28.84}, gap=4.0),
  # ---- 5. close + comment prompt ----
  dict(id='5a', clip='s5', a=0.16, b=6.88, scene='final',
       subs=[[0.16, 'ఎక్కువ సంపాదించడం తప్పు కాదు;'], [2.36, "కానీ 'ఎంత వరకు చాలు' తెలియకుండా పరుగెత్తడమే ప్రమాదం."]], kw={'ok': 1.32, 'danger': 5.776}, gap=0.8),
  dict(id='5b', clip='s5', a=6.96, b=12.4, scene='comment',
       subs=[[6.96, "మీ దృష్టిలో 'సరిపోతుంది' అనే గీత ఎక్కడ ఉండాలి?"], [10.92, 'కింద కామెంట్‌లో రాయండి.']], gap=0.4),
  dict(id='5c', clip='s5', a=12.457, b=16.72, scene='follow', text='ఇలాంటి మరిన్ని ఆలోచింపజేసే ఎపిసోడ్స్ కోసం ఛానెల్‌ని ఫాలో అవ్వండి.', kw={'sub': 15.787}, gap=0.0),
]
