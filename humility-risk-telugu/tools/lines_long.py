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
  # ---- 1. introduction ----
  dict(id='1a', clip='s1', a=0.16, b=3.84, scene='win', text='మనకు ఏదైనా పెద్ద విజయం లేదా లాభం వచ్చినప్పుడు,', gap=0.2),
  dict(id='1b', clip='s1', a=3.88, b=7.68, scene='ego', text="'ఇదంతా నా ప్రతిభ వల్లే వచ్చింది' అని అనుకోవడం సహజం.", kw={'me': 4.56, 'natural': 6.827}, gap=0.4),
  dict(id='1c', clip='s1', a=7.76, b=13.547, scene='fail',
       subs=[[7.76, 'అలాగే, మనకు లేదా ఇతరులకు'], [10.4, 'ఏదైనా నష్టం లేదా వైఫల్యం జరిగినప్పుడు,']], kw={'loss': 10.88}, gap=0.2),
  dict(id='1d', clip='s1', a=13.573, b=20.08, scene='blame',
       subs=[[13.573, "'అంతా వాళ్ళ తప్పు' లేదా"], [15.64, "'నా చేతకానితనం వల్లే ఇలా జరిగింది' అని నిందించుకుంటూ ఉంటాం."]],
       kw={'them': 14.08, 'bself': 15.947}, gap=0.6),
  dict(id='1e', clip='s1', a=20.147, b=25.28, scene='episode', text='కానీ, మన విజయంలో అదృష్టాన్ని గుర్తించడం, వైఫల్యంలో రిస్క్‌ను గౌరవించడం వల్ల',
       kw={'eluck': 21.733, 'erisk': 24.2}, gap=0.1),
  dict(id='1f', clip='s1', a=25.36, b=29.84, scene='episode', text='మన ఆలోచనల్లో ఎలాంటి మార్పు వస్తుందో ఈ రోజు మాట్లాడుకుందాం.', gap=3.6),
  # ---- 2. recognising luck in success ----
  dict(id='2a', clip='s2', a=0.0, b=10.4, scene='accept',
       subs=[[0.0, 'మన విజయంలో మన కష్టం, తెలివితేటలు ఎంత ఉన్నాయో..'], [4.64, 'అదృష్టం లేదా సరైన పరిస్థితుల పాత్ర కూడా'], [8.0, 'కొంతమేర ఉండొచ్చని అంగీకరిస్తే,']],
       kw={'effort': 1.52, 'luck': 4.64, 'accept': 9.147}, gap=0.1),
  dict(id='2b', clip='s2', a=10.427, b=12.24, scene='humble', text='మనకు అహంకారం తగ్గుతుంది.', kw={'ego': 10.96}, gap=0.3),
  dict(id='2c', clip='s2', a=13.84, b=16.48, scene='humble', text='విజయం వచ్చినప్పుడు వినయం పెరుగుతుంది.', kw={'grow': 15.12}, gap=0.5),
  dict(id='2d', clip='s2', a=16.56, b=21.6, scene='empathy', text='అంతేకాకుండా, ఇతరుల పరిస్థితులను అర్థం చేసుకునే తత్వం అలవడుతుంది.', kw={'understand': 18.987}, gap=0.4),
  dict(id='2e', clip='s2', a=21.64, b=27.28, scene='tailwind',
       subs=[[21.64, "'నాకు కలిసి వచ్చిన పరిస్థితులు"], [23.52, "అందరికీ కలిసి రాకపోవచ్చు' అనే అవగాహన ఏర్పడుతుంది."]], kw={'all': 23.52}, gap=3.6),
  # ---- 3. respecting risk in failure ----
  dict(id='3a', clip='s3', a=0.16, b=10.88, scene='storm',
       subs=[[0.16, 'మన జీవితంలో లేదా ఇతరుల జీవితంలో ఏదైనా వైఫల్యం జరిగినప్పుడు,'], [5.12, 'దాని వెనుక రిస్క్ లేదా మన నియంత్రణలో లేని'], [8.267, 'పరిస్థితులు కూడా ఉండవచ్చని గ్రహించాలి.']],
       kw={'risk': 5.76, 'control': 7.16}, gap=0.5),
  dict(id='3b', clip='s3', a=11.4, b=13.52, scene='control', text='ప్రతిదీ మన చేతుల్లో ఉండదు.', kw={'hands': 12.187}, gap=0.3),
  dict(id='3c', clip='s3', a=13.6, b=18.56, scene='detour', text='ఊహించని మార్పులు లేదా పరిస్థితులు ఎదురైనప్పుడు ఫలితం మారిపోవచ్చు.', kw={'change': 14.187, 'result': 16.88}, gap=0.4),
  dict(id='3d', clip='s3', a=18.587, b=24.32, scene='calm',
       subs=[[18.587, 'ఇలా రిస్క్‌ను అర్థం చేసుకుంటే,'], [20.56, 'మన మీద మనకు ఉండే అనవసరమైన ఆత్మవిమర్శ తగ్గుతుంది,']], kw={'self': 22.56, 'less': 23.44}, gap=0.2),
  dict(id='3e', clip='s3', a=24.347, b=28.48, scene='noblame', text='అలాగే ఇతరుల మీద అనవసరమైన నిందలు వేయడం కూడా తగ్గుతుంది.', kw={'blame': 26.68, 'less2': 27.68}, gap=3.6),
  # ---- 4. conclusion + CTA ----
  dict(id='4a', clip='s4', a=0.16, b=5.84, scene='twoway', text='విజయం వచ్చినప్పుడు వినయంగా ఉండటం, వైఫల్యం వచ్చినప్పుడు వాస్తవికంగా ఆలోచించడం',
       kw={'humble': 1.32, 'real': 4.12}, gap=0.1),
  dict(id='4b', clip='s4', a=5.867, b=8.44, scene='peace', text='మనకు మానసిక ప్రశాంతతను ఇస్తుంది.', kw={'peace': 6.8}, gap=0.3),
  dict(id='4c', clip='s4', a=8.48, b=16.4, scene='motto',
       subs=[[8.48, 'అదృష్టాన్ని గుర్తించడం, రిస్క్‌ను గౌరవించడం అనేది'], [12.08, 'మన ఆర్థిక మరియు వ్యక్తిగత జీవితానికి చాలా అవసరం.']],
       kw={'money': 12.4, 'life': 13.46}, gap=0.8),
  dict(id='4d', clip='s4', a=16.48, b=20.92, scene='comment',
       subs=[[16.48, 'ఈ పాయింట్ మీకు ఎలా అనిపించింది?'], [18.667, 'మీ అభిప్రాయాన్ని కామెంట్స్‌లో చెప్పండి.']], gap=0.3),
  dict(id='4e', clip='s4', a=20.96, b=24.333, scene='subscribe', text='ఇలాంటి మరిన్ని విషయాల కోసం ఛానెల్‌ని సబ్స్క్రైబ్ చేసుకోండి.', kw={'sub': 23.067}, gap=0.3),
  dict(id='4f', clip='s4', a=24.4, b=25.28, scene='thanks', text='థాంక్యూ!', kw={'thanks': 24.4}, gap=0.0),
]
