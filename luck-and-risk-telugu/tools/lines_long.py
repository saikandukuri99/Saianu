# Narration lines for the 3-minute film. Times (a, b, subs, kw) are seconds inside each ElevenLabs take,
# taken from the word timestamps it returned. gap = pause after the line on the film timeline.
OUT_JS = 'timeline.js'
START = 3.0      # title card before the first word
GAP = 0.75
END_HOLD = 6.0
TARGET = 180.0
EXTRA = 0.33   # the end card stretches to make the film 3:00

LINES = [
  # ---- 1. hook ----
  dict(id='1a', clip='s1', a=0.16, b=3.44, scene='success', text='మనం ఎవరినైనా గొప్ప స్థాయిలో చూసినప్పుడు...', gap=0.5),
  dict(id='1b', clip='s1', a=3.48, b=8.72, scene='success', text="'వాళ్ళు చాలా కష్టపడ్డారు, వాళ్ళకి విపరీతమైన టాలెంట్ ఉంది' అని అనుకుంటాం.",
       kw={'hard': 4.4, 'talent': 6.75}, gap=0.5),
  dict(id='1c', clip='s1', a=8.8, b=10.56, scene='success', text='అది నిజమే కావచ్చు.', kw={'check': 9.0}, gap=0.9),
  dict(id='1d', clip='s1', a=10.627, b=16.24, scene='hidden', text='కానీ, ఆ విజయం వెనుక మన కంటికి కనిపించని కొన్ని అదృశ్య కారణాలు ఉంటాయి.', gap=0.6),
  dict(id='1e', clip='s1', a=16.32, b=19.76, scene='twowords', text='అవే — అదృష్టం... మరియు రిస్క్!', kw={'luck': 17.2, 'risk': 18.8}, gap=1.0),
  dict(id='1f', clip='s1', a=19.787, b=23.12, scene='coin', text='ఇవి రెండూ ఒకే నాణేనికి రెండు వైపులాంటివి.', kw={'coin': 20.96}, gap=0.7),
  dict(id='1g', clip='s1', a=23.2, b=25.68, scene='episode', text='ఈ రోజు మనం దీని గురించే మాట్లాడుకుందాం.', kw={'ep': 23.2}, gap=3.8),
  # ---- 2. core concept ----
  dict(id='2a', clip='s2', a=0.0, b=5.12, scene='world', text='ప్రపంచంలో జరిగే ప్రతీ సంఘటన వెనుక ఎన్నో అదృశ్య కారణాలు ఉంటాయి.', gap=0.6),
  dict(id='2b', clip='s2', a=5.147, b=12.88, scene='timing',
       subs=[[5.147, 'ముఖ్యంగా — సరైన సమయంలో, సరైన చోట ఉండటం...'], [9.147, 'అంటే టైమింగ్ — అనేది చాలా పెద్ద పాత్ర పోషిస్తుంది.']],
       kw={'clock': 6.24, 'pin': 7.52, 'timing': 9.84}, gap=0.9),
  dict(id='2c', clip='s2', a=14.56, b=17.28, scene='remember', text='మనం ఎప్పుడూ ఒక విషయాన్ని గుర్తుంచుకోవాలి:', gap=0.4),
  dict(id='2d', clip='s2', a=17.36, b=21.36, scene='coin2', text='అదృష్టం పనిచేసే చోటే, రిస్క్ కూడా పనిచేస్తుంది.', kw={'luck2': 17.36, 'risk2': 19.44}, gap=0.6),
  dict(id='2e', clip='s2', a=21.387, b=27.28, scene='fork',
       subs=[[21.387, 'ఒకే పరిస్థితి ఒకరికి అదృష్టాన్ని ఇస్తే,'], [24.24, 'మరొకరికి ఊహించని రిస్క్‌ను తీసుకురావచ్చు.']],
       kw={'forkA': 22.5, 'forkB': 24.24}, gap=0.6),
  dict(id='2f', clip='s2', a=27.307, b=30.48, scene='balance', text='అందుకే రెండింటినీ సమానంగా గౌరవించాలి.', kw={'level': 28.9}, gap=3.8),
  # ---- 3. the real story ----
  dict(id='3a', clip='s3', a=0.0, b=2.76, scene='bill', text='దీనికి బెస్ట్ ఎగ్జాంపుల్ — బిల్ గేట్స్.', kw={'name': 1.84}, gap=0.5),
  dict(id='3b', clip='s3', a=3.04, b=10.24, scene='school',
       subs=[[3.04, 'తన బాల్యంలోనే కంప్యూటర్ టైమ్‌షేరింగ్ యాక్సెస్ ఉన్న హైస్కూల్‌లో చదవడం'], [7.44, 'ఆయనకు దక్కిన ఒక అరుదైన అదృష్టం.']],
       kw={'computer': 4.2, 'rare': 8.667}, gap=0.6),
  dict(id='3c', clip='s3', a=10.32, b=14.48, scene='few', text='ఆ రోజుల్లో అలాంటి అవకాశం చాలా తక్కువ మందికి మాత్రమే ఉండేది.', kw={'few': 12.56}, gap=0.6),
  dict(id='3d', clip='s3', a=14.56, b=18.72, scene='rise', text='అది ఆయన జీవితాన్ని ఏ స్థాయికి తీసుకెళ్లిందో మనందరికీ తెలుసు.', gap=1.2),
  dict(id='3e', clip='s3', a=19.36, b=24.08, scene='friends', text='కానీ అదే స్కూల్‌కు చెందిన ఆయన స్నేహితుడు కెంట్ ఇవాన్స్ కూడా...', kw={'kent': 22.4}, gap=0.4),
  dict(id='3f', clip='s3', a=24.12, b=27.2, scene='friends', text='బిల్ గేట్స్ అంతే తెలివైనవాడు, ప్రతిభావంతుడు.', kw={'equal': 24.8}, gap=0.8),
  dict(id='3g', clip='s3', a=27.744, b=32.24, scene='mountain', text='దురదృష్టవశాత్తూ ఆయన ఒక పర్వతారోహణ ప్రమాదంలో మరణించారు.', gap=0.7),
  dict(id='3h', clip='s3', a=32.32, b=34.0, scene='mountain', text='అది ఒక ఊహించని రిస్క్!', kw={'unexpected': 32.88}, gap=1.6),
  dict(id='3i', clip='s3', a=35.013, b=37.36, scene='paths', text='ఇద్దరూ అంతే ప్రతిభావంతులైనా...', gap=0.3),
  dict(id='3j', clip='s3', a=37.413, b=42.96, scene='paths', text='అదృష్టం, రిస్క్ కారణంగా ఇద్దరి జీవిత గమనం పూర్తిగా వేరేలా మారిపోయింది.', kw={'split': 39.6}, gap=3.8),
  # ---- 4. conclusion + CTA ----
  dict(id='4a', clip='s4', a=0.08, b=5.52, scene='win', text='అందుకే ఫ్రెండ్స్, ఎవరి విజయాన్ని చూసినా 100% వాళ్ళ గొప్పతనం అనుకోకూడదు...', kw={'pct': 2.84}, gap=0.5),
  dict(id='4b', clip='s4', a=5.547, b=10.72, scene='lose', text='అలా అని ఎవరి ఓటమినైనా 100% వాళ్ళ చేతకానితనం అనుకోకూడదు.', kw={'pct2': 7.76}, gap=0.6),
  dict(id='4c', clip='s4', a=10.773, b=16.88, scene='unknown', text='ఎందుకంటే అదృష్టం, రిస్క్ ఎప్పుడు ఎవరిని ఎలా తాకుతాయో ఎవరూ చెప్పలేరు.', gap=1.3),
  dict(id='4d', clip='s4', a=17.84, b=19.76, scene='comment', text='ఈ పాయింట్ మీకు ఎలా అనిపించింది?', gap=0.4),
  dict(id='4e', clip='s4', a=19.84, b=23.76, scene='comment', text="మీ జీవితంలో 'సరైన టైమింగ్' వల్ల కలిగిన అనుభవం ఏదైనా ఉందా?", gap=0.3),
  dict(id='4f', clip='s4', a=23.84, b=25.92, scene='comment', text='కింద కామెంట్స్‌లో నాతో షేర్ చేయండి.', kw={'bubbles': 23.84}, gap=0.3),
  dict(id='4g', clip='s4', a=25.947, b=29.84, scene='subscribe', text='ఇలాంటి మరిన్ని ఇంట్రెస్టింగ్ విషయాల కోసం ఛానెల్‌ని సబ్స్క్రైబ్ చేసుకోండి.', kw={'sub': 28.64}, gap=0.4),
  dict(id='4h', clip='s4', a=29.92, b=31.44, scene='thanks', text='థాంక్యూ సో మచ్!', kw={'thanks': 29.92}, gap=0.0),
]
