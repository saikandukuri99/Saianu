# Narration lines for the vertical reel (times inside the 'reel' ElevenLabs take).
OUT_JS = 'timeline.js'
START = 0.1
GAP = 0.3
END_HOLD = 2.6
TARGET = None
SPEED = 1.1
GAP_SCALE = 1.0

LINES = [
  dict(id='r1', clip='reel', a=0.08, b=4.4, scene='flat', text='చక్రవడ్డీ మొదటి కొన్ని సంవత్సరాలు ఏమీ జరగనట్లే అనిపిస్తుంది.', kw={'years': 1.68, 'flatline': 3.04}, gap=0.15),
  dict(id='r2', clip='reel', a=4.693, b=8.56, scene='exit', text='అందుకే చాలామంది గ్రాఫ్ పైకి లేచేలోపే ఆపేస్తారు.', kw={'quit': 7.6}, gap=0.05),
  dict(id='r3', clip='reel', a=8.64, b=15.04, scene='snowball',
       subs=[[8.64, 'కొండ మీంచి వదిలిన మంచు బంతిలా,'], [10.96, 'సమయం గడిచేకొద్దీ దాని బలం ఊహించలేనంతగా పెరుగుతుంది.']], kw={'roll': 9.28, 'grow': 11.4, 'huge': 13.12}, gap=0.05),
  dict(id='r4', clip='reel', a=15.154, b=22.04, scene='race',
       subs=[[15.154, 'ఒక ఏడాది 40% లాభం కంటే,'], [17.867, 'దశాబ్దాల పాటు ఆగని సాధారణ రాబడే ఎక్కువ సంపద ఇస్తుంది.']],
       kw={'hard': 17.04, 'decades': 17.867, 'steady': 19.333, 'wealth': 20.96}, gap=0.05),
  dict(id='r5', clip='reel', a=22.08, b=29.131, scene='tower',
       subs=[[22.08, 'అత్యవసర నిధి, తక్కువ అప్పులు, భరించగలిగే రిస్క్,'], [25.92, 'ఈ సేఫ్టీ బఫరే మిమ్మల్ని మార్కెట్‌లో నిలబెడుతుంది.']],
       kw={'fund': 22.08, 'debt': 23.36, 'bear': 24.48, 'storm': 26.107, 'shield': 27.147}, gap=0.05),
  dict(id='r6', clip='reel', a=29.2, b=32.813, scene='comment', text='మీ దృష్టిలో సేఫ్టీ బఫర్ అంటే ఏంటి? కామెంట్ చేయండి,', gap=0.05),
  dict(id='r7', clip='reel', a=32.88, b=34.08, scene='sub', text='సబ్‌స్క్రైబ్ చేసుకోండి!', kw={'sub': 32.88}, gap=0.0),
]
