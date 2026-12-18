# Narration lines for the long film. Times (a, b, subs, kw) are seconds inside each ElevenLabs take,
# taken from the word timestamps it returned. gap = pause after the line on the film timeline.
OUT_JS = 'timeline.js'
START = 0.5
GAP = 0.8
END_HOLD = 4.0
TARGET = None
EXTRA = 0.0
SPEED = 0.95
GAP_SCALE = 1.5

LINES = [
  # ---- 1. hook: the bend you cannot see ----
  dict(id='1a', clip='s1', a=0.08, b=4.56, scene='brain', text='మన మెదడుకు వేగం తెలుసు, కానీ చక్రవడ్డీ వేగం అర్థం కాదు.', kw={'speed': 0.88, 'cspeed': 2.64, 'nope': 3.84}, gap=0.8),
  dict(id='1b', clip='s1', a=5.12, b=12.4, scene='flat',
       subs=[[5.12, 'మొదటి కొన్ని సంవత్సరాలు ఏమీ జరగనట్లే అనిపిస్తుంది,'], [8.72, 'కష్టపడ్డా, దాచినా ఫలితం చదునుగానే ఉంటుంది.']],
       kw={'years': 5.707, 'work': 8.72, 'save': 9.72, 'flatline': 11.12}, gap=0.5),
  dict(id='1c', clip='s1', a=12.79, b=17.4, scene='flash',
       subs=[[12.79, 'కానీ అసలు మ్యాజిక్ ఎక్కడ దాగి ఉందో తెలుసా?'], [15.76, 'ఆ నిశ్శబ్ద కాలంలోనే!']], kw={'magic': 13.84, 'quiet': 16.0}, gap=0.5),
  dict(id='1d', clip='s1', a=17.76, b=22.32, scene='episode', text="ఈ రోజు 'నిశ్శబ్దంగా పెరిగే చక్రవడ్డీ' వెనుక ఉన్న అసలు నిజాన్ని చూద్దాం.", kw={'truth': 20.987}, gap=5.0),
  # ---- 2. time is the real power ----
  dict(id='2a', clip='s2', a=0.08, b=3.68, scene='exit', text='కాంపౌండింగ్ ప్రారంభంలో చాలా నెమ్మదిగా కనిపిస్తుంది.', kw={'slow': 2.0}, gap=0.3),
  dict(id='2b', clip='s2', a=3.76, b=7.387, scene='exit', text='అందుకే చాలామంది గ్రాఫ్ నిజంగా పైకి లేచేలోపే ఆపేస్తారు.', kw={'quit': 6.8}, gap=0.8),
  dict(id='2c', clip='s2', a=8.537, b=14.4, scene='snowball',
       subs=[[8.537, 'ఒక చిన్న మంచు బంతిని కొండ పైనుంచి వదిలితే,'], [11.627, 'మొదటి కొంత దూరం అది పెద్దగా కదలదు.']], kw={'roll': 10.72, 'barely': 13.52}, gap=0.2),
  dict(id='2d', clip='s2', a=14.42, b=19.84, scene='snowball', text='కానీ దూరం పెరిగేకొద్దీ దాని బరువు, వేగం ఊహించలేనంతగా మారుతాయి.',
       kw={'grow': 15.376, 'weight': 16.6, 'fast': 17.28, 'huge': 17.84}, gap=0.5),
  dict(id='2e', clip='s2', a=19.92, b=22.8, scene='hourglass', text='డబ్బులో కూడా సమయమే అసలు బలం.', kw={'timep': 20.96}, gap=0.3),
  dict(id='2f', clip='s2', a=22.88, b=28.24, scene='hourglass',
       subs=[[22.88, 'మనం తొందరపడి ఫలితం అడుగుతాం;'], [24.98, 'కానీ చక్రవడ్డీకి కావాల్సింది సమయం మాత్రమే.']], kw={'rush': 23.2, 'only': 27.147}, gap=5.0),
  # ---- 3. steadiness over speed ----
  dict(id='3a', clip='s3', a=0.067, b=4.52, scene='lure', text='కొద్దికాలం వచ్చే భారీ రిటర్న్స్ చూసి మనసు ఆకర్షితమవుతుంది.', kw={'big': 1.12, 'lure': 3.04}, gap=0.2),
  dict(id='3b', clip='s3', a=4.56, b=10.4, scene='lure', text='ఒక ఏడాదిలో 30% లేదా 40% లాభం వస్తే గొప్పగా అనిపిస్తుంది.', kw={'p30': 5.547, 'p40': 7.0, 'wow': 8.68}, gap=0.6),
  dict(id='3c', clip='s3', a=10.711, b=16.28, scene='race', text='కానీ నిజ జీవితంలో ఆ వేగాన్ని ఎక్కువ కాలం నిలబెట్టుకోవడం చాలా కష్టం.', kw={'hard': 15.36}, gap=0.2),
  dict(id='3d', clip='s3', a=16.32, b=24.173, scene='race',
       subs=[[16.32, 'దానికి బదులు, దశాబ్దాల పాటు ఆగకుండా కొనసాగే'], [19.84, 'సాధారణ రాబడి దీర్ఘకాలంలో ఎక్కువ సంపద ఇస్తుంది.']],
       kw={'decades': 17.44, 'steady': 19.84, 'wealth': 22.72}, gap=0.6),
  dict(id='3e', clip='s3', a=24.24, b=28.64, scene='stand', text='ఎందుకంటే లెక్కలో గెలవడం వేరు, ఆటలో నిలబడటం వేరు.', kw={'math': 25.28, 'stay': 26.8}, gap=0.3),
  dict(id='3f', clip='s3', a=28.72, b=31.92, scene='reset', text='మధ్యలో ఆగిపోతే చక్రవడ్డీ రీసెట్ అవుతుంది.', kw={'stopmid': 29.2, 'reset': 30.76}, gap=5.0),
  # ---- 4. why a safety buffer matters ----
  dict(id='4a', clip='s4', a=0.16, b=9.467, scene='deal',
       subs=[[0.16, 'దీనికి ప్రాక్టికల్ పాయింట్ చాలా సింపుల్:'], [2.816, 'ప్రతిసారి బెస్ట్ డీల్ వెతకడం కంటే,'], [5.467, 'మార్కెట్‌లో ఎక్కువ కాలం నిలదొక్కుకునే సేఫ్టీ బఫర్‌పై దృష్టి పెట్టండి.']],
       kw={'simple': 2.0, 'deal': 3.72, 'buffer': 7.787}, gap=0.8),
  dict(id='4b', clip='s4', a=10.64, b=17.92, scene='tower',
       subs=[[10.64, 'అత్యవసర నిధి, అతిగా అప్పులు లేకపోవడం, భరించగలిగే రిస్క్,'], [15.627, 'ఇవి లాభంలా కనిపించకపోవచ్చు.']],
       kw={'fund': 10.64, 'debt': 12.133, 'bear': 14.0, 'noprofit': 16.08}, gap=0.2),
  dict(id='4c', clip='s4', a=17.94, b=23.12, scene='tower', text='కానీ కష్టకాలంలో మిమ్మల్ని బయటకు నెట్టేయకుండా కాపాడే కవచం ఇదే.', kw={'storm': 18.64, 'shield': 21.52}, gap=0.6),
  dict(id='4d', clip='s4', a=23.6, b=27.68, scene='onside', text='మీరు మార్కెట్‌లో ఉన్నంత కాలమే చక్రవడ్డీ మీ పక్షాన ఉంటుంది.', kw={'inmarket': 24.56, 'side': 26.587}, gap=5.0),
  # ---- 5. close + comment prompt ----
  dict(id='5a', clip='s5', a=0.16, b=5.56, scene='final',
       subs=[[0.16, 'భారీ స్పీడ్ కంటే, ఆగని ప్రయాణం ముఖ్యం.'], [3.52, 'మీ ప్లాన్‌లో నిలబడే శక్తి ఉందా?']], kw={'journey': 1.68, 'plan': 3.696}, gap=0.8),
  dict(id='5b', clip='s5', a=6.617, b=10.64, scene='comment',
       subs=[[6.617, 'మీ దృష్టిలో సేఫ్టీ బఫర్ అంటే ఏంటి?'], [9.08, 'కింద కామెంట్‌లో షేర్ చేయండి.']], gap=0.1),
  dict(id='5c', clip='s5', a=10.72, b=13.6, scene='sub', text='ఇలాంటి మరిన్ని ఎపిసోడ్స్ కోసం సబ్‌స్క్రైబ్ చేసుకోండి.', kw={'sub': 12.4}, gap=0.0),
]
