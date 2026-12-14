# Narration lines for the 55-second vertical reel (times inside the 'reel' ElevenLabs take).
OUT_JS = 'timeline.js'
START = 0.1
GAP = 0.22
END_HOLD = 2.0
TARGET = None
SPEED = 1.2
GAP_SCALE = 0.8
LINES = [
  dict(id='r1', clip='reel', a=0.16, b=3.48, scene='success', text='విజయం వెనుక కేవలం ప్రతిభ మాత్రమే ఉందా?', gap=0.35),
  dict(id='r2', clip='reel', a=3.984, b=4.8, scene='success', text='కాదు!', kw={'no': 3.984}, gap=0.3),
  dict(id='r3', clip='reel', a=4.88, b=8.48, scene='hidden', text='ప్రతి విజయం వెనుక కంటికి కనిపించని రెండు శక్తులు ఉంటాయి'),
  dict(id='r4', clip='reel', a=8.88, b=11.28, scene='twowords', text='అదృష్టం... మరియు రిస్క్.', kw={'luck': 8.96, 'risk': 10.32}, gap=0.35),
  dict(id='r5', clip='reel', a=11.307, b=14.16, scene='coin', text='ఇవి ఒకే నాణేనికి రెండు వైపులు.', kw={'coin': 12.16}, gap=0.35),
  dict(id='r6', clip='reel', a=14.2, b=18.48, scene='school', text='బిల్ గేట్స్ చదివిన హైస్కూల్‌లో, ఆ రోజుల్లోనే కంప్యూటర్ యాక్సెస్ ఉండేది.', kw={'computer': 16.92}),
  dict(id='r7', clip='reel', a=18.56, b=21.36, scene='school', text='అది ఆయనకు దక్కిన అరుదైన అదృష్టం.', kw={'rare': 19.867}, gap=0.35),
  dict(id='r8', clip='reel', a=21.44, b=26.32, scene='friends', text='కానీ అదే స్కూల్‌లో, ఆయనంత తెలివైన స్నేహితుడు కెంట్ ఇవాన్స్...', kw={'kent': 25.12, 'equal': 25.6}),
  dict(id='r9', clip='reel', a=26.347, b=29.2, scene='mountain', text='ఒక పర్వతారోహణ ప్రమాదంలో మరణించారు.', kw={'unexpected': 27.36}, gap=0.5),
  dict(id='r10', clip='reel', a=29.28, b=31.2, scene='paths', text='ఇద్దరిలోనూ అంతే ప్రతిభ...'),
  dict(id='r11', clip='reel', a=31.22, b=33.68, scene='paths', text='కానీ జీవితాలు పూర్తిగా వేరు.', kw={'split': 31.6}, gap=0.35),
  dict(id='r12', clip='reel', a=33.74, b=38.16, scene='win', text='అందుకే, ఎవరి విజయాన్నీ 100% వాళ్ళ గొప్పతనం అనుకోకండి...', kw={'pct': 35.72}),
  dict(id='r13', clip='reel', a=38.213, b=42.4, scene='lose', text='ఎవరి ఓటమినీ 100% వాళ్ళ చేతకానితనం అనుకోకండి.', kw={'pct2': 39.52}),
  dict(id='r14', clip='reel', a=42.427, b=45.36, scene='comment', text='మీ జీవితంలో టైమింగ్ కలిసొచ్చిన అనుభవం ఉందా?'),
  dict(id='r15', clip='reel', a=45.38, b=49.04, scene='follow', subs=[[45.38, 'కామెంట్ చేయండి...'], [46.48, 'ఇలాంటి మరిన్ని వీడియోల కోసం ఫాలో అవ్వండి!']], kw={'sub': 48.107}, gap=0.0),
]
