# Narration lines for the vertical reel (times inside the 'reel' ElevenLabs take).
OUT_JS = 'timeline.js'
START = 0.1
GAP = 0.3
END_HOLD = 2.6
TARGET = None
SPEED = 1.1
GAP_SCALE = 1.0

LINES = [
  dict(id='r1', clip='reel', a=0.08, b=3.547, scene='chase', text='ఒక నంబర్ చేరుకున్నాక కూడా మనసు ఎందుకు కుదుటపడదు?', gap=0.3),
  dict(id='r2', clip='reel', a=4.16, b=7.12, scene='compare', text='ఎందుకంటే మనం ఇతరులతో పోల్చుకుంటాం.', kw={'compare': 5.493, 'slip': 6.4}, gap=0.1),
  dict(id='r3', clip='reel', a=7.147, b=11.12, scene='goalpost', text='పోలికకు అంతు లేదు, గోల్‌పోస్ట్ ఎప్పుడూ కదులుతూనే ఉంటుంది.', kw={'reach': 8.72, 'next': 9.72, 'shrink': 10.4}, gap=0.2),
  dict(id='r4', clip='reel', a=11.2, b=17.28, scene='orbs',
       subs=[[11.2, 'హద్దు లేకుండా పరుగెత్తితే..'], [13.32, 'నమ్మకం, స్వేచ్ఛ, సంబంధాలు, మనశ్శాంతి,']],
       kw={'gone': 11.6, 'trust': 13.32, 'freedom': 14.107, 'rel': 15.12, 'peace': 16.24}, gap=0.05),
  dict(id='r5', clip='reel', a=17.36, b=19.52, scene='stake', text='తిరిగి రాని వాటిని పణంగా పెడతాం.', kw={'cost': 17.36, 'stake': 18.4}, gap=0.3),
  dict(id='r6', clip='reel', a=19.58, b=24.4, scene='floor', text='అందుకే మీకు నిజంగా సరిపోయే కనీస స్థాయిని ముందే నిర్వచించుకోండి.', kw={'floor': 21.8, 'life': 22.32, 'family': 22.9, 'calm': 23.4}, gap=0.2),
  dict(id='r7', clip='reel', a=24.52, b=28.08, scene='bonus', text='ఆ గీత దాటాక వచ్చే ప్రతి రూపాయి బోనస్ మాత్రమే.', kw={'cross': 25.08, 'bonus': 26.8}, gap=0.3),
  dict(id='r8', clip='reel', a=28.16, b=31.12, scene='comment', text="మీ 'సరిపోతుంది' గీత ఎక్కడ? కామెంట్ చేయండి,", gap=0.05),
  dict(id='r9', clip='reel', a=31.2, b=32.08, scene='follow', text='ఫాలో అవ్వండి!', kw={'sub': 31.2}, gap=0.0),
]
